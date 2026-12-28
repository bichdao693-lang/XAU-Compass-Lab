# XAU Compass Lab

简体中文 | [English](README.en.md)

黄金新闻驱动的研究与模拟交易工具。把新闻、行情、特征、信号、回测和模拟交易串成一个可以检查与复现的研究流程。

本项目面向学习金融数据工程、研究黄金新闻策略和验证策略想法的开发者与研究者，可在本地运行和扩展。

在线演示（课程部署实例）：<http://49.51.70.210:8088>。测试账号由部署者单独提供，公开仓库不保存密码。

## 它能做什么

- 采集新闻与行情，记录来源健康状态，支持配置多个来源和故障切换。
- 通过关键词规则或可选的外部 LLM API 分析新闻情感、评分和事件标签。
- 计算技术、情感、时间及已有宏观数据特征，支持规则策略、模型加载和策略组合。
- 逐根 K 线回测，进行有边界的参数优化，并输出研究指标。
- 使用虚拟资金模拟订单与持仓，执行止损、止盈、风险限制与熔断。
- 在 Web 界面查看新闻、信号、回测、模拟交易和风险事件。
- 提供认证、结构化日志、监控指标、备份及可选的灾难恢复工具。

```text
新闻与行情 → 分析 → 特征 → 信号 → 回测 / 模拟交易 → 风控与复盘
```

## 重要边界

- 新闻情感分类准确率不等于金价涨跌预测准确率。
- 模型需要合适的数据和已训练的模型文件；缺失模型或校准样本不足时保留安全回退行为。
- 测试样本和模拟交易结果不能证明长期盈利。研究仍需独立数据、交易成本、滑点和不同市场阶段的评估。
- IBKR 模拟账户工具默认关闭，需单独配置并由操作者监督使用；真实资金交易未启用。

## 快速开始

需要 Docker 与 Docker Compose。前端开发使用 Node.js 22；后端开发使用 Python 3.13 或更高版本。

克隆仓库，并在 PowerShell 中创建自己的本地配置：

```powershell
git clone https://github.com/bichdao693-lang/XAU-Compass-Lab.git
Set-Location XAU-Compass-Lab
Copy-Item .env.example .env
```

编辑 `.env`，替换 PostgreSQL、Redis、Grafana 密码以及 `AUTH_TOKEN_SECRET` 占位符；同步更新 `DATABASE_URL` 和 `REDIS_URL`。不要使用示例占位密码。LLM 默认关闭，不需要 API Key 就能使用规则分析。

构建应用并初始化数据库：

```powershell
docker compose build api web
docker compose up -d postgres redis
docker compose run --rm api python -m alembic upgrade head
```

按照[启动指南](docs/startup_guide.md)的“初始化首个管理员”步骤创建自己的登录账户。可选：写入演示数据（要求管理员用户名为 `admin`，或用 `DEMO_AUTHOR_USERNAME` 指定其他管理员），然后启动研究服务：

```powershell
docker compose run --rm api python scripts/seed_demo_data.py
docker compose up -d api worker beat web flower
```

| 入口 | 默认地址 |
| --- | --- |
| Web 界面 | http://localhost:3000 |
| API 健康检查 | http://localhost:8000/api/v1/health |
| 交互式 API 文档 | http://localhost:8000/docs |
| Celery Flower | http://localhost:5555 |

新闻和行情是否可用取决于外部来源及其限制。默认来源仅为配置示例，可以通过环境变量替换；启动成功不代表外部数据已经全部采集完成。

## 可选 LLM 分析

在本地 `.env` 中配置 `LLM_ANALYSIS_ENABLED`、`LLM_API_KEY`、`LLM_MODEL`、`LLM_ENDPOINT_URL` 和 `LLM_PROVIDER`。仓库提供 ModelScope 的 OpenAI 兼容接口示例，代码也支持 Anthropic 请求格式。

LLM 调用包含缓存、批量处理、重试和预算控制。缺少密钥、请求失败或预算耗尽时，回退到规则分析。预算采用内部估算，不等于服务商账单；外部调用由用户自己的账户承担。

## 技术栈与开发

- API：FastAPI、SQLAlchemy、Alembic、PostgreSQL。
- 异步任务：Celery、Redis。
- Web：Vue3、Vite、Vue Router、Pinia（原 Next.js 实现保留在 `apps/web-next` 供参考）。
- 研究：规则策略、scikit-learn 模型接口、Optuna、可选概率校准。
- 监控：Flower、Prometheus、Grafana。

在项目 Python 环境中运行 API 测试，需要独立的 PostgreSQL 数据库及正确的 `DATABASE_URL`。测试会创建和清理自己的 schema。

```powershell
python -m pytest apps/api/tests/ -q -p no:cacheprovider
npm install --prefix apps/web
npm --prefix apps/web run test
npm --prefix apps/web run build
```

## 文档

- [启动、配置与首次登录](docs/startup_guide.md)
- [架构概览](docs/architecture/01_overview.md)与[模块说明](docs/architecture/02_modules.md)
- [数据库设计](docs/architecture/03_database.md)与[REST API](docs/architecture/04_api.md)
- [风险与工程约束](docs/architecture/05_tasks_risk.md)
- [功能说明与研究限制](docs/capabilities.md)
- [测试与验证](docs/testing.md)
- [贡献指南](CONTRIBUTING.md)
- [项目化考核部署与答辩指南](docs/deployment_course.md)
- [答辩稿（10 分钟版 + 常见问答）](docs/defense_script.md)
- [目录与文件说明](docs/project_structure.md)

可选工具：[券商模拟账户安全](docs/operations/broker_safety.md)、[观测数据采集](docs/operations/paper_observation.md)、[IBKR 模拟平仓检查](docs/operations/ibkr_paper_verification.md)及[研究报告模板](docs/operations/strategy_report_template.md)。这些工具不属于默认启动步骤。

## 许可证

项目代码使用 [MIT](LICENSE) 许可证。第三方依赖保留各自许可；新闻、行情和外部模型服务按其提供方的条款使用。本项目不提供可再分发的实时行情或新闻全文数据包。
