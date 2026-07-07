#!/usr/bin/env bash
# AI Stylist — 一键启动开发环境
# 用法: ./start.sh

set -e

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"
VENV_DIR="$ROOT_DIR/.venv"
BACKEND_PORT="${BACKEND_PORT:-8001}"
FRONTEND_PORT="${FRONTEND_PORT:-3000}"

echo "========================================"
echo "  AI Stylist — 开发环境启动"
echo "========================================"

# ── 0. 检查必需工具 ──
echo ""
echo "[0/5] 检查环境…"

if ! command -v python &>/dev/null; then
  echo "  ❌ 未找到 python，请先安装 Python 3.11+"
  exit 1
fi

PY_VER=$(python --version 2>&1)
echo "  ✓ $PY_VER"

if ! command -v node &>/dev/null; then
  echo "  ❌ 未找到 node，请先安装 Node.js 18+"
  exit 1
fi

NODE_VER=$(node --version 2>&1)
echo "  ✓ Node $NODE_VER"

# ── 1. Python 虚拟环境 ──
echo ""
echo "[1/5] 设置 Python 虚拟环境…"

if [ ! -d "$VENV_DIR" ]; then
  python -m venv "$VENV_DIR"
  echo "  ✓ 已创建虚拟环境"
else
  echo "  ✓ 虚拟环境已存在"
fi

source "$VENV_DIR/Scripts/activate"

# ── 2. 安装后端依赖 ──
echo ""
echo "[2/5] 安装后端依赖…"
pip install -r "$BACKEND_DIR/requirements.txt" -q 2>&1 | tail -1 || pip install -r "$BACKEND_DIR/requirements.txt" -q
echo "  ✓ 后端依赖已安装"

# ── 3. 数据库初始化 + 种子数据 ──
echo ""
echo "[3/5] 初始化数据库…"

cd "$BACKEND_DIR"
# 检查 DB 是否已有数据
if [ -f "ai_stylist.db" ]; then
  DB_SIZE=$(python -c "import os; print(os.path.getsize('ai_stylist.db'))")
  if [ "$DB_SIZE" -gt 4096 ]; then
    echo "  ✓ 数据库已存在 (${DB_SIZE} bytes)"
  else
    echo "  ⚠ 数据库文件过小，重新创建…"
    python seed_data.py 2>&1 | tail -2
    echo "  ✓ 种子数据已插入"
  fi
else
  python seed_data.py 2>&1 | tail -2
  echo "  ✓ 种子数据已插入"
fi
cd "$ROOT_DIR"

# ── 4. 安装前端依赖 ──
echo ""
echo "[4/5] 安装前端依赖…"
cd "$FRONTEND_DIR"
if [ ! -d "node_modules" ]; then
  npm install --silent 2>&1 | tail -1
  echo "  ✓ 前端依赖已安装"
else
  echo "  ✓ 前端依赖已存在"
fi
cd "$ROOT_DIR"

# ── 5. 启动服务 ──
echo ""
echo "[5/5] 启动服务…"
echo ""

# 后端
cd "$BACKEND_DIR"
source "$VENV_DIR/Scripts/activate"
python -m uvicorn app.main:app --host 0.0.0.0 --port "$BACKEND_PORT" &
BACKEND_PID=$!
echo "  ▶ 后端服务: http://localhost:$BACKEND_PORT (PID: $BACKEND_PID)"

# 前端
cd "$FRONTEND_DIR"
npm run dev &
FRONTEND_PID=$!
echo "  ▶ 前端服务: http://localhost:$FRONTEND_PORT (PID: $FRONTEND_PID)"

cd "$ROOT_DIR"

# ── 等待 ──
sleep 4
echo ""
echo "========================================"
echo "  服务已启动！"
echo "  前端: http://localhost:$FRONTEND_PORT"
echo "  后端: http://localhost:$BACKEND_PORT"
echo "  API:  http://localhost:$BACKEND_PORT/docs"
echo "========================================"
echo ""
echo "  按 Ctrl+C 停止所有服务"
echo ""

# 捕获 SIGINT/SIGTERM 停止子进程
trap "echo ''; echo '正在停止服务…'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo '已停止'; exit 0" SIGINT SIGTERM

# 等待子进程
wait
