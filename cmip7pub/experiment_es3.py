"""
experiment_es3.py -- Experiments performed by MIROC-ES3
"""
from . import cmip7_cv_utils as cv_utils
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
]

#
# Branch times in the parent
#
BRANCH_TIME_IN_PARENT = {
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
    Return sub-directories for the experiment (ES3).
    """
    if expt.name in RUN_VARIANTS:
        variant = RUN_VARIANTS[expt.name][run_no - 1]
    else:
        variant = Variant(run_no)

    activity = cv_utils.activity_id(expt.name)

    return [f'cm7.es3-0.{activity}.{expt.name}.{variant}']
