import builtins
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from ..exceptions import (
    LiveActivityAttributesIsNotJSONSerializable,
    LiveActivityContentStateIsNotJSONSerializable,
    RelevanceScoreOutOfRangeException,
)
from .critical_sound import CriticalSound
from .interruption_level import InterruptionLevel
from .live_activity_event import LiveActivityEvent
from .payload_alert import PayloadAlert


class Payload(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    alert: str | PayloadAlert | None = None
    badge: int | None = None
    sound: str | CriticalSound | None = None
    thread_id: str | None = Field(default=None, alias="thread-id")
    category: str | None = None
    content_available: bool = Field(default=False, alias="content-available")
    mutable_content: bool = Field(default=False, alias="mutable-content")
    target_content_id: str | None = Field(default=None, alias="target-content-id")
    interruption_level: InterruptionLevel | None = Field(default=None, alias="interruption-level")
    relevance_score: float | None = Field(default=None, alias="relevance-score")
    filter_criteria: str | None = Field(default=None, alias="filter-criteria")
    custom: builtins.dict[str, Any] | None = None

    def model_post_init(self, __context: Any) -> None:
        if self.relevance_score:
            self._validate_relevance_score()

    def _validate_relevance_score(self):
        if not self.relevance_score:
            pass
        elif 0.0 <= self.relevance_score <= 1.0:
            pass
        else:
            raise RelevanceScoreOutOfRangeException(relevance_score=self.relevance_score)

    def dict(self, **kwargs: Any) -> dict[str, Any]:
        if kwargs:
            raise TypeError("Payload.dict() does not accept serialization options.")
        aps: dict[str, Any] = {
            "alert": self.alert.dict() if isinstance(self.alert, PayloadAlert) else self.alert,
            "badge": self.badge,
            "sound": self.sound.dict() if isinstance(self.sound, CriticalSound) else self.sound,
            "thread-id": self.thread_id,
            "category": self.category,
            "target-content-id": self.target_content_id,
            "relevance-score": self.relevance_score,
            "filter-criteria": self.filter_criteria,
        }
        if self.content_available:
            aps["content-available"] = 1
        if self.mutable_content:
            aps["mutable-content"] = 1
        if self.interruption_level is not None:
            aps["interruption-level"] = self.interruption_level.value
        aps = {k: v for k, v in aps.items() if v is not None}
        payload = {
            "aps": aps,
        }
        if self.custom:
            payload.update(self.custom)

        return payload

    @classmethod
    def build_from_apns_file(cls, apns_file: str | Path) -> tuple[str, "Payload | None"]:
        if isinstance(apns_file, str):
            path = Path(apns_file)
        elif isinstance(apns_file, Path):
            path = apns_file
        else:
            raise ValueError("Type of 'apns_file' must be specified by str or Path.")
        if not path.exists():
            raise FileNotFoundError(f"{path} is not found.")
        json_data = json.loads(path.read_bytes())
        if (topic := json_data.pop("Simulator Target Bundle", None)) is None:
            raise ValueError("Simulator Target Bundle is not found in the APNS file.")

        payload: Payload | None = None

        if aps := json_data.pop("aps", None):
            if "custom" in aps:
                raise ValueError("'custom' must not be inside 'aps'.")
            payload = cls.model_validate({**aps, "custom": json_data or None})
        return topic, payload


class LiveActivityPayload(Payload):
    timestamp: datetime = Field(default_factory=datetime.now)
    event: LiveActivityEvent = LiveActivityEvent.UPDATE
    content_state: builtins.dict[str, Any] = Field(default_factory=builtins.dict, alias="content-state")
    stale_date: datetime | None = Field(default=None, alias="stale-date")
    dismissal_date: datetime | None = Field(default=None, alias="dismissal-date")
    attributes_type: str | None = Field(default=None, alias="attributes-type")
    attributes: builtins.dict[str, Any] | None = None

    def model_post_init(self, __context: Any) -> None:
        if self.event == LiveActivityEvent.START:
            self._validate_event_is_start()
        try:
            _ = json.dumps(self.content_state)
        except TypeError as e:
            raise LiveActivityContentStateIsNotJSONSerializable() from e
        super().model_post_init(__context)

    def _validate_relevance_score(self):
        # You can set any Double value; for example, 25, 50, 75, or 100.
        pass

    def _validate_event_is_start(self):
        if self.attributes_type is None or self.attributes is None:
            raise ValueError(
                "attributes_type and attributes must be specified when event is start.\nPlease see documentation: https://developer.apple.com/documentation/usernotifications/setting_up_a_remote_notification_server/generating_a_remote_notification"  # noqa: E501
            )
        try:
            _ = json.dumps(self.attributes)
        except TypeError as e:
            raise LiveActivityAttributesIsNotJSONSerializable() from e

    def dict(self, **kwargs: Any) -> dict[str, Any]:
        payload = super().dict(**kwargs)
        additional: dict[str, Any | None] = {
            "timestamp": int(self.timestamp.timestamp()),
            "event": self.event.value,
            "content-state": self.content_state,
            "stale-date": int(self.stale_date.timestamp()) if self.stale_date else None,
            "dismissal-date": int(self.dismissal_date.timestamp()) if self.dismissal_date else None,
            "attributes-type": self.attributes_type,
            "attributes": self.attributes,
        }
        additional = {k: v for k, v in additional.items() if v is not None}
        payload["aps"].update(additional)

        return payload
