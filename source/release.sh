#!/bin/bash
set -eu
cd "$(dirname "$0")"
PY=/Library/Frameworks/Python.framework/Versions/3.12/bin/python3
"$PY" -B -m unittest
bash package.sh "$1"
zipfile=DEV-KERNEL-SkillManager-0.2.1-macOS-arm64.zip
test ! -e "../$zipfile"
(cd "../$1" && COPYFILE_DISABLE=1 /usr/bin/zip -q -X -r "../$zipfile" . -x '*.DS_Store')
"$PY" -I verify_zip.py "../$zipfile"
ditto -x -k "../$zipfile" "../work/$1-unpacked"
codesign --verify --deep --strict "../work/$1-unpacked/"*.app
stat -f '%z bytes' "../$zipfile"
shasum -a 256 "../$zipfile"
