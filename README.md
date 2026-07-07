# AI Stylist — 智能穿搭发型推荐系统

一个基于 AI 的个性化穿搭与发型推荐系统。用户上传照片并提供个人信息，系统智能推荐并生成「所选即所见」的 AI 效果图。

## 核心功能

| 功能 | 说明 |
|------|------|
| 📸 **照片输入** | 摄像头拍照 / 本地上传 |
| 🧠 **智能画像** | MediaPipe 自动分析脸型、肤色、年龄、发色；用户可逐步完善性格/风格偏好 |
| 🎯 **个性化推荐** | 7 维加权评分（脸型适配 + 肤色匹配 + 身材适配 + 风格偏好 + 场合匹配 + 性格匹配 + CLIP 视觉相似度） |
| 💇 **发型试换** | 基于 HairFastGAN / REHair（规划中） |
| 👗 **穿搭试穿** | 基于 OOTDiffusion / FitDiT（规划中） |
| 📊 **反馈闭环** | 用户的选择/生成/收藏行为记录到数据库，持续优化推荐 |
| 🛠 **素材管理** | 内置 CRUD 管理页面，可随时增删改发型/穿搭素材 |
| 🔐 **认证系统** | JWT 注册/登录，密码强度校验 |

## 技术栈

| 层 | 技术 |
|----|------|
| **前端** | Next.js 14 + React + Tailwind CSS + TypeScript |
| **后端** | FastAPI + SQLAlchemy (async) + Pydantic v2 |
| **认证** | JWT (python-jose) + bcrypt |
| **数据库** | SQLite（开发）/ PostgreSQL + pgvector（生产） |
| **文件存储** | MinIO / S3 |
| **AI 视觉** | MediaPipe (人脸检测/分析) |
| **CI/CD** | Alembic 数据库迁移管理 |
| **部署** | Docker + Nginx + Let's Encrypt |

## 快速开始

### 方式一：一键启动（推荐）

```bash
# Git Bash / WSL
./start.sh

# Windows Cmd
start.bat
```

一键脚本自动完成：创建虚拟环境 → 安装后端依赖 → 初始化数据库 + 种子数据 → 安装前端依赖 → 启动前后端。

### 方式二：手动启动

```bash
# 1. Python 虚拟环境
python -m venv .venv
source .venv/Scripts/activate      # Windows Git Bash
# 或 .venv\Scripts\activate.bat     # Windows Cmd

# 2. 安装后端依赖 && 种子数据
cd backend
pip install -r requirements.txt
python seed_data.py

# 3. 启动后端（注意：不要用 --reload，SQLite + WatchFiles 在 Windows 下有进程隔离问题）
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001

# 4. 新开终端，启动前端
cd frontend
npm install
npm run dev
```

启动后访问：

| 地址 | 说明 |
|------|------|
| http://localhost:3000 | **前端** — 首页 |
| http://localhost:3000/admin | **素材管理** |
| http://localhost:8001/docs | **API 文档** (Swagger) |
| http://localhost:8001/health | **健康检查** |

## 页面路由

| 路由 | 功能 | 需要登录 |
|------|------|:--------:|
| `/` | 首页 — 拍照/上传照片，AI 分析 | ❌ |
| `/login` | 登录 | ❌ |
| `/register` | 注册（密码强度实时校验） | ❌ |
| `/tryon` | 试穿试换 — 浏览推荐或全部素材 | 推荐需要 |
| `/profile` | 完善个人画像（6 步问卷） | ❌ |
| `/assets/hair` | 发型素材库浏览 | ❌ |
| `/assets/outfit` | 穿搭素材库浏览 | ❌ |
| `/admin` | 素材管理 CRUD | ✅ |

## API 端点

### 用户
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/users/register` | 注册（8-72位，需大小写+数字+特殊字符） |
| POST | `/api/v1/users/login` | 登录 |
| GET | `/api/v1/users/me` | 获取当前用户信息 |
| PUT | `/api/v1/users/me` | 更新用户信息 |
| GET | `/api/v1/users/profile` | 获取用户画像 |
| PUT | `/api/v1/users/profile` | 更新用户画像 |
| POST | `/api/v1/users/profile/analyze` | MediaPipe 人脸分析 |

### 素材
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/assets/hair` | 发型素材列表 |
| GET | `/api/v1/assets/outfit` | 穿搭素材列表 |
| GET | `/api/v1/assets/hair/{id}` | 发型详情 |
| GET | `/api/v1/assets/outfit/{id}` | 穿搭详情 |

