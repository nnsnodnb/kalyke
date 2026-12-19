import builtins
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from pydantic import Field, SerializerFunctionWrapHandler, model_serializer

from ..exceptions import (
    LiveActivityAttributesIsNotJSONSerializable,
    LiveActivityContentStateIsNotJSONSerializable,
    RelevanceScoreOutOfRangeException,
)
from ..types import IntBool, UnixTimestamp
from .base_model import BaseModel
from .critical_sound import CriticalSound
from .interruption_level import InterruptionLevel
from .live_activity_event import LiveActivityEvent
from .payload_alert import PayloadAlert


class Payload(BaseModel):
    alert: str | PayloadAlert | None = None
    badge: int | None = None
    sound: str | CriticalSound | None = None
    thread_id: str | None = Field(default=None, validation_alias="thread-id", serialization_alias="thread-id")
    category: str | None = None
    content_available: IntBool | None = Field(
        default=None, validation_alias="content-available", serialization_alias="content-available"
    )
    mutable_content: IntBool | None = Field(
        default=None, validation_alias="mutable-content", serialization_alias="mutable-content"
    )
    target_content_id: str | None = Field(
        default=None, validation_alias="target-content-id", serialization_alias="target-content-id"
    )
    interruption_level: InterruptionLevel | None = Field(
        default=None, validation_alias="interruption-level", serialization_alias="interruption-level"
    )
    relevance_score: float | None = Field(
        default=None, validation_alias="relevance-score", serialization_alias="relevance-score"
    )
    filter_criteria: str | None = Field(
        default=None, validation_alias="filter-criteria", serialization_alias="filter-criteria"
    )
    custom: builtins.dict[str, Any] | None = None

    def model_post_init(self, __context: Any) -> None:
        if self.relevance_score:
            self._validate_relevance_score()

    def _validate_relevance_score(self):
        if not self.relevance_score:
            return
        elif 0.0 <= self.relevance_score <= 1.0:
            return
        else:
            raise RelevanceScoreOutOfRangeException(relevance_score=self.relevance_score)

    @model_serializer(mode="wrap")
    def _serialize(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        aps = handler(self)
        custom = aps.pop("custom", None)
        return {"aps": aps, **(custom or {})}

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

        data: dict = {}
        if aps := json_data.pop("aps", None):
            data = aps
        if json_data:
            data["custom"] = json_data
        payload = cls.model_validate(data)
        return topic, payload


class LiveActivityPayload(Payload):
    timestamp: UnixTimestamp = Field(default_factory=datetime.now)
    event: LiveActivityEvent = LiveActivityEvent.UPDATE
    content_state: builtins.dict[str, Any] = Field(default_factory=builtins.dict, serialization_alias="content-state")
    stale_date: UnixTimestamp | None = Field(default=None, serialization_alias="stale-date")
    dismissal_date: UnixTimestamp | None = Field(default=None, serialization_alias="dismissal-date")
    attributes_type: str | None = Field(default=None, serialization_alias="attributes-type")
    attributes: builtins.dict[str, Any] | None = None

    def model_post_init(self, __context: Any) -> None:
        if self.event == LiveActivityEvent.START.value:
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

    @classmethod
    def build_from_apns_file(cls, apns_file: str | Path) -> tuple[str, "Payload | None"]:
        raise NotImplementedError("LiveActivityPayload.build_from_apns_file is not implemented.")
