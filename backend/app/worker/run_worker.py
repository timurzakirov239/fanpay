"""Worker entrypoint — starts the WorkerManager and periodic scheduler."""

import asyncio
import sys

from app.core.logging import setup_logging, get_logger
from app.worker.manager import WorkerManager
from app.worker.scheduler import periodic_sync


async def main():
    setup_logging()
    logger = get_logger("worker.main")

    logger.info("worker_starting", msg="FunPay AI Worker starting...")

    manager = WorkerManager()
    scheduler_task = None

    try:
        await manager.start()
        status = manager.status
        logger.info("worker_ready", **status)

        if not status["running"]:
            logger.warning("no_listeners", msg="No active accounts — worker running in standby mode. Waiting for accounts to be configured.")

        # Start periodic sync
        scheduler_task = asyncio.create_task(periodic_sync(interval_seconds=600))

        # Keep running
        while True:
            await asyncio.sleep(60)
            logger.debug("worker_heartbeat", **manager.status)

    except KeyboardInterrupt:
        logger.info("worker_interrupted")
    except Exception as exc:
        logger.error("worker_fatal", error=str(exc))
        sys.exit(1)
    finally:
        if scheduler_task:
            scheduler_task.cancel()
            try:
                await scheduler_task
            except asyncio.CancelledError:
                pass
        await manager.stop()
        logger.info("worker_stopped")


if __name__ == "__main__":
    asyncio.run(main())
