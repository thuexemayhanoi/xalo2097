#!/bin/sh
# Quay trọn một cảnh: quay.sh <blender> <to_khai.json> <thu_muc> <ra.mp4> [W H spp so_moc buoc_lop]
set -e; B=$1; K=$2; D=$3; R=$4; W=${5:-1280}; H=${6:-720}; P=${7:-16}; M=${8:-3}; T=${9:-2}; Q=$(dirname "$0"); mkdir -p "$D"; [ -n "$LUONG" ] && B="$B -t $LUONG"
# bản đồ vị trí tạm cỡ 10 MB một khung: cần chỗ trống trước khi quay, xong thì tự xóa
TRONG=$(df -Pm "$D" | awk 'NR==2{print $4}'); [ "$TRONG" -gt 5000 ] || { echo "HET CHO: còn $TRONG MB, cần 5000"; exit 3; }
# tờ khai đổi thì khung cũ không còn đúng: xóa để quay lại từ đầu
DAU=$(cat "$K" | md5sum | cut -d" " -f1)-$W-$H-$P-$M-$T; [ "$DAU" = "$(cat "$D/dau.txt" 2>/dev/null)" ] || { rm -f "$D"/moc*_*.* "$D"/moc.json "$D"/vt_*.exr "$D"/lop_*.png "$D"/bong*_*.png; echo "$DAU" > "$D/dau.txt"; }
cp "$K" "$D/to_khai.json"; $B -b --factory-startup -P $Q/xep.py -- $K $D/canh.blend | grep "^XEP\|^NHE\|rror" 
N=$(python3 -c "import json;k=json.load(open('$K'));print(round(k['giay']*k.get('fps',24)))")
[ -s $D/moc.json ] || { rm -f $D/moc_*.png; $B -b $D/canh.blend -P $Q/moc.py -- $D $W $H $P 1 $N $M vitri | grep "^VITRI\|rror"; python3 $Q/chon_moc.py $D $M; }
$B -b $D/canh.blend -P $Q/moc.py -- $D $W $H $P 1 $N $M moc | grep "^MOC\|rror"
$B -b $D/canh.blend -P $Q/lop.py -- $D $W $H ${LOP_SPP:-8} 1 $N $T | grep "^BONG\|rror" || true
python3 $Q/chieu.py $D $R 24
X=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$R")
[ "$X" = "$N" ] || { echo "THIEU KHUNG: $X/$N"; exit 4; }
rm -f "$D"/vt_*.exr
