"""
cmip7_cv_utils.py -- Utilities for MIP tables (CV and so on).
"""
import json
import os

MIP_TABLE_DIR = os.getenv('MIP_TABLE_DIR')
if MIP_TABLE_DIR is None:
    raise RuntimeError('The environment variable MIP_TABLE_DIR must be set.')

_TABLE_FILES = {
    'CV': '../tables-cvs/cmor-cvs.json',
    'axis_entry': 'CMIP7_coordinate.json',
    'cell_measures': 'CMIP7_cell_measures.json',
    'formula_entry': 'CMIP7_formula_terms.json',
    'long_name_overrides': 'CMIP7_long_name_overrides.json',
}


class InvalidName(Exception):
    """
    Error: Invalid name in CMIP7.
    """


def _load_table(name):
    """
    `name`: 'CV', 'axis_entry', 'cell_measures', 'formula_entry'.
    """
    path = _TABLE_FILES[name]
    with open(os.path.join(MIP_TABLE_DIR, path)) as fp:
        jobj = json.load(fp)

    return jobj[name]


def _load_realm_table(realm):
    """
    Load `variable_entry` for the `realm`.
    """
    path = f'CMIP7_{realm}.json'
    with open(os.path.join(MIP_TABLE_DIR, path)) as fp:
        jobj = json.load(fp)

    return jobj['variable_entry']


#
# Load CV and check some keys.
#
_CV = _load_table('CV')
assert 'activity_id' in _CV
assert 'experiment_id' in _CV
assert 'institution_id' in _CV
assert 'source_id' in _CV

#
# Cache for loaded items.
#
_CELL_MEASURES_CACHE = None
_LONG_NAME_CACHE = None
_VARIABLE_ENTRY_CACHE = {}


def experiment_attributes(exp_id):
    """
    Return attributes of the experiment (exp_id).
    """
    if exp_id not in _CV['experiment_id']:
        raise InvalidName(f'{exp_id}: No such experiment')

    return _CV['experiment_id'][exp_id]


def variable_entries(realm):
    """
    Return a `variable_entry` in specified realm.
    """
    validate_by_CV(realm, 'realm')

    if realm not in _VARIABLE_ENTRY_CACHE:
        _VARIABLE_ENTRY_CACHE[realm] = _load_realm_table(realm)

    return _VARIABLE_ENTRY_CACHE[realm]


def parent_experiments(exp_id):
    """
    Return a list of parent experiments.
    """
    exp_attr = experiment_attributes(exp_id)

    if 'parent_experiment_id' not in exp_attr:
        return None

    if len(exp_attr['parent_experiment_id']) == 0:
        return None

    if exp_attr['parent_experiment_id'][0] == 'no parent':
        return None

    return exp_attr['parent_experiment_id']


def activity_id(exp_id):
    """
    Return an `activity_id`

    Note: len(exp_attr['activity_id']) == 1 in CMIP7
    """
    exp_attr = experiment_attributes(exp_id)

    return exp_attr['activity_id'][0]


def find_multiple_parents():
    """
    Find experiments which has multiple parents (it is rare?).

    Note: No experiment in CMIP7.
    """
    exp_ids = []
    for exp_id in _CV['experiment_id']:
        parents = parent_experiments(exp_id)
        if parents and len(parents) > 1:
            exp_ids.append(exp_id)
    return exp_ids


def _get_scalar_integer(exp_id, key):
    """
    Return an integer value (from experiment_id)
    """
    exp_attr = experiment_attributes(exp_id)
    try:
        value = int(exp_attr[key])
    except (KeyError, ValueError):
        value = -1
    return value


def start_year(exp_id):
    """
    Return `start_year` (-1 if not specified).
    """
    return _get_scalar_integer(exp_id, 'start_year')


def end_year(exp_id):
    """
    Return `end_year` (-1 if not specified).
    """
    return _get_scalar_integer(exp_id, 'end_year')


