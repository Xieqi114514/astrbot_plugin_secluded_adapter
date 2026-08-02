import json
from astrbot.api.event import AstrMessageEvent, MessageChain
from astrbot.api.platform import AstrBotMessage, PlatformMetadata, MessageType
from astrbot.api.message_components import Plain, Image, Record, Video, At, Reply
from astrbot import logger


class SecludedMessageEvent(AstrMessageEvent):
    def __init__(self, message_str: str, message_obj: AstrBotMessage,
                 platform_meta: PlatformMetadata, session_id: str, client,
                 msg_type: MessageType):
        super().__init__(message_str, message_obj, platform_meta, session_id)
        self.client = client
        self.msg_type = msg_type

    def get_sender_id(self) -> str:
        return self.message_obj.sender.user_id if self.message_obj.sender else ""

    async def send(self, message: MessageChain) -> None:
        if not self.client.websocket:
            logger.error("[Secluded] WebSocket 未连接，无法发送")
            return

        # 确定目标
        if self.msg_type == MessageType.GROUP_MESSAGE:
            target = {"Group": "Group", "GroupId": self.session_id}
        else:
            target = {"Friend": "Friend", "Uin": self.get_sender_id()}

        seq = self.client.next_seq()
        data = [{"Account": self.client.account, **target}]
        reply_id = None

        for comp in message.chain:
            if isinstance(comp, Reply):
                # 提取被回复消息的 ID
                reply_id = comp.id
                continue
            elif isinstance(comp, Plain):
                data.append({"Text": comp.text})
            elif isinstance(comp, Image):
                data.append({"Img": comp.file or comp.url})
            elif isinstance(comp, Record):
                data.append({"Ptt": comp.file or comp.url, "SilkEncode": "SilkEncode"})
            elif isinstance(comp, Video):
                data.append({"Video": comp.file or comp.url})
            elif isinstance(comp, At):
                if comp.qq == "all":
                    data.append({"AtAll": "AtAll"})
                else:
                    data.append({"AtUin": comp.qq, "AtName": comp.name or ""})
            else:
                logger.debug(f"[Secluded] 未支持的组件类型: {type(comp)}")

        # 如果有回复，添加到元数据
        if reply_id:
            data[0]["Reply"] = reply_id

        payload = {
            "seq": seq,
            "cmd": "SendOicqMsg",
            "rsp": True,
            "data": data
        }

        try:
            await self.client.websocket.send(json.dumps(payload))
            logger.info(f"[Secluded] 消息已发送, seq={seq}, 目标={target}, 回复ID={reply_id}")
        except Exception as e:
            logger.error(f"[Secluded] 发送失败: {e}")

        await super().send(message)