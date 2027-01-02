"""
datapath.py
"""
import glob
import os
import pathlib

from . import cmip7_cv_utils as cv_utils
from . import cmip7_variable_name as vn
from . import model
from .basic_terms import Experiment, Variant

#
# The directory where the input data exist.
#
_DATAROOT = os.getenv('DATAROOT') or './'

#
# Mapping from (realm, root) to MIROC filename.
#
_MIROC_FILENAME = {
    'aerosol': {
        'abs550aer':   ('ATM', 'tauta'),
        'depdust':     ('ATM', 'tdftdu'),
        'dryso2':      ('ATM', 'drfso2'),
        'emibc':       ('ATM', 'emitfbc'),
        'emidms':      ('ATM', 'emitfdms'),
        'emidust':     ('ATM', 'emitfdu'),
        'emiso2':      ('ATM', 'emitfso2'),
        'emiss':       ('ATM', 'emitfsa'),
        'od550aer':    ('ATM', 'taut'),
        'od550bc':     ('ATM', 'taubc'),
        'od550dust':   ('ATM', 'taudu'),
        'od550lt1aer': ('ATM', 'tautf'),
        'od550oa':     ('ATM', 'tauoc'),
        'od550so4':    ('ATM', 'tausu'),
        'od550ss':     ('ATM', 'tausa'),
        'wetbc':       ('ATM', 'weftbc'),
        'wetdust':     ('ATM', 'weftdu'),
        'wetso2':      ('ATM', 'weftso2'),
        'wetso4':      ('ATM', 'weftsu'),
        'wetss':       ('ATM', 'weftsa'),
        # cloud
        'cdnc':        ('ATM', 'cmpclu'),
        'reffclwtop':  ('ATM', 'cmpctr'),
        # backscatter/extinction
        'bs550aer':    ('ATM', 'cbak'),
        'ec550aer':    ('ATM', 'cext'),
    },
    'atmos': {
        # 2m
        'hurs':    ('ATM', 'rh2'),
        'huss':    ('ATM', 'q2'),
        'tas':     ('ATM', 'T2'),
        'tdps':    ('ATM', 'Td2'),
        # 10m
        'sfcWind': ('ATM', 'uvabs'),
        'uas':     ('ATM', 'u10'),
        'vas':     ('ATM', 'v10'),
        # sfc
        'evspsbl': ('ATM', 'evap'),
        'pr':      ('ATM', 'prcp'),
        'prc':     ('ATM', 'prcpc'),
        'prsn':    ('ATM', 'snfal'),
        'prsnc':   ('ATM', 'snfalc'),
        'ps':      ('ATM', 'Ps'),
        'psl':     ('ATM', 'slp'),
        'tauu':    ('ATM', 'taux'),
        'tauv':    ('ATM', 'tauy'),
        'ts':      ('ATM', 'Ts'),
        # water path (water := liquid + ice)
        'prw':     ('ATM', 'precw'),
        'clivic':  ('ATM', 'iwpc'),
        'clwvic':  ('ATM', 'twpc'),
        # top radiation
        'rlut':    ('ATM', 'olr'),
        'rsdt':    ('ATM', 'osrd'),
        'rsut':    ('ATM', 'osru'),
        # top radiation (clear-sky)
        'rlutcs':  ('ATM', 'olrc'),
        'rsdtcs':  ('ATM', 'osrdc'),
        'rsutcs':  ('ATM', 'osruc'),
        # surface radiation
        'hfls':    ('ATM', 'evap'),
        'hfss':    ('ATM', 'sens'),
        'rlds':    ('ATM', 'slrd'),
        'rlus':    ('ATM', 'slru'),
        'rsds':    ('ATM', 'ssrd'),
        'rsus':    ('ATM', 'ssru'),
        # surface radiation (clear-sky)
        'rldscs':  ('ATM', 'slrdc'),
        'rluscs':  ('ATM', 'slruc'),
        'rsdscs':  ('ATM', 'ssrdc'),
        'rsuscs':  ('ATM', 'ssruc'),
        # cloud
        'ccb':     ('ATM', 'cbase'),
        'cct':     ('ATM', 'ctop'),
        'clt':     ('ATM', 'ccover1'),
        'cldnci':  ('ATM', 'impctu'),
        'cldncl':  ('ATM', 'cmpctu'),
        # qint
        'intuaw':  ('ATM', 'uqint'),
        'intvaw':  ('ATM', 'vqint'),
        # eddy {diffusivity, viscosity}
        'edt':     ('ATM', 'dfh'),
        'evu':     ('ATM', 'dfm'),
        # atmos 3D
        'hur': ('ATM', 'rh'),
        'hus': ('ATM', 'q'),
        'ta':  ('ATM', 'T'),
        'ua':  ('ATM', 'u'),
        'va':  ('ATM', 'v'),
        'wap': ('ATM', 'omg'),
        'zg':  ('ATM', 'z'),
        # atmos 3D cloud
        'cl': ('ATM', 'cldfrc'),
        'mc': ('ATM', 'cmflx'),
        # ratiation 3D
        'rld': ('ATM', 'rfxld'),
        'rlu': ('ATM', 'rfxlu'),
        'rsd': ('ATM', 'rfxsd'),
        'rsu': ('ATM', 'rfxsu'),
        # ratiation 3D (clear-sky)
        'rldcs': ('ATM', 'rfxlcd'),
        'rlucs': ('ATM', 'rfxlcu'),
        'rsdcs': ('ATM', 'rfxscd'),
        'rsucs': ('ATM', 'rfxscu'),
        # atmos 3D tendency of temperature
        'tnta':     ('ATM', 'dtdyn'),
        'tntmp':    ('ATM', 'dtphy'),
        'tntrl':    ('ATM', 'dtradl'),
        'tntrs':    ('ATM', 'dtrads'),
        # atmos 3D tendency of humidity
        'tnhusa':     ('ATM', 'dqdyn'),
        'tnhusmp':    ('ATM', 'dqphy'),
        'tnhusscpbl': ('ATM', 'dqlsc'),
        # gravity wave
        'utendnogw':  ('ATM', 'duhins'),
        'utendogw':   ('ATM', 'dugrav'),
        'vtendnogw':  ('ATM', 'dvhins'),
        'vtendogw':   ('ATM', 'dvgrav'),
        # column density of aerosol
        'loadbc':     ('ATM', 'colbc'),
        'loaddust':   ('ATM', 'coldu'),
        'loadoa':     ('ATM', 'coloc'),
        'loadso4':    ('ATM', 'colsu'),
        'loadss':     ('ATM', 'colsa'),
        # ISCCP
        'albisccp': ('ATM', 'meanalbedocld'),
        'clisccp':  ('ATM', 'clisccp'),
        'cltisccp': ('ATM', 'cltisccp'),
        'pctisccp': ('ATM', 'pctisccp'),
        # CALIPSO
        'clhcalipso': ('ATM', 'clhcalipso'),
        'cllcalipso': ('ATM', 'cllcalipso'),
        'clmcalipso': ('ATM', 'clmcalipso'),
        'cltcalipso': ('ATM', 'cltcalipso'),
    },
    'atmosChem': {
    },
    'land': {
    },
    'landIce': {
    },
    'ocean': {
        # 2D
        'hfds':   ('OCN', 'ofhfds'),
        'rsntds': ('OCN', 'swabs'),
        'sos':    ('OCN', 'sss'),
        'tauuo':  ('OCN', 'otaux'),
        'tauvo':  ('OCN', 'otauy'),
        'tos':    ('OCN', 'sst'),
        'wfo':    ('OCN', 'fw'),
        'zos':    ('OCN', 'shod'),
        # 3D
        'hfx':    ('OCN', 'ftx'),
        'hfy':    ('OCN', 'fty'),
        'so':     ('OCN', 'so'),
        'thetao': ('OCN', 'to'),
        'uo':     ('OCN', 'uo'),
        'vo':     ('OCN', 'vo'),
        'wo':     ('OCN', 'wzc'),
    },
    'ocnBgchem': {
    },
    'seaIce': {
        'siconc': ('OCN', 'aig'),
        'sitimefrac': ('OCN', 'itfrac'),
    },
}

