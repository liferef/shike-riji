# 生活打卡：从零到手机微信能用（逐步操作手册）

本文目标：让你**照着做完后，能在手机微信里打开体验版小程序并正常打卡**。

全程大约分 8 大步。建议按顺序做，每一步做完再进入下一步。

> 文中所有 `habit.example.com`、`你的域名`，请替换成你自己的真实域名，例如 `habit.xxx.com`。  
> 本地项目路径按你机器上的实际路径理解，下文以 `D:\lxhcode\mycode\record` 为例。

---

## 开始前：确认你手头有什么

请先打勾确认：

- [ ] 一台腾讯云轻量服务器（有公网 IP，能 SSH 登录）
- [ ] 一个已备案或可用于小程序的域名（至少能解析到这台服务器）
- [ ] 一台 Windows 电脑（用来写代码、编译、上传）
- [ ] 一部装了微信的手机（最终验收用）
- [ ] 本项目代码已在电脑上：`D:\lxhcode\mycode\record`

还没有的，先补齐再往下。

---

## 第 1 步：注册微信小程序账号并拿到 AppID / AppSecret

### 1.1 注册

1. 电脑浏览器打开：https://mp.weixin.qq.com/
2. 右上角点 **立即注册**
3. 账号类型选 **小程序**
4. 按页面要求完成：邮箱激活 → 信息登记 → 主体信息（个人即可）
5. 注册完成后，用管理员微信扫码登录公众平台

### 1.2 拿到 AppID

1. 登录后，左侧菜单点 **开发** → **开发管理** → **开发设置**
2. 找到 **开发者 ID** 区域
3. 复制并保存：
   - **AppID(小程序ID)**：形如 `wxaaaaaaaaaaaaaaaa`
4. 记到记事本，后面多处要用

### 1.3 拿到 AppSecret

1. 同一页找到 **AppSecret(小程序密钥)**
2. 点 **生成** / **重置**（按页面提示）
3. 用管理员微信扫码确认
4. **立刻复制保存**到安全地方（一般只显示一次）
5. 记事本建议写成：

```text
AppID=wx你的id
AppSecret=你的secret
```

### 1.4 设置小程序基本信息（建议现在做）

微信后台改版后，**首页**就会引导你填信息，不一定非要找左侧「设置」。

**做法 A（你现在这个界面，最直接）：**

1. 登录后先停在左侧菜单最上方的 **首页**
2. 页面中间「完善小程序信息」区域，第一行是 **小程序信息**（状态多半是「未填写」）
3. 点这一行右侧绿色按钮 **去填写**
4. 按页面要求填写：
   - 小程序名称（如：生活打卡；若重名就换一个能过的）
   - 头像（正方形图片即可）
   - 介绍 / 简介（一两句说明用途）
5. 保存提交后，回到首页，这一项应变为已填写

接着在首页同一列表里：

6. 第二行 **小程序类目** → 点 **去补充**
7. 选一个尽量贴近的类目（生活服务 / 工具 等，以后台可选为准）
8. 保存

> 「小程序备案」「微信认证」首页也会显示。  
> **自用体验版**：可以先不做备案/认证，把信息 + 类目填好，继续往后部署即可。  
> 以后若要正式发布给所有人搜，再按微信要求补备案/认证。

**做法 B（传统入口，若首页引导消失后可用）：**

1. 左侧点 **设置**（在侧栏偏下方）
2. 再进 **基本设置** / **账号设置** 一类页面改名称、头像、简介
3. 类目一般在 **设置 → 基本设置 → 服务类目**，或首页「小程序类目」

到这里，你已经有了小程序“身份证”。先不要急着发布。

---

## 第 2 步：把域名解析到腾讯云服务器

下面以你已有的域名 **`lwuyan.cn`**、腾讯云「云解析 / 权威解析」界面为例。  
目标：让 `habit.lwuyan.cn` 指向你的轻量服务器公网 IP。

### 2.1 在腾讯云添加 A 解析记录

#### 2.1.1 进入解析页

