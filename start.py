#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
start.py — 台风预测系统 一键启动脚本
用法：python start.py          → 完整启动（迁移 + 导入数据 + 前后端）
      python start.py --quick  → 快速启动（跳过数据导入）
      python start.py --init   → 仅初始化（迁移 + 导入数据，不启动服务）

可以拷贝到任意电脑上运行，自动完成环境检查、依赖安装、数据库初始化。
"""
import os
import sys
import time
import signal
import subprocess
import argparse
import platform
import io

# ---- 强制 UTF-8 输出（Windows GBK 终端兼容） ----
if platform.system() == "Windows":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    # 设置控制台代码页为 UTF-8
    try:
        subprocess.run(["chcp", "65001"], capture_output=True, shell=True)
    except Exception:
        pass

# ============================================================
# 路径配置
# ============================================================
ROOT = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(ROOT, "backend")
FRONTEND_DIR = os.path.join(ROOT, "frontend")
REQUIREMENTS_TXT = os.path.join(ROOT, "requirements.txt")

# 服务端口
BACKEND_HOST = "0.0.0.0"
BACKEND_PORT = 12340
FRONTEND_HOST = "0.0.0.0"
FRONTEND_PORT = 12341

# 管理员账号
ADMIN_USER = "admin"
ADMIN_PASS = "admin"
ADMIN_EMAIL = "admin@admin.com"

# 存储子进程
processes = []


# ============================================================
# 工具函数
# ============================================================
IS_WIN = platform.system() == "Windows"


def _run(cmd, **kwargs):
    """subprocess.run 包装，Windows 下默认使用 utf-8 编码"""
    if IS_WIN:
        kwargs.setdefault("encoding", "utf-8")
        kwargs.setdefault("errors", "replace")
        # 强制子进程也使用 UTF-8（解决 Django manage 命令的 GBK 问题）
        env = kwargs.get("env", os.environ.copy())
        env["PYTHONIOENCODING"] = "utf-8"
        env["PYTHONUTF8"] = "1"
        kwargs["env"] = env
    return subprocess.run(cmd, **kwargs)


def print_header(title):
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}")


def find_cmd(name):
    """查找可执行命令（自动处理 Windows 后缀）"""
    try:
        if IS_WIN:
            for suffix in [".cmd", ".exe", ""]:
                r = _run([name + suffix, "--version"], capture_output=True,
                         text=True, shell=True, encoding="utf-8", errors="replace")
                if r.returncode == 0:
                    return name + suffix
        else:
            r = _run([name, "--version"], capture_output=True, text=True)
            if r.returncode == 0:
                return name
    except Exception:
        pass
    return name


# ============================================================
# 环境检查
# ============================================================
def check_python():
    """检查 Python 环境"""
    print_header("检查 Python 环境")
    try:
        r = _run([sys.executable, "--version"], capture_output=True, text=True)
        print(f"  Python: {r.stdout.strip()}")
    except Exception:
        print("  ✗ 找不到 Python，请先安装 Python 3.11+")
        return False
    return True


def check_django():
    """检查 Django 是否可用，不可用则安装依赖"""
    print_header("检查依赖")
    try:
        r = _run(
            [sys.executable, "-c", "import django; print(django.VERSION)"],
            capture_output=True, text=True, cwd=BACKEND_DIR,
        )
        if r.returncode == 0:
            print(f"  Django: {r.stdout.strip()}")
            return True
    except Exception:
        pass

    print("  ⚠ Django 未安装，正在安装依赖...")
    install_deps()
    return True


def install_deps():
    """安装后端依赖（优先 requirements.txt pip 安装，最稳定）"""
    # 方案 1：pip install -r requirements.txt
    if os.path.exists(REQUIREMENTS_TXT):
        req_path = REQUIREMENTS_TXT
    else:
        req_path = os.path.join(BACKEND_DIR, "requirements.txt")

    if os.path.exists(req_path):
        print(f"  pip install -r {os.path.basename(req_path)} ...")
        r = _run(
            [sys.executable, "-m", "pip", "install", "-r", req_path],
            cwd=BACKEND_DIR,
        )
        if r.returncode == 0:
            print("  ✓ 依赖安装完成")
            _verify_deps()
            return
        print("  ⚠ requirements.txt 安装失败，尝试逐个安装核心依赖...")

    # 方案 2：逐个安装核心依赖
    deps = [
        "django", "djangorestframework", "django-cors-headers",
        "django-environ", "django-filter", "drf-yasg",
        "numpy", "pandas", "matplotlib", "seaborn",
        "torch", "scikit-learn", "joblib",
        "pillow", "python-dotenv", "requests", "openai",
    ]
    _run([sys.executable, "-m", "pip", "install"] + deps)
    print("  ✓ 依赖安装完成")
    _verify_deps()


def _verify_deps():
    """验证关键依赖是否正确安装"""
    critical = {
        "django": "Django",
        "torch": "PyTorch（LSTM 预测必需）",
        "numpy": "NumPy",
        "pandas": "Pandas",
        "sklearn": "Scikit-learn",
    }
    missing = []
    for mod, desc in critical.items():
        try:
            __import__(mod)
        except ImportError:
            missing.append(f"    ✗ {mod} — {desc}")
    if missing:
        print("  ⚠ 以下关键依赖未安装成功，LSTM 预测等功能可能不可用：")
        for m in missing:
            print(m)
        print("  请手动运行: pip install -r requirements.txt")
    else:
        print("  ✓ 所有关键依赖验证通过")


def check_frontend():
    """检查前端依赖"""
    print_header("检查前端环境")
    node_modules = os.path.join(FRONTEND_DIR, "node_modules")
    if os.path.exists(node_modules):
        print("  ✓ 前端依赖就绪")
        return True

    print("  node_modules 不存在，正在 npm install ...")
    npm = find_cmd("npm")
    try:
        r = _run([npm, "install"], cwd=FRONTEND_DIR, shell=IS_WIN)
        if r.returncode != 0:
            print("  ⚠ npm install 失败，请手动在 frontend/ 目录执行 npm install")
            return False
    except FileNotFoundError:
        print("  ⚠ 找不到 npm，请安装 Node.js")
        return False
    print("  ✓ 前端依赖就绪")
    return True


# ============================================================
# 数据库初始化
# ============================================================
def init_database():
    """数据库迁移 + 数据导入 + 创建管理员"""
    print_header("数据库初始化")

    # 1. 生成迁移文件（database 的 models 需要迁移）
    print("\n[1/4] 生成迁移文件...")
    _run([sys.executable, "manage.py", "makemigrations", "database"],
         cwd=BACKEND_DIR)

    # 2. 执行迁移（处理迁移历史不一致的情况）
    print("\n[2/4] 执行数据库迁移...")
    r = _run([sys.executable, "manage.py", "migrate"], cwd=BACKEND_DIR)
    if r.returncode != 0:
        # 如果迁移历史不一致（如从其他电脑拷贝了 DB），删除旧库重试
        print("  ⚠ 迁移冲突，删除旧数据库重试...")
        _delete_db_file()
        r = _run([sys.executable, "manage.py", "migrate"], cwd=BACKEND_DIR)
        if r.returncode != 0:
            print("  ✗ 数据库迁移失败")
            return False
    print("  ✓ 迁移完成")

    # 3. 导入台风数据集
    print("\n[3/4] 导入台风数据集...")
    r = _run(
        [sys.executable, "manage.py", "import_dataset", "--skip-if-exists"],
        cwd=BACKEND_DIR,
    )
    if r.returncode == 0:
        print("  ✓ 数据集导入完成")
    else:
        print("  ⚠ 数据集导入失败（可稍后手动导入）")

    # 4. 创建管理员（设置 DJANGO_SETTINGS_MODULE 后运行）
    print("\n[4/4] 创建管理员账号...")
    create_admin_script = (
        "import os; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')\n"
        "import django; django.setup()\n"
        "from django.contrib.auth import get_user_model\n"
        "User = get_user_model()\n"
        "u, created = User.objects.get_or_create(\n"
        "    username='{ADMIN_USER}',\n"
        "    defaults={{'email': '{ADMIN_EMAIL}', 'role': 'admin'}}\n"
        ")\n"
        "if created:\n"
        "    u.set_password('{ADMIN_PASS}')\n"
        "    u.save()\n"
        "    print('  [OK] Admin created: {ADMIN_USER} / {ADMIN_PASS}')\n"
        "else:\n"
        "    print('  [OK] Admin already exists')\n"
    ).format(ADMIN_USER=ADMIN_USER, ADMIN_EMAIL=ADMIN_EMAIL, ADMIN_PASS=ADMIN_PASS)
    tmp_script = os.path.join(BACKEND_DIR, "_create_admin.py")
    with open(tmp_script, "w", encoding="utf-8") as f:
        f.write(create_admin_script)
    _run([sys.executable, tmp_script], cwd=BACKEND_DIR)
    try:
        os.remove(tmp_script)
    except Exception:
        pass
    return True


def _delete_db_file():
    """删除 SQLite 数据库文件"""
    import glob
    # 常见的 SQLite 数据库位置
    patterns = [
        os.path.join(BACKEND_DIR, "storage", "db", "*.sqlite3"),
        os.path.join(BACKEND_DIR, "*.sqlite3"),
    ]
    for pattern in patterns:
        for f in glob.glob(pattern):
            try:
                os.remove(f)
                print(f"  已删除: {f}")
            except Exception as e:
                print(f"  无法删除 {f}: {e}")


# ============================================================
# 服务启动
# ============================================================
def start_backend():
    """启动 Django 开发服务器"""
    print_header("启动后端服务")
    print(f"  Django 开发服务器: http://{BACKEND_HOST}:{BACKEND_PORT}")

    proc = subprocess.Popen(
        [sys.executable, "manage.py", "runserver",
         f"{BACKEND_HOST}:{BACKEND_PORT}", "--noreload"],
        cwd=BACKEND_DIR,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    processes.append(("Django", proc))
    print(f"  ✓ 后端已启动 PID={proc.pid}")


def start_frontend():
    """启动 Vite 前端开发服务器"""
    print_header("启动前端服务")
    print(f"  Vite 开发服务器: http://localhost:{FRONTEND_PORT}")

    npx = find_cmd("npx")
    proc = subprocess.Popen(
        [npx, "vite", "--host", FRONTEND_HOST, "--port", str(FRONTEND_PORT)],
        cwd=FRONTEND_DIR,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        shell=IS_WIN,
    )
    processes.append(("Vite", proc))
    print(f"  ✓ 前端已启动 PID={proc.pid}")


# ============================================================
# 优雅退出
# ============================================================
def cleanup(signum=None, frame=None):
    """终止所有子进程"""
    print("\n\n正在关闭服务...")
    for name, proc in processes:
        if proc.poll() is None:
            print(f"  终止 {name} (PID={proc.pid})...")
            if IS_WIN:
                _run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                     capture_output=True)
            else:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
    print("所有服务已关闭。")
    sys.exit(0)


# ============================================================
# 主流程
# ============================================================
def main():
    parser = argparse.ArgumentParser(
        description="台风预测系统 — 一键启动脚本",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python start.py          完整启动（初始化数据库 + 前后端）
  python start.py --quick  快速启动（跳过初始化）
  python start.py --init   仅初始化数据库（不启动服务）
        """,
    )
    parser.add_argument("--quick", action="store_true", help="跳过数据库初始化")
    parser.add_argument("--init", action="store_true", help="仅初始化数据库，不启动服务")
    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("    🌪️  台风路径与强度预测系统")
    print("    基于 LSTM 的台风路径与强度分析及预测")
    print("=" * 60)

    # ---------- 检查环境 ----------
    if not check_python():
        sys.exit(1)
    check_django()

    # ---------- 初始化数据库 ----------
    if not args.quick:
        init_database()
    else:
        print_header("快速模式")
        print("  跳过数据库初始化")

    if args.init:
        print_header("初始化完成")
        print(f"  后端启动: cd backend && python manage.py runserver {BACKEND_HOST}:{BACKEND_PORT}")
        print(f"  前端启动: cd frontend && npm run dev")
        return

    # ---------- 检查前端 ----------
    check_frontend()

    # ---------- 注册退出处理 ----------
    signal.signal(signal.SIGINT, cleanup)
    signal.signal(signal.SIGTERM, cleanup)
    if not IS_WIN:
        signal.signal(signal.SIGHUP, cleanup)

    # ---------- 启动服务 ----------
    start_backend()
    time.sleep(2)
    start_frontend()

    print_header("系统就绪")
    print(f"  🌐 前端页面:   http://localhost:{FRONTEND_PORT}")
    print(f"  🔧 后端 API:   http://localhost:{BACKEND_PORT}/api/")
    print(f"  📖 Swagger:    http://localhost:{BACKEND_PORT}/swagger/")
    print(f"  👤 管理员账号: {ADMIN_USER} / {ADMIN_PASS}")
    print(f"\n  按 Ctrl+C 停止所有服务\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        cleanup()


if __name__ == "__main__":
    main()
