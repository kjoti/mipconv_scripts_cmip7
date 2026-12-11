"""
model_es3.py -- Meta-data about MIROC-ES3
"""
from .basic_terms import GridSize

#
# GridSize(Nx, Ny, Nz, grid_label, nominal_resolution)
#
# `GridSize` is also used to determine the batch size.
#
_GRID_T85ATM = GridSize(256, 128, 40, "g123", "250 km")
_GRID_T85LND = GridSize(256, 128, 6,  "g123", "250 km")
_GRID_T85SFC = GridSize(256, 128, 1,  "g123", "250 km")
_GRID_MED52  = GridSize(360, 256, 63, "g124", "100 km")
_GRID_SEAICE = GridSize(360, 256, 5,  "g124", "100 km")

#
# Mapping: `realm` to Grid
#
GRID_BY_REALM = {
    'aerosol':   _GRID_T85ATM,
    'atmos':     _GRID_T85ATM,
    'atmosChem': _GRID_T85ATM,
    'land':      _GRID_T85LND,
    'landIce':   _GRID_T85SFC,
    'ocean':     _GRID_MED52,
    'ocnBgchem': _GRID_MED52,
    'seaIce':    _GRID_SEAICE,
}

#
# Global attributes depending on the model.
#
ATTRIBUTES = {
    'institution_id': 'MIROC',
    'source_id': 'MIROC-ES3',
}
