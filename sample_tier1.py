"""
sample_tier1.py
"""
import itertools
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

import cmip7pub

_OUTDIR = pathlib.Path(os.getenv('OUTDIR') or './')

_VARIABLES = [
    [   # mon 2D
        "atmos.clivi.tavg-u-hxy-u.mon.glb",
        "atmos.clt.tavg-u-hxy-u.mon.glb",
        "atmos.clwvi.tavg-u-hxy-u.mon.glb",
        "atmos.evspsbl.tavg-u-hxy-u.mon.glb",
        "atmos.hfls.tavg-u-hxy-u.mon.glb",
        "atmos.hfss.tavg-u-hxy-u.mon.glb",
        "atmos.hurs.tavg-h2m-hxy-u.mon.glb",
        "atmos.huss.tavg-h2m-hxy-u.mon.glb",
        "atmos.pr.tavg-u-hxy-u.mon.glb",
        "atmos.prc.tavg-u-hxy-u.mon.glb",
        "atmos.prsn.tavg-u-hxy-u.mon.glb",
        "atmos.prw.tavg-u-hxy-u.mon.glb",
        "atmos.ps.tavg-u-hxy-u.mon.glb",
        "atmos.psl.tavg-u-hxy-u.mon.glb",
        "atmos.rlds.tavg-u-hxy-u.mon.glb",
        "atmos.rldscs.tavg-u-hxy-u.mon.glb",
        "atmos.rlus.tavg-u-hxy-u.mon.glb",
        "atmos.rluscs.tavg-u-hxy-u.mon.glb",
        "atmos.rlut.tavg-u-hxy-u.mon.glb",
        "atmos.rlutcs.tavg-u-hxy-u.mon.glb",
        "atmos.rsds.tavg-u-hxy-u.mon.glb",
        "atmos.rsdscs.tavg-u-hxy-u.mon.glb",
        "atmos.rsdt.tavg-u-hxy-u.mon.glb",
        "atmos.rsus.tavg-u-hxy-u.mon.glb",
        "atmos.rsuscs.tavg-u-hxy-u.mon.glb",
        "atmos.rsut.tavg-u-hxy-u.mon.glb",
        "atmos.rsutcs.tavg-u-hxy-u.mon.glb",
        "atmos.sfcWind.tavg-h10m-hxy-u.mon.glb",
        "atmos.tas.tavg-h2m-hxy-u.mon.glb",
        "atmos.tauu.tavg-u-hxy-u.mon.glb",
        "atmos.tauv.tavg-u-hxy-u.mon.glb",
        "atmos.ts.tavg-u-hxy-u.mon.glb",
        "atmos.uas.tavg-h10m-hxy-u.mon.glb",
        "atmos.vas.tavg-h10m-hxy-u.mon.glb",
        "ocean.sos.tavg-u-hxy-sea.mon.glb",
        "ocean.tos.tavg-u-hxy-sea.mon.glb",
        "ocean.zos.tavg-u-hxy-sea.mon.glb",
        "seaIce.siconc.tavg-u-hxy-u.mon.glb",
    ],
    [   # mon p19
        "atmos.hur.tavg-p19-hxy-air.mon.glb",
        # "atmos.hus.tavg-p19-hxy-air.mon.glb",
        "atmos.ta.tavg-p19-hxy-air.mon.glb",
        "atmos.ua.tavg-p19-hxy-air.mon.glb",
        "atmos.va.tavg-p19-hxy-air.mon.glb",
        "atmos.wap.tavg-p19-hxy-air.mon.glb",
        "atmos.zg.tavg-p19-hxy-air.mon.glb",
    ],
    [   # mon alev
        "atmos.cl.tavg-al-hxy-u.mon.glb",
        "atmos.cli.tavg-al-hxy-u.mon.glb",
        "atmos.clw.tavg-al-hxy-u.mon.glb",
    ],
    [   # mon olev
        "ocean.so.tavg-ol-hxy-sea.mon.glb",
        "ocean.thetao.tavg-ol-hxy-sea.mon.glb",
        "ocean.uo.tavg-ol-hxy-sea.mon.glb",
        "ocean.vo.tavg-ol-hxy-sea.mon.glb",
        "ocean.wo.tavg-ol-hxy-sea.mon.glb",
    ],
    [   # day 2D
        "atmos.clt.tavg-u-hxy-u.day.glb",
        "atmos.hurs.tavg-h2m-hxy-u.day.glb",
        "atmos.huss.tavg-h2m-hxy-u.day.glb",
        "atmos.pr.tavg-u-hxy-u.day.glb",
        "atmos.ps.tavg-u-hxy-u.day.glb",
        "atmos.psl.tavg-u-hxy-u.day.glb",
        "atmos.rsds.tavg-u-hxy-u.day.glb",
        "atmos.sfcWind.tavg-h10m-hxy-u.day.glb",
        "atmos.tas.tavg-h2m-hxy-u.day.glb",
        "atmos.tas.tmax-h2m-hxy-u.day.glb",
        "atmos.tas.tmin-h2m-hxy-u.day.glb",
        "atmos.uas.tavg-h10m-hxy-u.day.glb",
        "atmos.vas.tavg-h10m-hxy-u.day.glb",
        "ocean.sos.tavg-u-hxy-sea.day.glb",
        "ocean.tos.tavg-u-hxy-sea.day.glb",
        "seaIce.siconc.tavg-u-hxy-u.day.glb",
        "ocean.zos.tavg-u-hxy-sea.day.glb",
    ],
    [   # day p19
        "atmos.hur.tavg-p19-hxy-air.day.glb",
        # "atmos.hus.tavg-p19-hxy-air.day.glb",
        "atmos.ta.tavg-p19-hxy-air.day.glb",
        "atmos.ua.tavg-p19-hxy-air.day.glb",
        "atmos.va.tavg-p19-hxy-air.day.glb",
        "atmos.wap.tavg-p19-hxy-air.day.glb",
        "atmos.zg.tavg-p19-hxy-air.day.glb",
    ],
    [   # 6hr
        "atmos.hurs.tavg-h2m-hxy-u.6hr.glb",
        "atmos.ta.tpt-p3-hxy-air.6hr.glb",
        "atmos.ua.tpt-p3-hxy-air.6hr.glb",
        "atmos.va.tpt-p3-hxy-air.6hr.glb",
    ],
    [   # 3hr
        "atmos.huss.tpt-h2m-hxy-u.3hr.glb",
        "atmos.pr.tavg-u-hxy-u.3hr.glb",
        "atmos.tas.tpt-h2m-hxy-u.3hr.glb",
        "atmos.uas.tpt-h10m-hxy-u.3hr.glb",
        "atmos.vas.tpt-h10m-hxy-u.3hr.glb",
    ],
    [   # 1hr
        "atmos.pr.tavg-u-hxy-u.1hr.glb",
    ],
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
    for v in itertools.chain.from_iterable(_VARIABLES):
        try:
            cmip7pub.vn.validate_cmip7_name(v)
            expr = cmip7pub.preprocess.expr_of_preprocess(v)
            if expr is None:
                _ = cmip7pub.datapath.hist_filename(v)
        except cmip7pub.cv_utils.InvalidName:
            print(f'{v}: No such variable in MIP tables', file=sys.stderr)
            err_found = True
        except KeyError:
            print(f'{v}: Unsupported variable (No datapath)', file=sys.stderr)
            err_found = True

    if err_found:
        sys.exit(1)


def process_var_with_expr(expt: cmip7pub.Experiment, run_no: int,
                          name: str, expr: str, tmpdir: str):
    """
    Process a variable with the preprocess (`expr`)
    """
    in_data = cmip7pub.data_for_preprocess(expt, run_no, name)
    for x in in_data:
        for path in x.paths:
            if not path.is_file():
                raise NoData(f'{path}: No such file')

    tmpfiles = cmip7pub.apply_expression(tmpdir, in_data, expr)
    cmip7pub.mipconv(_OUTDIR, expt, run_no, name, tmpfiles)
    cmip7pub.repack(_OUTDIR, expt, run_no, name)


def process_var(expt: cmip7pub.Experiment, run_no: int, name: str):
    """
    Process a variable (as it is).
    """
    datapaths = cmip7pub.datapath.list_datapaths(expt, run_no, name)
    for path in datapaths:
        if not path.is_file():
            raise NoData(f'{path}: No such file')

    cmip7pub.mipconv(_OUTDIR, expt, run_no, name, datapaths)
    cmip7pub.repack(_OUTDIR, expt, run_no, name)


def process_run(exp_id: str, run_no: int, cmip7names: list[str]):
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

    for name in cmip7names:
        try:
            expr = cmip7pub.preprocess.expr_of_preprocess(name)
            if expr is not None:
                tmpdir = tempfile.mkdtemp()
                try:
                    process_var_with_expr(expt, run_no, name, expr, tmpdir)
                finally:
                    shutil.rmtree(tmpdir)
            else:
                process_var(expt, run_no, name)

        except subprocess.CalledProcessError:
            sys.exit(1)

        except NoData as exc:
            print(exc, file=sys.stderr)


def main():
    check_preconditions()
    process_run('scen7-h', 1, _VARIABLES[0])


if __name__ == '__main__':
    main()
