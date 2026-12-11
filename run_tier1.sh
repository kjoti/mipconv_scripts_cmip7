#!/bin/sh
#
# run_tier1.sh
#
export CMIP7_ENV=${HOME}/cmip7_env

#
# CMIP/CMOR
#
export MIP_TABLE_DIR=${CMIP7_ENV}/share/WCRP-CMIP/cmip7-cmor-tables/tables
export CMOR_DRS_VERSION="v20261211"

#
# mipconv/libgtool3
#
export MIPCONV_EXE=${CMIP7_ENV}/bin/mipconv
export GTAX_PATH=${CMIP7_ENV}/share/gtool3/axes

#
# Input data / Output directory
#
export DATAROOT="/SET/YOUR/INPUT/DATAPATH"
export OUTDIR=${CMIP7_ENV}/out

[ -d $OUTDIR ] || mkdir $OUTDIR

python3 sample_tier1.py
