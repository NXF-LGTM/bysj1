#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
一键运行所有测试
用法: python test/run_tests.py              # 全部测试
      python test/run_tests.py --backend    # 仅后端
      python test/run_tests.py --frontend   # 仅前端
      python test/run_tests.py --algorithm  # 仅算法
"""
import os
import sys
import subprocess
import platform

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(ROOT, 'backend')
FRONTEND_DIR = os.path.join(ROOT, 'frontend')
TEST_DIR = os.path.join(ROOT, 'test')

IS_WIN = platform.system() == 'Windows'


def run(cmd, cwd=None):
    print(f"\n{'='*60}")
    print(f"  {cmd if isinstance(cmd, str) else ' '.join(cmd)}")
    print(f"{'='*60}")
    env = os.environ.copy()
    env.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    env['PYTHONIOENCODING'] = 'utf-8'
    env['PYTHONUTF8'] = '1'
    # 将项目根目录加入 PYTHONPATH，以便 test.backend.* 可被导入
    pythonpath = ROOT
    if 'PYTHONPATH' in env:
        pythonpath = ROOT + os.pathsep + env['PYTHONPATH']
    env['PYTHONPATH'] = pythonpath
    return subprocess.run(cmd, cwd=cwd or ROOT, env=env)


def run_backend():
    """运行 Django 后端测试"""
    print("\n>>> 后端 API 测试 <<<")
    python = sys.executable
    return run([
        python, '-m', 'django', 'test',
        'test.backend.test_auth',
        'test.backend.test_dataset',
        'test.backend.test_typhoon_query',
        'test.backend.test_statistics',
        'test.backend.test_typhoon_compare',
        'test.backend.test_lstm_predict',
        'test.backend.test_evaluation',
        '--verbosity=2',
        '--keepdb',
    ], cwd=BACKEND_DIR)


def run_algorithm():
    """运行算法模块测试（pytest）"""
    print("\n>>> 算法模块测试 <<<")
    python = sys.executable
    test_file = os.path.join(TEST_DIR, 'algorithm', 'test_prediction_service.py')
    return run([python, '-m', 'pytest', test_file, '-v', '--tb=short'])


def run_frontend():
    """运行前端测试（vitest）"""
    print("\n>>> 前端测试 <<<")
    npx = 'npx.cmd' if IS_WIN else 'npx'
    return run([npx, 'vitest', 'run'], cwd=FRONTEND_DIR)


def main():
    import argparse
    parser = argparse.ArgumentParser(description='运行台风预测系统测试')
    parser.add_argument('--backend', action='store_true', help='仅运行后端测试')
    parser.add_argument('--frontend', action='store_true', help='仅运行前端测试')
    parser.add_argument('--algorithm', action='store_true', help='仅运行算法测试')
    args = parser.parse_args()

    # 将所有测试源目录添加到 sys.path
    sys.path.insert(0, BACKEND_DIR)

    results = {}
    all_tests = not (args.backend or args.frontend or args.algorithm)

    if all_tests or args.backend:
        results['backend'] = run_backend().returncode
    if all_tests or args.algorithm:
        results['algorithm'] = run_algorithm().returncode
    if all_tests or args.frontend:
        results['frontend'] = run_frontend().returncode

    # 打印汇总
    print(f"\n{'='*60}")
    print("  测试汇总")
    print(f"{'='*60}")
    passed = True
    for name, code in results.items():
        status = '[PASS]' if code == 0 else '[FAIL]'
        print(f"  {name}: {status}")
        if code != 0:
            passed = False

    sys.exit(0 if passed else 1)


if __name__ == '__main__':
    main()
