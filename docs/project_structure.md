# 项目目录与文件说明

> 用途：答辩时快速定位“这个文件是干什么的”。
> 当前线上运行的是 `apps/web`（Vue3）和 `apps/api`（FastAPI）；`apps/web-next` 是保留的旧 Next.js 参考版本，不参与线上运行。
> 目录说明中的 `__init__.py` 均为 Python 包标记文件；没有特殊逻辑的 `__init__.py` 不再逐行重复说明。

## 一、顶层结构

```text
XAU-Compass-Lab/
├─ .github/workflows/        CI/CD 工作流
├─ apps/
│  ├─ api/                   FastAPI 后端、数据库迁移、测试
│  ├─ web/                   当前 Vue3 + Vite 前端
│  └─ web-next/              旧 Next.js 前端，仅保留作参考
├─ docs/                     项目文档、架构、考核清单、答辩稿
├─ infra/                    Docker、Nginx、备份、监控、DR、灰度脚本
├─ docker-compose.yml        本地/服务器一键编排（项目名 xau-compass-lab）
├─ .env.example              环境变量模板
├─ .gitignore                不提交 .env、node_modules、dist 等
├─ package.json              根级 npm 快捷脚本（调用 apps/web）
├─ pnpm-workspace.yaml       前端 workspace 声明（apps/web）
├─ README.md / README.en.md  中英文项目说明
├─ CONTRIBUTING.md           贡献说明
└─ LICENSE                   MIT 许可证
```

### 根目录文件

| 文件 | 作用 |
| --- | --- |
| `.github/workflows/ci.yml` | 推送/PR 时自动跑 API pytest、Web 测试和构建、完整 Compose 启动检查 |
| `.github/workflows/cd.yml` | 打标签时构建 API/Web Docker 镜像并推送 GHCR |
| `.dockerignore` | Docker 构建时排除 `.env`、`.git`、`node_modules`、缓存等 |
| `.env.example` | 环境变量模板；含数据库、Redis、JWT、CORS、端口绑定、采集和 LLM 配置 |
| `.gitignore` | 忽略 `.env`、`node_modules/`、`dist/`、`.venv/` 等敏感或生成文件 |
| `.gitattributes` | Git 换行与文本属性配置 |
| `docker-compose.yml` | 定义 web、api、worker、beat、flower、prometheus、grafana、postgres、redis 九个服务；固定项目名 `xau-compass-lab` |
| `package.json` | 根级 `web:dev` / `web:build` / `web:test` 快捷命令 |
| `pnpm-workspace.yaml` | 声明前端 workspace 包含 `apps/web` |
| `README.md` | 中文主文档：功能、快速开始、技术栈、文档入口 |
| `README.en.md` | 英文说明 |
| `CONTRIBUTING.md` | 贡献和开发约定 |
| `LICENSE` | MIT 许可证 |

## 二、前端 `apps/web`（当前线上使用）

### 入口和配置

| 文件 | 作用 |
| --- | --- |
| `index.html` | Vite HTML 入口；设置中文 lang、viewport，挂载 `#app` |
| `src/main.js` | 创建 Vue 应用，注册 Pinia 和 Vue Router，加载全局 CSS |
| `src/App.vue` | 顶层布局：登录页布局、侧头导航、退出登录、toast 通知、路由 outlet |
| `src/router/index.js` | 路由表；登录/创建账号/业务页；`beforeEach` 登录守卫 |
| `src/stores/auth.js` | Pinia 登录状态：token、当前用户、角色、login/logout 方法 |
| `src/lib/api.js` | 统一请求封装：API 基础路径、Bearer token、401 刷新 token、错误抛出一致化 |
| `src/lib/format.js` | 数字、百分比、日期时间和状态标签格式化 |
| `src/lib/format.test.js` | Vitest 单元测试，测格式化函数 |
| `src/styles/main.css` | 全站主题、卡片/按钮/表单样式和 900px/600px 响应式断点 |
| `vite.config.js` | Vite 开发/预览代理：`/backend` 重写到后端，`/ws` WebSocket 代理 |
| `package.json` | Vue/Vue Router/Pinia、Vite、Vitest 依赖和 dev/test/build 脚本 |
| `package-lock.json` | npm 锁定文件，CI 用 `npm ci` 复现安装 |
| `README.md` | 前端启动、环境变量和页面权限表 |

### 页面 `src/views`

