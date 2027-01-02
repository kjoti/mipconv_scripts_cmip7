"""
command.py -- About mipconv
"""
import itertools
import os
import pathlib
import subprocess
import tempfile

from . import cmip7_variable_name as vn
from . import datapath, experiment, model
from .basic_terms import Experiment
from .cmor_user_input import gen_user_input

_MIPCONV_EXE = os.getenv('MIPCONV_EXE')
if _MIPCONV_EXE is None:
    raise RuntimeError('The environment variable MIPCONV_EXE must be set.')

_CMIP7_ENV = os.getenv('CMIP7_ENV') or './'
_DEPTHFILE = f'{_CMIP7_ENV}/data/ocean/deptho'

#
# Mapping from root names to variable options (for MIROC).
#
_VARIABLE_OPTION = {
    'evspsbl': ["=ukg m-2 s-1", "=e2.5e6 /"],
    'tauu': ["=pup"],
    'tauv': ["=pup"],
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


def _list_replace_lastpart(filenames, name, level=1):
    paths = []
    for x in filenames:
        y = pathlib.Path(*x.parts[0:-level])
        paths.append(y.joinpath(name))

    return paths


def mipconv(outdir: pathlib.Path, expt: Experiment, run_no: int,
            cmip7name: str,
            datapaths: list[pathlib.Path]):
    """
    Run `mipconv`.

    run_no: run number (1, 2, ...)
    """
    realm, root, suffix, freq, _ = vn.decompose_cmip7_name(cmip7name)
    temp, vert, _, _ = vn.decompose_branding_suffix(suffix)

    is_alevel = vert in ('al', 'alh')
    is_olevel = vert in ('ol', 'olh')

    branded = vn.branded_variable(root, suffix)

    batch_size = _batch_size(model.estimate_size_per_year(cmip7name))
    batches = itertools.batched(datapaths, batch_size)

    if is_alevel:
        # ps as z-factor.
        psname = f'atmos.ps.{temp}-u-hxy-u.{freq}.glb'
        psfiles = datapath.list_datapaths(expt, run_no, psname)
        ps_batches = itertools.batched(psfiles, batch_size)
    if is_olevel:
        # eta as z-factor (zos is unavailable).
        tosname = f'ocean.tos.{temp}-u-hxy-sea.{freq}.glb'
        etafiles = datapath.list_datapaths(expt, run_no, tosname)
        etaname = 'sh' if freq == 'day' else 'sho'
        etafiles = _list_replace_lastpart(etafiles, etaname)
        eta_batches = itertools.batched(etafiles, batch_size)

    # user input (JSON) as a temporary file.
    fd, user_input = tempfile.mkstemp('.json', 'cmor_')
    try:
        os.close(fd)

        # Generate user input JSON.
        with open(user_input, 'w') as fp:
            str_json = gen_user_input(expt.name, run_no, cmip7name)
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
            # zf_argv: arguments for z factors.
            zf_argv = []
            if is_alevel:
                # hybrid sigma pressure coordinate (ps)
                zf_argv.append(':ps1' if temp == 'tpt' else ':ps')
                zf_argv.extend(next(ps_batches))
            elif is_olevel:
                # ocean sigma over z coordinate (eta, depth)
                zf_argv.append(':eta')
                zf_argv.append('=e-999.0 0. subst')
                zf_argv.extend(next(eta_batches))
                zf_argv.append(':depth')
                zf_argv.append('=e-999.0 0. subst')
                zf_argv.append(_DEPTHFILE)

            subprocess.run(mipconv_argv + list(batch) + zf_argv, check=True)

    finally:
        os.unlink(user_input)


def repack(outdir: pathlib.Path, expt: Experiment, run_no: int,
           cmip7name: str):
    """
    Invoke `cmip7repack` for output files ('*.nc').
    """
    variant = experiment.variant(expt, run_no)
    filepath = datapath.output_path(expt, variant, cmip7name)
    outpath = outdir.joinpath(filepath)

    repack_command = f"""
PATH={_CMIP7_ENV}/bin:${{PATH}}

find {outpath} -name '*.nc' | xargs cmip7repack -o
"""
    subprocess.run(['/bin/sh', '-c', repack_command], check=True)
