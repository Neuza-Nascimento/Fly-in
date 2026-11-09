from pydantic import BaseModel, Field, model_validator
from enum import Enum
from datetime import datetime
from typing import Optional
from typing_extensions import Self


class TypeDrones(str, Enum):
    NORMAL = "normal"
    PRIORITY = "priority"
    RESTRICTED = "restricted"
    BLOCKED = "blocked"


class Hub(BaseModel):
    name: str
    coordenates: tuple[int, int]
    type: TypeDrones
    max_drones: int = Field(ge=0)
    color: Optional[str]


class Parse:
    def __init__(self):
        self.number_drones = 0
        self.zones: list[Hub] = []
        self.start_hub = None
        self.end_hub = None
        self.conections: list[tuple[str, str, int]] = []
        self.drones: list[dict[str, list[str]]] = []

    

    def open_file(name: str) -> None:
        try:
            with open(name, "r") as file:
                name = file.read()
        except (FileNotFoundError) as e:
            return e

