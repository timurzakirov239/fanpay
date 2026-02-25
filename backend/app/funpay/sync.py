"""Synchronization — pull chats and lots from FunPay into DB."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.funpay.client import FunPayClient

logger = get_logger("funpay.sync")


async def sync_chats(client: FunPayClient, account_id: str, db: AsyncSession) -> int:
    """Sync chats from FunPay into the database.

    Returns the number of chats synced.
    """
    chats = await client.get_chats()
    if not chats:
        logger.info("no_chats_to_sync", account_id=account_id)
        return 0

    # TODO: Upsert chats into DB
    # for chat_data in chats:
    #     existing = await db.execute(
    #         select(Chat).where(Chat.funpay_chat_id == chat_data["id"])
    #     )
    #     ...

    logger.info("sync_chats_stub", account_id=account_id, count=len(chats))
    return len(chats)


async def sync_lots(client: FunPayClient, account_id: str, db: AsyncSession) -> int:
    """Sync lots from FunPay into the database.

    Returns the number of lots synced.
    """
    lots = await client.get_lots()
    if not lots:
        logger.info("no_lots_to_sync", account_id=account_id)
        return 0

    # TODO: Upsert lots into DB
    logger.info("sync_lots_stub", account_id=account_id, count=len(lots))
    return len(lots)
