"""
sample_tier1.py
"""
import os
import pathlib
import subprocess
import sys

import cmip7pub

_OUTDIR = pathlib.Path(os.getenv('OUTDIR') or './')

_VARIABLES = [
    "atmos.hfls.tavg-u-hxy-u.mon.glb",
    "atmos.hfss.tavg-u-hxy-u.mon.glb",
    "atmos.hurs.tavg-h2m-hxy-u.mon.glb",
    "atmos.huss.tavg-h2m-hxy-u.mon.glb",
    "atmos.pr.tavg-u-hxy-u.mon.glb",
    "atmos.ps.tavg-u-hxy-u.mon.glb",
    "atmos.psl.tavg-u-hxy-u.mon.glb",
    "atmos.rlds.tavg-u-hxy-u.mon.glb",
    "atmos.rlus.tavg-u-hxy-u.mon.glb",
    "atmos.rlut.tavg-u-hxy-u.mon.glb",
    "atmos.rsds.tavg-u-hxy-u.mon.glb",
    "atmos.rsdt.tavg-u-hxy-u.mon.glb",
    "atmos.rsus.tavg-u-hxy-u.mon.glb",
    "atmos.rsut.tavg-u-hxy-u.mon.glb",
    "atmos.sfcWind.tavg-h10m-hxy-u.mon.glb",
    "atmos.tas.tavg-h2m-hxy-u.mon.glb",
    "atmos.tauu.tavg-u-hxy-u.mon.glb",
    "atmos.tauv.tavg-u-hxy-u.mon.glb",
    "atmos.ts.tavg-u-hxy-u.mon.glb",
    "atmos.uas.tavg-h10m-hxy-u.mon.glb",
    "atmos.vas.tavg-h10m-hxy-u.mon.glb",
    "ocean.sos.tavg-u-hxy-sea.mon.glb",
    "ocean.tos.tavg-u-hxy-sea.mon.glb",
    "seaIce.siconc.tavg-u-hxy-u.mon.glb",
]


class NoData(Exception):
    """
    No Data
    """


def check_preconditions():
    """
    sys.exit(1) if any error.
    """
    if not _OUTDIR.is_dir():
        print(f'{_OUTDIR}: No such directory (OUTDIR)')
        sys.exit(1)

    err_found = False
    for v in _VARIABLES:
        try:
            cmip7pub.vn.validate_cmip7_name(v)
        except cmip7pub.cv_utils.InvalidName:
            print(f'{v}: No such variable', file=sys.stderr)
            err_found = True

    if err_found:
        sys.exit(1)


def process_eachrun(exp_id: str, run_no: int, variables: list[str]):
    """
    exp_id: experimental id (defined in CV)
    run_no: run number (1, 2, ...)
    """
    expt = cmip7pub.experiment.lookup_experiment(exp_id)
    if expt is None:
        print(f'{exp_id}: No such experiment')
        return

    exptroot = cmip7pub.datapath.experiment_path(expt, run_no)
    if not exptroot.is_dir():
        print(f'{exptroot}: No such data directory')
        return

    for var in variables:
        try:
            datapaths = cmip7pub.datapath.list_datapaths(expt, run_no, var)
            for path in datapaths:
                if not path.is_file():
                    raise NoData(f'{path}: No such file')

            cmip7pub.mipconv(_OUTDIR, expt, run_no,
                             var, datapaths)

        except subprocess.CalledProcessError as exc:
            sys.exit(1)

        except NoData as exc:
            print(exc, file=sys.stderr)


def main():
    check_preconditions()
    process_eachrun('scen7-h', 1, _VARIABLES)


if __name__ == '__main__':
    main()
