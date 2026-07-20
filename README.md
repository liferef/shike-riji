# 生活打卡（Habit Record）

私人生活日志 + 亲密圈互督。微信小程序与 H5 共用一套 uni-app 前端，后端为 FastAPI。

## 仓库结构

```
apps/mini/     # uni-app（mp-weixin + h5）
server/        # FastAPI
deploy/        # Docker Compose + Caddy
docs/          # 部署与验收说明
```

## 本地开发

### 1. 后端

```bash
cd server
# Windows
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

默认使用 SQLite（`server/.env`），并开启 `ALLOW_DEV_LOGIN`。

### 2. 前端

```bash
cd apps/mini
npm install
npm run dev:h5
# 或微信小程序：
npm run dev:mp-weixin
```

用微信开发者工具打开 `apps/mini/dist/dev/mp-weixin`。

H5 开发登录：打开 `/pages/h5-login/index`，或在小程序「我的」生成登录码后到 H5 兑换。

## 在微信里真正用起来（推荐从这里看）

逐步操作手册（注册小程序 → 上云 → 编译 → 体验版 → 手机打开）：

**[docs/wechat-step-by-step.md](docs/wechat-step-by-step.md)**

服务器部署摘要另见 [docs/deploy.md](docs/deploy.md)。
