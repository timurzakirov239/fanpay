"""FunPay API wrapper — abstracts FunPayAPI library for the worker."""

from __future__ import annotations

from app.core.logging import get_logger

logger = get_logger("funpay.client")


class FunPayClient:
    """Wrapper around FunPayAPI library.

    In dry-run mode (no golden_key), methods log actions instead of making real calls.
    """

    def __init__(self, golden_key: str | None = None, user_agent: str = ""):
        self._golden_key = golden_key
        self._user_agent = user_agent
        self._account = None
        self._runner = None
        self.dry_run = golden_key is None or golden_key == ""

    async def connect(self) -> dict:
        """Connect to FunPay and return account info."""
        if self.dry_run:
            logger.info("dry_run_mode", msg="FunPay client in dry-run mode, not connecting")
            return {"username": "dry-run", "id": "0"}

        # TODO: Integrate with actual FunPayAPI
        # from FunPayAPI.account import Account
        # self._account = Account(self._golden_key, user_agent=self._user_agent).get()
        # return {"username": self._account.username, "id": str(self._account.id)}

        logger.info("connect_stub", msg="FunPay connection stub")
        return {"username": "stub", "id": "0"}

    async def get_chats(self) -> list[dict]:
        """Get list of chats from FunPay."""
        if self.dry_run:
            logger.info("dry_run_get_chats")
            return []

        # TODO: Implement using FunPayAPI
        return []

    async def get_chat_messages(self, chat_id: str) -> list[dict]:
        """Get messages for a specific chat."""
        if self.dry_run:
            return []

        # TODO: Implement using FunPayAPI
        return []

    async def send_message(self, chat_id: str, text: str) -> bool:
        """Send a message to a FunPay chat."""
        if self.dry_run:
            logger.info("dry_run_send", chat_id=chat_id, text_preview=text[:50])
            return True

        # TODO: Implement using FunPayAPI
        # self._account.send_message(chat_id, text)
        logger.info("send_stub", chat_id=chat_id)
        return True

    def start_listener(self, requests_delay: int = 4):
        """Start the event listener (Runner)."""
        if self.dry_run:
            logger.info("dry_run_listener", msg="Listener not started — dry-run mode")
            return None

        # TODO: Implement using FunPayAPI
        # from FunPayAPI.runner import Runner
        # self._runner = Runner(self._account)
        # return self._runner
        return None

    async def get_lots(self) -> list[dict]:
        """Get seller's active lots."""
        if self.dry_run:
            return []

        # TODO: Implement using FunPayAPI
        return []
