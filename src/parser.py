from models import Hub, TypeZone, Connection, ParseError
from typing import Callable
import re


class Parse:
    def __init__(self, name: str) -> None:
        self.name_file: str = name
        self.number_drones = 0
        self.zones: dict[str, Hub] = {}
        self.start_hub: Hub | None = None
        self.end_hub: Hub | None = None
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

            numbered: list[tuple[int, str]] = []
            for num, raw in enumerate(file.splitlines(), start=1):
                text = raw.strip()
                if text and not text.startswith("#"):
                    numbered.append((num, text))

            if not numbered:
                raise ParseError("Empty file or one containing only comments")

            if numbered[0][1].startswith("nb_drones:"):
                self._parse_drones(numbered[0][1], numbered[0][0])
            else:
                raise ParseError("nb_drones must be the first declaration.")

            for i, line in numbered[1:]:
                if (line.startswith("start_hub:") or line.startswith("hub:")
                        or line.startswith("end_hub:")):
                    self._parse_line(line, self._parse_hub, i,
                                     ("color", "max_drones", "zone"))
                elif line.startswith("connection:"):
                    self._parse_line(line, self._parse_conecction, i,
                                     ("max_link_capacity",))
                else:
                    raise ParseError(f"Error Syntax: line {i} invalid: {line}")

            self._verify_map()
        except ParseError as e:
            raise ParseError(f'Error {e}')
        except FileNotFoundError:
            raise FileNotFoundError(f"File {self.name_file} not found")

    def _parse_line(self, line: str, func: Callable, n: int,
                    meta_keys: tuple) -> None:
        meta_filter = re.search(r'\[(.*?)\]', line)
        meta_str = meta_filter.group(1) if meta_filter else ""
        meta_dict = self._parse_metadata(meta_str, n, meta_keys)
        base_line: str = re.sub(r'\[.*?\]\s*', '', line).strip()
        func(base_line, meta_dict, n)

    def _parse_metadata(self, metadata: str, line: int, keys: tuple) -> dict:
        if not metadata:
            return {}
        meta_dict = {}
        for i in metadata.split():
            if '=' in i:
                key, value = i.split("=", 1)
                if key in meta_dict:
                    raise ParseError(f"Error in line {line}: "
                                     f"duplicate metadata key '{key}'")
                if not value:
                    raise ParseError(f"Error in line {line}: "
                                     "Missing value for metadata key '{key}'")
                if key not in keys:
                    raise ParseError(f"Error in line {line}: "
                                     f"Unknown metadata key '{key}'")

                meta_dict[key] = value
            else:
                raise ParseError("Error syntax: must be '[key=value]'")
        return meta_dict

    def _parse_drones(self, content: str, line: int) -> None:
        try:
            self.number_drones = int(content.split(":")[1].strip())
        except ValueError:
            raise ParseError(f"line {line}: Invalid nb_drones format.")
        if self.number_drones <= 0:
            raise ParseError(f"line {line}: Number drones must be positive")

    def _parse_hub(self, data: str, metadata: dict, line: int) -> None:
        content: list[str] = data.split(" ")
        if len(content) != 4:
            raise ParseError(f"Error in line {line}: format invalid")

        hub: dict = {}
        type_hub: str = content[0]
        hub["name"] = content[1]

        if '-' in hub["name"]:
            raise ParseError(f"Error in line {line}: hifen is forbidden")

        if hub["name"] in self.zones:
            raise ParseError(f"Error in line {line}: zone"
                             "'{name_zone}' exists")

        try:
            hub["coord_x"], hub["coord_y"] = int(content[2]), int(content[3])
        except ValueError:
            raise ParseError(f"Error in line {line}: coordenates must be int")

        max_drones_str = metadata.get("max_drones")
        hub["max_drones"] = 1
        if max_drones_str:
            try:
                hub["max_drones"] = int(max_drones_str)
            except ValueError:
                raise ParseError(
                    f"Error in line {line}: max_drones must be int")

        if hub["max_drones"] < 1:
            raise ParseError(
                f"Error in line {line}: max_drones must be positive")

        if type_hub in ("start_hub:", "end_hub:"):
            hub["max_drones"] = self.number_drones

        hub["type_zone"] = metadata.get("zone", "normal")

        if hub["type_zone"]not in {item.value for item in TypeZone}:
            raise ParseError(f"Error in line {line}: invalid type zone")

        hub["color"] = metadata.get("color", "black")
        zone = Hub(
           **hub
        )
        self.zones[hub["name"]] = zone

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
            res: str = content[1]
            z1, z2 = res.split("-", 1)
        except ValueError:
            raise ParseError(f"Error in line {line}: connection invalid")

        if z1 not in self.zones or z2 not in self.zones:
            raise ParseError(f"Error in line {line}: zone "
                             f"'{z1}' or '{z2}' not exits")

        if z1 == z2:
            raise ParseError(f"Error in line {line}:"
                             "The connection must have two different zones.")

        a, b = sorted((z1, z2))
        pair: tuple[str, str] = (a, b)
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
