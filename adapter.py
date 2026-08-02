import asyncio
import json
import websockets
from astrbot.api.platform import (
    Platform, AstrBotMessage, MessageMember, 
    PlatformMetadata, MessageType
)
from astrbot.api.message_components import Plain, Image, Record, Video, At
from astrbot.api.event import MessageChain
from astrbot.core.platform.message_session import MessageSession
from astrbot import logger
from .event import SecludedMessageEvent


class SecludedPlatformAdapter(Platform):
    def __init__(self, platform_config: dict, platform_settings: dict, event_queue: asyncio.Queue) -> None:
        super().__init__(platform_config, event_queue)
        self.config = platform_config
        self.settings = platform_settings
        self.ws_url = self.config.get("ws_url", "ws://127.0.0.1:24804")
        self.token = self.config.get("token", "")
        self.account = self.config.get("account", "")
        self.websocket = None
        self.seq = 0
        self._running = False

    def meta(self) -> PlatformMetadata:
        return PlatformMetadata(
            id="secluded",
            name="Secluded 平台适配器",
            description="基于 WebSocket 的 Secluded 平台适配器"
        )

    async def run(self) -> None:
        self._running = True
        ws_url_with_token = f"{self.ws_url}/?token={self.token}"
        while self._running:
            try:
                async with websockets.connect(ws_url_with_token) as websocket:
                    self.websocket = websocket
                    logger.info(f"[Secluded] 已连接到 {self.ws_url}")
                    sync_msg = await websocket.recv()
                    logger.info(f"[Secluded] 收到 Sync: {sync_msg}")
                    async for message in websocket:
                        await self._on_received(message)
            except websockets.exceptions.ConnectionClosed:
                logger.warning("[Secluded] 连接断开，5秒后重连...")
                await asyncio.sleep(5)
            except Exception as e:
                logger.error(f"[Secluded] 连接错误: {e}")
                await asyncio.sleep(5)

    async def _on_received(self, raw_message: str) -> None:
        try:
            data = json.loads(raw_message)
            cmd = data.get("cmd")
            if cmd == "PushOicqMsg":
                abm = await self.convert_message(data)
                if abm:
                    await self.handle_msg(abm)
            elif cmd == "Response":
                pass
            else:
                logger.debug(f"[Secluded] 未处理命令: {cmd}")
        except json.JSONDecodeError as e:
            logger.error(f"[Secluded] JSON 解析失败: {e}")

    async def convert_message(self, data: dict) -> AstrBotMessage | None:
        msg_data = data.get("data", [])
        if not msg_data:
            return None
        # 协议要求：不能依赖固定数组下标，需遍历判断 tag 来定位元数据
        meta = None
        for item in msg_data:
            if isinstance(item, dict) and ("Group" in item or "Friend" in item):
                meta = item
                break
        if not meta:
            logger.debug(f"[Secluded] 未知消息类型: {msg_data}")
            return None
        if "Group" in meta:
            msg_type = MessageType.GROUP_MESSAGE
            group_id = meta.get("GroupId", "")
            session_id = group_id
        else:
            msg_type = MessageType.FRIEND_MESSAGE
            group_id = None
            session_id = meta.get("Uin", "")

        message_chain = []
        message_str = ""
        video_suffixes = (".mp4", ".mov", ".avi", ".mkv", ".flv", ".wmv", ".webm")
        for item in msg_data:
            if not isinstance(item, dict) or item is meta:
                continue
            if "Text" in item:
                text = item["Text"]
                message_chain.append(Plain(text=text))
                message_str += text
            elif "Img" in item:
                # 协议中视频消息也使用 Img 标签，通过文件后缀区分
                if str(item["Img"]).lower().endswith(video_suffixes):
                    message_chain.append(Video(file=item["Img"], url=item.get("Url", item["Img"])))
                else:
                    message_chain.append(Image(file=item["Img"], url=item.get("Url", item["Img"])))
            elif "Ptt" in item:
                message_chain.append(Record(file=item["Ptt"], url=item.get("Url", item["Ptt"])))
            elif "AtUin" in item:
                message_chain.append(At(qq=item["AtUin"], name=item.get("AtName", "")))
                message_str += f"@{item.get('AtName', item['AtUin'])}"

        abm = AstrBotMessage()
        abm.type = msg_type
        abm.message = message_chain
        abm.message_str = message_str
        abm.group_id = group_id
        abm.sender = MessageMember(
            user_id=meta.get("Uin", ""),
            nickname=meta.get("UinName", "")
        )
        abm.self_id = self.account
        abm.session_id = session_id
        abm.message_id = meta.get("MsgId", "")
        abm.raw_message = data
        return abm

    async def handle_msg(self, message: AstrBotMessage) -> None:
        if not message:
            return
        client = SecludedClient(self.websocket, self.account, self._next_seq)
        message_event = SecludedMessageEvent(
            message_str=message.message_str,
            message_obj=message,
            platform_meta=self.meta(),
            session_id=message.session_id,
            client=client,
            msg_type=message.type   # 传入消息类型用于回复判断
        )
        self.commit_event(message_event)

    async def send_by_session(self, session: MessageSession, message_chain: MessageChain) -> None:
        # 此方法由 AstrBot 调用，但 Secluded 适配器实际通过事件类发送，可保持空实现或直接调用
        # 为了兼容，我们实现基本发送
        if not self.websocket:
            logger.error("[Secluded] WebSocket 未连接")
            return
        if session.message_type == MessageType.GROUP_MESSAGE:
            target = {"Group": "Group", "GroupId": session.session_id}
        else:
            target = {"Friend": "Friend", "Uin": session.session_id}
        seq = self._next_seq()
        data = [{"Account": self.account, **target}]
        for comp in message_chain:
            if isinstance(comp, Plain):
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
        payload = {"seq": seq, "cmd": "SendOicqMsg", "rsp": True, "data": data}
        await self.websocket.send(json.dumps(payload))
        logger.info(f"[Secluded] 消息已发送, seq={seq}")

    def _next_seq(self) -> int:
        self.seq += 1
        return self.seq

    async def terminate(self) -> None:
        self._running = False
        if self.websocket:
            await self.websocket.close()
        logger.info("[Secluded] 适配器已终止")


class SecludedClient:
    def __init__(self, websocket, account: str, seq_gen):
        self.websocket = websocket
        self.account = account
        self._seq_gen = seq_gen

    def next_seq(self) -> int:
        """公开方法，供事件类获取下一个序号"""
        return self._seq_gen()