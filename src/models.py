from pydantic import BaseModel, Field, model_validator
from enum import Enum
from typing import Optional, Any
from typing_extensions import Self


class TypeZone(str, Enum):
    NORMAL = "normal"
    PRIORITY = "priority"
    RESTRICTED = "restricted"
    BLOCKED = "blocked"


class MovimentCost(Enum):
    NORMAL = 9
    PRIORITY = 10
    RESTRICTED = 20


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


class Drone(BaseModel):
    id: int
    path: list[tuple[str, int]] = Field(default_factory=list)


class Map(BaseModel):
    number_drones: int
    zones: dict[str, Hub]
    start_hub: Hub
    end_hub: Hub
    connections: list[Connection]

    @model_validator(mode="before")
    @classmethod
    def transform_data(cls, data: Any) -> dict[str, Any]:
        from parser import Parse

        if isinstance(data, Parse):
            return {
                "number_drones": data.number_drones,
                "zones": data.zones,
                "start_hub": data.start_hub,
                "end_hub": data.end_hub,
                "connections": data.conections,
            }
        return {}

    @model_validator(mode="after")
    def validate_map(self) -> Self:

        def get_neighbor(connection: Connection, zone: str) -> Hub | None:
            hub1: Hub = connection.hub1
            hub2: Hub = connection.hub2
            if zone == hub1.name:
                return hub2
            if zone == hub2.name:
                return hub1
            return None

        def find_path() -> bool:
            zones_visted: list[Hub] = [self.start_hub]
            next_zones: list[Hub] = [self.start_hub]

            while next_zones:
                zone: Hub = next_zones.pop(0)

                if zone == self.end_hub:
                    return True

                for connection in self.connections:
                    neighbor: Hub | None = get_neighbor(connection, zone.name)

                    if neighbor and neighbor not in zones_visted:
                        if neighbor.type_zone != TypeZone.BLOCKED:
                            zones_visted.append(neighbor)
                            next_zones.append(neighbor)

            return False

        if (self.end_hub.type_zone == TypeZone.BLOCKED
                or self.start_hub.type_zone == TypeZone.BLOCKED):
            raise ParseError("Start_hub and end_hub cannot be blocked zones")

        if find_path() is False:
            raise ParseError("There must be a path")

        return self


class ParseError(Exception):
    def __init__(self, message: str = "Unknown parse error") -> None:
        super().__init__(message)