1. 打开你现在这个「权威解析」列表页（能看到 `lwuyan.cn`）
2. 在 `lwuyan.cn` 那一行，点右侧蓝色 **解析**（不要点「添加域名」，域名已经在列表里了）
3. 进入后会看到该域名的记录列表，右上角一般有 **添加记录**

#### 2.1.2 添加一条 A 记录

点 **添加记录**，按下面填写：

| 字段 | 填什么 | 说明 |
|------|--------|------|
| 主机记录 | `habit` | 最终域名是 `habit.lwuyan.cn` |
| 记录类型 | `A` | 把域名指到 IP |
| 线路类型 | 默认 | 保持默认即可 |
| 记录值 | `你的轻量服务器公网IP` | 在腾讯云轻量控制台首页能看到，形如 `1.2.3.4` |
| TTL | `600` 或默认 | 都可以 |

点 **保存** / **确定**。

> 若你想直接用根域名 `lwuyan.cn`（不带 habit），主机记录填 `@`。  
> 本手册后续示例统一用：`habit.lwuyan.cn`。

#### 2.1.3 关键「未使用云解析 DNS 地址」（很重要）

如果你列表里 `lwuyan.cn` 状态是灰色 **未使用云解析 DNS 地址**，说明：  
**域名还没有把 DNS 服务器改成腾讯云**，你刚加的 A 记录可能暂时不生效。

按下面补做：

1. 仍在 `lwuyan.cn` 的解析相关页面，找 **DNS 服务器** / **修改 DNS** / 页面提示里的 DNS 地址  
   （常见腾讯云 DNS 形如：`f1g1ns1.dnspod.net`、`f1g1ns2.dnspod.net`，以你页面显示为准）
2. 复制页面给出的 **两条 DNS 服务器地址**
3. 打开域名注册商控制台（域名是在哪买的就去哪改）：
   - 若也在腾讯云买的：打开「域名注册控制台」→ 找到 `lwuyan.cn` → **DNS 修改 / 修改 DNS 服务器**
   - 若在阿里云/其他平台买的：到对应平台改 DNS 服务器
4. 把 DNS 服务器改成腾讯云刚才给你的那两条，保存
5. 等 10 分钟～数小时（有时要更久），回到权威解析列表，状态应变为正常/已使用

可点页面右上角 **解析步骤说明** 对照官方图文。

### 2.2 验证解析是否生效

在你自己电脑 PowerShell 执行：

```powershell
nslookup habit.lwuyan.cn
```

看到返回的 IP **等于你的轻量服务器公网 IP**，就说明解析 OK。  
若还是不对，再等一会儿，或确认 2.1.3 的 DNS 服务器是否已改成功。

### 2.3 服务器安全组 / 防火墙放行端口

腾讯云控制台 → 你的轻量服务器 → 防火墙：

- 放行 **TCP 80**（HTTP，申请证书需要）
- 放行 **TCP 443**（HTTPS）
- （可选）22 仅你自己 IP，用于 SSH

---

## 第 3 步：在服务器上安装 Docker（若还没装）

用 SSH 登录服务器（腾讯云网页终端或本地 SSH 都行）。

### 3.1 检查是否已有 Docker

```bash
docker --version
docker compose version
```

若两条都有版本号，跳到第 4 步。

### 3.2 安装（以常见 Linux 为例）

若 `docker --version` 已有输出，但 `docker compose version` 报：

```text
docker: unknown command: docker compose
```

说明只装了 Docker，还缺 **Compose 插件**。在 Ubuntu 上执行：

```bash
sudo apt-get update
sudo apt-get install -y docker-compose-v2
```

