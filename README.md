# AstrBot Secluded 适配器插件

通过 WebSocket 协议接入 [Secluded](https://github.com/MCSQNXA/Secluded) 平台的 AstrBot 适配器，使您的 AstrBot 能够收发 QQ 消息（群聊、私聊）。

## ✨ 功能特性

- ✅ 支持群聊消息收发
- ✅ 支持私聊消息收发
- ✅ 支持文本、图片、语音、视频等多媒体消息
- ✅ 自动重连机制
- ✅ 通过 WebUI 管理配置
- ✅ 多账号支持（Secluded 支持多号登录，适配器可指定任一登录号）

## 📦 安装

### 方法一：通过 WebUI 上传安装（推荐）

1. 克隆或下载本仓库代码，打包成 ZIP（确保 `metadata.yaml` 在根目录）。
2. 在 AstrBot 管理后台 → `插件管理` → `安装插件` → 上传 ZIP 文件。
3. 系统会自动安装并加载。

### 方法二：手动安装

将插件文件夹复制到 AstrBot 的 `data/plugins` 目录下，重启 AstrBot。

## 🔧 配置

插件安装后，在 AstrBot WebUI 中：

1. 进入 `机器人` → `适配器` → `新增适配器`
2. 选择 `secluded`
3. 填写以下配置项：

| 配置项 | 说明 | 示例 |
|--------|------|------|
| `ws_url` | Secluded WebSocket 服务地址 | `ws://127.0.0.1:24804` |
| `token` | Secluded 控制台生成的插件令牌 | `Token` |
| `account` | 要登录的 QQ 号（需与 Secluded 已登录账号一致） | `123456789` |

> **获取 token**：在 Secluded 软件中，进入 `设置` → `插件协议` 查看或生成令牌。

保存后适配器会自动启动，若连接成功，日志会显示 `[Secluded] 已连接到 ...`。

## 🚀 使用

配置完成后，您的 AstrBot 即可通过 Secluded 收发 QQ 消息。

- 群聊消息会正常回复到群内
- 私聊消息会正常回复给发送者

您可以在 AstrBot 的 `对话` 或 `技能` 模块中定义机器人的行为。

## 🧪 开发与调试

如需调试适配器，可查看 AstrBot 日志（WebUI 底部或控制台）。关键日志前缀为 `[Secluded]`。

## ❓ 常见问题

**Q: 连接失败（Connection refused）**  
A: 确保 Secluded 已启动，且 `ws_url` 端口正确（默认 24804）。

**Q: 鉴权失败（401）**  
A: 检查 `token` 是否与控制台一致，或重新生成令牌。

**Q: 群聊回复跑到了私聊**  
A: 请确保您使用的是本适配器最新版本（已修复该问题）。

**Q: 收不到消息**  
A: 检查 `account` 是否与 Secluded 登录号一致；查看 Secluded 日志是否有推送。

**Q: 支持多账号吗？**  
A: 一个适配器实例绑定一个账号。若需多账号，可新增多个适配器实例，分别配置不同的 `account`。

## 📎 相关链接

- [AstrBot 官网](https://astrbot.app)
- [AstrBot 文档](https://docs.astrbot.app)
- [Secluded 项目](https://github.com/MCSQNXA/Secluded)
- [Secluded 插件开发文档](https://github.com/MCSQNXA/SecludedPluginDemo)