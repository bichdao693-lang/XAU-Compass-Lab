# 项目化考核答辩稿（约 10 分钟）

> 项目：XAU Compass Lab · 黄金新闻驱动的研究与模拟交易平台
> 线上地址：<http://49.51.70.210:8088>
> 测试账号：`admin` / `trader` / `viewer`（密码单独放在提交材料中，不要写进公开仓库）
> 答辩前：提前 5 分钟打开线上地址，确认登录页能打开；准备用 `viewer` 演示只读、用 `trader` 演示研究备注 CRUD。
> 目录与文件说明见：[project_structure.md](project_structure.md)。

## 一、时间分配

| 时间 | 内容 |
| --- | --- |
| 0:00–1:00 | 开场：项目是什么、给谁用、解决什么问题 |
| 1:00–3:00 | 项目功能：核心闭环、角色权限、研究备注 |
| 3:00–5:00 | 现场功能演示 |
| 5:00–7:30 | 技术栈、架构、代码讲解（前端 + 后端） |
| 7:30–9:00 | 服务器、部署、隔离、日志与备份 |
| 9:00–10:00 | 边界、总结、回答提问 |

如果老师只给 3 分钟：用下面的“三十秒版本”加一次登录和备注演示即可。

## 二、开场逐字稿（约 1 分钟）

“各位老师好，我的项目叫 XAU Compass Lab，是一个黄金新闻驱动的研究和模拟交易平台。它面向学习金融数据工程、想研究新闻情绪和量化策略的同学。

现在的黄金资讯、情绪分析、策略信号、回测和模拟交易往往分散在不同工具里，研究过程不容易追溯。我这个项目把它们串成一条可检查的流程：新闻采集 → 情感分析 → 特征计算 → 策略信号 → 历史回测 → 模拟交易 → 风控，同时增加研究备注，让每一次策略观察和复盘都能记录下来。

项目是 Vue3 + Vite 前端、FastAPI 后端、PostgreSQL 数据库和 Redis 缓存，已部署到腾讯云，公网可以访问。”

## 三、项目介绍（约 2 分钟）

### 1. 用户和真实需求

- 用户：学习金融数据工程的学生、做策略研究的研究者、课程项目答辩演示。
- 需求：把新闻情绪、市场数据、策略信号、回测和模拟交易放在同一个平台里，结果能复现，过程能记录。
- 现有方案不足：看新闻的工具不懂策略，做回测的工具不保留新闻证据，模拟交易又缺少风控说明；本项目把它们放在一个研究闭环中。
- 研究边界：新闻情感不等于金价涨跌预测，模拟交易不等于真实交易；平台不提供真实资金交易。

### 2. 功能清单

- 7 个业务页面：总览、新闻舆情、策略信号、历史回测、模拟交易、风险事件、研究备注。
- 登录页和创建账号页。
- 三种角色：viewer 只读、trader 可以创建回测和备注、admin 可以管理账号。
- 研究备注完整 CRUD、关键词搜索、分页，并能按创建者/管理员控制编辑和删除。
- 新闻、信号支持搜索、筛选和分页；回测可以创建、查看详情和成交明细。
- 统一的状态处理：加载、空数据、接口错误、正常数据和分页边界。
- 手机和桌面响应式布局。

### 3. 权限设计

- 后端用 JWT 登录态，路由依赖注入校验角色：
  - 读接口要求 `viewer` 及以上；
  - 写接口要求 `trader` 或 `admin`；
  - 注册接口只允许 `admin`。
- 前端根据角色隐藏写入口，并用路由守卫拦截未登录访问。
- 研究备注进一步限制：只有创建者本人或管理员可以编辑、删除。

> 当前注册采用“管理员创建账号”的模式，不开放匿名自助注册；这是为了防止任何访问者自己注册成 trader/admin。如果老师问，直接说明这是有意的安全设计。

## 四、现场演示（约 2 分钟）

建议只演示最有代表性的 3 个动作，不要把所有页面都点一遍。

1. **viewer 只读**：打开线上地址，用 viewer 登录，进入“研究备注”。展示列表能看，但没有新增表单、没有编辑/删除按钮。
2. **trader 写权限和 CRUD**：退出，用 trader 登录，进入“研究备注”，创建一个临时备注，搜索它，编辑再删除。说明这是 Vue 页面调用统一接口封装、后端做权限校验的结果。
3. **核心页面**：打开“总览”看状态指标和最新新闻/信号；打开“历史回测”看一条已完成的回测记录。如果时间允许，再用 trader 在回测页填策略运行 ID 创建一次回测，证明回测创建链路可用。

演示注意：

- 操作前先确认已经登录，避免现场网络慢时等待太久。
- 如果临时创建备注，演示完可以删除，保持线上整洁。
- 如果外部行情源临时不稳定，直接说明“演示数据已预置，外部数据源状态不影响页面、权限和 CRUD 演示”。

