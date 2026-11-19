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


class Conection(BaseModel):
    hub1: Hub
    hub2: Hub
    max_link: int


class ParseError(Exception):
    def __init__(self, message: str = "Unknown parse error") -> None:
        super().__init__(message)


class Parse:
    def __init__(self, name: str) -> None:
        self.name: str = name
        self.number_drones = 0
        self.zones: dict[str, Hub] = []
        self.start_hub: Hub = None
        self.end_hub: Hub = None
        self.conections: list[Conection] = []


    @staticmethod
    def _open_file(name: str) -> str:
        try:
            with open(name, "r", encoding="utf-8") as file:
                content: str = file.read()
                return content
        except FileNotFoundError as e:
            raise FileNotFoundError(e)

    def parse(self) -> None:
        try:
            file: str = self._open_file(self.name)

            lines: list[str] = file.splitlines()
            frist: str = ""

            for line in lines:
                clean: str = line.split("#")[0].strip()

                if clean:
                    frist = clean
                    break

            if frist.startswith("nb_drones:"):
                self._parse_drones(frist)
            else:
                raise ParseError("nb_drones must be the first declaration.")

            for i, line in enumerate(lines):
                line.strip()
                if line.startswith("#", "\n"):
                    continue
                elif (line.startswith("start_hub:") or line.startswith("hub:")
                      or line.startswith("end_hub:")):
                    self._parse_line(line, self._parse_hub(), i)
                elif line.startswith("connection:"):
                    self._parse_line(line, self._parse_conecction())
                else:
                    raise ParseError(f"Error Syntax: line {i} invalid: {line}")
        except ParseError as e:
            raise ParseError(e)
        except FileNotFoundError:
            raise ParseError(f"File {self.name} not found")

    def _parse_line(self, line: str, func: callable, n: int) -> None:
        meta_filter = re.search(r'\[(.*?)\]', line)
        meta_str = meta_filter.group(1) if meta_filter else ""
        meta_dict = self._parse_metadata(meta_str)
        base_line = re.sub(r'\s*\[.*?\]\s*', '', line).strip()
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

    def _parse_hub(self, data: str, metadata: dict, line: int) -> None:
        content: list[str] = data.split(" ")
        if len(content) != 4:
            raise ParseError(f"{line}: format invalid")

        type_hub = content[0]
        name_zone = content[1]

        if '-' in name_zone:
            raise ParseError(f"Error in line {line}: hifen is forbidden")

        if name_zone in self.zones:
            raise ParseError(f"Error in line {line}: zone {name_zone} exists")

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
                raise ParseError(f"Error in line {line}: max_drones must be int")

        if max_drones < 1:
            raise ParseError(f"Error in line {line}: max_drones must be positive")

        if type_hub in ("start_hub:", "end_hub:"):
            max_drones: int = self.number_drones

        type_zone = metadata.get("zone", "normal")
        if type_zone not in TypeZone:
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

        if type_hub == "start-hub":
            if self.start_hub:
                raise ParseError(f"Error in line {line}: only one start_hub")
            self.start_hub = zone
        elif type_hub == "end-hub":
            if self.end_hub:
                raise ParseError(f"Error in line {line}: only one end_hub")
            self.end_hub = zone

    def _parse_conecction(self, data: str, metadata: dict, line: int) -> None:
        content = data.split()
        if len(content) != 2:
            raise ParseError(f"Error in line {line}: format invalid")
        try:
            connection = content[1]
            z1, z2 = connection.split("-", 1)
        except ValueError:
            raise ParseError(f"Error in line {line}: connection invalid")
        if z1 not in self.zones or z2 not in self.zones:
            raise ParseError(f"Error in line {line}: zone not exits")
        pair: tuple[str, str] = tuple(sorted((z1, z2)))
        

        
        
        




        

  
