# 《前端框架应用开发》项目化考核要求逐条对照清单

> 核对日期：2026-12-28
> 对照依据：《前端框架应用开发》项目化考核要求 2026-2027-1（PDF）与本次改造任务约束。
> 状态说明：✅ 已满足并已在本机验证；⚠️ 已具备代码/方案，但需要人工执行或确认；❌ 尚未完成。

## 一、技术要求逐条对照

| # | 考核要求 | 状态 | 本项目实现与证据 | 验证结果 / 仍需人工操作 |
| --- | --- | --- | --- | --- |
| 1 | 前端使用 Vue3 + Vite | ✅ | `apps/web` 使用 Vue 3.5、Vite 7、`@vitejs/plugin-vue`；入口 `apps/web/src/main.js` | 已用托管 Node 22.22.2 执行 `npm --prefix apps/web run build`，47 个模块构建成功 |
| 2 | 至少 3 个业务页面，包含登录/注册 | ✅ | 总览、新闻、信号、回测、模拟交易、风险、研究备注 7 个业务页，加登录、创建账号共 9 个页面；路由见 `apps/web/src/router/index.js` | 已构建通过；登录页公开，创建账号页未登录可访问并提示需管理员权限，实际创建由后端强制 admin 权限 |
| 3 | 使用路由、状态管理、接口封装 | ✅ | Vue Router：`apps/web/src/router/index.js`；Pinia：`apps/web/src/stores/auth.js`；统一请求/Token 刷新封装：`apps/web/src/lib/api.js` | 构建通过；路由守卫要求除登录、创建账号提示页外先认证 |
| 4 | 适配手机与桌面 | ✅ | `apps/web/index.html` 含 viewport；`apps/web/src/styles/main.css` 含 900px / 600px 响应式断点、可横向滚动的表格、44px 触控导航 | 代码检查通过；建议答辩前在真实手机/浏览器开发者工具再走查一遍 |
| 5 | 后端提供接口，实现注册登录与权限控制 | ✅ | FastAPI 提供 `/auth/login`、`/auth/refresh`、`/auth/register`；viewer / trader / admin 三级角色；注册仅 admin 可调用 | 后端回归测试 `test_auth.py` 通过；注册采用“管理员创建账号”模型，不是公开自助注册 |
| 6 | 连接 SQLite / MySQL / PostgreSQL 等主流数据库，表结构合理，有主键、外键、常用索引 | ✅ | PostgreSQL 16；模型含 UUID 主键、`research_notes.created_by -> users.id` 外键、`created_at`/`created_by` 索引；核心模型见 `apps/api/app/models` | 迁移测试 `test_database_foundation.py` 通过；Alchemy 模型与迁移一致 |
| 7 | 准备建表脚本与初始化数据 | ✅ | Alembic 迁移 13 个，当前 head 为 `20261228_0013`（研究备注表）；首个管理员由 `ensure_admin` 初始化；演示数据由 `apps/api/scripts/seed_demo_data.py` 写入 | 迁移链已用 `alembic heads` 验证为单一 head；seed 脚本已在本机新库验证，可幂等写入新闻、信号、回测、模拟持仓、风险事件和研究备注 |
| 8 | 完成核心业务闭环 | ✅ | 黄金新闻 → 情绪分析 → 特征 → 策略信号 → 回测 → 模拟交易 → 风控；研究备注作为研究过程记录 | 核心代码保留，未改动业务逻辑；本次仅补齐 API 字段一致性 |
| 9 | 支持增删改查、搜索、分页 | ✅ | 研究备注完整 CRUD、关键词搜索、分页；新闻/信号搜索与分页也在 Vue 页面接入；后端查询实现见 `apps/api/app/routes/notes.py`、`apps/web/src/views/NotesView.vue` | `test_notes_api.py` 通过：未认证 401、viewer 不可写 403、创建者/管理员权限、管理员覆盖、删除 404、q 搜索、分页全部覆盖 |
| 10 | 权限控制 | ✅ | 后端所有读接口 `require_viewer`，写操作 `require_trader`，注册 `require_roles("admin")`；前端按角色隐藏写入口 | 后端鉴权测试通过；前端至少具备路由守卫、角色显示、写入口隐藏 |
| 11 | 提供测试账号与演示数据 | ⚠️ | 后端不内置默认密码；演示数据可由 seed 脚本写入；测试账号需在部署后由管理员创建 | **部署后人工完成**：初始化管理员、创建 admin/trader/viewer 测试账号、执行 seed 脚本，并把账号写入 README/答辩材料 |
| 12 | 手机与桌面端通用功能（前端状态处理） | ✅ | `apps/web/src/components/StatePanels.vue` 统一处理加载中、失败（可重试）、空数据、正常数据；`PaginationBar.vue` 处理分页边界；各列表页均使用 | 构建通过；本次修复了研究备注空状态按钮无响应的问题，点击后会滚动并聚焦新增表单 |
| 13 | 工程：Git 管理代码，README、`.env.example`、`.gitignore` | ✅ | 仓库已有 Git、`README.md`、`README.en.md`、`.env.example`、`.gitignore`；`.gitignore` 忽略 `.env`、`node_modules/`、`dist/` | 已推送到 `https://github.com/bichdao693-lang/XAU-Compass-Lab`（当前为私有仓库）；若答辩需要公开链接，可在 GitHub 仓库设置中改为 Public |
| 14 | 不提交密码、密钥、`node_modules` | ✅ | `.gitignore` 覆盖 `.env`、`node_modules/`；`apps/web/node_modules` 未被跟踪；`.env.example` 只有占位值 | 已核对 `git status`；新生成的 `apps/web/package-lock.json` 应提交，`node_modules` 不提交 |

