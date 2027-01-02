"""
experiment_miroc7.py -- Experiments performed by MIROC7
"""
from .basic_terms import Date, Experiment, Variant

__all__ = [
    'BRANCH_TIME_IN_PARENT',
    'EXPERIMENTS',
    'RUN_VARIANTS',
    'subdirs',
]

# Aliases
Exp = Experiment
D = Date

#
# The list of experiments:
# * experiment id
# * start date (including)
# * stop date (excluding)
# * the number of the runs
# * string format for each run
#
EXPERIMENTS = [
    # CMIP
    Exp('piControl-spinup',  D(181),  D(2601), 1,  'run001'),
    Exp('piControl',         D(2601), D(3101), 1,  'run001'),
    Exp('1pctCO2',           D(2801), D(2951), 1,  'run001'),
    Exp('abrupt-4xCO2',      D(2801), D(3101), 1,  'run001'),
    Exp('historical',        D(1850), D(2022), 16, 'run{:03}'),
    Exp('amip',              D(1979), D(2022), 10, 'run{:03}'),
    # ScenarioMIP
    Exp('scen7-h',           D(2022), D(2101), 3,  'run{:03}'),
    Exp('scen7-hl',          D(2022), D(2101), 3,  'run{:03}'),
    Exp('scen7-m',           D(2022), D(2101), 3,  'run{:03}'),
    Exp('scen7-ml',          D(2022), D(2101), 3,  'run{:03}'),
    Exp('scen7-ln',          D(2022), D(2101), 3,  'run{:03}'),
    Exp('scen7-vl',          D(2022), D(2101), 3,  'run{:03}'),
    # DAMIP
    Exp('hist-GHG',          D(1850), D(2036), 3,  'run{:03}'),
    Exp('hist-aer',          D(1850), D(2036), 3,  'run{:03}'),
    Exp('hist-nat',          D(1850), D(2036), 3,  'run{:03}'),
    Exp('scen7-m-GHG',       D(2036), D(2101), 3,  'run{:03}'),
    Exp('scen7-m-aer',       D(2036), D(2101), 3,  'run{:03}'),
    # CMIP
    Exp('piClim-control',    D(1850), D(1880), 1,  'run{:03}'),
    Exp('piClim-4xCO2',      D(1850), D(1880), 1,  'run{:03}'),
    Exp('piClim-anthro',     D(1850), D(1880), 1,  'run{:03}'),
    # RFMIP
    Exp('piClim-ghg',        D(1850), D(1880), 1,  'run{:03}'),
    Exp('piClim-aer',        D(1850), D(1880), 1,  'run{:03}'),
    Exp('piClim-lu',         D(1850), D(1880), 1,  'run{:03}'),
    Exp('piClim-histall',    D(1850), D(2101), 1,  'run{:03}'),
    Exp('piClim-histaer',    D(1850), D(2101), 1,  'run{:03}'),
    # PMIP
    Exp('abrupt-127k',       D(2901), D(3001), 1,  'run{:03}'),
]

#
# Branch times in the parent
#
BRANCH_TIME_IN_PARENT = {
    'piControl': [     # branch off from piControl-spinup
        D(2601),
    ],
    '1pctCO2': [       # branch off from piControl
        D(2801),
    ],
    'abrupt-4xCO2': [  # branch off from piControl
        D(2801),
    ],
    'historical': [    # branch off from piControl
        D(2801), D(2821), D(2841), D(2861), D(2881),
        D(2901), D(2921), D(2941), D(2961), D(2981),
        D(3001), D(3021), D(3041), D(3061), D(3081),
    ],
    'hist-GHG': [      # branch off from piControl
        D(2801), D(2821), D(2841),
    ],
    'hist-aer': [      # branch off from piControl
        D(2801), D(2821), D(2841),
    ],
    'hist-nat': [      # branch off from piControl
        D(2801), D(2821), D(2841),
    ],
    'abrupt-127k': [   # branch off from piControl
        D(2901),
    ],
}

#
# Map from the `run number` to Variant.
#
# RUN_VARIANTS = {
#     'historical': [
#         *[Variant(r,1,1,1) for r in range(1, 11)],
#         *[Variant(r,1,1,2) for r in range(1, 21)],
#     ],
# }
RUN_VARIANTS = {
}


def subdirs(expt: Experiment, run_no: int) -> list[str]:
    """
    Return sub-directories for the experiment (MIROC7).
    """
    return [expt.name, expt.label.format(run_no)]
