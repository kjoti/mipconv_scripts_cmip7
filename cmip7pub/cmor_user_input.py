"""
cmor_user_input.py -- Generate a user input file (JSON) for CMOR
"""
import datetime
import json
import sys

from . import cmip7_cv_utils as cv_utils
from . import cmip7_variable_name as vn
from . import experiment as exp
from . import model
from .basic_terms import Date, Experiment, Variant

__all__ = ['gen_user_input']

_REQUIRED_BY_CMOR = {
    '_AXIS_ENTRY_FILE': 'CMIP7_coordinate.json',
    '_FORMULA_VAR_FILE': 'CMIP7_formula_terms.json',
    '_controlled_vocabulary_file': '../tables-cvs/cmor-cvs.json',
    'outpath': './',
}


_REQUIRED_BY_CMIP7 = {
    '_cmip7_option': 1,
    'Conventions': 'CF-1.12',
    'license_id': 'CC-BY-4.0',
}


def difftime_in_day(date1: Date, date0: Date) -> float:
    """
    Return the difftime [day] between date0 and date1.
    """
    t1 = datetime.datetime(date1.year, date1.mon, date1.day)
    t0 = datetime.datetime(date0.year, date0.mon, date0.day)
    dt = t1 - t0
    return dt.days + dt.seconds / (24. * 3600.)


def _attr_parent(child: Experiment, child_var: Variant, parent: Experiment):
    """
    Attributes for an experiment having parents.
    """
    if child.name in exp.BRANCH_TIME_IN_PARENT:
        run_no = exp.run_number(child, child_var)
        branchtime = exp.BRANCH_TIME_IN_PARENT[child.name][run_no - 1]
    else:
        branchtime = parent.stop

    parent_basetime = exp.basetime(parent)
    child_basetime = exp.basetime(child)
    time_in_parent = difftime_in_day(branchtime, parent_basetime)
    time_in_child = difftime_in_day(child.start, child_basetime)

    # FIXME: ad hoc
    if child.start == parent.stop:
        parent_var = child_var
    else:
        parent_var = exp.variant(parent, 1)

    return {
        'branch_time_in_child': time_in_child,
        'branch_time_in_parent': time_in_parent,
        'parent_mip_era': 'CMIP7',
        'parent_source_id': model.ATTRIBUTES['source_id'],
        'parent_time_units': f'days since {parent_basetime}',
        'parent_variant_label': str(parent_var),
    }


def _attr_about_expt(expt: Experiment, var: Variant):
    """
    Return GA dependent on the run of the experiment.
    """
    exp_attr = {
        'experiment_id': expt.name,
        'calendar': str(expt.calendar),
        'realization_index': f'r{var.r}',
        'initialization_index': f'i{var.i}',
        'physics_index': f'p{var.p}',
        'forcing_index': f'f{var.f}',
    }

    parent_ids = cv_utils.parent_ids(expt.name)
    if parent_ids:
        exp_attr['parent_experiment_id'] = parent_ids[0]
        exp_attr['parent_activity_id'] = parent_ids[1]

        parent = exp.lookup_experiment(parent_ids[0])
        exp_attr.update(_attr_parent(expt, var, parent))

    return exp_attr


def _attr_about_var(cmip7name):
    """
    Return attributes about the variable.
    """
    realm, _, _, freq, region = vn.decompose_cmip7_name(cmip7name)
    grid = model.GRID_BY_REALM[realm]
    return {
        'frequency': freq,
        'region': region,
        'grid_label': grid.label,
        'nominal_resolution': grid.resolution,
    }


def gen_user_input(exp_id: str, run_no: int, cmip7name: str) -> str:
    """
    Generate a JSON required by CMOR as user inputs.

    exp_id:    experiment id       (e.g., 'piControl')
    run_no:    run number          (1, 2, 3, ...)
    cmip7name: CMIP7 compound name (e.g., 'atmos.tas.tavg-h2m-hxy-u.mon.glb')
    """
    expt = exp.lookup_experiment(exp_id)

    attrs = {}
    attrs.update(_REQUIRED_BY_CMOR)
    attrs.update(_REQUIRED_BY_CMIP7)
    attrs.update(model.ATTRIBUTES)

    # Add attributes depending on the variable
    attrs.update(_attr_about_var(cmip7name))

    # Add attributes depending on the experiment
    attrs.update(_attr_about_expt(expt, exp.variant(expt, run_no)))

    #
    # Add extra (required by mipconv)
    #
    cell = cv_utils.cell_measures(cmip7name)
    if cell is not None:
        attrs['_cell_measures'] = cell

    long_name = cv_utils.long_name_override(cmip7name)
    if long_name is not None:
        attrs['_long_name'] = long_name

    attrs['_basetime'] = str(exp.basetime(expt))

    return json.dumps(attrs, indent=4)
