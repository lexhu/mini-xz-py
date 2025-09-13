import asyncio
import sys

import qasync
from PyQt5.QtWidgets import QApplication

from src.application import Application


from loguru import logger

logger.configure(handlers=[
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
    }
])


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
        result = await system_initializer.handle_activation_process("gui")
        success = bool(result.get("is_activated", False))
        logger.info(f"激活流程完成，结果: {success}")
        return success
    except Exception as e:
        logger.error(f"激活流程异常: {e}", exc_info=True)
        return False


async def start_app() -> int:
    """
    启动应用的统一入口（在已有事件循环中执行）.
    """
    logger.info("启动小智AI客户端")

    # 处理激活流程
    b_activated = await handle_activation()
    if not b_activated:
        logger.error("设备激活失败，程序退出")
        return 1

    # 创建并启动应用程序
    app = Application.get_instance()
    return await app.run()


if __name__ == "__main__":
    exit_code = 1
    try:

        qt_app = QApplication.instance() or QApplication(sys.argv)
        loop = qasync.QEventLoop(qt_app)
        asyncio.set_event_loop(loop)
        logger.info("已在main中创建qasync事件循环")

        with loop:
            exit_code = loop.run_until_complete(
                start_app()
            )

    except KeyboardInterrupt:
        logger.info("程序被用户中断")
        exit_code = 0

    except Exception as e:
        logger.error(f"程序异常退出: {e}", exc_info=True)
        exit_code = 1

    finally:
        sys.exit(exit_code)

