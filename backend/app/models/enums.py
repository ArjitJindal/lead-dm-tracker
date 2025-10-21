from __future__ import annotations

from enum import Enum


class LeadStatus(str, Enum):
    new = "new"
    contacted = "contacted"
    follow_up = "follow_up"
    won = "won"
    lost = "lost"


class LeadTagType(str, Enum):
    custom = "custom"
    preset = "preset"


class ActivityType(str, Enum):
    dm_received = "dm_received"
    dm_sent = "dm_sent"
    tag_added = "tag_added"
    note_added = "note_added"
    reminder_created = "reminder_created"
    reminder_completed = "reminder_completed"
    status_changed = "status_changed"


class Platform(str, Enum):
    twitter = "twitter"
    linkedin = "linkedin"
    manual = "manual"
