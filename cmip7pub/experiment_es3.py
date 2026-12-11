"""
experiment_es3.py -- Experiments performed by MIROC-ES3
"""
from .basic_terms import Date, Experiment, Variant

__all__ = ['BRANCH_TIME_IN_PARENT', 'EXPERIMENTS', 'RUN_VARIANTS']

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
