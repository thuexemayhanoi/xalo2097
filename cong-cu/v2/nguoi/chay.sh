#!/bin/sh
# chay.sh <script.py> [đối số]: chạy Blender 4.3.2 cùng MPFB2 bản ghim 3dd4b202 và gói tài sản MakeHuman CC0.
# Cần đặt MPFB_NHA = thư mục đã có config/extensions/user_default/mpfb và dữ liệu CC0 (tạo bằng NGUOI-001/khai-v2/dung-va-render.sh).
set -eu
: "${MPFB_NHA:?đặt MPFB_NHA}"
export XDG_CONFIG_HOME="$MPFB_NHA/xdg" BLENDER_USER_CONFIG="$MPFB_NHA/config" BLENDER_USER_EXTENSIONS="$MPFB_NHA/config/extensions" PYTHONDONTWRITEBYTECODE=1
P=$1; shift
exec "${BLENDER:-blender}" -b -t "${LUONG:-2}" --factory-startup --python-exit-code 1 --python "$P" -- "$@"
