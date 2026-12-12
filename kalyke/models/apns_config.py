import time
import uuid
from typing import Any, Literal

import httpx2
from pydantic import BaseModel, ConfigDict, Field

from .apns_priority import ApnsPriority
from .apns_push_type import ApnsPushType


class ApnsConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    topic: str
    push_type: ApnsPushType = ApnsPushType.ALERT
    identifier: str | None = None
    priority: ApnsPriority = ApnsPriority.IMMEDIATELY
    expiration: int = Field(default_factory=lambda: int(time.time()) + 2592000)
    collapse_id: str | None = None

    def model_post_init(self, __context: Any) -> None:
        if self.identifier:
            try:
                _ = uuid.UUID(hex=self.identifier, version=4)
            except ValueError as e:
                raise ValueError(f"{self.identifier} is invalid format.") from e

    def make_headers(self) -> dict[str, str]:
        headers: dict[str, str | None] = {
            "apns-push-type": self.push_type.value,
            "apns-id": self.identifier,
            "apns-expiration": str(self.expiration),
            "apns-priority": str(self.priority.value),
            "apns-topic": self.topic,
            "apns-collapse-id": self.collapse_id,
            "user-agent": f"python-httpx2/{httpx2.__version__} {self.topic}",
        }
        attached_headers: dict[str, str] = {k: v for k, v in headers.items() if v is not None}
        return attached_headers


class LiveActivityApnsConfig(ApnsConfig):
    push_type: Literal[ApnsPushType.LIVEACTIVITY] = ApnsPushType.LIVEACTIVITY

    def model_post_init(self, __context: Any) -> None:
        if not self.topic.endswith(".push-type.liveactivity"):
            raise ValueError(f"topic must end with .push-type.liveactivity, but {self.topic}.")
        if self.priority == ApnsPriority.POWER_CONSIDERATIONS_OVER_ALL_OTHER_FACTORS:
            raise ValueError("priority must be BASED_ON_POWER or IMMEDIATELY.")
        super().model_post_init(__context)


class VoIPApnsConfig(ApnsConfig):
    push_type: Literal[ApnsPushType.VOIP] = ApnsPushType.VOIP

    def model_post_init(self, __context: Any) -> None:
        if not self.topic.endswith(".voip"):
            raise ValueError(f"topic must end with .voip, but {self.topic}.")
        super().model_post_init(__context)