| 文件 | 作用 |
| --- | --- |
| `LoginView.vue` | 登录表单；用户名/密码必填校验；错误提示；登录后跳回原页面 |
| `RegisterView.vue` | 管理员创建账号：用户名、密码、确认密码、角色、启用状态；非管理员显示提示 |
| `DashboardView.vue` | 总览：系统健康、4h 情绪、模拟账户、风控状态、最新新闻/信号 |
| `NewsView.vue` | 新闻列表：关键词搜索、状态筛选、情感筛选、分页 |
| `SignalsView.vue` | 策略信号列表：依据搜索、方向筛选、分页 |
| `BacktestView.vue` | 回测：新建表单、状态筛选、分页、列表、详情和成交明细 |
| `PaperView.vue` | 模拟交易：账户指标、持仓、订单、订单状态筛选和分页 |
| `RiskView.vue` | 风控：交易开关/回撤/持仓/最近事件指标、风险事件筛选和分页 |
| `NotesView.vue` | 研究备注：新增、编辑、删除、关键词搜索、分页、创建者权限展示 |

### 组件 `src/components`

| 文件 | 作用 |
| --- | --- |
| `StatePanels.vue` | 统一渲染加载中、加载失败（可重试）、空数据、正常内容四种状态 |
| `PaginationBar.vue` | 上一页/下一页、总数与当前页、首尾边界按钮禁用 |

## 三、后端 `apps/api`

### 顶层文件

| 文件 | 作用 |
| --- | --- |
| `pyproject.toml` | 后端依赖、Python 版本（≥3.13）、pytest 配置 |
| `alembic.ini` | Alembic 配置，迁移命令入口 |
| `README.md` | 后端启动、迁移、测试和认证说明 |
| `app/main.py` | 创建 FastAPI 应用；注册 CORS、日志、请求 ID、指标中间件、异常处理和所有路由 |
| `app/config.py` | 从环境变量读取配置（数据库、Redis、CORS、LLM、采集参数等） |
| `app/database.py` | SQLAlchemy engine/session、Base、UTC 时间类型和 `get_database_url()` |
| `app/schemas.py` | Pydantic 请求/响应模型、分页、健康检查、统一返回结构、异常类型 |
| `app/celery_app.py` | Celery 应用及任务队列配置 |
| `app/logging_config.py` | 日志初始化：日志级别、格式、请求 ID 关联 |

### 认证与权限 `app/auth`

| 文件 | 作用 |
| --- | --- |
| `models.py` | `User` 和 `Role` 表模型；一个用户可有多个角色 |
| `security.py` | 密码哈希/校验，access/refresh JWT 生成与校验 |
| `dependencies.py` | 从 Authorization 头取当前用户；`require_viewer`、`require_trader`、`require_roles()` |
| `rate_limit.py` | 登录失败限流，防止暴力尝试 |

### 中间件 `app/middleware`

| 文件 | 作用 |
| --- | --- |
| `logging.py` | 请求访问日志 |
| `request_id.py` | 为请求生成并在响应头返回 `request_id`，便于排查 |
| `metrics.py` | Prometheus 指标采集与 `/metrics` 渲染 |

### 路由 `app/routes`

| 文件 | 作用 |
| --- | --- |
| `health.py` | `GET /health`：检查 PostgreSQL/Redis 连通性 |
| `auth.py` | 登录、刷新 token、管理员创建账号 |
| `core_api.py` | 新闻、新闻详情、情绪聚合、事件标签、信号列表 |
| `backtest.py` | 回测创建、列表、详情 |
| `paper.py` | 模拟订单、持仓、账户、风险事件、风险状态 |
| `notes.py` | 研究备注列表/搜索/分页、创建、读取、修改、删除 |
| `live.py` | 可选的模拟/灰度对比与紧急停止接口 |
| `websocket.py` | 带认证的 WebSocket 实时流 |

### 数据模型 `app/models`

