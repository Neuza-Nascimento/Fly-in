from pydantic import BaseModel, Field, model_validator
from enum import Enum
from typing import Literal, Optional
from typing_extensions import Self
import re


class TypeZone(str, Enum):
    NORMAL = "normal"
    PRIORITY = "priority"
    RESTRICTED = "restricted"
    BLOCKED = "blocked"


class Hub(BaseModel):
    name: str
    coord_x: int
    coord_y: int
    type: TypeZone
    max_drones: int = Field(ge=1)
    color: Optional[str]


class Connection(BaseModel):
    hub1: Hub
    hub2: Hub
    max_link: int


class ParseError(Exception):
    def __init__(self, message: str = "Unknown parse error") -> None:
        super().__init__(message)


class Parse:
    def __init__(self, name: str) -> None:
        self.name_file: str = name
        self.number_drones = 0
        self.zones: dict[str, Hub] = {}
        self.start_hub: Hub = None
        self.end_hub: Hub = None
        self.conections: list[Connection] = []
        self.duplicated_connections: list[tuple[str, str]] = []

    @staticmethod
    def _open_file(name: str) -> str:
        try:
            with open(name, "r", encoding="utf-8") as file:
                content: str = file.read()
                return content
        except FileNotFoundError:
            raise FileNotFoundError(f"File {name} not found")
        except PermissionError:
            raise PermissionError(f"File {name} does not have permission")

    def parse(self) -> None:
        try:
            file: str = self._open_file(self.name_file)

            lines: list[str] = file.splitlines()
            lines_filtered = [
                clean_line
                for line in lines
                if line is not None and (clean_line := line.strip()) and not
                clean_line.startswith("#")
            ]

            if lines_filtered[0].startswith("nb_drones:"):
                self._parse_drones(lines_filtered[0])
            else:
                raise ParseError("nb_drones must be the first declaration.")

            for i, line in enumerate(lines_filtered[1:]):
                if (line.startswith("start_hub:") or line.startswith("hub:")
                        or line.startswith("end_hub:")):
                    self._parse_line(line, self._parse_hub, i)
                elif line.startswith("connection:"):
                    self._parse_line(line, self._parse_conecction, i)
                else:
                    raise ParseError(f"Error Syntax: line {i} invalid: {line}")
            self._verify_map()
        except ParseError as e:
            raise ParseError(e)
        except FileNotFoundError:
            raise FileNotFoundError(f"File {self.name_file} not found")

    def _parse_line(self, line: str, func: callable, n: int) -> None:
        meta_filter = re.search(r'\[(.*?)\]', line)
        meta_str = meta_filter.group(1) if meta_filter else ""
        meta_dict = self._parse_metadata(meta_str)
        base_line: str = re.sub(r'\[.*?\]\s*', '', line).strip()
        func(base_line, meta_dict, n)

    def _parse_metadata(self, metadata: str) -> dict:
        if not metadata:
            return {}
        meta_dict = {}
        for i in metadata.split():
            if '=' in i:
                key, value = i.split("=", 1)
                meta_dict[key] = value
            else:
                raise ParseError("Error syntax: must be '[key=value]'")
        return meta_dict

    def _parse_drones(self, content: str) -> None:
        try:
            self.number_drones = int(content.split(":")[1].strip())
        except ValueError:
            raise ParseError("Invalid nb_drones format.")
        if self.number_drones <= 0:
            raise ParseError("Number drones must be positive")

    def _parse_hub(self, data: str, metadata: dict, line: int) -> None:
        content: list[str] = data.split(" ")
        if len(content) != 4:
            raise ParseError(f"Error in line {line}: format invalid")

        type_hub = content[0]
        name_zone = content[1]

        if '-' in name_zone:
            raise ParseError(f"Error in line {line}: hifen is forbidden")

        if name_zone in self.zones:
            raise ParseError(f"Error in line {line}: zone"
                             "'{name_zone}' exists")

        try:
            posx, posy = int(content[2]), int(content[3])
        except ValueError:
            raise ParseError(f"Error in line {line}: coordenates must be int")

        max_drones_str = metadata.get("max_drones")
        max_drones = 1
        if max_drones_str:
            try:
                max_drones = int(max_drones_str)
            except ValueError:
                raise ParseError(
                    f"Error in line {line}: max_drones must be int")

        if max_drones < 1:
            raise ParseError(
                f"Error in line {line}: max_drones must be positive")

        if type_hub in ("start_hub:", "end_hub:"):
            max_drones: int = self.number_drones

        type_zone = metadata.get("zone", "normal")

        if type_zone not in {item.value for item in TypeZone}:
            raise ParseError(f"Error in line {line}: invalid type zone")

        color_zone = metadata.get("color", "black")
        zone = Hub(
            name=name_zone,
            coord_x=posx,
            coord_y=posy,
            type=type_zone,
            max_drones=max_drones,
            color=color_zone
        )
        self.zones[name_zone] = zone

        if type_hub == "start_hub:":
            if self.start_hub:
                raise ParseError(f"Error in line {line}: "
                                 "there only needs to be one start_hub")
            self.start_hub = zone
        elif type_hub == "end_hub:":
            if self.end_hub:
                raise ParseError(f"Error in line {line}: "
                                 "there only needs to be one end_hub")
            self.end_hub = zone

    def _parse_conecction(self, data: str, metadata: dict, line: int) -> None:
        content: list[str] = data.split()
        if len(content) != 2:
            raise ParseError(f"Error in line {line}: format invalid")

        try:
            connection: str = content[1]
            z1, z2 = connection.split("-", 1)
        except ValueError:
            raise ParseError(f"Error in line {line}: connection invalid")

        if z1 not in self.zones or z2 not in self.zones:
            raise ParseError(f"Error in line {line}: zone "
                             f"'{z1}' or '{z2}' not exits")

        if z1 == z2:
            raise ParseError(f"Error in line {line}:"
                             "The connection must have two different zones.")

        pair: tuple[str, str] = tuple(sorted((z1, z2)))
        if pair in self.duplicated_connections:
            raise ParseError(f"Error in line {line}: connection duplicated")
        self.duplicated_connections.append(pair)

        connection = Connection(
            hub1=self.zones[z1],
            hub2=self.zones[z2],
            max_link=int(metadata.get("max_link_capacity", 1))
        )
        self.conections.append(connection)

    def _verify_map(self) -> None:
        if self.end_hub is None:
            raise ParseError("Must be a end zone.")
        if self.start_hub is None:
            raise ParseError("Must be a start zone.")
