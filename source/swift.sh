#!/bin/bash
set -eu
swiftc -swift-version 5 -target arm64-apple-macos13.0 -module-cache-path "$PWD/../work/modules" -parse-as-library Model.swift Window.swift -o "$1/Contents/MacOS/SkillManager"
