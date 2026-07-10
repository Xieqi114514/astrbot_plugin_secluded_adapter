from astrbot.api.star import Star, Context
from astrbot.api.platform import register_platform_adapter
from .adapter import SecludedPlatformAdapter
from astrbot import logger

class Main(Star):
    def __init__(self, context: Context, config: dict = None):
        # 兼容两种调用方式：传入 config 或 None
        if config is None:
            config = {}
        super().__init__(context, config)

        # 在插件初始化时注册适配器
        decorator = register_platform_adapter(
            "secluded",
            "Secluded 平台适配器",
            default_config_tmpl={
                "ws_url": "ws://127.0.0.1:24804",
                "token": "Token",
                "account": "1234567890"
            }
        )
        decorator(SecludedPlatformAdapter)

    async def initialize(self):
        """插件初始化（可选）"""
        logger.info("[Secluded] 插件初始化")
        pass

    async def terminate(self):
        """插件终止（可选）"""
        logger.info("[Secluded] 插件终止")
        pass