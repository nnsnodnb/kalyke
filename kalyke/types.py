from datetime import datetime
from typing import Annotated

from pydantic import PlainSerializer

IntBool = Annotated[bool, PlainSerializer(int, return_type=int)]
UnixTimestamp = Annotated[datetime, PlainSerializer(lambda v: int(v.timestamp()), return_type=int)]