| 文件 | 对应的表/作用 |
| --- | --- |
| `news_source.py` | 新闻源（RSS 地址、状态、抓取周期、健康状态） |
| `news_item.py` | 新闻正文、摘要、来源、发布时间、处理状态 |
| `sentiment_score.py` | 新闻情感分数、标签、置信度和分析器类型 |
| `event_tag.py` | 新闻事件标签（货币政策、地缘政治、经济数据等） |
| `market_bar.py` | 行情 K 线（symbol/timeframe/bar_time/open/high/low/close/volume） |
| `strategy_run.py` | 策略运行配置、版本、参数、是否启用 |
| `signal.py` | 策略信号：方向、强度、置信度、价格、依据、特征 |
| `backtest_run.py` | 回测记录、指标、权益曲线和成交明细 |
| `paper_order.py` | 模拟订单 |
| `paper_position.py` | 模拟持仓 |
| `risk_event.py` | 风险事件记录（回撤、仓位、熔断等） |
| `research_note.py` | 研究备注；创建人外键到 `users.id` |
| `model_version.py` | 模型版本和登记信息 |
| `economic_event.py` | 宏观/经济事件数据 |
| `live_parallel_observation.py` | 模拟/实盘并行观察记录 |
| `audit_log.py` | 审计日志 |

> 所有 `__init__.py` 只负责把模型导入和包注册，保证 Alembic 和 SQLAlchemy 能发现全部表。

### 核心服务 `app/services`

#### 核心与健康

| 文件 | 作用 |
| --- | --- |
| `core_api.py` | 新闻/信号/事件/情绪聚合的查询、过滤、分页与序列化 |
| `health.py` | 健康检查：数据库和 Redis TCP 连通性 |

#### 新闻与行情采集

| 文件 | 作用 |
| --- | --- |
| `news_ingestion/service.py` | RSS 新闻抓取、去重、写入新闻源和新闻条目 |
| `market_ingestion/service.py` | Yahoo/Stooq 行情拉取、符号映射、重试、写 K 线 |
| `price_feed/service.py` | 实时价格源服务 |
| `price_feed/pubsub.py` | Redis 发布/订阅，用于价格流 |
| `alt_data/cot_data.py` | CFTC COT 持仓数据 |
| `alt_data/dxy_index.py` | 美元指数数据 |
| `alt_data/etf_flows.py` | 黄金 ETF 资金流数据 |

#### 分析与特征

| 文件 | 作用 |
| --- | --- |
| `feature_engine/service.py` | 特征计算总入口 |
| `feature_engine/sentiment_features.py` | 新闻情绪特征 |
| `feature_engine/technical_indicators.py` | 价格技术指标 |
| `llm_analysis/service.py` | LLM 情感分析服务（默认关闭，规则分析可用） |
| `llm_analysis/llm_analyzer.py` | LLM 调用、缓存和结果解析 |
| `llm_analysis/prompts.py` | LLM 分析提示词模板 |
| `calibration/service.py` | 模型概率校准 |

#### 信号、回测与模拟交易

| 文件 | 作用 |
| --- | --- |
| `signal_engine/service.py` | 取特征、生成信号、保存信号 |
| `signal_engine/rule_strategy.py` | 规则策略（情绪阈值、动量阈值） |
| `signal_engine/ml_strategy.py` | 模型策略接口 |
| `signal_engine/ensemble_strategy.py` | 多策略组合 |
| `signal_engine/model_registry.py` | 模型版本注册/加载 |
| `signal_engine/strategy_interface.py` | 策略统一接口 |
| `backtest_engine/service.py` | 逐根 K 线回测：成交、止损止盈、滑点手续费、指标和明细 |
| `paper_execution/service.py` | 模拟订单、持仓、账户快照、订单执行 |
| `paper_execution/position_monitor.py` | 定时检查持仓止损/止盈/移动止损 |
| `risk_engine/service.py` | 风控配置、账户快照、信号风控检查、风险事件 |

#### 优化、合规和辅助

| 文件 | 作用 |
| --- | --- |
| `optimization/service.py` | 参数优化服务 |
| `optimization/objective.py` | 优化目标函数 |
| `compliance/retention.py` | 数据保留和清理守卫 |
| `compliance/strategy_report.py` | 策略报告生成 |
| `live_readiness/service.py` | 模拟/实盘上线前检查 |
| `phase1_acceptance/walk_forward.py` | Walk-forward 验证 |
| `phase1_acceptance/llm_eval.py` | LLM 评价工具 |
| `broker/interface.py` | 券商适配器接口 |
| `broker/paper_broker.py` | 模拟券商实现 |
| `broker/ibkr_broker.py` | IBKR 适配器 |
| `broker/ibkr_paper_runtime_verification.py` | IBKR 模拟环境验证 |
| `broker/mt5_broker.py` | MT5 适配器 |

