from pydantic import BaseModel, Field, model_validator
from enum import Enum
from typing import Any
from typing_extensions import Self


class TypeZone(str, Enum):
    """Zone types accepted in the map file.

    NORMAL costs 1 turn, PRIORITY costs 1 turn but is preferred,
    RESTRICTED costs 2 turns and BLOCKED cannot be entered.
    """

    NORMAL = "normal"
    PRIORITY = "priority"
    RESTRICTED = "restricted"
    BLOCKED = "blocked"


class MovimentCost(Enum):
    """Cost of entering a zone, used by the pathfinder to compare paths.

    These are search weights, not turns. Blocked zones have no cost
    because they are never entered.
    """

    NORMAL = 10
    PRIORITY = 9
    RESTRICTED = 20


class Hub(BaseModel):
    """A zone of the map.

    Attributes:
        name: Unique zone name.
        coord_x: X coordinate.
        coord_y: Y coordinate.
        type_zone: Zone type.
        max_drones: Maximum drones in the zone at the same time (>= 1).
        color: Color name used in the visual representation.
    """

    name: str
    coord_x: int
    coord_y: int
    type_zone: TypeZone
    max_drones: int = Field(ge=1)
    color: str


class Connection(BaseModel):
    """A bidirectional connection between two zones.

    Attributes:
        hub1: One end of the connection.
        hub2: The other end of the connection.
        max_link: Maximum drones using the connection at the same time.
    """

    hub1: Hub
    hub2: Hub
    max_link: int


class Drone(BaseModel):
    """A drone and its planned path.

    Attributes:
        id: Drone identifier, starting at 1.
        path: Planned path as (zone name, turn) pairs.
    """

    id: int
    path: list[tuple[str, int]] = Field(default_factory=list)


class Map(BaseModel):
    """A validated map, built from a parsed file.

    Attributes:
        number_drones: Number of drones.
        zones: All zones indexed by name.
        start_hub: Start zone.
        end_hub: End zone.
        connections: All connections of the map.
    """

    number_drones: int
    zones: dict[str, Hub]
    start_hub: Hub
    end_hub: Hub
    connections: list[Connection]

    @model_validator(mode="before")
    @classmethod
    def transform_data(cls, data: Any) -> dict[str, Any]:
        """Convert a Parse object into the fields of the model.

        The import is done inside the function to avoid a circular import
        with the parser module.

        Args:
            data: Object received by the model, expected to be a Parse.

        Returns:
            The fields of the map, or an empty dict if data is not a Parse.
        """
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
        """Check that start and end are usable and connected.

        Returns:
            The map itself, if valid.

        Raises:
            ParseError: If the start or end zone is blocked, or if there
                is no path between them.
        """

        def get_neighbor(connection: Connection, zone: str) -> Hub | None:
            """Return the other end of a connection, or None.

            Args:
                connection: Connection to check.
                zone: Name of one end of the connection.

            Returns:
                The zone on the other end, or None if zone is not part of
                the connection.
            """
            hub1: Hub = connection.hub1
            hub2: Hub = connection.hub2
            if zone == hub1.name:
                return hub2
            if zone == hub2.name:
                return hub1
            return None

        def find_path() -> bool:
            """Tell if the end zone is reachable from the start zone.

            Breadth-first search that ignores blocked zones.

            Returns:
                True if a path exists.
            """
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
    """Error raised when the map file or the map is invalid."""

    def __init__(self, message: str = "Unknown parse error") -> None:
        """Create the error.

        Args:
            message: Description of the problem.
        """
        super().__init__(message)
