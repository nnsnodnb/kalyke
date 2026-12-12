from pydantic import Field

from .base_model import BaseModel


class PayloadAlert(BaseModel):
    title: str | None = None
    subtitle: str | None = None
    body: str | None = None
    launch_image: str | None = Field(default=None, validation_alias="launch-image", serialization_alias="launch-image")
    title_loc_key: str | None = Field(
        default=None, validation_alias="title-loc-key", serialization_alias="title-loc-key"
    )
    title_loc_args: list[str] | None = Field(
        default=None, validation_alias="title-loc-args", serialization_alias="title-loc-args"
    )
    subtitle_loc_key: str | None = Field(
        default=None, validation_alias="subtitle-loc-key", serialization_alias="subtitle-loc-key"
    )
    subtitle_loc_args: list[str] | None = Field(
        default=None, validation_alias="subtitle-loc-args", serialization_alias="subtitle-loc-args"
    )
    action_loc_key: str | None = Field(
        default=None, validation_alias="action-loc-key", serialization_alias="action-loc-key"
    )
    loc_key: str | None = Field(default=None, validation_alias="loc-key", serialization_alias="loc-key")
    loc_args: list[str] | None = Field(default=None, validation_alias="loc-args", serialization_alias="loc-args")
