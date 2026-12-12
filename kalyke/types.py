from typing import Annotated

from pydantic import PlainSerializer

IntBool = Annotated[bool, PlainSerializer(int, return_type=int)]