### 定时任务 `app/tasks`

| 文件 | 作用 |
| --- | --- |
| `news.py` | 定时抓取新闻 |
| `analysis.py` | 定时做情感分析 |
| `market.py` | 定时同步行情 K 线 |
| `paper.py` | 定时检查持仓和待执行信号 |
| `live.py` | 并行观察/灰度相关任务 |

### 演示数据与初始化 `apps/api/scripts`

| 文件 | 作用 |
| --- | --- |
| `phase5_soak_setup.py` | 初始化管理员、设置策略阈值的运维脚本；线上只调用了 `ensure_admin` |
| `seed_demo_data.py` | 幂等写入新闻、情绪、标签、策略、信号、K 线、回测、模拟持仓、风险事件和研究备注 |

### 数据库迁移 `apps/api/alembic`

| 文件 | 作用 |
| --- | --- |
| `env.py` | Alembic 运行环境，连接数据库和执行迁移 |
| `script.py.mako` | 新迁移文件模板 |
| `versions/20260401_0001_phase1_tables.py` | 基础表：新闻源、新闻、行情等 |
| `versions/20260401_0002_phase2_analysis_tables.py` | 情感、事件标签、策略运行、信号 |
| `versions/20260401_0003_enforce_news_item_statuses.py` | 新闻状态约束 |
| `versions/20260402_0004_task6_strategy_runs_and_signals.py` | 策略/信号相关补充 |
| `versions/20260408_0005_task8_backtest_runs.py` | 回测表 |
| `versions/20260408_0006_task10_paper_trading.py` | 模拟订单和持仓表 |
| `versions/20260415_0007_model_versions.py` | 模型版本表 |
| `versions/20260429_0008_economic_events.py` | 经济事件表 |
| `versions/20260429_0009_phase2_stops.py` | 止损/止盈字段 |
| `versions/20260430_0010_phase3_auth.py` | 用户和角色表 |
| `versions/20260501_0011_phase5_parallel_observations.py` | 并行观察记录表 |
| `versions/20260501_0012_phase5_retention_guards.py` | 数据保留相关约束 |
| `versions/20261228_0013_research_notes.py` | 研究备注表（本次新增） |

### 测试 `apps/api/tests`

| 文件 | 覆盖内容 |
| --- | --- |
| `conftest.py` | 测试数据库 schema、Alembic 迁移、数据清理 fixture |
| `test_auth.py` | 登录、注册、refresh、管理员/普通用户权限 |
| `test_notes_api.py` | 研究备注 CRUD、搜索、分页、401/403/404 |
| `test_core_api.py` | 新闻/信号/情绪/事件接口 |
| `test_backtest_api.py` | 回测创建、列表、详情、成交明细 |
| `test_backtest_engine.py` | 回测引擎逻辑：交易、止损、手续费、滑点 |
| `test_paper_api.py` | 模拟订单、持仓、账户接口 |
| `test_paper_execution.py` | 模拟下单、成交、持仓管理 |
| `test_database_foundation.py` | 模型与迁移一致性 |
| `test_health.py` | 健康检查 |
| `test_news_ingestion.py` | 新闻抓取/去重 |
| `test_news_analysis.py` | 情感分析 |
| `test_market_ingestion.py` | 行情抓取和符号映射 |
| `test_features_signals.py` | 特征和信号 |
| `test_strategy_registry.py` | 策略注册和模型版本 |
| `test_optimization_service.py` | 参数优化 |
| `test_alt_data_features.py` | 另类数据特征 |
| `test_calibration_diagnostics.py` | 概率校准诊断 |
| `test_live_api.py` | 可选 live 接口 |
| `test_live_readiness.py` | 上线前检查 |
| `test_websocket_api.py` | WebSocket 接口 |
| `test_metrics_endpoint.py` | Prometheus 指标 |
| `test_observability_config.py` | 日志/可观测配置 |
| `test_request_id_middleware.py` | 请求 ID 中间件 |
| `test_security_config.py` | 安全配置约束 |
| `test_ci_workflows.py` | CI/CD 配置断言 |
| `test_backup_scripts.py` | 备份脚本 |
| `test_broker_interface.py` | 券商接口 |
| `test_ibkr_paper_order_execution.py` | IBKR 模拟下单 |
| `test_ibkr_paper_sandbox_adapter.py` | IBKR 沙盒适配 |
| `test_ibkr_paper_runtime_verification.py` | IBKR 模拟运行验证 |
| `test_phase1_llm_eval.py` | LLM 评价 |
| `test_phase1_walk_forward.py` | Walk-forward |
| `test_phase5_dr_deployment.py` | 灾备部署脚本 |
| `test_phase5_gray_release_ops.py` | 灰度发布运维 |
| `test_phase5_retention.py` | 数据保留 |
| `test_phase5_runbook.py` | 运维手册 |
| `test_phase5_strategy_report.py` | 策略报告 |
| `test_task_execute_pending_signals.py` | 待执行信号任务 |
| `test_task10_database.py` | 模拟交易数据库约束 |
| `test_open_source_docs.py` | 开源文档完整性 |
| `fixtures/phase1_llm_eval_empty.json` | LLM 评价空输入夹具 |
| `fixtures/phase1_llm_eval_invalid_sentiment.json` | 非法情感结果的评价夹具 |
| `fixtures/phase1_llm_eval_provider_recorded.json` | 外部模型提供方录制结果夹具 |
| `fixtures/phase1_llm_eval_provider_samples.json` | 外部模型提供方样本夹具 |
| `fixtures/phase1_llm_eval_samples.json` | LLM 评价样本夹具 |
| `fixtures/phase1_walk_forward_samples.json` | Walk-forward 验证样本夹具 |

