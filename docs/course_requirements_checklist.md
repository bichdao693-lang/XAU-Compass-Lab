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
| 7 | 准备建表脚本与初始化数据 | ✅ | Alembic 迁移 13 个，当前 head 为 `20261228_0013`（研究备注表）；首个管理员由 `ensure_admin` 初始化；演示数据由 `apps/api/scripts/seed_demo_data.py` 写入，包含 2120 根 XAUUSD 1h 市场 K 线 | 迁移链已用 `alembic heads` 验证为单一 head；seed 脚本已在本机新库和线上验证，可幂等写入新闻、信号、回测、市场 K 线、模拟持仓、风险事件和研究备注 |
| 8 | 完成核心业务闭环 | ✅ | 黄金新闻 → 情绪分析 → 特征 → 策略信号 → 回测 → 模拟交易 → 风控；研究备注作为研究过程记录 | 核心代码保留，未改动业务逻辑；本次仅补齐 API 字段一致性 |
| 9 | 支持增删改查、搜索、分页 | ✅ | 研究备注完整 CRUD、关键词搜索、分页；新闻/信号搜索与分页也在 Vue 页面接入；后端查询实现见 `apps/api/app/routes/notes.py`、`apps/web/src/views/NotesView.vue` | `test_notes_api.py` 通过：未认证 401、viewer 不可写 403、创建者/管理员权限、管理员覆盖、删除 404、q 搜索、分页全部覆盖 |
| 10 | 权限控制 | ✅ | 后端所有读接口 `require_viewer`，写操作 `require_trader`，注册 `require_roles("admin")`；前端按角色隐藏写入口 | 后端鉴权测试通过；前端至少具备路由守卫、角色显示、写入口隐藏 |
| 11 | 提供测试账号与演示数据 | ✅ | 线上已创建 admin / trader / viewer 三个角色账号；已执行 seed 脚本写入新闻、信号、回测、模拟持仓、风险事件、研究备注等演示数据；密码单独保存在服务器 `/home/ubuntu/xau-compass-lab-accounts.txt`（600 权限），不写入公开仓库 | 已将测试账号和演示数据用于答辩准备；如需在 README 中公开测试账号，请自行决定是否放密码 |
| 12 | 手机与桌面端通用功能（前端状态处理） | ✅ | `apps/web/src/components/StatePanels.vue` 统一处理加载中、失败（可重试）、空数据、正常数据；`PaginationBar.vue` 处理分页边界；各列表页均使用 | 构建通过；本次修复了研究备注空状态按钮无响应的问题，点击后会滚动并聚焦新增表单 |
| 13 | 工程：Git 管理代码，README、`.env.example`、`.gitignore` | ✅ | 仓库已有 Git、`README.md`、`README.en.md`、`.env.example`、`.gitignore`；`.gitignore` 忽略 `.env`、`node_modules/`、`dist/` | 已推送到公开仓库 `https://github.com/bichdao693-lang/XAU-Compass-Lab`；最新 CI 全部通过 |
| 14 | 不提交密码、密钥、`node_modules` | ✅ | `.gitignore` 覆盖 `.env`、`node_modules/`；`apps/web/node_modules` 未被跟踪；`.env.example` 只有占位值 | 已核对 `git status`；新生成的 `apps/web/package-lock.json` 应提交，`node_modules` 不提交 |

## 二、部署、运维与提交要求