若上面包装不到，再用官方插件方式：

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-compose-plugin
```

装完验证：

```bash
docker --version
docker compose version
```

应看到类似：

```text
Docker Compose version v2.x.x
```

> 注意命令是 **`docker compose`**（中间有空格），不是老式的 `docker-compose`。  
> 若系统里只有老命令，也可：`sudo apt-get install -y docker-compose`，之后用 `docker-compose`（带横杠）。本手册后续统一写 `docker compose`。

若 Docker 本身都没有，再装 Docker Engine，然后执行：

```bash
sudo systemctl enable docker
sudo systemctl start docker
docker --version
docker compose version
```

---

## 第 4 步：把项目代码放到服务器

任选一种方式。

### 方式 A：用 Git（推荐）

在服务器上：

```bash
cd /opt
sudo mkdir -p apps
sudo chown $USER:$USER apps
cd /opt/apps
git clone <你的仓库地址> record
cd record
```

若你还没推到 Git，用方式 B。

### 方式 B：本机打包上传

在 Windows 本机，把整个 `record` 目录（可先排除 `apps/mini/node_modules`、`server/.venv`）打成 zip，  
用 SCP / WinSCP / 腾讯云文件上传到服务器，例如解压到：

```text
/opt/apps/record
```

服务器上确认：

```bash
ls /opt/apps/record
# 应能看到 apps  server  deploy  docs  README.md
```

---

## 第 5 步：配置后端环境变量

在服务器上执行：

```bash
cd /opt/apps/record
cp server/.env.example server/.env
nano server/.env
```

（不会用 nano 可用 `vi`，或本机改好再上传覆盖。）

把内容改成类似下面（**请替换为你的真实值**）：

```env
DATABASE_URL=postgresql+asyncpg://habit:habit@db:5432/habit
JWT_SECRET=请改成一长串随机字符例如a8f3K9mQ2xZ7
ALLOW_DEV_LOGIN=false
WECHAT_APP_ID=wx你的AppID
WECHAT_APP_SECRET=你的AppSecret
SUBSCRIBE_TEMPLATE_ID=
REMINDER_HOUR=20
REMINDER_MINUTE=0
TIMEZONE=Asia/Shanghai
CORS_ORIGINS=https://habit.你的域名.com
DEBUG=false
```

说明：

- `JWT_SECRET`：随便生成一长串，不要用示例值
- `ALLOW_DEV_LOGIN=false`：上线后关闭开发登录
- `WECHAT_APP_ID` / `WECHAT_APP_SECRET`：第 1 步拿到的
- `CORS_ORIGINS`：你的 H5 访问域名（和 Caddy 域名一致）

保存退出。

---

## 第 6 步：配置 HTTPS 域名（Caddy）

### 6.1 改 Caddyfile

```bash
cd /opt/apps/record
nano deploy/Caddyfile
```

把文件改成（只改域名这一行）：

```caddy
habit.你的域名.com {
	encode gzip

	handle /api/* {
		reverse_proxy api:8000
	}

	handle {
		root * /srv/h5
		try_files {path} /index.html
		file_server
	}
}
```

保存。

> Caddy 会自动申请 Let’s Encrypt 证书。前提：域名已解析到这台机器，且 80/443 已放行。

---

## 第 7 步：在本机编译前端，再上传到服务器

小程序和 H5 建议在 Windows 本机编译（Node 环境更方便），再把产物拷到服务器。

### 7.1 本机安装依赖

打开 PowerShell：

```powershell
cd D:\lxhcode\mycode\record\apps\mini
npm install
```

### 7.2 填写小程序 AppID

用编辑器打开：

`D:\lxhcode\mycode\record\apps\mini\src\manifest.json`

找到：

```json
"mp-weixin" : {
    "appid" : "",
```

改成：

```json
"mp-weixin" : {
    "appid" : "wx你的AppID",
```

保存。

### 7.3 填写生产环境 API 地址

打开：

`D:\lxhcode\mycode\record\apps\mini\.env.production`

改成（**必须是完整 https，小程序不能用相对路径 `/api`**）：

```env
VITE_API_BASE=https://habit.你的域名.com/api
VITE_SUBSCRIBE_TMPL_ID=
VITE_ALLOW_DEV_LOGIN=false
```

保存。

### 7.4 编译 H5 + 微信小程序

仍在 `apps\mini` 目录：

```powershell
npm run build:h5
npm run build:mp-weixin
```

成功后应存在：

- H5：`D:\lxhcode\mycode\record\apps\mini\dist\build\h5\`
- 小程序：`D:\lxhcode\mycode\record\apps\mini\dist\build\mp-weixin\`

### 7.5 把 H5 产物同步到服务器

服务器的 Docker 会读取服务器上的：

`/opt/apps/record/apps/mini/dist/build/h5`

所以要把本机编好的 `h5` 目录上传覆盖到服务器同名路径。

可用 WinSCP 拖拽，或本机 PowerShell（把用户名、IP 换成你的）：

```powershell
scp -r D:\lxhcode\mycode\record\apps\mini\dist\build\h5\* root@你的服务器IP:/opt/apps/record/apps/mini/dist/build/h5/
```

若服务器上还没有目录，先 SSH 执行：

```bash
mkdir -p /opt/apps/record/apps/mini/dist/build/h5
```

同时确保服务器上的代码、`.env`、`Caddyfile` 也是最新的。

---

## 第 8 步：在服务器启动服务

SSH 到服务器：

```bash
cd /opt/apps/record/deploy
docker compose up -d --build
```

第一次会拉取镜像、构建 API，可能要几分钟。

查看状态：

```bash
docker compose ps
docker compose logs -f api
```

按 `Ctrl+C` 退出日志跟随（不会停服务）。

### 8.1 验收 API 是否通

在你自己电脑浏览器打开：

```text
https://habit.你的域名.com/api/health
```

应看到类似：

```json
{"ok":true,"app":"Habit Record"}
```

如果打不开：

1. 检查域名解析是否指向这台机
2. 检查 80/443 是否放行
3. 看 Caddy 日志：`cd /opt/apps/record/deploy && docker compose logs caddy`
4. 看 API 日志：`docker compose logs api`

**这一步不过，后面小程序一定连不上，不要跳过。**

---

## 第 9 步：微信公众平台配置服务器域名

1. 浏览器打开 https://mp.weixin.qq.com/ 并登录
2. 左侧 **开发** → **开发管理** → **开发设置**
3. 找到 **服务器域名**，点 **修改**
4. 管理员扫码确认
5. 在 **request合法域名** 里新增一行：

```text
https://habit.你的域名.com
```

注意：

- 必须 `https://`
- **不要**写成 `https://habit.你的域名.com/api`
- **不要**末尾斜杠
- 保存

若提示域名未备案 / 校验失败，按微信提示处理（国内主体小程序通常要求备案域名）。

---

## 第 10 步：用微信开发者工具打开并预览

### 10.1 安装开发者工具

下载安装：https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html

安装后用微信扫码登录（建议就是小程序管理员微信）。

### 10.2 导入项目

1. 打开微信开发者工具
2. 点 **+** / **导入项目**
3. 目录选择（二选一，正式上传用 build）：

```text
D:\lxhcode\mycode\record\apps\mini\dist\build\mp-weixin
```

4. AppID：选择 **使用自己的 AppID**，填入第 1 步的 AppID  
5. 项目名称可填：生活打卡  
6. 点确定

### 10.3 本地设置（首次）

1. 右上角 **详情**
2. 本地设置里：
   - 开发阶段可临时勾选 **不校验合法域名...**（方便排查）
   - 等域名配置生效后，建议取消勾选，模拟真实环境
3. 点编译

### 10.4 看模拟器是否正常

正常时应看到：

- 底部四个 Tab：今日 / 圈子 / 周报 / 我的
- 今日页有默认习惯（睡觉、喝水、吃鱼油、今日必做）
- 能点「勾选 / +1 / 记现在」

若请求失败：

1. 看调试器 Console / Network
2. 确认 `VITE_API_BASE` 编进包了（改 env 后必须重新 `npm run build:mp-weixin`，再重新导入或刷新）
3. 确认 `https://域名/api/health` 本机浏览器可打开
4. 确认公众平台已配 request 合法域名

### 10.5 真机预览（可选）

开发者工具点 **预览** → 手机微信扫码。  
这时手机要能访问你的公网 API（所以第 8 步必须先通）。

---

## 第 11 步：上传代码并设为体验版（真正给手机长期用）

### 11.1 上传

1. 开发者工具右上角点 **上传**
2. 版本号例如：`1.0.0`
3. 项目备注例如：`首个体验版`
4. 确定上传

### 11.2 设为体验版

1. 回到 https://mp.weixin.qq.com/
2. 左侧 **管理** → **版本管理**
3. 在 **开发版本** 里找到刚上传的版本
4. 点 **选为体验版**

### 11.3 添加体验成员（否则别人扫不了）

1. 左侧 **管理** → **成员管理**
2. 找到 **体验成员**
3. 添加你自己的微信号，以及要一起打卡的人的微信号

### 11.4 手机打开体验版

任选一种：

**方法 1：扫码**

1. 版本管理 → 体验版 → 二维码
2. 手机微信扫码打开

**方法 2：小程序助手**

1. 手机微信搜索「小程序助手」或从公众平台成员通知进入
2. 找到你的小程序体验版

打开后应能登录并打卡。到此即「真正在微信上用上了」。

---

## 第 12 步：邀请另一人一起监督（可选）

1. 你在小程序里打开 **圈子**
2. 创建圈子，复制邀请码
3. 对方也要先被加成体验成员，并能打开同一体验版
4. 对方在圈子页输入邀请码加入
5. 双方今日页应能看到对方进度；可点「催一下」

---

## 第 13 步：以后改代码怎么更新

每次改完前端：

```powershell
cd D:\lxhcode\mycode\record\apps\mini
npm run build:h5
npm run build:mp-weixin
```

1. 把新的 `dist/build/h5` 同步到服务器（若改了 H5）
2. 微信开发者工具重新打开/编译 `dist/build/mp-weixin`
3. 再点 **上传**
4. 公众平台版本管理里把新开发版 **设为体验版**

若只改了后端：

```bash
cd /opt/apps/record/deploy
docker compose up -d --build api
```

---

## 第 14 步：正式发布（可以后再做）

体验版已经够自用。若要任何人可搜：

1. 完善隐私协议、用户协议、类目
2. 版本管理 → 提交审核
3. 审核通过 → 发布

个人主体、生活打卡类产品审核规则会变，以微信后台提示为准。

---

## 对照检查清单（做完请自测）

- [ ] `https://域名/api/health` 浏览器可打开
- [ ] 公众平台已配置 request 合法域名
- [ ] `manifest.json` 已填 AppID
- [ ] `.env.production` 的 `VITE_API_BASE` 是 `https://域名/api`
- [ ] 已 `build:mp-weixin` 并用开发者工具打开 **dist 目录**（不是 src）
- [ ] 模拟器能打卡
- [ ] 已上传并设为体验版
- [ ] 自己微信已是体验成员
- [ ] 手机微信能打开并完成一次打卡

---

## 常见问题速查

### Q1：开发者工具里能用，手机不行

多半是：合法域名没配、API 不是 HTTPS、手机网络访问不到服务器、或体验成员没加自己。

### Q2：提示 login/code2session 失败

检查服务器 `server/.env` 的 `WECHAT_APP_ID`、`WECHAT_APP_SECRET` 是否与当前小程序一致，改完后：

```bash
cd /opt/apps/record/deploy
docker compose up -d --build api
```

### Q3：改了 `.env.production` 没生效

必须重新执行 `npm run build:mp-weixin`，环境变量是编译时打进包的。

### Q4：导入目录选错了

不要选 `apps/mini` 源码根目录当小程序项目（除非你用 HBuilderX 那套工作流）。  
本项目应导入：

```text
apps/mini/dist/build/mp-weixin
```

### Q5：还想本机先看效果，不上云

可以：

```powershell
# 终端1
cd D:\lxhcode\mycode\record\server
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000

# 终端2
cd D:\lxhcode\mycode\record\apps\mini
# 确保 .env.development 里是 http://127.0.0.1:8000/api
npm run dev:mp-weixin
```

然后开发者工具打开 `apps/mini/dist/dev/mp-weixin`，并勾选「不校验合法域名」。  
这只适合电脑模拟器，**不是手机长期用法**。

---

## 你卡在哪一步时怎么反馈

按下面格式发我，我可以对着具体步排查：

1. 当前做到第几步（例如 8.1）
2. 完整报错原文或截图
3. `https://你的域名/api/health` 能不能打开
4. 用的是模拟器还是手机体验版
