#!/bin/sh
# Makes tests/samples/usb-stick.dd, a small invented USB stick. Everything in it is harmless.
# From the main folder:
#   docker run --rm -v "$PWD/backend:/work" python:3.12-slim sh /work/scripts/make_sample_image.sh
set -e
apt-get update -qq
apt-get install -y -qq dosfstools mtools >/dev/null
pip install -q pillow
cd /tmp
python - <<'P'
from PIL import Image
from PIL.TiffImagePlugin import IFDRational as R

exif = Image.Exif()
exif[271], exif[272] = "Samsung", "Galaxy A14"
exif.get_ifd(0x8769)[36867] = "2026:11:28 22:47:10"
exif.get_ifd(0x8825).update(
    {1: "N", 2: (R(31), R(35), R(33)), 3: "E", 4: (R(74), R(18), R(34))}
)
Image.new("RGB", (320, 240), "#5B7C85").save("night photo.jpg", exif=exif)
open("holiday.jpg", "wb").write(b"MZ" + b"This is not a real program. " * 20)
open("shopping list.txt", "w").write("Milk, bread, eggs\n")
open("meeting plan.txt", "w").write("Meet at the old bridge at 23:00. Delete this after reading.\n")
open("market links.txt", "w").write("Invented address: " + "casetracedemo234" * 3 + "example2.onion\n")
P
touch -d "2026-11-20 10:15:00" "shopping list.txt"
touch -d "2026-11-28 22:47:10" "night photo.jpg"
touch -d "2026-11-29 01:12:00" "holiday.jpg"
touch -d "2026-11-29 01:20:00" "market links.txt"
touch -d "2026-11-29 01:31:00" "meeting plan.txt"
truncate -s 1440K usb.dd
mkfs.vfat -n EVIDENCE usb.dd >/dev/null
mmd -i usb.dd ::/Photos
mcopy -m -i usb.dd "night photo.jpg" holiday.jpg ::/Photos/
mcopy -m -i usb.dd "shopping list.txt" "market links.txt" "meeting plan.txt" ::/
mdel -i usb.dd "::/market links.txt" "::/meeting plan.txt"
mkdir -p /work/tests/samples
cp usb.dd /work/tests/samples/usb-stick.dd
