"""
basic_terms.py
"""
import pathlib
from dataclasses import dataclass
from enum import Enum, StrEnum, auto


class Calendar(StrEnum):
    """
    Calendar
    """
    GREGORIAN = "proleptic_gregorian"
    NOLEAP = "noleap"
    DAY360 = "360_day"


class Axis(Enum):
    """
    Axis type (spatial)
    """
    NIL = auto()
    LON = auto()
    LAT = auto()
    PLEVEL = auto()
    ALTITUDE = auto()
    DEPTH = auto()
    ALEVEL = auto()
    ALEVHALF = auto()
    OLEVEL = auto()
    OLEVHALF = auto()
    SITE = auto()
    MISC = auto()


class TimeAxis(Enum):
    """
    Axis type (temporal)
    """
    NIL = auto()
    MEAN = auto()
    POINT = auto()


class FreqUnits(Enum):
    """
    Units of the sampling frequency.
    """
    SEC = auto()
    MIN = auto()
    HOUR = auto()
    DAY = auto()
    MON = auto()
    YEAR = auto()


@dataclass(frozen=True)
class Frequency:
    """
    Sampling frequency.
    """
    value: int = 1
    units: FreqUnits = FreqUnits.MON


@dataclass(frozen=True)
class VarAxes:
    """
    Variable
    """
    x: Axis = Axis.LON
    y: Axis = Axis.LAT
    z: Axis = Axis.NIL
    t: TimeAxis = TimeAxis.MEAN


@dataclass(frozen=True)
class Date:
    year: int = 1850
    mon: int = 1
    day: int = 1

    def __str__(self):
        return f'{self.year:04}-{self.mon}-{self.day}'


@dataclass(frozen=True)
class Experiment:
    """
    Metadata for experiments
    """
    name: str = ""
    start: Date = Date()
    stop: Date = Date()
    num_runs: int = 1
    label: str = ""
    calendar: Calendar = Calendar.GREGORIAN


@dataclass(frozen=True)
class GridSize:
    x: int = 1
    y: int = 1
    z: int = 1
    label: str = ""
    resolution: str = ""


@dataclass(frozen=True)
class Variant:
    """
    Experiment variant
    """
    r: int = 1
    i: int = 1
    p: int = 1
    f: int = 1

    def __str__(self):
        return f'r{self.r}i{self.i}p{self.p}f{self.f}'


@dataclass
class Datafile:
    """
    Named datafile (a set of paths).

    `name`: the name of data
    `paths`: a set of paths
    """
    name: str = ""
    paths: tuple[pathlib.Path, ...] = ()