## 四、基础设施 `infra`

| 文件 | 作用 |
| --- | --- |
| `docker/api.Dockerfile` | API 镜像：Python 3.13 slim，安装后端依赖，启动 uvicorn |
| `docker/web.Dockerfile` | Web 镜像：Node 22 构建，Nginx 1.27 托管静态文件 |
| `docker/nginx.conf` | 容器内 Nginx：静态页、`/backend` 代理到 API、`/ws` WebSocket 代理 |
| `backup/pg_backup.sh` | PostgreSQL 自定义格式备份脚本 |
| `backup/pg_restore.sh` | 备份恢复脚本 |
| `backup/README.md` | 备份/恢复说明 |
| `prometheus/prometheus.yml` | Prometheus 抓取配置 |
| `grafana/provisioning/datasources/prometheus.yml` | Grafana 数据源自动配置 |
| `grafana/provisioning/dashboards/dashboard.yml` | Grafana 仪表盘自动加载配置 |
| `grafana/dashboards/api_overview.json` | API 监控仪表盘 |
| `grafana/dashboards/risk_monitoring.json` | 风险监控仪表盘 |
| `grafana/dashboards/trading_signals.json` | 交易信号仪表盘 |
| `dr/docker-compose.phase5-dr.yml` | 灾备 PostgreSQL 流复制/Redis Sentinel 栈 |
| `dr/postgres-primary-init/01_create_replication_user.sh` | DR 主库复制用户初始化 |
| `dr/verify_phase5_dr.ps1` | DR 验证脚本 |
| `dr/README.md` | 灾备演练说明 |
| `phase5/finalize_gray_release_window.sh` | 结束灰度窗口并收尾 |
| `phase5/install_gray_release_cron.sh` | 安装灰度发布定时任务 |
| `phase5/preflight_local_wsl_gray_release.sh` | 本地 WSL 灰度环境预检 |
| `phase5/run_gray_release_daily_snapshot_loop.sh` | 循环生成每日灰度快照 |
| `phase5/start_gray_release_window.sh` | 开始灰度发布窗口 |
| `phase5/start_local_wsl_tmux_gray_release.sh` | 在 WSL tmux 中启动本地灰度环境 |
| `phase5/write_gray_release_daily_snapshot.sh` | 写入每日灰度快照 |

## 五、文档 `docs`

| 文件 | 作用 |
| --- | --- |
| `defense_script.md` | 本项目的 10 分钟答辩稿和常见问答 |
| `project_structure.md` | 当前这份目录/文件说明 |
| `deployment_course.md` | 课程要求的 Docker/Nginx/服务器部署、数据隔离和答辩指南 |
| `course_requirements_checklist.md` | 考核要求逐条对照、验证结果和人工待办 |
| `startup_guide.md` | 启动、首次管理员、日志、停止和端口冲突说明 |
| `testing.md` | 测试命令与验证范围 |
| `development.md` | 本地开发说明 |
| `capabilities.md` | 功能能力和研究边界 |
| `architecture/01_overview.md` | 架构总览 |
| `architecture/02_modules.md` | 模块说明 |
| `architecture/03_database.md` | 数据库设计 |
| `architecture/04_api.md` | REST API 契约 |
| `architecture/05_tasks_risk.md` | 任务与风险约束 |
| `operations/broker_safety.md` | IBKR/券商模拟安全边界 |
| `operations/paper_observation.md` | 模拟交易观察数据说明 |
| `operations/ibkr_paper_verification.md` | IBKR 模拟环境验证说明 |
| `operations/strategy_report_template.md` | 策略报告模板 |

