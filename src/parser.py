from models import Hub, TypeZone, Connection, ParseError
from typing import Callable
import re


class Parse:
    """Parse a map file into zones and connections.

    Attributes:
        name_file: Path of the map file.
        number_drones: Number of drones declared by ``nb_drones``.
        zones: Zones indexed by their unique name.
        start_hub: Start zone, or None if not yet parsed.
        end_hub: End zone, or None if not yet parsed.
        conections: Connections between zones.
        duplicated_connections: Sorted name pairs already seen, used to
            detect duplicated connections.
    """

    def __init__(self, name: str) -> None:
        """Initialise an empty parser.

        Args:
            name: Path of the map file to parse.
        """
        self.name_file: str = name
        self.number_drones = 0
        self.zones: dict[str, Hub] = {}
        self.start_hub: Hub | None = None
        self.end_hub: Hub | None = None
        self.conections: list[Connection] = []
        self.duplicated_connections: list[tuple[str, str]] = []

    @staticmethod
    def _open_file(name: str) -> str:
        """Read the whole content of a file.

        Args:
            name: Path of the file.

        Returns:
            The file content.

        Raises:
            FileNotFoundError: If the file does not exist.
            PermissionError: If the file cannot be read.
        """
        try:
            with open(name, "r", encoding="utf-8") as file:
                content: str = file.read()
                return content
        except FileNotFoundError:
            raise FileNotFoundError(f"File {name} not found")
        except PermissionError:
            raise PermissionError(f"File {name} does not have permission")

    def parse(self) -> None:
        """Parse the map file and fill the parser attributes.

        Empty lines and comments are ignored, but the original line
        numbers are kept for error messages.

        Raises:
            ParseError: If the file content is invalid.
            FileNotFoundError: If the file does not exist.
            PermissionError: If the file cannot be read.
        """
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
            raise ParseError(e)
        except FileNotFoundError:
            raise FileNotFoundError(f"File {self.name_file} not found")

    def _parse_line(
            self, line: str,
            func: Callable[[str, dict[str, str], int], None],
            n: int, meta_keys: tuple[str, ...]) -> None:
        """Split a line into data and metadata, then dispatch it.

        Args:
            line: Declaration without surrounding whitespace.
            func: Method that parses this kind of declaration.
            n: Line number in the file.
            meta_keys: Metadata keys allowed for this declaration.

        Raises:
            ParseError: If the metadata or the declaration is invalid.
        """
        meta_filter = re.search(r'\[(.*?)\]', line)
        meta_str = meta_filter.group(1) if meta_filter else ""
        meta_dict = self._parse_metadata(meta_str, n, meta_keys)
        base_line: str = re.sub(r'\[.*?\]\s*', '', line).strip()
        func(base_line, meta_dict, n)

    def _parse_metadata(self, metadata: str, line: int,
                        keys: tuple[str, ...]) -> dict[str, str]:
        """Convert the text inside brackets into a dictionary.

        Args:
            metadata: Space-separated ``key=value`` items.
            line: Line number in the file.
            keys: Allowed keys.

        Returns:
            The metadata values indexed by key.

        Raises:
            ParseError: If an item is malformed, unknown or duplicated.
        """
        if not metadata:
            return {}
        meta_dict: dict[str, str] = {}
        for i in metadata.split():
            if '=' in i:
                key, value = i.split("=", 1)
                if key in meta_dict:
                    raise ParseError(f"Error in line {line}: "
                                     f"duplicate metadata key '{key}'")
                if not value:
                    raise ParseError(f"Error in line {line}: "
                                     f"Missing value for metadata key '{key}'")
                if key not in keys:
                    raise ParseError(f"Error in line {line}: "
                                     f"Unknown metadata key '{key}'")

                meta_dict[key] = value
            else:
                raise ParseError("Error syntax: must be '[key=value]'")
        return meta_dict

    def _parse_drones(self, content: str, line: int) -> None:
        """Parse the ``nb_drones`` declaration.

        Args:
            content: The declaration line.
            line: Line number in the file.

        Raises:
            ParseError: If the value is not a positive integer.
        """
        try:
            self.number_drones = int(content.split(":")[1].strip())
        except ValueError:
            raise ParseError(f"line {line}: Invalid nb_drones format.")
        if self.number_drones <= 0:
            raise ParseError(f"line {line}: Number drones must be positive")

    def _parse_hub(self, data: str, metadata: dict[str, str], line: int
                   ) -> None:
        """Parse a zone declaration and register the zone.

        Args:
            data: Declaration without metadata (type, name, x, y).
            metadata: Zone metadata.
            line: Line number in the file.

        Raises:
            ParseError: If any field is invalid, the name is repeated, or
                there is more than one start or end zone.
        """
        content: list[str] = data.split(" ")
        if len(content) != 4:
            raise ParseError(f"Error in line {line}: format invalid")

        type_hub: str = content[0]
        name: str = content[1]

        if '-' in name:
            raise ParseError(f"Error in line {line}: hifen is forbidden")

        if name in self.zones:
            raise ParseError(f"Error in line {line}: zone "
                             f"'{name}' exists")

        try:
            coord_x, coord_y = int(content[2]), int(content[3])
        except ValueError:
            raise ParseError(f"Error in line {line}: coordenates must be int")

        max_drones: int = 1
        max_drones_str = metadata.get("max_drones")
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
            max_drones = self.number_drones

        try:
            type_zone = TypeZone(metadata.get("zone", "normal"))
        except ValueError:
            raise ParseError(f"Error in line {line}: invalid type zone")

        zone = Hub(
            name=name,
            coord_x=coord_x,
            coord_y=coord_y,
            max_drones=max_drones,
            type_zone=type_zone,
            color=metadata.get("color", "white"),
        )
        self.zones[name] = zone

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

    def _parse_conecction(self, data: str, metadata: dict[str, str],
                          line: int) -> None:
        """Parse a connection declaration and register it.

        Args:
            data: Declaration without metadata.
            metadata: Connection metadata.
            line: Line number in the file.

        Raises:
            ParseError: If the format is invalid, a zone is unknown, or the
                connection is duplicated or links a zone to itself.
        """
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
                             f"'{z1}' or '{z2}' not exit")

        if z1 == z2:
            raise ParseError(f"Error in line {line}:"
                             "The connection must have two different zones.")

        a, b = sorted((z1, z2))
        pair: tuple[str, str] = (a, b)
        if pair in self.duplicated_connections:
            raise ParseError(f"Error in line {line}: connection duplicated")
        self.duplicated_connections.append(pair)
        
        try:
            max_link = int(metadata.get("max_link_capacity", 1))
        except ValueError:
            raise ParseError(f"Error in line {line}: max_link_capacity must be" 
                             " int")
        if max_link < 1:
            raise ParseError(
                f"Error in line {line}: max_link_capacity must be positive")

        connection = Connection(
            hub1=self.zones[z1],
            hub2=self.zones[z2],
            max_link=max_link
        )
        self.conections.append(connection)

    def _verify_map(self) -> None:
        """Check that the map has a start and an end zone.

        Raises:
            ParseError: If either zone is missing.
        """
        if self.end_hub is None:
            raise ParseError("Must be a end zone.")
        if self.start_hub is None:
            raise ParseError("Must be a start zone.")
