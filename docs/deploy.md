# 腾讯云轻量服务器部署与验收

> 若你需要「点哪里、填什么」的逐步教程，请先看：  
> **[wechat-step-by-step.md](wechat-step-by-step.md)**

## 前置条件

1. 轻量服务器已安装 Docker 与 Docker Compose
2. 域名 A 记录指向服务器公网 IP
3. 微信小程序账号（AppID / AppSecret）
4. （可选）订阅消息模板 ID

## 步骤

### 1. 配置环境变量

```bash
cp server/.env.example server/.env
```

至少修改：

- `JWT_SECRET`
- `WECHAT_APP_ID` / `WECHAT_APP_SECRET`
- `ALLOW_DEV_LOGIN=false`（正式环境）
- `SUBSCRIBE_TEMPLATE_ID`（若已申请）
- `CORS_ORIGINS` 为你的 H5 域名

### 2. 修改 Caddy 域名

编辑 `deploy/Caddyfile`，把 `habit.example.com` 换成你的域名。

### 3. 构建 H5

```bash
cd apps/mini
npm ci
npm run build:h5
```

产物目录：`apps/mini/dist/build/h5`（Compose 已挂载到 Caddy）。

### 4. 启动

```bash
cd deploy
docker compose up -d --build
```

健康检查：`https://你的域名/api/health`

### 5. 微信小程序

1. 微信公众平台配置 request 合法域名：`https://你的域名`
2. `apps/mini` 的 `manifest.json` → `mp-weixin.appid` 填入 AppID
3. `.env.production` 中 `VITE_API_BASE=https://你的域名/api`
4. `npm run build:mp-weixin`，用开发者工具上传体验版

### 6. 订阅消息（可选）

在公众平台申请一次性订阅模板，把模板 ID 配到：

- 服务端 `SUBSCRIBE_TEMPLATE_ID`
- 前端 `VITE_SUBSCRIBE_TMPL_ID`

用户在「我的 → 授权提醒」攒发送额度；每晚定时任务与「催一下」会尝试消耗额度。

## 自用验收清单

- [ ] 开发/体验版能登录并看到今日清单
- [ ] 勾选 / +1 喝水 / 记睡觉时间均可一击完成
- [ ] 创建圈子、复制邀请码、另一账号加入
- [ ] 今日页能看到同伴完成率；圈子页可「催一下」
- [ ] 周报能看上周/本周完成率与分项
- [ ] H5：小程序生成登录码 → H5 兑换后可看今日与周报
- [ ] 域名 HTTPS 正常，`/api/health` 返回 ok

## 提醒能力说明

习惯类目通常无「长期订阅」。产品以「打开即见缺口」为主路径，订阅消息为辅；额度不足时「催一下」仍会写站内记录。
