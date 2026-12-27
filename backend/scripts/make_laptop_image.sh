#!/bin/sh
# Makes tests/samples/laptop.dd, a small disk with the invented email, browser history and a log.
# Run make_sample_files.py first. Then, from the main folder:
#   docker run --rm -v "$PWD/backend:/work" python:3.12-slim sh /work/scripts/make_laptop_image.sh
set -e
apt-get update -qq
apt-get install -y -qq dosfstools mtools >/dev/null
cd /tmp
cp /work/tests/samples/phishing.eml /work/tests/samples/History .
cp /work/tests/samples/new-user.evtx Security.evtx
printf 'MZThis is not a real program.' > viewer.exe
touch -d "2026-11-28 08:58:12" phishing.eml
touch -d "2026-11-28 21:41:00" History Security.evtx
touch -d "2026-11-28 09:09:30" viewer.exe
truncate -s 1440K laptop.dd
mkfs.vfat -n LAPTOP laptop.dd >/dev/null
mmd -i laptop.dd ::/Mail ::/Browser ::/Logs ::/Downloads
mcopy -m -i laptop.dd phishing.eml ::/Mail/
mcopy -m -i laptop.dd History ::/Browser/
mcopy -m -i laptop.dd Security.evtx ::/Logs/
mcopy -m -i laptop.dd viewer.exe ::/Downloads/
mdel -i laptop.dd ::/Downloads/viewer.exe
cp laptop.dd /work/tests/samples/laptop.dd
