"""Scheduler — periodic background tasks (sync chats/lots)."""

from __future__ import annotations

import asyncio

from app.core.logging import get_logger

logger = get_logger("worker.scheduler")


async def periodic_sync(interval_seconds: int = 600):
    """Run periodic sync tasks every `interval_seconds` (default: 10 min).

    Tasks:
    - Sync chats from FunPay
    - Sync lots from FunPay
    """
    while True:
        try:
            await asyncio.sleep(interval_seconds)
            logger.info("periodic_sync_start")

            # TODO: Iterate over active accounts and sync
            # async with async_session_factory() as db:
            #     accounts = await db.execute(
            #         select(FunPayAccount).where(FunPayAccount.status == AccountStatus.active)
            #     )
            #     for account in accounts.scalars():
            #         client = FunPayClient(...)
            #         await sync_chats(client, account.id, db)
            #         await sync_lots(client, account.id, db)

            logger.info("periodic_sync_complete")

        except asyncio.CancelledError:
            break
        except Exception as exc:
            logger.error("periodic_sync_error", error=str(exc))
            await asyncio.sleep(30)  # Backoff on error
