"""Initial migration — all tables + pgvector extension.

Revision ID: 001_initial
Revises: None
Create Date: 2026-02-24
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from pgvector.sqlalchemy import Vector

revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable pgvector
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    # users
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("email", sa.String(320), unique=True, nullable=False, index=True),
        sa.Column("password_hash", sa.String(128), nullable=False),
        sa.Column("role", sa.Enum("superadmin", "seller", name="userrole"), nullable=False, server_default="seller"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # subscriptions
    op.create_table(
        "subscriptions",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), unique=True),
        sa.Column("plan", sa.Enum("free", "basic", "pro", name="subscriptionplan"), server_default="basic"),
        sa.Column("status", sa.Enum("active", "expired", "cancelled", name="subscriptionstatus"), server_default="active"),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # funpay_accounts
    op.create_table(
        "funpay_accounts",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("owner_user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE")),
        sa.Column("username", sa.String(255), nullable=True),
        sa.Column("user_agent", sa.Text(), nullable=False),
        sa.Column("golden_key_encrypted", sa.Text(), nullable=False),
        sa.Column("status", sa.Enum("active", "invalid", name="accountstatus"), server_default="active"),
        sa.Column("last_connected_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # chats
    op.create_table(
        "chats",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("funpay_chat_id", sa.String(255), unique=True, nullable=False, index=True),
        sa.Column("funpay_account_id", sa.Uuid(), sa.ForeignKey("funpay_accounts.id", ondelete="CASCADE")),
        sa.Column("counterparty_name", sa.String(255), nullable=True),
        sa.Column("looking_link", sa.Text(), nullable=True),
        sa.Column("looking_text", sa.Text(), nullable=True),
        sa.Column("last_message_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # lots
    op.create_table(
        "lots",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("funpay_lot_id", sa.String(255), unique=True, nullable=False, index=True),
        sa.Column("funpay_account_id", sa.Uuid(), sa.ForeignKey("funpay_accounts.id", ondelete="CASCADE")),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("price", sa.Numeric(12, 2), nullable=True),
        sa.Column("currency", sa.String(10), nullable=True),
        sa.Column("raw_json", postgresql.JSONB(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # messages (with pgvector)
    op.create_table(
        "messages",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("chat_id", sa.Uuid(), sa.ForeignKey("chats.id", ondelete="CASCADE"), index=True),
        sa.Column("funpay_message_id", sa.String(255), unique=True, nullable=False, index=True),
        sa.Column("direction", sa.Enum("inbound", "outbound", name="messagedirection"), nullable=False),
        sa.Column("author_id", sa.String(255), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("embedding", Vector(384), nullable=True),
        sa.Column("meta", postgresql.JSONB(), nullable=True),
    )

    # llm_runs
    op.create_table(
        "llm_runs",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("message_id", sa.Uuid(), sa.ForeignKey("messages.id", ondelete="CASCADE"), index=True),
        sa.Column("model_name", sa.String(100), nullable=False),
        sa.Column("prompt_tokens", sa.Integer(), nullable=True),
        sa.Column("completion_tokens", sa.Integer(), nullable=True),
        sa.Column("latency_ms", sa.Integer(), nullable=True),
        sa.Column("policy_flags", postgresql.JSONB(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # settings
    op.create_table(
        "settings",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("funpay_account_id", sa.Uuid(), sa.ForeignKey("funpay_accounts.id", ondelete="CASCADE"), unique=True),
        sa.Column("autopilot_enabled", sa.Boolean(), server_default="true"),
        sa.Column("requests_delay_sec", sa.Integer(), server_default="4"),
        sa.Column("max_reply_len", sa.Integer(), server_default="600"),
        sa.Column("tone", sa.Text(), nullable=True, server_default="friendly"),
        sa.Column("forbidden_patterns", postgresql.JSONB(), nullable=True),
        sa.Column("confidence_threshold", sa.Float(), server_default="0.7"),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # notifications
    op.create_table(
        "notifications",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), index=True),
        sa.Column("type", sa.Enum("escalation", "system", "info", name="notificationtype"), server_default="escalation"),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("chat_id", sa.Uuid(), sa.ForeignKey("chats.id", ondelete="SET NULL"), nullable=True),
        sa.Column("is_read", sa.Boolean(), server_default="false"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("notifications")
    op.drop_table("settings")
    op.drop_table("llm_runs")
    op.drop_table("messages")
    op.drop_table("lots")
    op.drop_table("chats")
    op.drop_table("funpay_accounts")
    op.drop_table("subscriptions")
    op.drop_table("users")
    op.execute("DROP TYPE IF EXISTS userrole")
    op.execute("DROP TYPE IF EXISTS subscriptionplan")
    op.execute("DROP TYPE IF EXISTS subscriptionstatus")
    op.execute("DROP TYPE IF EXISTS accountstatus")
    op.execute("DROP TYPE IF EXISTS messagedirection")
    op.execute("DROP TYPE IF EXISTS notificationtype")
    op.execute("DROP EXTENSION IF EXISTS vector")
