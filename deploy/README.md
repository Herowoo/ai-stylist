# AI Stylist — 生产部署指南

## 服务器要求

| 组件 | 最低配置 | 推荐配置 |
|------|---------|---------|
| CPU | 2 核 | 4 核 |
| 内存 | 4 GB | 8 GB |
| 磁盘 | 20 GB | 50 GB |
| GPU（可选） | - | NVIDIA T4 / RTX 3060+ |
| 系统 | Ubuntu 22.04+ / Debian 12 | 同左 |
| Docker | 24+ | 同左 |

## 快速部署

### 1. 准备服务器

```bash
# 安装 Docker
curl -fsSL https://get.docker.com | bash
sudo apt install docker-compose-plugin -y

# 创建部署用户
sudo useradd -m -s /bin/bash deploy
sudo usermod -aG docker deploy
```

### 2. 克隆代码 & 配置

```bash
git clone https://github.com/your-org/ai-stylist.git /opt/ai-stylist
cd /opt/ai-stylist

# 创建配置文件
cp .env.example .env
nano .env   # 填写 DB_PASSWORD, SECRET_KEY 等敏感信息
```

### 3. 启动服务

```bash
# 生产模式（使用 PostgreSQL，绑定 127.0.0.1 不对外暴露）
docker compose -f deploy/docker-compose.prod.yml --env-file .env up -d

# 查看启动状态
docker compose -f deploy/docker-compose.prod.yml ps

# 查看日志
docker compose -f deploy/docker-compose.prod.yml logs -f
```

### 4. 初始化数据库

```bash
# 首次部署需要运行种子数据
docker exec -it ai-stylist-backend-1 python seed_data.py
```

### 5. 配置 Nginx + SSL

```bash
# 参考 deploy/nginx.conf 配置反向代理
sudo cp deploy/nginx.conf /etc/nginx/sites-available/ai-stylist
sudo ln -s /etc/nginx/sites-available/ai-stylist /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx

# 申请 SSL 证书 (Let's Encrypt)
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

## Nginx 反向代理架构

```
用户 → HTTPS (443) → Nginx
                        ├── /api/* → backend (:8000)
                        ├── /docs   → backend (:8000)
                        └── /*      → frontend (:3000)
```

## 服务端口映射

| 服务 | 端口 | 绑定地址 | 说明 |
|------|------|---------|------|
| Nginx | 443/80 | 0.0.0.0 | 对外暴露，SSL 终结 |
| Frontend | 3000 | 127.0.0.1 | Nginx 代理，不直接暴露 |
| Backend | 8000 | 127.0.0.1 | Nginx 代理，不直接暴露 |
| PostgreSQL | 5432 | 127.0.0.1 | 仅内网 |
| Redis | 6379 | 127.0.0.1 | 仅内网 |
| MinIO | 9000 | 127.0.0.1 | 仅内网 |

## 常用命令

```bash
# 查看所有服务
docker compose -f deploy/docker-compose.prod.yml ps

# 查看日志
docker compose -f deploy/docker-compose.prod.yml logs -f backend
docker compose -f deploy/docker-compose.prod.yml logs -f frontend

# 重启单个服务
docker compose -f deploy/docker-compose.prod.yml restart backend

# 更新到最新版本
git pull
docker compose -f deploy/docker-compose.prod.yml build
docker compose -f deploy/docker-compose.prod.yml up -d

# 停止所有服务
docker compose -f deploy/docker-compose.prod.yml down

# 完全清理（会删除数据库！）
docker compose -f deploy/docker-compose.prod.yml down -v
```

## GPU 支持（AI 模型推理）

如服务器有 NVIDIA GPU，按以下步骤启用：

```bash
# 安装 NVIDIA 驱动和容器工具包
sudo apt install nvidia-driver-550 nvidia-container-toolkit -y
sudo systemctl restart docker

# 取消 docker-compose.prod.yml 中 worker 服务的 deploy.resources 注释
# 确保 AI_DEVICE=cuda

# 重新创建 worker
docker compose -f deploy/docker-compose.prod.yml up -d worker
```

## 备份与恢复

```bash
# 备份数据库
docker exec -t ai-stylist-postgres-1 pg_dump -U stylist ai_stylist > backup_$(date +%Y%m%d).sql

# 恢复数据库
cat backup_20250101.sql | docker exec -i ai-stylist-postgres-1 psql -U stylist ai_stylist

# 备份 MinIO 文件
docker run --rm -v miniodata:/data -v $(pwd):/backup alpine tar czf /backup/minio_backup_$(date +%Y%m%d).tar.gz -C /data .
```

## 监控检查

```bash
# 健康检查
curl https://your-domain.com/health

# 检查各服务状态
docker compose -f deploy/docker-compose.prod.yml ps

# 查看资源占用
docker stats

# 查看日志中的错误
docker compose -f deploy/docker-compose.prod.yml logs --tail=100 | grep -i error
```
