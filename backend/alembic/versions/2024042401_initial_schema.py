"""Initial database schema"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

from backend.app.models.enums import ActivityType, LeadStatus, LeadTagType, Platform
from backend.app.models.types import EncryptedText

activity_type_enum = sa.Enum(ActivityType, name="activity_type")
lead_status_enum = sa.Enum(LeadStatus, name="lead_status")
lead_tag_type_enum = sa.Enum(LeadTagType, name="lead_tag_type")
platform_enum = sa.Enum(Platform, name="platform")

# revision identifiers, used by Alembic.
revision = "2024042401"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    activity_type_enum.create(bind, checkfirst=True)
    lead_status_enum.create(bind, checkfirst=True)
    lead_tag_type_enum.create(bind, checkfirst=True)
    platform_enum.create(bind, checkfirst=True)

    op.create_table(
        "user",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=True),
        sa.Column("oauth_provider", sa.String(), nullable=True),
        sa.Column("oauth_sub", sa.String(), nullable=True),
        sa.Column("timezone", sa.String(), nullable=True, server_default="UTC"),
        sa.Column("notification_email", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("email", name="uq_user_email"),
    )
    op.create_index("ix_user_oauth_provider", "user", ["oauth_provider"])
    op.create_index("ix_user_oauth_sub", "user", ["oauth_sub"])

    op.create_table(
        "lead",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("handle", sa.String(), nullable=True),
        sa.Column("platform", platform_enum, nullable=False, server_default=Platform.manual.value),
        sa.Column("last_message_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", lead_status_enum, nullable=False, server_default=LeadStatus.new.value),
        sa.Column("headline", sa.String(), nullable=True),
        sa.Column("location", sa.String(), nullable=True),
        sa.Column("snippet", EncryptedText(), nullable=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("user.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_lead_name", "lead", ["name"])
    op.create_index("ix_lead_handle", "lead", ["handle"])
    op.create_index("ix_lead_platform", "lead", ["platform"])
    op.create_index("ix_lead_last_message_at", "lead", ["last_message_at"])
    op.create_index("ix_lead_status", "lead", ["status"])
    op.create_index("ix_lead_user_id", "lead", ["user_id"])

    op.create_table(
        "tag",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("color", sa.String(), nullable=True),
        sa.Column("type", lead_tag_type_enum, nullable=False, server_default=LeadTagType.custom.value),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("user.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_tag_name", "tag", ["name"])
    op.create_index("ix_tag_user_id", "tag", ["user_id"])

    op.create_table(
        "subscription",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("user.id", ondelete="CASCADE"), nullable=False),
        sa.Column("stripe_customer_id", sa.String(), nullable=True),
        sa.Column("stripe_subscription_id", sa.String(), nullable=True),
        sa.Column("status", sa.String(), nullable=False, server_default="inactive"),
        sa.Column("current_period_end", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("stripe_customer_id", name="uq_subscription_customer"),
        sa.UniqueConstraint("stripe_subscription_id", name="uq_subscription_subscription"),
    )
    op.create_index("ix_subscription_user_id", "subscription", ["user_id"])

    op.create_table(
        "activity",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("lead_id", sa.Integer(), sa.ForeignKey("lead.id", ondelete="SET NULL"), nullable=True),
        sa.Column("type", activity_type_enum, nullable=False),
        sa.Column("description", sa.String(), nullable=False),
        sa.Column("metadata", sa.String(), nullable=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("user.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_activity_lead_id", "activity", ["lead_id"])
    op.create_index("ix_activity_type", "activity", ["type"])
    op.create_index("ix_activity_user_id", "activity", ["user_id"])

    op.create_table(
        "leadtaglink",
        sa.Column("lead_id", sa.Integer(), sa.ForeignKey("lead.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("tag_id", sa.Integer(), sa.ForeignKey("tag.id", ondelete="CASCADE"), primary_key=True),
    )
    op.create_index("ix_leadtaglink_lead_id", "leadtaglink", ["lead_id"])
    op.create_index("ix_leadtaglink_tag_id", "leadtaglink", ["tag_id"])

    op.create_table(
        "dmmessage",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("lead_id", sa.Integer(), sa.ForeignKey("lead.id", ondelete="CASCADE"), nullable=False),
        sa.Column("sender", sa.String(), nullable=False, server_default="lead"),
        sa.Column("body", EncryptedText(), nullable=False),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("external_id", sa.String(), nullable=True),
        sa.Column("direction", sa.String(), nullable=False, server_default="inbound"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_dmmessage_lead_id", "dmmessage", ["lead_id"])
    op.create_index("ix_dmmessage_sender", "dmmessage", ["sender"])
    op.create_index("ix_dmmessage_sent_at", "dmmessage", ["sent_at"])
    op.create_index("ix_dmmessage_external_id", "dmmessage", ["external_id"])

    op.create_table(
        "note",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("lead_id", sa.Integer(), sa.ForeignKey("lead.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("user.id", ondelete="SET NULL"), nullable=True),
        sa.Column("content", EncryptedText(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_note_lead_id", "note", ["lead_id"])
    op.create_index("ix_note_user_id", "note", ["user_id"])

    op.create_table(
        "reminder",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("lead_id", sa.Integer(), sa.ForeignKey("lead.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("user.id", ondelete="SET NULL"), nullable=True),
        sa.Column("remind_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("message", EncryptedText(), nullable=True),
        sa.Column("is_done", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("notification_channel", sa.String(), nullable=False, server_default="browser"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_reminder_lead_id", "reminder", ["lead_id"])
    op.create_index("ix_reminder_user_id", "reminder", ["user_id"])
    op.create_index("ix_reminder_remind_at", "reminder", ["remind_at"])


def downgrade() -> None:
    bind = op.get_bind()
    op.drop_index("ix_reminder_remind_at", table_name="reminder")
    op.drop_index("ix_reminder_user_id", table_name="reminder")
    op.drop_index("ix_reminder_lead_id", table_name="reminder")
    op.drop_table("reminder")

    op.drop_index("ix_note_user_id", table_name="note")
    op.drop_index("ix_note_lead_id", table_name="note")
    op.drop_table("note")

    op.drop_index("ix_dmmessage_external_id", table_name="dmmessage")
    op.drop_index("ix_dmmessage_sent_at", table_name="dmmessage")
    op.drop_index("ix_dmmessage_sender", table_name="dmmessage")
    op.drop_index("ix_dmmessage_lead_id", table_name="dmmessage")
    op.drop_table("dmmessage")

    op.drop_index("ix_leadtaglink_tag_id", table_name="leadtaglink")
    op.drop_index("ix_leadtaglink_lead_id", table_name="leadtaglink")
    op.drop_table("leadtaglink")

    op.drop_index("ix_activity_user_id", table_name="activity")
    op.drop_index("ix_activity_type", table_name="activity")
    op.drop_index("ix_activity_lead_id", table_name="activity")
    op.drop_table("activity")

    op.drop_index("ix_subscription_user_id", table_name="subscription")
    op.drop_table("subscription")

    op.drop_index("ix_tag_user_id", table_name="tag")
    op.drop_index("ix_tag_name", table_name="tag")
    op.drop_table("tag")

    op.drop_index("ix_lead_user_id", table_name="lead")
    op.drop_index("ix_lead_status", table_name="lead")
    op.drop_index("ix_lead_last_message_at", table_name="lead")
    op.drop_index("ix_lead_platform", table_name="lead")
    op.drop_index("ix_lead_handle", table_name="lead")
    op.drop_index("ix_lead_name", table_name="lead")
    op.drop_table("lead")

    op.drop_index("ix_user_oauth_sub", table_name="user")
    op.drop_index("ix_user_oauth_provider", table_name="user")
    op.drop_table("user")

    activity_type_enum.drop(bind, checkfirst=True)
    lead_tag_type_enum.drop(bind, checkfirst=True)
    lead_status_enum.drop(bind, checkfirst=True)
    platform_enum.drop(bind, checkfirst=True)