### 管理（需登录）
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/admin/hair` | 新增发型 |
| PUT | `/api/v1/admin/hair/{id}` | 编辑发型 |
| DELETE | `/api/v1/admin/hair/{id}` | 删除发型 |
| POST | `/api/v1/admin/outfit` | 新增穿搭 |
| PUT | `/api/v1/admin/outfit/{id}` | 编辑穿搭 |
| DELETE | `/api/v1/admin/outfit/{id}` | 删除穿搭 |

### 推荐
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/recommend/hair` | 发型推荐（7维加权） |
| POST | `/api/v1/recommend/outfit` | 穿搭推荐（7维加权） |

### 反馈
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/feedback` | 记录用户行为 |
| GET | `/api/v1/feedback/history` | 查询反馈历史 |

## 推荐引擎

7 维加权评分算法：

```
score = 0.15 × 脸型适配度
      + 0.10 × 肤色匹配度
      + 0.15 × 身材适配度
      + 0.25 × 风格偏好匹配度
      + 0.15 × 场合匹配度
      + 0.10 × 性格匹配度
      + 0.10 × CLIP 视觉相似度（预留）
```

权重可通过 `backend/.env` 中的 `RECOMMEND_WEIGHT_*` 变量调整。

## 项目结构

```
ai-stylist/
├── backend/                    # FastAPI 后端
│   ├── app/
│   │   ├── api/                # 路由（7 个模块）
│   │   ├── core/               # 配置 / 数据库 / JWT 安全
│   │   ├── models/             # 5 张表：User / UserStyleProfile / HairAsset / OutfitAsset / RecommendationLog
│   │   ├── schemas/            # Pydantic 请求/响应模型
│   │   ├── services/           # 推荐引擎 / MediaPipe 人脸分析
│   │   └── tasks/              # Celery AI 任务（预留）
│   ├── alembic/                # 数据库迁移管理
│   ├── models/                 # MediaPipe 模型文件
│   ├── seed_data.py            # 15 发型 + 15 穿搭种子数据
│   ├── .env                    # 环境变量
│   └── requirements.txt
├── frontend/                   # Next.js 前端
│   ├── src/
│   │   ├── app/                # 8 个页面
│   │   ├── components/         # UI 组件（Toast）
│   │   ├── contexts/           # AuthContext
│   │   └── lib/                # API 客户端
│   ├── public/                 # 静态资源 + SVG 占位图
│   ├── .env.local
│   └── package.json
├── deploy/                     # 生产部署
│   ├── docker-compose.prod.yml # PostgreSQL + Redis + MinIO + Nginx
│   ├── nginx.conf              # 反向代理 + SSL 配置
│   └── README.md               # 部署指南
├── scripts/                    # 运维脚本
├── docker-compose.yml          # 开发环境 Docker
├── start.sh / start.bat        # 一键启动
├── CHECKLIST.md                # 上线检查清单
├── .env.example                # 环境变量模板
└── .gitignore
```

## 开发说明

### 数据库迁移（Alembic）

```bash
# 修改模型后生成迁移
cd backend
alembic revision --autogenerate -m "描述你的改动"

# 审查生成的迁移文件 → 执行
alembic upgrade head

# 回退
alembic downgrade -1
```

### 已知问题

- **SQLite + --reload 不兼容**：Windows WatchFiles 会 fork 子进程导致 SQLite 锁冲突，启动后端时不加 `--reload`
- **重置数据库**：`cd backend && rm -f ai_stylist.db && python seed_data.py`
- **切换生产数据库**：设置环境变量 `DATABASE_URL=postgresql+asyncpg://...`，然后 `alembic upgrade head`

## 部署

详见 [deploy/README.md](deploy/README.md)。

```bash
# 生产环境一键部署
cp .env.example .env   # 填写密码和密钥
docker compose -f deploy/docker-compose.prod.yml --env-file .env up -d
```

## License

MIT
