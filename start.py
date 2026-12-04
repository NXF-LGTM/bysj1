#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
start.py — 台风预测系统 一键启动脚本

用法：python start.py          → 完整启动（自动创建 venv + 安装依赖 + 初始化 + 前后端）
      python start.py --quick  → 快速启动（跳过数据库初始化）
      python start.py --init   → 仅初始化（创建 venv + 安装依赖 + 迁移 + 导入数据）
      python start.py --setup  → 仅环境搭建（创建 venv + 安装依赖，不启动）

流程：
  1. 检查 Python 环境
  2. 检查/创建虚拟环境（.venv）
  3. 虚拟环境下安装后端依赖（requirements.txt）
  4. 检查前端环境（Node.js + npm install）
  5. 数据库迁移 + 导入台风数据 + 创建管理员
  6. 启动 Django 后端 → 轮询等待就绪
  7. 启动 Vite 前端 → 轮询等待就绪
  8. 输出前后端地址，不自动打开浏览器
"""

import os
import sys
import time
import signal
import subprocess
import argparse
import platform
import io
import socket

# ---- 强制 UTF-8 输出（Windows GBK 终端兼容） ----
IS_WIN = platform.system() == "Windows"
if IS_WIN:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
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
VENV_DIR = os.path.join(ROOT, ".venv")
REQUIREMENTS_TXT = os.path.join(ROOT, "requirements.txt")

# 虚拟环境中的可执行文件路径
if IS_WIN:
    VENV_PYTHON = os.path.join(VENV_DIR, "Scripts", "python.exe")
    VENV_PIP = os.path.join(VENV_DIR, "Scripts", "pip.exe")
else:
    VENV_PYTHON = os.path.join(VENV_DIR, "bin", "python")
    VENV_PIP = os.path.join(VENV_DIR, "bin", "pip")

# 服务端口
BACKEND_HOST = "127.0.0.1"
BACKEND_PORT = 12340
FRONTEND_HOST = "127.0.0.1"
FRONTEND_PORT = 12341

# 健康检查配置
HEALTH_CHECK_TIMEOUT = 60   # 最多等 60 秒
HEALTH_CHECK_INTERVAL = 1.5  # 每 1.5 秒检查一次

# 管理员账号
ADMIN_USER = "admin"
ADMIN_PASS = "admin"
ADMIN_EMAIL = "admin@admin.com"

# 存储子进程
processes = []


# ============================================================
# 工具函数
# ============================================================
def _run(cmd, **kwargs):
    """subprocess.run 包装，Windows 下默认 UTF-8"""
    if IS_WIN:
        kwargs.setdefault("encoding", "utf-8")
        kwargs.setdefault("errors", "replace")
        env = kwargs.get("env", os.environ.copy())
        env["PYTHONIOENCODING"] = "utf-8"
        env["PYTHONUTF8"] = "1"
        kwargs["env"] = env
    return subprocess.run(cmd, **kwargs)


def print_header(title):
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}")


def print_step(step, total, desc):
    print(f"\n  [{step}/{total}] {desc}...", end=" ", flush=True)


def print_ok():
    print("✓")


def print_fail(reason=""):
    print(f"✗  {reason}")


def find_cmd(name):
    """查找可执行命令"""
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


def is_port_open(host, port, timeout=2):
    """检查端口是否可连接（TCP 连接成功即认为服务就绪）"""
    try:
        sock = socket.create_connection((host, port), timeout=timeout)
        sock.close()
        return True
    except (socket.timeout, socket.error, ConnectionRefusedError):
        return False


def wait_for_service(host, port, name, timeout=HEALTH_CHECK_TIMEOUT):
    """轮询等待服务就绪，返回是否成功"""
    print(f"  等待 {name} ({host}:{port}) 就绪...", end=" ", flush=True)
    start = time.time()
    while time.time() - start < timeout:
        if is_port_open(host, port):
            elapsed = time.time() - start
            print(f"✓ ({elapsed:.1f}s)")
            return True
        time.sleep(HEALTH_CHECK_INTERVAL)
    print(f"✗ ({timeout}s 超时)")
    return False


def open_browser(url):
    """打开浏览器"""
    print(f"\n  正在打开浏览器: {url}")
    try:
        if IS_WIN:
            # 使用 Edge 无痕窗口（和 start.bat 一致）
            _run(["start", "msedge", "--inprivate", url], shell=True)
        else:
            _run(["xdg-open", url])
    except Exception:
        print(f"  无法自动打开浏览器，请手动访问: {url}")


# ============================================================
# Step 1: 检查 Python 环境
# ============================================================
def check_python():
    """检查 Python 版本"""
    print_header("Step 1: 检查 Python 环境")
    try:
        r = _run([sys.executable, "--version"], capture_output=True, text=True)
        ver = r.stdout.strip()
        print(f"  Python: {ver}")
        # 解析版本号
        import re
        match = re.search(r'(\d+)\.(\d+)', ver)
        if match:
            major, minor = int(match.group(1)), int(match.group(2))
            if major < 3 or (major == 3 and minor < 11):
                print(f"  ⚠ 需要 Python 3.11+，当前为 {major}.{minor}")
                return False
        return True
    except Exception:
        print("  ✗ 找不到 Python，请先安装 Python 3.11+")
        return False


# ============================================================
# Step 2: 虚拟环境
# ============================================================
def setup_venv():
    """检查/创建虚拟环境，返回 venv python 路径"""
    print_header("Step 2: 虚拟环境")

    if os.path.exists(VENV_PYTHON):
        print(f"  ✓ 虚拟环境已存在: {VENV_DIR}")
        # 验证 venv 可用
        r = _run([VENV_PYTHON, "--version"], capture_output=True, text=True)
        if r.returncode == 0:
            print(f"  Python: {r.stdout.strip()}")
            return True
        else:
            print("  ⚠ 虚拟环境损坏，重新创建...")
            _run([sys.executable, "-m", "venv", VENV_DIR, "--clear"])

    else:
        print(f"  创建虚拟环境: {VENV_DIR}")
        r = _run([sys.executable, "-m", "venv", VENV_DIR])
        if r.returncode != 0:
            print("  ✗ 创建虚拟环境失败")
            return False

    # 验证
    if os.path.exists(VENV_PYTHON):
        r = _run([VENV_PYTHON, "--version"], capture_output=True, text=True)
        print(f"  ✓ 虚拟环境就绪: {r.stdout.strip()}")
        return True
    else:
        print("  ✗ 虚拟环境创建后无法找到 Python")
        return False


# ============================================================
# Step 3: 安装后端依赖
# ============================================================
def install_deps():
    """在虚拟环境下安装 requirements.txt"""
    print_header("Step 3: 安装后端依赖")

    if not os.path.exists(REQUIREMENTS_TXT):
        print("  ⚠ requirements.txt 不存在，跳过")
        return True

    print(f"  pip install -r requirements.txt")
    print(f"  (可能需要 5-15 分钟，包含 PyTorch ~2.5GB)")
    print()

    r = _run([VENV_PIP, "install", "-r", REQUIREMENTS_TXT],
             cwd=ROOT)

    if r.returncode == 0:
        print("\n  ✓ 后端依赖安装完成")
        return _verify_deps()
    else:
        print("\n  ⚠ 部分依赖安装可能失败，尝试验证关键依赖...")
        return _verify_deps()


def _verify_deps():
    """验证关键依赖"""
    critical = {
        "django": "Django",
        "torch": "PyTorch（LSTM 预测必需）",
        "numpy": "NumPy",
        "pandas": "Pandas",
        "sklearn": "Scikit-learn",
        "yaml": "PyYAML",
    }
    missing = []
    for mod, desc in critical.items():
        r = _run([VENV_PYTHON, "-c", f"import {mod}"], capture_output=True, text=True)
        if r.returncode != 0:
            missing.append(f"    ✗ {mod} — {desc}")
    if missing:
        print("  ⚠ 以下关键依赖未安装成功：")
        for m in missing:
            print(m)
        print(f"  请手动运行: {VENV_PIP} install -r requirements.txt")
        return False
    else:
        print("  ✓ 所有关键依赖验证通过")
        return True


# ============================================================
# Step 4: 检查前端环境
# ============================================================
def check_frontend():
    """检查 Node.js 并安装前端依赖"""
    print_header("Step 4: 前端环境")

    # 检查 node_modules
    node_modules = os.path.join(FRONTEND_DIR, "node_modules")
    if os.path.exists(node_modules):
        print("  ✓ 前端依赖已就绪")
        return True

    print("  正在 npm install ...")
    npm = find_cmd("npm")
    try:
        r = _run([npm, "install"], cwd=FRONTEND_DIR, shell=IS_WIN)
        if r.returncode == 0:
            print("  ✓ 前端依赖安装完成")
            return True
        else:
            print("  ⚠ npm install 失败，请手动在 frontend/ 目录执行 npm install")
            return False
    except FileNotFoundError:
        print("  ⚠ 找不到 npm，请安装 Node.js 18+")
        print("        https://nodejs.org/")
        return False


# ============================================================
# Step 5: 数据库初始化
# ============================================================
def init_database():
    """数据库迁移 + 数据导入 + 创建管理员"""
    print_header("Step 5: 数据库初始化")

    # 1. 生成迁移文件
    print_step(1, 4, "生成迁移文件")
    r = _run([VENV_PYTHON, "manage.py", "makemigrations", "database"],
             cwd=BACKEND_DIR)
    if r.returncode == 0:
        print_ok()
    else:
        print_fail()

    # 2. 执行迁移
    print_step(2, 4, "执行数据库迁移")
    r = _run([VENV_PYTHON, "manage.py", "migrate"], cwd=BACKEND_DIR)
    if r.returncode != 0:
        print_fail("删除旧库重试...")
        _delete_db_file()
        r = _run([VENV_PYTHON, "manage.py", "migrate"], cwd=BACKEND_DIR)
        if r.returncode != 0:
            print_fail("数据库迁移失败")
            return False
    print_ok()

    # 3. 导入台风数据集
    print_step(3, 4, "导入台风数据集")
    r = _run(
        [VENV_PYTHON, "manage.py", "import_dataset", "--skip-if-exists"],
        cwd=BACKEND_DIR,
    )
    if r.returncode == 0:
        print_ok()
    else:
        print_fail("可稍后手动导入")

    # 4. 创建管理员
    print_step(4, 4, "创建管理员账号")
    create_admin_script = f'''import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()
u, created = User.objects.get_or_create(
    username='{ADMIN_USER}',
    defaults={{'email': '{ADMIN_EMAIL}', 'role': 'admin'}}
)
if created:
    u.set_password('{ADMIN_PASS}')
    u.save()
    print('  [OK] Admin created: {ADMIN_USER} / {ADMIN_PASS}')
else:
    print('  [OK] Admin already exists')
'''
    tmp_script = os.path.join(BACKEND_DIR, "_create_admin.py")
    with open(tmp_script, "w", encoding="utf-8") as f:
        f.write(create_admin_script)
    r = _run([VENV_PYTHON, tmp_script], cwd=BACKEND_DIR)
    try:
        os.remove(tmp_script)
    except Exception:
        pass
    if r.returncode == 0:
        print_ok()
    else:
        print_fail()

    return True


def _delete_db_file():
    """删除 SQLite 数据库文件"""
    import glob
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
# Step 6 & 7: 启动服务
# ============================================================
def start_backend():
    """启动 Django 开发服务器"""
    print_header("Step 6: 启动后端服务")
    print(f"  Django: http://{BACKEND_HOST}:{BACKEND_PORT}")

    proc = subprocess.Popen(
        [VENV_PYTHON, "manage.py", "runserver",
         f"{BACKEND_HOST}:{BACKEND_PORT}", "--noreload"],
        cwd=BACKEND_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    processes.append(("Django", proc))
    print(f"  PID: {proc.pid}")

    # 等后端就绪
    ok = wait_for_service(BACKEND_HOST, BACKEND_PORT, "Django 后端")
    return ok


def start_frontend():
    """启动 Vite 前端开发服务器"""
    print_header("Step 7: 启动前端服务")
    print(f"  Vite: http://{FRONTEND_HOST}:{FRONTEND_PORT}")

    npx = find_cmd("npx")
    proc = subprocess.Popen(
        [npx, "vite", "--host", FRONTEND_HOST, "--port", str(FRONTEND_PORT)],
        cwd=FRONTEND_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        shell=IS_WIN,
    )
    processes.append(("Vite", proc))
    print(f"  PID: {proc.pid}")

    # 等前端就绪
    ok = wait_for_service(FRONTEND_HOST, FRONTEND_PORT, "Vite 前端")
    return ok


# ============================================================
# 终止已有服务（端口占用检测与清理）
# ============================================================
def _find_pids_by_port(port):
    """查找占用指定端口的进程 PID 列表（返回去重后的 int 列表）"""
    pids = []
    if IS_WIN:
        # 方法1: PowerShell — 最可靠
        try:
            ps_cmd = (
                f'Get-NetTCPConnection -LocalPort {port} -ErrorAction SilentlyContinue '
                f'| Where-Object {{ $_.State -eq "Listen" }} '
                f'| Select-Object -ExpandProperty OwningProcess'
            )
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_cmd],
                capture_output=True, text=True, timeout=10,
                encoding="utf-8", errors="replace",
            )
            for line in result.stdout.strip().split("\n"):
                line = line.strip()
                if line and line.isdigit():
                    pids.append(int(line))
            if pids:
                return list(set(pids))
        except Exception:
            pass

        # 方法2: netstat + findstr（shell=True, 系统编码）
        try:
            result = subprocess.run(
                f'netstat -ano | findstr ":{port} "',
                capture_output=True, shell=True, timeout=10,
            )
            # 用系统默认编码解码（Windows GBK）
            stdout = result.stdout.decode("gbk", errors="replace")
            for line in stdout.split("\n"):
                line = line.strip()
                if "LISTENING" in line and f":{port}" in line:
                    parts = line.split()
                    if parts:
                        pid_str = parts[-1]
                        if pid_str.isdigit():
                            pids.append(int(pid_str))
            if pids:
                return list(set(pids))
        except Exception:
            pass

        # 方法3: 纯 Python socket — 无法获取 PID，跳过
    else:
        # Linux / macOS: lsof
        try:
            result = subprocess.run(
                ["lsof", "-ti", f":{port}"],
                capture_output=True, text=True, timeout=10,
            )
            for line in result.stdout.strip().split("\n"):
                line = line.strip()
                if line and line.isdigit():
                    pids.append(int(line))
            if pids:
                return list(set(pids))
        except Exception:
            pass

        # fuser 备选
        try:
            result = subprocess.run(
                ["fuser", f"{port}/tcp"],
                capture_output=True, text=True, timeout=10,
            )
            for token in result.stdout.strip().split():
                token = token.strip()
                if token.isdigit():
                    pids.append(int(token))
            if pids:
                return list(set(pids))
        except Exception:
            pass

    return list(set(pids))


def kill_port_process(port):
    """终止占用指定端口的进程，返回是否成功释放"""
    pids = _find_pids_by_port(port)
    if not pids:
        print(f"  ℹ 未找到占用端口 {port} 的进程")
        return False

    for pid in pids:
        print(f"  🔍 检测到端口 {port} 被 PID={pid} 占用，正在终止...")
        try:
            if IS_WIN:
                subprocess.run(
                    ["taskkill", "/F", "/T", "/PID", str(pid)],
                    capture_output=True, timeout=10,
                )
            else:
                os.kill(pid, signal.SIGKILL)
        except Exception as e:
            print(f"  ⚠ 终止 PID={pid} 失败: {e}")

    # 等一会儿让端口释放
    time.sleep(1.0)
    # 再次检查是否成功释放
    remaining = _find_pids_by_port(port)
    if remaining:
        print(f"  ⚠ 端口 {port} 仍被占用 (PIDs={remaining})，尝试强制释放...")
        # 最后一搏：taskkill 强制
        for pid in remaining:
            try:
                if IS_WIN:
                    subprocess.run(
                        ["taskkill", "/F", "/T", "/PID", str(pid)],
                        capture_output=True, timeout=10,
                    )
                else:
                    os.kill(pid, signal.SIGKILL)
            except Exception:
                pass
        time.sleep(1.0)
        final_check = _find_pids_by_port(port)
        if final_check:
            print(f"  ❌ 端口 {port} 仍被占用，可能是系统进程")
            return False

    print(f"  ✓ 端口 {port} 已释放")
    return True


def kill_existing_services():
    """如果前后端端口已被占用，先终止旧的进程"""
    ports_to_check = [
        (BACKEND_HOST, BACKEND_PORT, "后端"),
        (FRONTEND_HOST, FRONTEND_PORT, "前端"),
    ]
    for host, port, name in ports_to_check:
        if is_port_open(host, port):
            print(f"\n  [{name}] 端口 {port} 已被占用，正在清理旧进程...")
            kill_port_process(port)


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
  python start.py          完整启动（自动创建 venv + 安装依赖 + 启动）
  python start.py --quick  快速启动（跳过数据库初始化）
  python start.py --init   仅初始化数据库（不启动服务）
  python start.py --setup  仅环境搭建（创建 venv + 安装依赖）
        """,
    )
    parser.add_argument("--quick", action="store_true", help="跳过数据库初始化")
    parser.add_argument("--init", action="store_true", help="仅初始化数据库，不启动服务")
    parser.add_argument("--setup", action="store_true", help="仅环境搭建（venv + 依赖）")
    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("    🌪️  台风路径与强度预测系统")
    print("    基于 LSTM 的台风路径与强度分析及预测")
    print("=" * 60)

    # ---- 注册退出处理 ----
    signal.signal(signal.SIGINT, cleanup)
    signal.signal(signal.SIGTERM, cleanup)
    if not IS_WIN:
        signal.signal(signal.SIGHUP, cleanup)

    # ---- Step 1: Python 环境 ----
    if not check_python():
        sys.exit(1)

    # ---- Step 2: 虚拟环境 ----
    if not setup_venv():
        sys.exit(1)

    # ---- Step 3: 后端依赖 ----
    if not install_deps():
        print("\n  ⚠ 依赖安装不完整，但继续后续步骤...")

    # ---- Step 4: 前端环境 ----
    check_frontend()

    # --setup 模式：到此为止
    if args.setup:
        print_header("环境搭建完成")
        print(f"  虚拟环境: {VENV_DIR}")
        print(f"  激活命令: {VENV_DIR}\\Scripts\\activate" if IS_WIN else f"  source {VENV_DIR}/bin/activate")
        print(f"  启动后端: cd backend && {VENV_PYTHON} manage.py runserver {BACKEND_HOST}:{BACKEND_PORT}")
        print(f"  启动前端: cd frontend && npm run dev")
        return

    # ---- Step 5: 数据库初始化 ----
    if not args.quick:
        init_database()
    else:
        print_header("Step 5: 数据库初始化")
        print("  ⏩ 快速模式 — 跳过")

    # --init 模式：到此为止
    if args.init:
        print_header("初始化完成")
        print(f"  激活虚拟环境: {VENV_DIR}\\Scripts\\activate" if IS_WIN else f"  source {VENV_DIR}/bin/activate")
        print(f"  后端启动: cd backend && {VENV_PYTHON} manage.py runserver {BACKEND_HOST}:{BACKEND_PORT}")
        print(f"  前端启动: cd frontend && npm run dev")
        return

    # ---- 清理已有服务（端口占用） ----
    kill_existing_services()

    # ---- Step 6: 启动后端 ----
    start_backend()

    # ---- Step 7: 启动前端 ----
    start_frontend()

    # ---- 启动完成 ----
    frontend_url = f"http://{FRONTEND_HOST}:{FRONTEND_PORT}"
    print_header("系统就绪")
    print(f"  🌐 前端页面:   {frontend_url}")
    print(f"  🔧 后端 API:   http://{BACKEND_HOST}:{BACKEND_PORT}/api/")
    print(f"  📖 Swagger:    http://{BACKEND_HOST}:{BACKEND_PORT}/swagger/")
    print(f"  👤 管理员账号: {ADMIN_USER} / {ADMIN_PASS}")
    print(f"\n  按 Ctrl+C 停止所有服务\n")

    # ---- 不自动打开浏览器，仅打印地址 ----

    # ---- 保持运行 ----
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        cleanup()


if __name__ == "__main__":
    main()
