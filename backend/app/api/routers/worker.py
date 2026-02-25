"""Worker status router."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/worker", tags=["worker"])


# Global worker status — updated by the worker process
_worker_status: dict = {
    "running": False,
    "accounts_active": 0,
    "last_heartbeat": None,
    "errors": [],
}


def update_worker_status(data: dict) -> None:
    """Called by the worker process to update status."""
    _worker_status.update(data)


@router.get("/status")
async def worker_status():
    """Get current worker status."""
    return _worker_status
