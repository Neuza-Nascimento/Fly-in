from pydantic import BaseModel, Field
from enum import Enum
from typing import Optional


class TypeZone(str, Enum):
    NORMAL = "normal"
    PRIORITY = "priority"
    RESTRICTED = "restricted"
    BLOCKED = "blocked"


class Hub(BaseModel):
    name: str
    coord_x: int
    coord_y: int
    type_zone: TypeZone
    max_drones: int = Field(ge=1)
    color: Optional[str]


class Connection(BaseModel):
    hub1: Hub
    hub2: Hub
    max_link: int


class Map(BaseModel):
    number_drones: int
    zones: dict[str, Hub]
    start_hub: Hub
    end_hub: Hub
    conections: list[Connection]

    

class ParseError(Exception):
    def __init__(self, message: str = "Unknown parse error") -> None:
        super().__init__(message)

