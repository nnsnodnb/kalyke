from collections.abc import Callable
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.main import IncEx


class PayloadAlert(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)

    title: str | None = None
    subtitle: str | None = None
    body: str | None = None
    launch_image: str | None = Field(default=None, alias="launch-image")
    title_loc_key: str | None = Field(default=None, alias="title-loc-key")
    title_loc_args: list[str] | None = Field(default=None, alias="title-loc-args")
    subtitle_loc_key: str | None = Field(default=None, alias="subtitle-loc-key")
    subtitle_loc_args: list[str] | None = Field(default=None, alias="subtitle-loc-args")
    action_loc_key: str | None = Field(default=None, alias="action-loc-key")
    loc_key: str | None = Field(default=None, alias="loc-key")
    loc_args: list[str] | None = Field(default=None, alias="loc-args")

    def dict(self, **kwargs: Any) -> dict[str, str | list[str]]:
        if kwargs:
            raise TypeError("PayloadAlert.dict() does not accept serialization options.")
        alert: dict[str, str | list[str] | None] = {
            "title": self.title,
            "subtitle": self.subtitle,
            "body": self.body,
            "launch-image": self.launch_image,
            "title-loc-key": self.title_loc_key,
            "title-loc-args": self.title_loc_args,
            "subtitle-loc-key": self.subtitle_loc_key,
            "subtitle-loc-args": self.subtitle_loc_args,
            "action-loc-key": self.action_loc_key,
            "loc-key": self.loc_key,
            "loc-args": self.loc_args,
        }
        attached_alert: dict[str, str | list[str]] = {k: v for k, v in alert.items() if v is not None}
        return attached_alert

    def model_dump(
        self,
        *,
        mode: Literal['json', 'python'] | str = 'python',
        include: IncEx | None = None,
        exclude: IncEx | None = None,
        context: Any | None = None,
        by_alias: bool | None = None,
        exclude_unset: bool = False,
        exclude_defaults: bool = False,
        exclude_none: bool = False,
        exclude_computed_fields: bool = False,
        round_trip: bool = False,
        warnings: bool | Literal['none', 'warn', 'error'] = True,
        fallback: Callable[[Any], Any] | None = None,
        serialize_as_any: bool = False,
        polymorphic_serialization: bool | None = None,
    ) -> dict[str, Any]:
        pass