## 二、部署、运维与提交要求

| # | 要求 | 状态 | 现状 | 仍需人工操作 |
| --- | --- | --- | --- | --- |
| 15 | 必须公网可访问，不能只 localhost | ❌ | 已提供 Docker Compose + Nginx 部署方案：`docker-compose.yml`、`infra/docker/web.Dockerfile`、`infra/docker/nginx.conf`；文档见 `docs/deployment_course.md` | 购买/准备带公网 IP 的云服务器或免费平台，完成实际部署并验证公网地址 |
| 16 | 前后端接入与数据库连通 | ✅（配置）/ ⚠️（线上未验证） | 前端 `/backend` 由 Nginx 反代到 `api:8000`；Compose 提供 postgres、redis、api、worker、beat、web；Vite 构建成功 | 线上需执行 `docker compose build api web`、迁移与服务启动；本机 Docker daemon 未运行，未做容器内冒烟 |
| 17 | 环境变量管理 | ✅ / ⚠️ | `.env.example` 含数据库、Redis、JWT、LLM、采集、前端路径等变量；`docker-compose.yml` 读取 `.env` | 部署时必须复制为 `.env` 并替换全部 `change_me_*`、生成强随机密码、把 `CORS_ALLOWED_ORIGINS` 改为公网域名/IP |
| 18 | 日志可查 | ✅ | FastAPI 结构化日志、请求 ID/访问日志中间件、`/metrics`；Docker Compose 可 `docker compose logs -f api web worker`；Grafana 监控 | 上线后人工验证日志可查 |
| 19 | 数据库有备份 | ✅（工具有脚本）/ ⚠️（未实际演练） | `infra/backup/pg_backup.sh`、`pg_restore.sh`、`infra/backup/README.md`；`docs/deployment_course.md` 也给了 `pg_dump` 方案 | 上线前人工执行一次备份，并在隔离库演练恢复；如用定时任务需额外配置 |
| 20 | 部署方式说明（Nginx / Docker 守护等） | ✅ | 前端 Nginx 静态服务并反代 `/backend`、`/ws`；Compose 作为进程守护；`docs/deployment_course.md` 有完整步骤 | 按文档实际执行并记录公网链接 |
| 21 | 提交源代码压缩包、部署链接、README、测试账号 | ❌ | 源码与文档齐全 | **必须人工完成**：按“序号_学号_姓名_网站项目名字.zip/.rar”打包（含 README），超星作业处填写公网链接和测试账号 |
| 22 | 答辩：10 分钟公网演示 + 代码讲解 | ❌ | `docs/deployment_course.md` 已给答辩要点 | 人工准备演示脚本、测试账号、演示数据，提前在公网环境演练 |

## 三、本次改造已完成的工程验证

### 前端（托管 Node 22.22.2 + npm 10.9.7）

```powershell
# 依赖安装阻塞已解决：清除损坏的 node_modules / 旧 lock 后在官方源完整安装
node.exe path\to\npm-cli.js install --no-audit --no-fund

# CI 中使用的安装方式已验证
node.exe path\to\npm-cli.js ci --prefix apps/web

# 单元测试与生产构建
node.exe path\to\npm-cli.js --prefix apps/web run test   # 1 个测试文件，4 个用例通过
node.exe path\to\npm-cli.js --prefix apps/web run build  # 47 个模块，构建成功
```

依赖阻塞原因：此前中断安装留下的 `node_modules` 不完整（缺少 `.bin`，且 `tinyrainbow` 的 `node.js` 被重命名为 `.DELETE`），`package-lock.json` 也不存在，导致 `vitest` 启动即报 `ERR_MODULE_NOT_FOUND`。清空后重新执行 `npm install` 生成完整 lock，再用 `npm ci` 验证可复现安装，共安装 85 个包；`.github/workflows/ci.yml` 中保留 `npm ci --prefix apps/web`（已验证可用）。

