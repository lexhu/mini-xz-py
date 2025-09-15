import asyncio
import sys

import qasync
from loguru import logger
from PyQt5.QtWidgets import QApplication

from src.application import Application

logger.configure(
    handlers=[
        {
            "sink": sys.stdout,
            "format": "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            "level": "DEBUG",
        },
        {
            "sink": "logs/app_{time:YYYY-MM-DD}.log",
            "format": "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            "level": "DEBUG",
            "rotation": "00:00",  # 每天轮换
            "retention": "30 days",  # 保留30天
            "compression": "zip",  # 压缩旧日志
        },
    ]
)


async def handle_activation() -> bool:
    """处理设备激活流程，依赖已有事件循环.

    Returns:
        bool: 激活是否成功
    """
    try:
        from src.core.system_initializer import SystemInitializer

        logger.info("开始设备激活流程检查...")

        system_initializer = SystemInitializer()
        # 统一使用 SystemInitializer 内的激活处理，GUI/CLI 自适应
        result = await system_initializer.handle_activation_process()
        success = bool(result.get("is_activated", False))
        logger.info(f"激活流程完成，结果: {success}")
        return success
    except Exception as e:
        logger.error(f"激活流程异常: {e}", exc_info=True)
        return False


async def main():
    try:
        logger.info("Starting py-xiaozhi")

        qt_app = QApplication.instance() or QApplication(sys.argv)
        loop = qasync.QEventLoop(qt_app)
        asyncio.set_event_loop(loop)
        logger.info("qasync event loop created in main")

        if not await handle_activation():
            logger.error("Device activation failed, exiting program")
            return  # graceful exit, avoids running the application

        with loop:
            exit_code = loop.run_until_complete(Application.get_instance().run())

        sys.exit(exit_code)

    except KeyboardInterrupt:
        logger.warning("Application interrupted by user")
        sys.exit(130)
    except Exception as e:
        logger.exception("Unexpected error occurred")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
