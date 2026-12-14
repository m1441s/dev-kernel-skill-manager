#!/bin/bash
set -eu
cd "$(dirname "$0")"
P=/Library/Frameworks/Python.framework/Versions/3.12
PY=$P/bin/python3
if [ ! -f Kernel.icns ]; then
  swift -module-cache-path /private/tmp/dk-swift-cache-011 icon.swift
  mkdir -p Kernel.iconset
  for n in 16 32 128 256 512; do
    sips -Z "$n" mark.png --out "Kernel.iconset/icon_${n}x${n}.png" >/dev/null
    sips -Z "$((n*2))" mark.png --out "Kernel.iconset/icon_${n}x${n}@2x.png" >/dev/null
  done
  "$PY" icns.py
fi
{
 echo 'DEV KERNEL Skill Manager 0.2.1 — distribution notices. See LICENSE.txt for the separate application terms.'
 echo 'Seven owner-authorized DEV KERNEL skills and 88 AI-assisted catalog skills'
 cat BuiltIn/devkernel-engineering/LICENSE
 echo 'Five ULTRON skills adapted by DEV KERNEL from Superpowers by Jesse Vincent (https://github.com/obra/superpowers)'
 cat BuiltIn/ultron-verification/LICENSE
 echo 'Python 3.12 (selected standard modules, arm64 slice, relocated libraries)'
 cat "$P/lib/python3.12/LICENSE.txt"
 echo 'License reference texts from SPDX license-list-data (https://github.com/spdx/license-list-data). See Resources/Licenses.'
} > Notices.txt
out="../$1"
app="$out/DEV KERNEL Skill Manager 0.2.1.app"
mkdir -p "$out"
"$PY" -I -B runtime.py "$app"
bash swift.sh "$app"
cp ../LICENSE.txt ../THIRD_PARTY_NOTICES.md 'Quick Start.txt' Notices.txt "$out/"
codesign --force --sign - "$app"
codesign --verify --deep --strict "$app"