## 五、技术栈与架构（约 2 分钟）

| 层 | 技术 | 选型理由 |
| --- | --- | --- |
| 前端 | Vue3 + Vite + Vue Router + Pinia | 组合式 API 写页面简单；Vite 启动和构建快；Vue Router 管理页面；Pinia 管理登录态 |
| 接口封装 | `fetch` 统一封装 | 统一处理 API 前缀、携带 token、401 自动刷新、错误信息 |
| 后端 | FastAPI + SQLAlchemy 2 + Alembic | 接口文档自动生成；类型清晰；数据库模型和迁移可管理 |
| 数据库 | PostgreSQL 16 | 支持事务、外键、索引、JSONB 和时间类型，适合研究数据 |
| 异步任务 | Celery + Redis | 新闻采集、行情同步、模拟交易检查等任务需要后台调度 |
| 部署 | Docker Compose + Nginx | 环境一致；Web、API、数据库、Redis 分别隔离；Nginx 统一入口 |
| 工程化 | Git、GitHub Actions、pytest、Vitest | 代码可追溯；每次推送自动测前后端和 Compose 启动 |

一句话架构：

“浏览器访问 Nginx 的 Web 容器，Web 里的静态页面通过 `/backend` 代理到 FastAPI；FastAPI 访问 PostgreSQL 和 Redis；worker/beat 负责后台采集和定时任务。”

## 六、代码讲解（约 2 分钟）

不需要逐行讲，建议只选三处：一个前端状态/请求点、一个后端权限点、一个数据库迁移点。

### 1. 前端：路由、状态和 api 封装（讲 40 秒）

打开三个文件：