def required_num_years(exp_id):
    """
    Return `min_number_yrs_per_sim` (-1 if not specified).
    """
    return _get_scalar_integer(exp_id, 'min_number_yrs_per_sim')


def list_ancestors(exp_id):
    """
    List all ancestors.
    """
    curr = exp_id
    exp_ids = []
    while True:
        parents = parent_experiments(curr)
        if parents is None:
            break
        curr = parents[0]
        exp_ids.append(curr)

    return exp_ids


def hist_in_ancestors(exp_id):
    """
    Return 'historical' or 'esm-hist' if `exp_id` is a descendant of them.
    """
    ancestors = list_ancestors(exp_id)
    if len(ancestors) > 0:
        for x in ('historical', 'esm-hist'):
            if x in ancestors:
                return x
    return None


def parent_ids(exp_id):
    """
    Return `parent_experiment_id` and `parent_activity_id`.
    """
    exp_attr = experiment_attributes(exp_id)
    parents = parent_experiments(exp_id)
    if parents is None:
        return None

    return (parents[0], exp_attr['parent_activity_id'][0])


def cell_measures(name):
    """
    name: CMIP7 compound name

    Return `cell_measures` attribute for the variable called `name`.
    """
    global _CELL_MEASURES_CACHE

    if _CELL_MEASURES_CACHE is None:
        _CELL_MEASURES_CACHE = _load_table('cell_measures')

    if name in _CELL_MEASURES_CACHE:
        return _CELL_MEASURES_CACHE[name]
    return None


def long_name_override(name):
    """
    name: CMIP7 compound name

    Return `long_name` attribute.
    """
    global _LONG_NAME_CACHE

    if _LONG_NAME_CACHE is None:
        _LONG_NAME_CACHE = _load_table('long_name_overrides')

    return _LONG_NAME_CACHE.get(name, None)


def entries_in_CV(section):
    """
    Return a list of entries in specified section in CV.
    section: a key name in `CV`.

    e.g.,
    entries_in_CV('realm')
    entries_in_CV('region')
    entries_in_CV('frequency')
    """
    if section not in _CV:
        raise InvalidName(f'{section}: No such key in CV')

    return _CV[section]


def validate_by_CV(value, section):
    """
    Raise InvalidName if unknown value.
    """
    if value not in entries_in_CV(section):
        raise InvalidName(f'{value}: No such value in CV ({section}).')


def _run_tests():
    """
    Run tests
    """
    assert hist_in_ancestors('piControl-spinup') is None
    assert hist_in_ancestors('piControl') is None
    assert hist_in_ancestors('historical') is None
    assert hist_in_ancestors('scen7-h') == 'historical'
    assert hist_in_ancestors('scen7-h-ext') == 'historical'

    assert hist_in_ancestors('esm-hist') is None
    assert hist_in_ancestors('esm-scen7-h') == 'esm-hist'
    assert hist_in_ancestors('esm-scen7-h-ext') == 'esm-hist'

    assert parent_ids('piControl-spinup') is None
    assert parent_ids('historical') == ('piControl', 'CMIP')
    assert parent_ids('scen7-h-ext') == ('scen7-h', 'ScenarioMIP')

    # Print all experiments
    print('='*32, ' ALL EXPERIMENTS ', '='*32)
    for exp_id, v in entries_in_CV('experiment_id').items():
        act_id = v['activity_id'][0]
        parents = parent_experiments(exp_id)
        parent = parents[0] if parents else 'None'
        hist = hist_in_ancestors(exp_id) or 'None'
        year0 = start_year(exp_id)
        year1 = end_year(exp_id)
        print(f'{exp_id:>28}{act_id:>14}{parent:>25}{hist:>12}'
              f'{year0:8}{year1:8}')

    # Print all variables
    print('='*8, ' # of variables in each realm ', '='*8)
    for realm in entries_in_CV('realm'):
        variables = variable_entries(realm)
        print(f'{realm:>28}{len(variables):8}')


if __name__ == '__main__':
    _run_tests()
