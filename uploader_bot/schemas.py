from __future__ import annotations

from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class QueueItemStatus(str, Enum):
    READY = "READY"
    PARTIAL = "PARTIAL"
    PUBLISHED = "PUBLISHED"
    BLOCKED_QA = "BLOCKED_QA"


class ChannelHealth(BaseModel):
    channel_key: str
    platform: str
    provider: str
    display_name: str
    enabled: bool
    ready: bool
    status_code: str
    detail: str
    account_info: dict[str, Any] = Field(default_factory=dict)


class QueueItem(BaseModel):
    slug: str
    folder: Path
    manifest_path: Path
    video_path: Path
    video_sha256: str | None = None
    title: str
    rubric_score: int | None = None
    rubric_passed: bool | None = None
    fatal_errors: list[str] = Field(default_factory=list)
    qa_issues: list[str] = Field(default_factory=list)
    video_duration_s: float | None = None
    video_resolution: str | None = None
    manifest_scheduled_at: str | None = None
    target_channels: list[str] = Field(default_factory=list)
    published_channels: list[str] = Field(default_factory=list)
    pending_channels: list[str] = Field(default_factory=list)
    status: QueueItemStatus
    modified_at: datetime


class ScheduledSlotPlan(BaseModel):
    slug: str
    channel_key: str
    scheduled_at: datetime | None = None
    timezone: str = "Asia/Ho_Chi_Minh"
    reason: str = ""
