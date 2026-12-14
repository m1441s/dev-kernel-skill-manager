#!/bin/bash
set -eu
app="../work/DEV KERNEL Skill Manager 0.2.1.app"
swiftc -swift-version 5 -target arm64-apple-macos13.0 -module-cache-path "$PWD/../work/modules" -parse-as-library -D SNAPSHOT Model.swift Window.swift Snapshot.swift -o "$app/Contents/MacOS/SkillManager"
cp bridge.py github.py skill_manager.py "$app/Contents/Resources/"
codesign --force -s - "$app"
