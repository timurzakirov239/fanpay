"""WorkerManager — manages FunPay listeners for multiple accounts."""

from __future__ import annotations

import asyncio
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.crypto import decrypt_value
from app.core.logging import get_logger
from app.db.models.funpay_account import FunPayAccount, AccountStatus
from app.db.session import async_session_factory
from app.funpay.client import FunPayClient
from app.worker.handlers import handle_new_message

logger = get_logger("worker.manager")


class AccountListener:
    """Listener for a single FunPay account."""

    def __init__(self, account_id: UUID, client: FunPayClient, requests_delay: int = 4):
        self.account_id = account_id
        self.client = client
        self.requests_delay = requests_delay
        self._task: asyncio.Task | None = None
        self._running = False

    async def start(self):
        """Start listening for events."""
        self._running = True
        self._task = asyncio.create_task(self._listen_loop())
        logger.info("listener_started", account_id=str(self.account_id))

    async def stop(self):
        """Stop listening."""
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("listener_stopped", account_id=str(self.account_id))

    async def _listen_loop(self):
        """Main event loop — polls FunPay for events."""
        while self._running:
            try:
                # TODO: Replace with actual FunPayAPI Runner.listen()
                # runner = self.client.start_listener(self.requests_delay)
                # if runner:
                #     for event in runner.listen(requests_delay=self.requests_delay):
                #         if event.type == EventType.NEW_MESSAGE:
                #             await handle_new_message(event, self.account_id)

                # Stub: just sleep and log
                await asyncio.sleep(self.requests_delay)
                logger.debug("poll_cycle", account_id=str(self.account_id))

            except asyncio.CancelledError:
                break
            except Exception as exc:
                logger.error("listener_error", account_id=str(self.account_id), error=str(exc))
                await asyncio.sleep(10)  # Backoff on error


class WorkerManager:
    """Manages multiple AccountListeners — one per active FunPay account."""

    def __init__(self):
        self._listeners: dict[UUID, AccountListener] = {}

    async def start(self):
        """Load all active accounts and start listeners."""
        logger.info("worker_manager_starting")

        async with async_session_factory() as db:
            result = await db.execute(
                select(FunPayAccount).where(FunPayAccount.status == AccountStatus.active)
            )
            accounts = result.scalars().all()

        if not accounts:
            logger.warning("no_active_accounts", msg="No active FunPay accounts found")
            return

        for account in accounts:
            await self._start_listener(account)

        logger.info("worker_manager_started", active_listeners=len(self._listeners))

    async def _start_listener(self, account: FunPayAccount):
        """Start a listener for a single account."""
        try:
            golden_key = decrypt_value(account.golden_key_encrypted)
            client = FunPayClient(golden_key=golden_key, user_agent=account.user_agent)

            # Try to connect
            info = await client.connect()
            logger.info("account_connected", account_id=str(account.id), username=info.get("username"))

            # Get settings
            requests_delay = 4
            if account.settings:
                requests_delay = account.settings.requests_delay_sec

            listener = AccountListener(
                account_id=account.id,
                client=client,
                requests_delay=requests_delay,
            )
            await listener.start()
            self._listeners[account.id] = listener

        except Exception as exc:
            logger.error("listener_start_failed", account_id=str(account.id), error=str(exc))

    async def stop(self):
        """Stop all listeners."""
        logger.info("worker_manager_stopping")
        for listener in self._listeners.values():
            await listener.stop()
        self._listeners.clear()
        logger.info("worker_manager_stopped")

    @property
    def status(self) -> dict:
        return {
            "running": len(self._listeners) > 0,
            "accounts_active": len(self._listeners),
            "account_ids": [str(aid) for aid in self._listeners.keys()],
        }
