# XAU Compass Lab Web

基于 Vue3 + Vite 的前端应用，包含 Vue Router 路由、Pinia 状态管理和统一接口封装。

## 本地开发

```bash
npm install
npm run dev
```

默认监听 `http://localhost:3000`，`/backend` 请求会代理到 `API_ORIGIN`（默认 `http://127.0.0.1:8000`）。

## 环境变量

- `VITE_API_BASE_PATH`：后端 API 前缀，默认 `/backend/api/v1`
- `API_ORIGIN`：开发/预览代理目标后端地址（仅本地开发使用，不打包进前端）

## 测试与构建

```bash
npm run test
npm run build
```

## 页面

| 路由 | 页面 | 权限 |
| --- | --- | --- |
| `/login` | 登录 | 公开 |
| `/register` | 管理员创建账号（未登录访问时显示登录提示） | 提交需 admin |
| `/` | 总览仪表盘 | 认证用户 |
| `/news` | 新闻舆情（搜索、筛选、分页） | 认证用户 |
| `/signals` | 策略信号（搜索、筛选、分页） | 认证用户 |
| `/backtest` | 历史回测（创建、列表、详情） | 创建需 trader/admin |
| `/paper` | 模拟交易（账户、持仓、订单） | 认证用户 |
| `/risk` | 风险事件（筛选、分页） | 认证用户 |
| `/notes` | 研究备注（增删改查） | 写需 trader/admin |

所有页面为移动端与桌面端响应式布局，列表类页面均覆盖加载、空、错误、有数据和边界状态。
