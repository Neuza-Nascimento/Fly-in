from pydantic import BaseModel, Field, model_validator
from enum import Enum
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
    is_start_end: bool


class ParseError(Exception):
    def __init__(self, message: str = "Unknown parse error") -> None:
        super().__init__(message)


class Parse:
    def __init__(self, name: str) -> None:
        self.name: str = name
        self.number_drones = 0
        self.zones: list[Hub] = []
        self.start_hub = None
        self.end_hub = None
        self.conections: list[tuple[str, str, int]] = []
        self.drones: list[dict[str, list[str]]] = []

    @staticmethod
    def _open_file(name: str) -> str:
        try:
            with open(name, "r", encoding="utf-8") as file:
                content: str = file.read()
                return content
        except FileNotFoundError as e:
            raise FileNotFoundError(e)

    def _parse_hub(self, data: str) -> None:
        content: list[str] = data.split(" ")
        if len(content) != 5:
            raise ParseError("Error parsing line hub, usage: hub: name "
                             "posX posY [color=color]")
        try:
            name = content[1]
            posx, posy = int(content[2]), int(content[3])

        except ValueError

        
    def parse(self) -> None:
        file: str = self._open_file(self.name)

        # checker: dict[str, Callable[[str], Any]] = {
        #     "WIDTH": check_width,
        #     "HEIGHT": check_height,
        #     "ENTRY": check_entry,
        #     "EXIT": check_exit,
        #     "OUTPUT_FILE": check_file,
        #     "PERFECT": check_perfect,
        #     "SEED": check_seed,
        #     "ALGORITHM": check_algo,
        # }

        for line in file:
            line.strip()
            if line.startswith("#", ""):
                continue
            elif line.startswith("nb_drones:")
            elif line.startswith("start_hub:"):
                pass
            elif line.startswith("hub:"):
                pass
            elif line.startswith("end_hub:"):
                pass
            elif line.startswith("connection:"):
                pass
            else:
                raise ParseError(f"Map format invalid - line {line} invalid.")