#
# Mapping from CMIP7 compound name to MIROC filename.
#
_MIROC_SPECIAL_NAME = {
    # tmin.*.day, tmax.*.day
    'atmos.hurs.tmax-h2m-hxy-u.day.glb': 'ATM/1dy/rh2max',
    'atmos.hurs.tmin-h2m-hxy-u.day.glb': 'ATM/1dy/rh2min',
    'atmos.sfcWind.tmax-h10m-hxy-u.day.glb': 'ATM/1dy/uvabsmax',
    'atmos.tas.tmax-h2m-hxy-u.day.glb': 'ATM/1dy/T2max',
    'atmos.tas.tmin-h2m-hxy-u.day.glb': 'ATM/1dy/T2min',
    # plev
    'atmos.ta.tavg-700hPa-hxy-air.day.glb':  'ATM/1dy/T700',
    'atmos.ta.tavg-850hPa-hxy-air.day.glb':  'ATM/1dy/T850',
    'atmos.wap.tavg-500hPa-hxy-air.day.glb': 'ATM/1dy/omg500',
    # tavg-p39-hy-air.day
    'atmos.ta.tavg-p39-hy-air.day.glb': 'ATM/1dy/Tbar',
    'atmos.ua.tavg-p39-hy-air.day.glb': 'ATM/1dy/ubar',
    'atmos.va.tavg-p39-hy-air.day.glb': 'ATM/1dy/vbar',
    'atmos.zg.tavg-p39-hy-air.day.glb': 'ATM/1dy/zbar',
}


