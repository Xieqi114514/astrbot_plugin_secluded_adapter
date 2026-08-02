# Secluded 适配器（AstrBot）

一个给 AstrBot 用的 [Secluded](https://github.com/MCSQNXA/Secluded) 平台适配器，走 WebSocket 协议，装上之后你的机器人就能通过 Secluded 收发 QQ 消息，群聊、私聊都行。

这插件是我自己搓着用的，代码水平有限，能用就行（笑）。有啥问题欢迎提 issue，或者直接 PR，我都会看的。

## 能干啥

- 群聊、私聊消息收发
- 文本、图片、语音、视频都支持
- 断线自动重连，不用管它
- Secluded 支持多号登录，想用哪个号就配哪个号

## 怎么装

### 方式一：WebUI 上传（推荐）

1. 把仓库代码打包成 ZIP，`metadata.yaml` 要在根目录
2. AstrBot 管理后台 → `插件管理` → `安装插件` → 上传
3. 完事

### 方式二：手动

把插件文件夹丢到 AstrBot 的 `data/plugins` 目录下，重启 AstrBot 就行。

## 配置

装好之后去 WebUI 的 `机器人` → `适配器` → `新增适配器`，选 `secluded`，填下面这几项：

| 配置项 | 说明 | 示例 |
|--------|------|------|
| `ws_url` | Secluded 的 WebSocket 地址 | `ws://127.0.0.1:24804` |
| `token` | Secluded 控制台里生成的插件令牌 | `Token` |
| `account` | 要用的 QQ 号（得是 Secluded 里已登录的） | `123456789` |

token 在 Secluded 的 `设置` → `插件协议` 里看，没有就生成一个。

保存后适配器会自动连，日志里看到 `[Secluded] 已连接到 ...` 就是成功了。

## 踩过的坑

- **连接失败**：先确认 Secluded 开着，端口对不对（默认 24804）
- **鉴权 401**：token 填错或者过期了，去控制台重新生成一个
- **收不到消息**：大概率是 `account` 和 Secluded 登录号对不上
- **多账号**：一个适配器实例绑一个号，想多开就多加几个适配器实例，各配各的 account
- 早期版本群聊回复偶尔跑到私聊去，现在的版本已经修了，升级就完事

## 调试

想看细节就直接看 AstrBot 日志，带 `[Secluded]` 前缀的都是这插件打的。

## 相关链接

- [AstrBot 官网](https://astrbot.app)
- [AstrBot 文档](https://docs.astrbot.app)
- [Secluded 项目](https://github.com/MCSQNXA/Secluded)
- [Secluded 插件开发文档](https://github.com/MCSQNXA/SecludedPluginDemo)
