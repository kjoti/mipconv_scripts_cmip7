"""
experiment.py
"""
from . import cmip7_cv_utils as cv_utils
from .basic_terms import Date, Experiment, Variant

if True:
    from .experiment_miroc7 import *
else:
    from .experiment_es3 import *


def _validate():
    for exp in EXPERIMENTS:
        cv_utils.validate_by_CV(exp.name, 'experiment_id')
        year = cv_utils.start_year(exp.name)
        if year > 0:
            assert year == exp.start.year

        req_years = cv_utils.required_num_years(exp.name)
        if req_years > 0:
            assert exp.stop.year - exp.start.year >= req_years


def lookup_experiment(exp_id):
    """
    Lookup the experiment defined in `experiment_*.py`.
    """
    for x in EXPERIMENTS:
        if exp_id == x.name:
            return x
    return None


def basetime(expt: Experiment) -> Date:
    """
    basetime: The origin of the time axis.

    https://zenodo.org/records/19366138
    (page-6) Note that ScenarioMIP simulations should always adopt
    the same units and calendar as the historical parent.
    """
    if cv_utils.hist_in_ancestors(expt.name):
        return Date(1850, 1, 1)

    return expt.start


def variant(expt: Experiment, run_no: int) -> Variant:
    """
    Mapping from `run_no` to Variant.
    """
    if expt.name in RUN_VARIANTS:
        return RUN_VARIANTS[expt.name][run_no - 1]
    return Variant(run_no)


def run_number(expt: Experiment, var: Variant) -> int:
    """
    Mapping from Variant to run number.
    """
    if expt.name in RUN_VARIANTS:
        idx = RUN_VARIANTS[expt.name].index(var)
        return idx + 1
    return var.r
