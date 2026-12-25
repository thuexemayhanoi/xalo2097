#!/bin/sh
# Quay trọn một cảnh: quay.sh <blender> <to_khai.json> <thu_muc> <ra.mp4> [W H spp so_moc buoc_lop]
set -e; B=$1; K=$2; D=$3; R=$4; W=${5:-1280}; H=${6:-720}; P=${7:-16}; M=${8:-3}; T=${9:-2}; Q=$(dirname "$0"); mkdir -p "$D"
$B -b --factory-startup -P $Q/xep.py -- $K $D/canh.blend | grep "^XEP\|rror" 
N=$(python3 -c "import json;k=json.load(open('$K'));print(round(k['giay']*k.get('fps',24)))")
$B -b $D/canh.blend -P $Q/moc.py -- $D $W $H $P 1 $N $M ca | grep "^MOC\|^VITRI\|rror"
$B -b $D/canh.blend -P $Q/lop.py -- $D $W $H 12 1 $N $T | grep "^BONG\|rror" || true
python3 $Q/chieu.py $D $R 24