## 六、旧版 `apps/web-next`（仅对照参考，线上不运行）

`apps/web-next` 是迁移前的 Next.js 前端副本。当前部署只运行 `apps/web` 的 Vue3 版本；如果老师问，说明它是为对照保留的旧实现即可。内部文件对应关系如下：

| 文件/目录 | 作用 |
| --- | --- |
| `app/layout.tsx` | 旧版 Next.js 全局布局 |
| `app/page.tsx` | 旧版总览页面入口 |
| `app/globals.css` | 旧版全局样式 |
| `app/backtest/page.tsx` | 旧版回测页面入口 |
| `app/news/page.tsx` | 旧版新闻页面入口 |
| `app/paper/page.tsx` | 旧版模拟交易页面入口 |
| `app/risk/page.tsx` | 旧版风险页面入口 |
| `app/signals/page.tsx` | 旧版信号页面入口 |
| `components/app-shell.tsx` | 旧版导航和页面外壳 |
| `components/backtest-page.tsx` | 旧版回测页面组件 |
| `components/cards.tsx` | 旧版指标卡片 |
| `components/dashboard-page.tsx` | 旧版总览页面组件 |
| `components/news-page.tsx` | 旧版新闻页面组件 |
| `components/paper-page.tsx` | 旧版模拟交易组件 |
| `components/risk-page.tsx` | 旧版风险页面组件 |
| `components/signals-page.tsx` | 旧版信号页面组件 |
| `components/simple-line-chart.tsx` | 旧版简易折线图 |
| `components/state-panels.tsx` | 旧版加载/错误/空状态组件 |
| `lib/api.ts` | 旧版 API 类型和请求 |
| `lib/format.ts` | 旧版格式化函数 |
| `lib/view-models.ts` | 旧版视图模型转换 |
| `lib/websocket.ts` | 旧版 WebSocket 封装 |
| `tests/view-models.test.ts` | 旧版视图模型测试 |
| `tests/websocket.test.ts` | 旧版 WebSocket 测试 |
| `next.config.mjs`、`next-env.d.ts`、`tsconfig.json` | 旧版 Next.js/TypeScript 配置 |
| `vitest.config.ts` | 旧版测试配置 |
| `package.json`、`package-lock.json`、`README.md` | 旧版依赖、锁定文件和说明 |
| `smoke-artifacts-live/` | 旧版页面的冒烟 HTML/截图产物，不参与运行 |

## 七、本地生成目录（不提交）

| 目录 | 说明 |
| --- | --- |
| `apps/web/node_modules/` | npm 安装的依赖，已 gitignore |
| `apps/web/dist/` | Vite 构建产物，已 gitignore |
| `.venv/` | 本机 Python 虚拟环境，已 gitignore；线上使用 Docker 镜像内的 Python |
| `output/` | 本地预留产物目录，不参与运行 |

## 八、答辩最值得记住的文件

| 顺序 | 文件 | 一句话 |
| --- | --- | --- |
| 1 | `apps/web/src/router/index.js` | 页面怎么跳、未登录怎么拦截 |
| 2 | `apps/web/src/stores/auth.js` | 登录态、用户和角色放在 Pinia |
| 3 | `apps/web/src/lib/api.js` | 所有接口如何统一封装、token 怎么带、401 怎么刷新 |
| 4 | `apps/web/src/views/NotesView.vue` | 研究备注页面的 CRUD、搜索、分页 |
| 5 | `apps/api/app/routes/notes.py` | 后端备注接口和创建者/管理员权限 |
| 6 | `apps/api/app/models/research_note.py` + `alembic/versions/20261228_0013_research_notes.py` | 备注表结构和迁移 |
| 7 | `docker-compose.yml` | 项目如何分服务、端口和卷如何隔离 |
| 8 | `docs/course_requirements_checklist.md` | 考核要求逐条满足情况 |
