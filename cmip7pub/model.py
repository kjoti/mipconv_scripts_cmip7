"""
model.py
"""
from . import cmip7_variable_name as vn
from .basic_terms import GridSize

if True:
    from .model_miroc7 import *
else:
    from .model_es3 import *


def _horizon_size(size: GridSize, hlabel: str) -> int:
    if hlabel == 'hxy':
        return size.x * size.y
    if hlabel == 'hy':
        return size.y
    if hlabel == 'hyb':
        return size.y * 3
    if hlabel == 'hs':
        return 126
    return 1


def _vertical_size(size: GridSize, vlabel: str) -> int:
    if vlabel in ('al', 'alh', 'ol', 'olh', 'sl'):
        return size.z

    fixed_size = {
        'h16': 16,
        'h40': 40,
        'p3':  3,
        'p5u': 5,
        'p6':  6,
        'p7c': 7,
        'p7h': 7,
        'p19': 19,
        'p39': 39,
    }
    return fixed_size.get(vlabel, 1)


def _frequency_size(freq: str) -> float:
    size = {
        '1hr': 365.25 * 24,
        '3hr': 365.25 * 8,
        '6hr': 365.25 * 4,
        'day': 365.25,
        'mon': 12.0,
        'yr':  1.0,
        'dec': 0.1,
    }
    return size.get(freq, 1.0)


def estimate_size_per_year(cmip7name: str) -> float:
    """
    Rough estimates of filesize per year (in mega byte).
    """
    realm, _, suffix, freq, _ = vn.decompose_cmip7_name(cmip7name)
    _, vlabel, hlabel, _ = suffix.split('-')

    hsize = _horizon_size(GRID_BY_REALM[realm], hlabel)
    vsize = _vertical_size(GRID_BY_REALM[realm], vlabel)
    freq  = _frequency_size(freq)
    compress_ratio = 0.5  # approx.

    return hsize * vsize * freq * 4 * compress_ratio * 1e-6
