#!/bin/sh
# Makes two small invented disks for the tests. From the main folder:
#   docker run --rm -v "$PWD/backend:/work" python:3.12-slim sh /work/scripts/make_small_images.sh
set -e
apt-get update -qq
apt-get install -y -qq e2fsprogs ntfs-3g gzip >/dev/null 2>&1
cd /tmp
echo "The first text" > first.txt
echo "A quite different second text" > second.txt
# Linux disk: the name old.txt is deleted, and its place now belongs to new.txt.
truncate -s 128K linux.dd
mke2fs -q -t ext2 -b 1024 -N 16 linux.dd
debugfs -w linux.dd -R "write first.txt keep.txt"
debugfs -w linux.dd -R "write second.txt old.txt"
debugfs -w linux.dd -R "ln old.txt new.txt"
# Linux deletes a name by making the entry before it longer, so that readers jump over it.
python - <<'P'
disk = bytearray(open("linux.dd", "rb").read())
keep, old = disk.index(b"keep.txt") - 8, disk.index(b"old.txt") - 8
new = disk.index(b"new.txt") - 8
disk[keep + 4 : keep + 6] = (new - keep).to_bytes(2, "little")
open("linux.dd", "wb").write(disk)
P
# Windows disk (NTFS): a normal file whose name starts with $, beside the files of NTFS itself.
truncate -s 1100K windows.dd
mkntfs -q -F -Q windows.dd >/dev/null 2>&1
ntfscp -f -q windows.dd second.txt '$note.txt' >/dev/null
cp linux.dd /work/tests/samples/linux.dd
gzip -9n < windows.dd > /work/tests/samples/windows.dd.gz
