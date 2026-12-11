"""
command.py -- About mipconv
"""
import itertools
import os
import pathlib
import subprocess
import tempfile

from . import cmip7_variable_name as vn
from . import model
from .basic_terms import Experiment
from .cmor_user_input import gen_user_input

_MIPCONV_EXE = os.getenv('MIPCONV_EXE')
if _MIPCONV_EXE is None:
    raise RuntimeError('The environment variable MIPCONV_EXE must be set.')

#
# Mapping from root names to variable options (for MIROC).
#
_VARIABLE_OPTION = {
    'evspsbl': ["=u'kg m-2 s-1'", "=e'2.5e6 /'"],
    'rtmt': ['=pup'],
    'tauu': ["=pup"],
    'tauv': ["=pup"],
    'simass': ["=ug/cm", "=e'0.9 *'"],  # Ice density 0.9 g/cm3
}


def _batch_size(one_size: float) -> int:
    """
    Return a batch_size.

    one_size: Mega byte
    """
    upper_size = 2500.0  # ~2.5 GB
    regular_batches = [1, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000]

    temp = upper_size / one_size
    prev = regular_batches[0]
    for x in regular_batches[1:]:
        if x > temp:
            break
        prev = x
    return prev


def mipconv(outdir: pathlib.Path, expt: Experiment, run_no: int,
            cmip7name: str,
            datapaths: list[pathlib.Path]):
    """
    Run `mipconv`.

    run_no: run number (1, 2, ...)
    """
    realm, root, suffix, _, _ = vn.decompose_cmip7_name(cmip7name)

    branded = vn.branded_variable(root, suffix)

    onesize = model.estimate_size_per_year(cmip7name)
    batches = itertools.batched(datapaths, _batch_size(onesize))

    # user input (JSON) as a temporary file.
    fd, user_input = tempfile.mkstemp('.json', 'cmor_')
    try:
        os.close(fd)

        # Generate user input JSON.
        with open(user_input, 'w') as fp:
            str_json = gen_user_input(expt.name, run_no, cmip7name)
            print(str_json)
            fp.write(str_json)

        grid_mapping = realm in ('ocean', 'ocnBgchem', 'seaIce')

        #
        # Construct command-line arguments for `mipconv`.
        #
        mipconv_argv = [_MIPCONV_EXE, '-v', '-d', str(outdir)]
        if grid_mapping:
            mipconv_argv += ['-g', 'tripolar']

        # User input JSON & MIP table for realm.
        mipconv_argv += [user_input, f'CMIP7_{realm}.json']

        if grid_mapping:
            mipconv_argv += ['CMIP7_grids.json']

        # Main variable
        mipconv_argv += [f':{branded}']
        if root in _VARIABLE_OPTION:
            mipconv_argv += _VARIABLE_OPTION[root]

        for batch in batches:
            subprocess.run(mipconv_argv + list(batch), check=True)

    finally:
        os.unlink(user_input)