### 后端（FastAPI + PostgreSQL 16 + Alembic）

```powershell
python -m compileall apps/api/app apps/api/tests -q   # 通过
python -m alembic -c alembic.ini heads               # 20261228_0013 (head)
python -m pytest apps/api/tests/test_notes_api.py \
  apps/api/tests/test_core_api.py apps/api/tests/test_auth.py \
  apps/api/tests/test_backtest_api.py -p no:cacheprovider -q
# 37 passed

python -m pytest apps/api/tests/test_database_foundation.py \
  apps/api/tests/test_ci_workflows.py -p no:cacheprovider -q
# 12 passed
```

> 后端测试使用本机临时 PostgreSQL 16 实例（端口 55432）与项目 `.venv`；未使用 Docker daemon，因为本机 Docker 服务未启动。Docker Compose 配置已执行 `docker compose --env-file .env.example config --quiet` 校验通过。

## 四、本次修复/调整的代码点

1. `apps/web/package-lock.json`：重新生成与 `package.json` 同步的完整 lockfile，支持 `npm ci`。
2. `apps/web/src/router/index.js`：允许未登录用户访问 `/register`（仅展示“需管理员登录后创建”的提示，后端仍强制 admin 才能创建），避免“登录/注册”入口出现死循环跳转。
3. `apps/web/src/views/NotesView.vue`：空状态“去上方创建”按钮补上处理函数，点击后滚动并聚焦新增备注标题输入框。
4. `apps/web/src/views/LoginView.vue`：修正文案中的页面名称（“用户注册” → “创建账号”）。
5. `apps/api/app/schemas.py`、`apps/api/app/services/backtest_engine/service.py`：补齐回测成交明细的 `exit_reason` 字段，与前端回测详情表格展示对齐；同期补充断言防止回归。
6. `apps/api/tests/test_backtest_api.py`：增加对 `trade_log[].exit_reason` 的回归断言。
7. `docs/course_requirements_checklist.md`：新增本对照清单。

## 五、仍需人工完成的事项（答辩前清单）

- [ ] 初始化管理员账号（按 `docs/startup_guide.md` 的 `ensure_admin` 流程，不设置默认公共密码）。
- [ ] 用管理员在前端“创建账号”页面创建并记录 admin / trader / viewer 角色测试账号；把测试账号写入 README 或答辩材料。
- [ ] 部署后执行 `docker compose run --rm api python scripts/seed_demo_data.py`，写入新闻、信号、回测、模拟交易、风险事件、研究备注等演示数据。
- [ ] 完成公网部署（云服务器或免费平台），把 `CORS_ALLOWED_ORIGINS` 改为公网地址，确认公网访问不是 localhost。
- [ ] 验证部署环境中的日志查询、数据库备份执行与恢复演练。
- [x] 已在 GitHub 仓库 `bichdao693-lang/XAU-Compass-Lab` 提交并推送代码。
- [ ] 关注 GitHub Actions 的 `npm ci`、前端测试/构建、后端 pytest 实际结果（本机已通过相同命令）。
- [ ] 服务器已有多个站点，部署前需取得 SSH 登录权限、检查已占用端口，并使用 `xau-compass-lab` Compose 项目名及独立端口/卷部署（见 `docs/deployment_course.md`）。
- [ ] 按“序号_学号_姓名_网站项目名字.rar/zip”打包源码，提交到超星并填写公网链接。
- [ ] 答辩前在公网地址上完整演练 10 分钟演示与代码讲解。

## 六、需要提前确认的取舍

- **注册方式**：当前后端注册接口仅 admin 可调用，测试也明确要求 viewer 不能注册（`test_auth.py::test_register_rejects_viewer_token`）。因此平台采用“管理员创建账号”的权限模型，而不是学生常见的公开自助注册。若课程评分明确要求公开注册，需要同时调整后端接口、前端表单、测试与安全策略，并重新评估权限模型；本次为保持核心业务与既有权限设计，没有改动。
- **五态处理**：统一组件覆盖加载、失败、空数据、正常数据；分页组件覆盖首尾边界。若课程把“无权限”单独算作第五态，当前通过路由守卫和角色隐藏入口实现，未做单独的无权限页面态展示。
- **Git**：代码已提交并推送到 `bichdao693-lang/XAU-Compass-Lab`；当前仓库为私有，可按答辩要求改为公开。
- **同机隔离**：Compose 项目名固定为 `xau-compass-lab`，容器名由 Compose 自动加项目前缀，PostgreSQL/Redis 使用本项目独立容器和卷；除 Web 外服务默认只绑定 `127.0.0.1`，生产部署需在 `.env` 中选择服务器上未占用的独立端口。
