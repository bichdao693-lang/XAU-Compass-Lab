# 项目化考核部署与答辩指南

本文件说明如何把 XAU Compass Lab 以「Vue3 + 后端 + 数据库」全栈形式部署到公网，并满足《前端框架应用开发》项目化考核要求。

## 一、技术栈对应关系

| 考核要求 | 本项目对应实现 |
| --- | --- |
| 前端 Vue3 + Vite | `apps/web`（Vue3 + Vite + Vue Router + Pinia） |
| 至少 3 个业务页面 + 登录/注册 | 总览、新闻、信号、回测、模拟交易、风险、研究备注、登录、管理员创建账号，共 9 个页面 |
| 路由、状态管理、接口封装 | `src/router`、`src/stores/auth.js`、`src/lib/api.js` |
| 手机与桌面适配 | `src/styles/main.css` 响应式断点 900px / 600px |
| 后端提供接口 | `apps/api`（FastAPI），REST 契约见 `docs/architecture/04_api.md` |
| 主流数据库 | PostgreSQL 16（含主键、外键、索引、Alembic 12+1 个迁移脚本） |
| 权限控制 | viewer / trader / admin 三级角色，注册接口仅管理员可调用 |
| 核心业务闭环 + CRUD | 新闻采集→分析→特征→信号→回测→模拟交易→风控；研究备注完整增删改查 + 搜索分页 |
| 环境变量 / 日志 / 备份 | `.env.example`、结构化日志、Prometheus/Grafana、备份脚本 |
| Git + README + .env.example + .gitignore | 均已具备，不提交密钥与 node_modules |

## 二、公网部署（推荐：云服务器 + Docker Compose）

适合需要 FastAPI + PostgreSQL + Redis 的完整全栈运行。

1. 准备一台带公网的云服务器（阿里云 ECS / 腾讯云轻量等，开放 80、3000 端口）。
2. 安装 Docker 与 Docker Compose。
3. 克隆仓库并创建配置：

```bash
git clone https://github.com/bichdao693-lang/XAU-Compass-Lab.git
cd XAU-Compass-Lab
cp .env.example .env
```

4. 编辑 `.env`，务必修改所有 `change_me_*` 占位符：PostgreSQL / Redis / Grafana 密码、`AUTH_TOKEN_SECRET`，并同步 `DATABASE_URL`、`REDIS_URL`。把 `CORS_ALLOWED_ORIGINS` 设为公网域名或 IP。
5. 构建并初始化数据库：

```bash
docker compose build api web
docker compose up -d postgres redis
docker compose run --rm api python -m alembic upgrade head
```

6. 初始化首个管理员账号（见 `docs/startup_guide.md` 对应章节）。如需答辩演示数据，先写入示例数据（要求管理员用户名默认为 `admin`，可用 `DEMO_AUTHOR_USERNAME` 指定其他管理员），再启动全部服务：

```bash
docker compose run --rm api python scripts/seed_demo_data.py
docker compose up -d api worker beat web flower
```

7. 公网访问 `http://<服务器IP>:3000`；可通过 Nginx 反向代理 80 端口并配置域名与 HTTPS。

前端容器用 Nginx 提供静态页面，并把 `/backend/` 与 `/ws/` 代理到后端 `api:8000`，因此浏览器端不存在跨域问题，且后端地址不暴露在前端打包产物中。

### 同一台服务器已有其他站点时（数据隔离）

本仓库 Compose 项目名固定为 `xau-compass-lab`。容器、网络和命名卷都由 Compose 自动加项目前缀；PostgreSQL 和 Redis 是本项目独立容器、独立数据卷，不复用其他站点的数据库或缓存。不要手工执行全局 `docker system prune --volumes`，也不要删除不属于本项目的容器或卷。

除 Web 外，API、PostgreSQL、Redis、Flower、Prometheus、Grafana 默认只绑定 `127.0.0.1`，不会暴露到公网。若 Web 的默认 3000 端口已被其他站点占用，在服务器 `.env` 中改用一组独立的空闲端口，例如：

```bash
WEB_BIND=0.0.0.0
WEB_PORT=3100
API_BIND=127.0.0.1
API_PORT=8100
POSTGRES_BIND=127.0.0.1
POSTGRES_PORT=55432
REDIS_BIND=127.0.0.1
REDIS_PORT=56379
FLOWER_PORT=15555
PROMETHEUS_PORT=19090
GRAFANA_PORT=13001
CORS_ALLOWED_ORIGINS=http://<服务器IP>:3100
```

部署前先用 `ss -lntp` 确认这些端口未被占用；部署后 Web 访问地址为 `http://<服务器IP>:3100`（需在云防火墙放行该端口）。如果服务器已有 Nginx，可把 `WEB_BIND` 改为 `127.0.0.1`，由宿主机 Nginx 反向代理到 `127.0.0.1:3100` 并配置域名/HTTPS。`docker compose logs`、`docker compose down` 只作用于本项目，不会停掉其他站点。

## 三、本地开发调试

```bash
# 后端
docker compose up -d postgres redis
docker compose run --rm api python -m alembic upgrade head
docker compose up -d api worker beat

# 前端（另一个终端）
cd apps/web
npm install
npm run dev
```

`npm run dev` 监听 3000 端口，`/backend` 代理到 `API_ORIGIN`（默认 `http://127.0.0.1:8000`）。

## 四、测试账号与演示数据

- 首次管理员账号按 `docs/startup_guide.md` 创建；创建后可在前端「创建账号」页面（管理员可见）创建 `viewer`、`trader`、`admin` 角色的测试账号，并分发给答辩演示使用。
- 演示数据取决于外部新闻源与行情源是否可用。若外部源受限，可通过 API 或初始化脚本写入样例新闻、行情、信号与回测记录，保证答辩现场有可见数据。
- 答辩前请准备：管理员账号（用于演示创建用户）、trader 账号（用于演示回测和研究备注增删改查）、viewer 账号（用于演示只读权限）。

## 五、日志、备份与回滚

- 日志：`docker compose logs -f api web worker`，API 结构化日志与 `/metrics` 监控指标；Grafana 端口默认 3001。
- 备份：PostgreSQL 数据卷 `postgres_data`，可用 `docker compose exec postgres pg_dump -U gold_agent gold_agent > backup.sql` 定期备份。
- 回滚：代码用 Git 版本回退后重新 `docker compose build api web`；数据库用 `alembic downgrade` 与备份 SQL 恢复。

## 六、答辩要点（约 10 分钟）

1. 需求：黄金新闻驱动的量化研究平台，面向学习金融数据工程与策略研究的开发者。
2. 功能：新闻→分析→特征→信号→回测→模拟交易→风控闭环，外加研究备注 CRUD。
3. 设计：页面结构、Vue Router 路由、Pinia 状态、统一 API 封装、PostgreSQL 表结构与 ER。
4. 技术栈：Vue3 + Vite（组件化、响应式）、FastAPI（异步接口与权限）、PostgreSQL（Decimal 精度与事务）。
5. 运维：Docker Compose 部署、Nginx 反向代理、环境变量管理、日志与备份。
6. 边界：新闻情绪不等于价格预测；模拟交易不等于真实成交；平台未启用真实资金交易。

## 七、提交清单

- 源代码压缩包（命名：`序号_学号_姓名_网站项目名字.zip`，含源码与 README）
- 公网部署链接
- README 与测试账号
- 现场代码讲解与功能演示