| # | 要求 | 状态 | 现状 | 仍需人工操作 |
| --- | --- | --- | --- | --- |
| 15 | 必须公网可访问，不能只 localhost | ✅ | 已部署到腾讯云轻量服务器，公网地址 `http://49.51.70.210:8088`（HTTP）；另有主机 Nginx 的 `http://xau.49-51-70-210.sslip.io` 备用域名 | 已从外网访问首页、健康检查并通过 Playwright 登录验证；若后续需要 HTTPS，可配置域名与证书 |
| 16 | 前后端接入与数据库连通 | ✅ | 线上 Docker Compose 项目 `xau-compass-lab` 运行 `web`、`api`、`worker`、`beat`、`postgres`、`redis`；前端 `/backend` 代理到 API；健康检查返回 db/redis 均 connected | 线上健康检查、管理员登录、全部业务页面均已验证通过 |
| 17 | 环境变量管理 | ✅ | 服务器 `.env` 由 `.env.example` 生成，已写入强随机 PostgreSQL/Redis 密码、JWT 密钥、Grafana 密码，并配置独立端口和 CORS；`.env` 权限 600 且不提交 | 已完成部署配置；本项目 CORS 值包含 `http://49.51.70.210:8088` |
| 18 | 日志可查 | ✅ | FastAPI 结构化日志、请求 ID/访问日志中间件、`/metrics`；Docker Compose 可 `docker compose logs -f api web worker`；独立 Nginx 访问日志 `/var/log/nginx/xau-compass.*.log` | 已查看 api/worker/beat 日志；Grafana/Prometheus 因内存限制未启动，可用 docker logs 查日志 |
| 19 | 数据库有备份 | ✅ | `infra/backup/pg_backup.sh`、`pg_restore.sh`；另在服务器创建了一次自定义格式备份 `/home/ubuntu/xau-compass-lab-backups/gold_agent_20261228T074720Z.dump`，并用 `pg_restore --list` 验证可读 | 已实际备份并验证；是否设置定时备份/恢复演练由你决定 |
| 20 | 部署方式说明（Nginx / Docker 守护等） | ✅ | 前端容器 Nginx 静态服务并反代 `/backend`、`/ws`；Compose 作为进程守护；服务器运行 Docker 29.1.3 / Compose 2.40.3；`docs/deployment_course.md` 有完整步骤 | 已完成部署；记录公网链接即可 |
| 21 | 提交源代码压缩包、部署链接、README、测试账号 | ❌ | 源码与文档齐全 | **必须人工完成**：按“序号_学号_姓名_网站项目名字.zip/.rar”打包（含 README），超星作业处填写公网链接和测试账号 |
| 22 | 答辩：10 分钟公网演示 + 代码讲解 | ⚠️ | `docs/deployment_course.md` 已给部署/答辩要点；`docs/defense_script.md` 已提供 10 分钟逐段演讲稿、3 分钟精简版和常见问答；`docs/project_structure.md` 逐个说明目录和文件 | 需要你把答辩稿讲熟，并在公网地址上完整演练一次 |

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

### 线上部署实例（2026-12-28，腾讯云轻量服务器）

- 服务器：`49.51.70.210`，2 核 CPU / 4GB 内存 / 60GB 磁盘 / 1.9GB Swap，Ubuntu 24.04；部署时服务器已有 4 个站点，继续运行且端口 8080/8081/8082 均可访问。
- 公网地址：`http://49.51.70.210:8088`（主地址）；主机 Nginx 另有 `http://xau.49-51-70-210.sslip.io` 备用域名。公网健康检查返回 `success=true`，DB/Redis 均 connected。
- 运行方式：Docker 29.1.3 + Compose 2.40.3；项目 `xau-compass-lab` 下仅启动 `web`、`api`、`worker`、`beat`、`postgres`、`redis` 六个核心服务，未启动 Grafana/Prometheus/Flower 以节省内存。
- 隔离：容器名由 Compose 项目前缀自动生成；独立网络 `xau-compass-lab_default`；独立卷 `xau-compass-lab_postgres_data`；API/PostgreSQL/Redis 分别仅绑定 `127.0.0.1:8100/55432/56379`，Web 绑定 `0.0.0.0:8088`。
- 内存：部署后主机 `used ≈ 1.3GiB`、`available ≈ 2.4GiB`；六个容器合计实际占用约 320MiB（api 68.6MiB、worker 121.9MiB、beat 80.6MiB、postgres 37.2MiB、redis 9.0MiB、web 3.1MiB）。为 api/worker/beat/web/postgres/redis 设置了 700m/512m/256m/128m/512m/128m 内存上限，worker 并发设为 1。
- 数据：线上已初始化 `admin`、`trader`、`viewer` 账号（密码不在仓库内）；已执行 seed 脚本写入演示数据和 2120 根市场 K 线。
- 功能验证：线上 API 逐项检查 36/36 通过；浏览器 UI 检查 13/13 通过；实际通过公开 API 以 trader 角色创建了一次回测，状态 `completed`，viewer 创建回测返回 403，越权与权限边界正常。
- 备份：已生成并验证一份自定义格式备份 `/home/ubuntu/xau-compass-lab-backups/gold_agent_20261228T074720Z.dump`。
- 外部行情源提示：部署验证时 Yahoo 行情接口返回 429/404，属于外部数据源限制；不影响已写入的演示数据、登录、CRUD、回测与页面展示。worker 的定时行情同步会继续重试，若需持续实时行情应更换数据源。
- CI：GitHub Actions 上 API regression、Web regression、Clean Compose startup 三项任务均通过。

