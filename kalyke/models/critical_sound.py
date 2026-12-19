from typing import Any

from pydantic import BaseModel, ConfigDict

from ..exceptions import VolumeOutOfRangeException
from ..types import IntBool


class CriticalSound(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    critical: IntBool
    volume: float
    name: str | None = None

    def model_post_init(self, context: Any, /) -> None:
        if 0.0 <= self.volume <= 1.0:
            pass
        else:
            raise VolumeOutOfRangeException(volume=self.volume)
