"""FastAPI application — main entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.logging import setup_logging, get_logger
from app.api.routers import auth, funpay, settings, dialogs, notifications, analytics, worker, admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — setup and teardown."""
    setup_logging()
    logger = get_logger("main")
    logger.info("app_starting", msg="FunPay AI Seller API starting")
    yield
    logger.info("app_stopping", msg="FunPay AI Seller API stopping")


app = FastAPI(
    title="FunPay AI Seller",
    description="SaaS AI auto-responder for FunPay sellers",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router)
app.include_router(funpay.router)
app.include_router(settings.router)
app.include_router(dialogs.router)
app.include_router(notifications.router)
app.include_router(analytics.router)
app.include_router(worker.router)
app.include_router(admin.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