## 四、本次修复/调整的代码点

1. `apps/web/package-lock.json`：重新生成与 `package.json` 同步的完整 lockfile，支持 `npm ci`。
2. `apps/web/src/router/index.js`：允许未登录用户访问 `/register`（仅展示“需管理员登录后创建”的提示，后端仍强制 admin 才能创建），避免“登录/注册”入口出现死循环跳转。
3. `apps/web/src/views/NotesView.vue`：空状态“去上方创建”按钮补上处理函数，点击后滚动并聚焦新增备注标题输入框。
4. `apps/web/src/views/LoginView.vue`：修正文案中的页面名称（“用户注册” → “创建账号”）。
5. `apps/api/app/schemas.py`、`apps/api/app/services/backtest_engine/service.py`：补齐回测成交明细的 `exit_reason` 字段，与前端回测详情表格展示对齐；同期补充断言防止回归。
6. `apps/api/tests/test_backtest_api.py`：增加对 `trade_log[].exit_reason` 的回归断言。
7. `apps/web/src/styles/main.css`：修复深色页头中用户信息和退出登录按钮对比度过低的问题。
8. `apps/web/vite.config.js`：开发/预览代理补上 `/backend` 前缀重写，修复本地登录 404；`DashboardView.vue` 同时识别后端的 `healthy` 状态。
9. `docker-compose.yml`：固定项目名，移除全局固定容器名，增加 `*_BIND` 绑定控制，并把 `CORS_ALLOWED_ORIGINS` 传入 API 容器。
10. `apps/api/scripts/seed_demo_data.py`：新增幂等演示数据脚本；已在本地新库和线上验证。
11. `docs/deployment_course.md`、`docs/course_requirements_checklist.md`：补充多站点隔离部署、演示数据脚本和线上部署记录。

## 五、仍需人工完成的事项（答辩前清单）

- [x] 初始化管理员账号（按 `docs/startup_guide.md` 的 `ensure_admin` 流程，不设置默认公共密码）。
- [x] 用管理员创建并验证 admin / trader / viewer 三个角色在线测试账号。
- [x] 部署后执行 `docker compose run --rm api python scripts/seed_demo_data.py`，写入新闻、信号、回测、模拟交易、风险事件、研究备注等演示数据。
- [x] 完成公网部署（腾讯云服务器，`http://49.51.70.210:8088`），健康检查确认 DB/Redis 连通。
- [x] 验证部署环境中的日志查询，并完成一次 PostgreSQL 备份与 `pg_restore --list` 校验。
- [x] 已在 GitHub 仓库 `bichdao693-lang/XAU-Compass-Lab` 提交并推送代码，仓库已公开。
- [x] GitHub Actions 的 Web、API、Clean Compose startup 三项任务已全部通过。
- [x] 服务器多站点隔离部署已完成：独立 Compose 项目、网络、卷、端口和内存上限，未影响原有 4 个站点。
- [ ] 把测试账号写入提交材料/答辩材料（密码不要放进公开仓库）。
- [ ] 如需要，配置定时备份与隔离库恢复演练、HTTPS 域名证书。
- [ ] 按“序号_学号_姓名_网站项目名字.rar/zip”打包源码，提交到超星并填写公网链接。
- [ ] 答辩前在公网地址上完整演练 10 分钟演示与代码讲解。

## 六、需要提前确认的取舍

- **注册方式**：当前后端注册接口仅 admin 可调用，测试也明确要求 viewer 不能注册（`test_auth.py::test_register_rejects_viewer_token`）。因此平台采用“管理员创建账号”的权限模型，而不是学生常见的公开自助注册。若课程评分明确要求公开注册，需要同时调整后端接口、前端表单、测试与安全策略，并重新评估权限模型；本次为保持核心业务与既有权限设计，没有改动。
- **五态处理**：统一组件覆盖加载、失败、空数据、正常数据；分页组件覆盖首尾边界。若课程把“无权限”单独算作第五态，当前通过路由守卫和角色隐藏入口实现，未做单独的无权限页面态展示。
- **Git**：代码已提交并推送到公开仓库 `bichdao693-lang/XAU-Compass-Lab`，仓库可见性已设为 Public。
- **同机隔离**：Compose 项目名固定为 `xau-compass-lab`，容器名由 Compose 自动加项目前缀，PostgreSQL/Redis 使用本项目独立容器和卷；除 Web 外服务默认只绑定 `127.0.0.1`，生产部署需在 `.env` 中选择服务器上未占用的独立端口。