- [router/index.js](../apps/web/src/router/index.js)：路由表和路由守卫。守卫判断有没有登录 token，没有就跳到 `/login`。
- [stores/auth.js](../apps/web/src/stores/auth.js)：Pinia 保存当前用户、角色和 token；登录成功后写入 state 和 localStorage，退出时清理。
- [lib/api.js](../apps/web/src/lib/api.js#L40)：所有请求统一走 `request()`，自动加 Bearer token；如果接口返回 401，会自动用 refresh token 刷新一次，刷新失败就清空登录态。

一句总结：

“前端不是每个页面各自写一遍请求，而是统一在 `api.js` 里封装；登录状态统一放在 Pinia；没有登录时由路由守卫拦截。”

### 2. 前端页面：五态和备注 CRUD（讲 20 秒）

- [views/NotesView.vue](../apps/web/src/views/NotesView.vue)：`startEdit`、`submit`、`remove` 分别对应编辑、创建/保存和删除；列表支持搜索和分页。
- [components/StatePanels.vue](../apps/web/src/components/StatePanels.vue)：统一处理加载中、加载失败、空数据和正常数据，页面只需要传 `state`。

### 3. 后端：备注权限和迁移（讲 60 秒）

打开 [routes/notes.py](../apps/api/app/routes/notes.py)：

- 列表：`GET /notes` 支持 `q` 搜索、`page/page_size` 分页；
- 创建：`POST /notes` 需要 trader/admin；
- 修改/删除：`PATCH/DELETE /notes/{id}` 先用 `_require_owner_or_admin()` 判断是否创建者本人或管理员；
- 不满足权限返回 403，不存在返回 404。

再打开 [models/research_note.py](../apps/api/app/models/research_note.py) 和 [alembic/versions/20261228_0013_research_notes.py](../apps/api/alembic/versions/20261228_0013_research_notes.py)：

- 数据库模型定义主键、外键 `created_by -> users.id`、索引和时间字段；
- Alembic 迁移负责真正建表；迁移链从 0001 到 0013，可以用 `alembic upgrade head` 从空库建出整张表结构。

一句总结：

“前端负责交互和展示，后端用依赖注入做权限校验，数据层用 SQLAlchemy + Alembic 可迁移；不是只在前端隐藏按钮，接口层也会拒绝越权请求。”

### 4. 测试和 CI（讲 20 秒）

- 前端：Vitest；后端：pytest；CI 还会启动一次完整 Docker Compose 检查。
- 已做过线上功能验证：API 36/36、浏览器 UI 13/13 通过；研究备注 CRUD、搜索分页、权限、回测创建、模拟交易和风险页面均验证过。
- GitHub Actions：API regression、Web regression、Clean Compose startup 三项通过。

## 七、服务器与运维（约 1 分钟）

“服务器是腾讯云轻量服务器，2 核 4G，已经运行了 4 个其他站点。为了不互相影响，我用 Docker Compose 的项目名 `xau-compass-lab` 做隔离：

- 本项目有自己的 PostgreSQL 容器和数据卷、自己的 Redis 容器、自己的网络；
- Web 对外端口是 `8088`；API、PostgreSQL、Redis 只监听 `127.0.0.1`，不对公网开放；
- 只启动 web、api、worker、beat、postgres、redis 六个核心服务，没有启动 Grafana/Prometheus/Flower；
- 给容器设置了内存上限，worker 并发为 1；部署后主机已用约 1.3G，可用约 2.4G，容器实际合计约 320M；
- 日志用 `docker compose logs` 查看，数据库已做过一次 `pg_dump` 备份并验证可读。”

部署与隔离细节见 [deployment_course.md](deployment_course.md) 和 [course_requirements_checklist.md](course_requirements_checklist.md)。

## 八、边界与总结（约 30 秒）

“这个项目重点是研究流程和工程化，不是承诺盈利。新闻情绪分类准确率不等于价格预测准确率；回测和模拟交易也不能证明长期盈利能力。通过这个项目我练习了 Vue3 前端、FastAPI 后端、权限控制、PostgreSQL、Docker 部署以及测试和 CI。”

## 九、如果只有 3 分钟：三十秒版本

“我的项目是黄金新闻研究平台，把新闻、情绪、信号、回测、模拟交易和风控串成闭环。前端是 Vue3 + Vite，后端是 FastAPI，数据库是 PostgreSQL；用 Docker 部署在腾讯云。权限分 viewer/trader/admin，研究备注支持完整增删改查、搜索、分页，并且只有创建者或管理员能改删。前端统一封装请求和登录态，后端用依赖注入做角色校验，数据库用 Alembic 迁移。线上地址和测试账号在提交材料里，下面我演示 trader 创建一条备注和 viewer 只能查看的区别。”

## 十、常见追问和回答

**问：为什么用 Vue3 + Vite？**
答：Vue3 的组件化写法适合管理多个业务页面，Vite 启动和打包都很快；路由、状态管理、接口封装也都能用官方生态实现。

**问：为什么保留 Next.js 目录？**
答：`apps/web-next` 是原项目 Next.js 版本的参考实现，保留下来方便对照迁移前后的功能；线上部署和当前使用的是 `apps/web` 的 Vue3 版本。

**问：Pinia 用来做什么？**
答：保存当前用户、角色、登录 token 和加载/错误状态，页面和路由守卫共享同一份登录态。

**问：权限是怎么实现的？**
答：后端 JWT 认证，`require_viewer`/`require_trader`/`require_roles("admin")` 依赖注入校验；备注操作再检查创建者或管理员；前端隐藏写入口只是交互层，真正拦截在后端。

**问：搜索和分页怎么做的？**
答：后端接收 `q`、`page`、`page_size`；`q` 对标题/内容或 reasoning 做 `ILIKE` 模糊匹配；分页用 offset/limit 并返回 total，前端用 PaginationBar 展示。

**问：为什么用 PostgreSQL？**
答：项目有用户、新闻、情绪、策略、信号、回测、模拟交易、风控等多张关联表，需要事务、外键、索引、JSONB 和时间类型；PostgreSQL 能覆盖这些需求。

**问：数据库怎么保证升级不丢数据？**
答：表结构由 Alembic 管理，当前 13 个迁移从 0001 到 0013；正常启动只做 `alembic upgrade head`，不会清空数据库。

**问：为什么不开放匿名注册？**
答：账号由管理员创建，避免访问者自己获得 trader/admin 权限；如果开放，需要重新设计默认角色、验证码/审核和安全策略。

**问：服务器上还有别的网站，怎么隔离？**
答：独立 Compose 项目名、独立网络和命名卷、独立端口、独立 PostgreSQL/Redis 容器；只有 Web 的 8088 对外，其他端口只绑定本机回环地址，并且设置容器内存上限。

**问：后端有测试吗？**
答：有，pytest 覆盖认证、权限、备注 CRUD、搜索分页、核心 API、回测、模拟交易、风控等；GitHub Actions 会自动跑；另外做过线上 API 36 项和 UI 13 项功能验证。

**问：真实交易接入了吗？**
答：没有。平台只做研究和模拟；IBKR 模拟接口默认关闭，真实资金交易未启用。

## 十一、答辩前检查清单

- [ ] 打开 <http://49.51.70.210:8088>，确认登录页正常。
- [ ] 记好三个测试账号；密码从提交材料/服务器获取，不放公开仓库。
- [ ] 提前用 viewer 和 trader 各登录一次，确认角色不同。
- [ ] 准备一条临时备注用于演示，演示完删除。
- [ ] 检查 GitHub 仓库公开和 CI 状态。
- [ ] 检查服务器内存仍有余量：`cd /opt/xau-compass-lab && sudo docker stats --no-stream`。
- [ ] 提前 5 分钟测试网络，不要开场后再找地址。
