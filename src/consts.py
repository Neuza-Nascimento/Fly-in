from enum import Enum


class Colors(Enum):

    RED = "\033[91m"
    GREEN = "\033[92m"
    BLUE = "\033[34m"
    YELLOW = "\033[93m"
    ORANGE = "\033[38;5;208m"
    CYAN = "\033[96m"
    PURPLE = "\033[35m"
    MAGENTA = "\033[35m"
    BROWN = "\033[38;5;94m"
    LIME = "\033[38;5;118m"
    GOLD = "\033[38;5;220m"
    BLACK = "\033[30m"
    MAROON = "\033[38;5;52m"
    DARKRED = "\033[38;5;88m"
    VIOLET = "\033[38;5;129m"
    CRIMSON = "\033[38;5;161m"
    RAINBOW = "\033[90m"
    WHITE = "\033[0m"
    END = "\033[0m"
    DEFAULT = "\033[0m"
