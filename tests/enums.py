from enum import IntFlag, StrEnum


class Color(StrEnum):
    RED = "red"
    BLUE = "blue"


class Permission(IntFlag):
    READ = 1
    WRITE = 2
