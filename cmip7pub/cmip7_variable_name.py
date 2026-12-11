"""
cmip7_variable_name.py -- Naming system for variables in CMIP7

* Branded variable
* Branding suffix
* CMIP7 compound name
"""
from . import cmip7_cv_utils as cv_utils


def compose_branding_suffix(temp, vert, hori, area):
    """
    Compose a branding suffix.
    """
    cv_utils.validate_by_CV(temp, 'temporal_label')
    cv_utils.validate_by_CV(vert, 'vertical_label')
    cv_utils.validate_by_CV(hori, 'horizontal_label')
    cv_utils.validate_by_CV(area, 'area_label')

    return f'{temp}-{vert}-{hori}-{area}'


def decompose_branding_suffix(suffix):
    """
    Decompose a branding suffix.
    """
    elems = suffix.split('-')
    if len(elems) != 4:
        raise cv_utils.InvalidName(f'{suffix}: Invalid branding suffix')

    _ = compose_branding_suffix(*elems)
    return tuple(elems)


def validate_branding_suffix(suffix):
    """
    Validate a branding suffix.
    """
    _ = decompose_branding_suffix(suffix)


def branded_variable(root, suffix):
    """
    Return a branded variable name.
    """
    return f'{root}_{suffix}'


def compose_cmip7_name(realm, root, suffix, freq, region):
    """
    Return a `CMIP7 compound name`.
    """
    cv_utils.validate_by_CV(region, 'region')
    cv_utils.validate_by_CV(realm, 'realm')
    cv_utils.validate_by_CV(freq, 'frequency')
    _ = decompose_branding_suffix(suffix)

    name = branded_variable(root, suffix)
    if name not in cv_utils.variable_entries(realm):
        raise cv_utils.InvalidName(f'{name}: No such name in {realm}.')

    return '.'.join((realm, root, suffix, freq, region))


def decompose_cmip7_name(name):
    """
    Decompose a `CMIP7 compound name`.
    Return a tuple with 5 elements.
    """
    elems = name.split('.')
    if len(elems) != 5:
        raise cv_utils.InvalidName(f'{name}: Invalid CMIP7 compound name')
    _ = compose_cmip7_name(*elems)

    return tuple(elems)


def validate_cmip7_name(name):
    """
    Validate `CMIP7 compound name`.
    """
    _ = decompose_cmip7_name(name)
