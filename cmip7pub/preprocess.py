"""
preprocess.py -- preprocesses prior to mipconv
"""
import os
import pathlib
import subprocess

from . import cmip7_variable_name as vn
from . import datapath
from .basic_terms import Datafile, Experiment

_CHAK_EXE = os.getenv('CHAK_EXE') or '/bin/false'

_PREPROCESS_EXPRS = {
    # expressions used in `chak`
    'aerosol': {
        'airmass': 'ATM:dens ATM:delz MUL',
        'drybc':   'ATM:dtftbc ATM:grftbc ADD',
        'drydust': 'ATM:dtftdu ATM:grftdu ADD',
        'dryoa':   'ATM:dtftoc ATM:grftoc ADD',
        'dryso4':  'ATM:dtftsu ATM:grftsu ADD',
        'dryss':   'ATM:dtftsa ATM:grftsa ADD',
    },
    'atmos': {
        'cli': 'ATM:qicec ATM:qicel ATM:qsnowl ADD ADD',
        'clw': 'ATM:qliqc ATM:qliql ATM:qrainl ADD ADD',
        'clivi': 'ATM:iwpc ATM:iwpl ATM:swp ADD ADD',
        'clwvi': 'ATM:twpc ATM:twpl ATM:rwp ATM:swp ADD ADD ADD',
        'rluscs': 'ATM:slrc ATM:slrdc ADD',
        'rsutcs': 'ATM:osrc ATM:osrd ADD',
        'rtmt': 'ATM:olr ATM:osr ADD -1.0 MUL',
        'tnhus':  'ATM:dqdyn  ATM:dqphy ADD',
        'tnhusc': 'ATM:dqcum ATM:dqvscn ADD',
        'tnhusscpbl': 'ATM:dqlsc ATM:dqvdf ATM:dqcph ADD ADD',
        'tnt':  'ATM:dtdyn ATM:dtphy ADD',
        'tntc': 'ATM:dtcum ATM:dtscn ADD',
        'tntr': 'ATM:dtrads ATM:dtradl ADD',
        'tntscpbl': 'ATM:dtlsc ATM:dtvdf ATM:dtcph ADD ADD',
    },
    'ocean': {
        # 'zos': 'OCN:sho OCN:hig 0.9 MUL OCN:hsg 0.33 MUL ADD ADD',
    },
}


def expr_of_preprocess(cmip7name: str):
    """
    Return an expression of the preprocess.
    """
    realm, root, _, _, _ = vn.decompose_cmip7_name(cmip7name)

    if realm in _PREPROCESS_EXPRS and root in _PREPROCESS_EXPRS[realm]:
        return _PREPROCESS_EXPRS[realm][root]
    return None


def data_for_preprocess(expt: Experiment, run_no: int,
                        cmip7name: str) -> list[Datafile]:
    """
    Return a list of Datafile used in the preprocess.
    """
    exptroot = datapath.experiment_path(expt, run_no)

    realm, root, suffix, freq, _ = vn.decompose_cmip7_name(cmip7name)
    _, vert, _, _ = vn.decompose_branding_suffix(suffix)
    subdirs = datapath.subdirs_in_hist(freq, vert)

    terms = _PREPROCESS_EXPRS[realm][root].split()

    datafiles = []
    for term in filter(lambda x: ':' in x, terms):
        topdir, name = term.split(':')

        # 'OCN/1dy/sho' => 'OCN/1dy/sh' (SYSIN error)
        if topdir == 'OCN' and name == 'sho' and freq == 'day':
            name = 'sh'

        filename = pathlib.Path(topdir, subdirs, name)

        paths = []
        for year in range(expt.start.year, expt.stop.year):
            paths.append(exptroot.joinpath(f'y{year:04}', filename))

        datafiles.append(Datafile(term, tuple(paths)))

    return datafiles


def apply_expression(outdir: str, data: list[Datafile], expr: str,
                     outname: str='tmp') -> list[pathlib.Path]:
    """
    Apply an expression defined in `_PREPROCESS_EXPRS` and output
    the results to temporary files in `outdir`.
    Finally, return a list of the temporary files.
    """
    name_to_paths = {}
    for x in data:
        name_to_paths[x.name] = x.paths

    terms = expr.split()
    num_files = len(data[0].paths)
    outfiles = []
    for n in range(num_files):
        argv = [_CHAK_EXE]

        for term in terms:
            if term in name_to_paths:
                argv.append(name_to_paths[term][n])
            else:
                argv.append(term)

        outfile = pathlib.Path(outdir, f'{outname}.{n:08}')
        argv += ['=', f'{outfile}', 'FMT=UR4']
        subprocess.run(argv, check=True,
                       stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
        outfiles.append(outfile)

    return outfiles