def subdirs_in_hist(freq: str, vert: str) -> pathlib.Path:
    """
    Return a list of subdirs in history file.
    """
    subdirs = []

    if freq in ('1hr', '3hr', '6hr'):
        subdirs.append(freq)
    elif freq == 'day':
        subdirs.append('1dy')

    if vert in ('al', 'alh'):
        lev = model.GRID_BY_REALM['atmos'].z
        subdirs.append(f'L{lev}')

    return pathlib.Path(*subdirs)


def hist_filename(cmip7name: str) -> pathlib.Path:
    """
    Return a filename of a history file (e.g., 'ATM/6hr/L90/T')
    """
    if cmip7name in _MIROC_SPECIAL_NAME:
        return pathlib.Path(_MIROC_SPECIAL_NAME[cmip7name])

    realm, root, suffix, freq, _ = vn.decompose_cmip7_name(cmip7name)
    _, vert, _, _ = vn.decompose_branding_suffix(suffix)

    topdir, name = _MIROC_FILENAME[realm][root]
    subdirs = subdirs_in_hist(freq, vert)

    return pathlib.Path(topdir, subdirs, name)


def experiment_path(expt: Experiment, run_no: int) -> pathlib.Path:
    """
    Path to the experiment.
    """
    return pathlib.Path(_DATAROOT,
                        expt.name,
                        expt.label.format(run_no))


def list_datapaths(expt: Experiment, run_no: int, cmip7name: str):
    """
    List datapaths in the experiment.
    """
    exptroot = experiment_path(expt, run_no)
    path = hist_filename(cmip7name)

    fullpaths = []
    for year in range(expt.start.year, expt.stop.year):
        fullpath = exptroot.joinpath(f'y{year:04}', path)
        fullpaths.append(fullpath)

    return fullpaths


def glob_datapaths(rootdir: str, subpattern: str):
    """
    List the datapath with glob-pattern.
    """
    return [pathlib.Path(x) for x in glob.glob(f'{rootdir}/{subpattern}')]


def _expand_template(tmpl: str, kwdict: dict) -> list[str]:
    """
    Expand a string "...<keyword1>...<keyword2>...".

    keyword? is expanded with `kwdict`.
    """
    elems = []

    in_keyword = False
    word = ""
    for ch in tmpl:
        if in_keyword:
            if ch == '>':
                elems.append(kwdict[word])
                in_keyword = False
                word = ""
                continue
            if ch == '<':
                raise RuntimeError("Invalid template (tmpl)")
        else:
            if ch == '<':
                if word != "":
                    elems.append(word)
                    word = ""
                in_keyword = True
                continue
            if ch == '>':
                raise RuntimeError("Invalid template (tmpl)")

        word += ch

    if word != "":
        elems.append(word)

    return elems


def output_path(expt: Experiment, var: Variant,
                cmip7name: str) -> pathlib.Path:
    """
    Return a path to output files.
    """
    realm, root, suffix, freq, region = vn.decompose_cmip7_name(cmip7name)

    kwdict = {
        'drs_specs': cv_utils._CV['drs_specs'],
        'mip_era': cv_utils._CV['mip_era'],
        'activity_id': cv_utils.activity_id(expt.name),
        'experiment_id': expt.name,
        'variant_label': str(var),
        'region': region,
        'frequency': freq,
        'variable_id': root,
        'branding_suffix': suffix,
        'grid_label': model.GRID_BY_REALM[realm].label,
        'version': os.getenv('CMOR_DRS_VERSION') or '',
    }
    kwdict.update(model.ATTRIBUTES)

    tmpl = cv_utils.entries_in_CV('DRS')['directory_path_template']
    path = _expand_template(tmpl, kwdict)
    while path[-1] == '':
        path.pop(-1)

    return pathlib.Path(*path)
