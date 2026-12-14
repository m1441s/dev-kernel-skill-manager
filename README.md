# DEV KERNEL Skill Manager 0.2.1

Manage AI assistant skills locally. Browse 100 built-in skills, scan local folders, or preview packages from public GitHub repositories. Search by category, select a preset, and review changes before installation.

## Downloads

[Download v0.2.1 from GitHub Releases](https://github.com/m1441s/dev-kernel-skill-manager/releases/tag/v0.2.1). Download the ZIP for your platform and extract the complete archive. Python is bundled.

| Platform | Launch | Release status |
| --- | --- | --- |
| [macOS 13+ on Apple Silicon](source/Quick%20Start.txt) | Open the app in Finder | Ad-hoc signed and not notarized. Gatekeeper may block launch. |
| [Windows 11 x64](windows/Windows%20Quick%20Start.txt) | Open the EXE alongside its engine folder | Unsigned preview. Requires .NET Framework 4.8 or later. Native Windows launch remains unverified. |

## Screenshots

| Browse the library | Choose a preset |
| --- | --- |
| ![Built-in library with skill details](docs/Library.png) | ![Nine editable skill presets](docs/Presets.png) |

Captured on macOS in v0.2. The Windows preview uses a different interface.

## First run

1. Browse the built-in library or scan a trusted folder containing SKILL.md packages.
2. Select skills individually or start with one of nine presets. Check the destination, license and supporting files.
3. Review the proposed changes and apply them to a supported agent, or export for manual setup. Use rollback to undo a managed installation.

GitHub discovery sends requests to GitHub. Imported skills stay inactive until installed. Inspect scripts and instructions before approval. A license check cannot establish that a package is safe.

## Credits

See [skill credits and third-party notices](THIRD_PARTY_NOTICES.md) for the five Superpowers adaptations, seven owner-provided skills and 88 AI-assisted catalog skills.

## Application license

The app is free for personal, noncommercial use. Commercial use requires prior written permission from the DEV KERNEL rights holder. Share the official release link. Redistribution requires separate permission. The bundled skills retain their MIT licenses. See the [Personal Use License](LICENSE.txt) for details and how to request permission. The application is source-available.

## Project layout

The source folder contains the SwiftUI macOS app, Python engine, tests, shared icon assets, notices and 100 packaged skills. The windows folder contains the Windows Forms interface, platform-specific engine, tests and builder. The bundled library is ready to use. Skip generate.py, which requires original authoring inputs.

## Build Windows x64

Use a clean extraction with Python 3.12+ and the .NET Framework 4.8 compiler on Windows or Mono mcs on macOS. Run from windows in PowerShell (use curl and python3 on macOS).

    mkdir work
    curl.exe -qfsS https://www.python.org/ftp/python/3.13.17/python-3.13.17-embed-amd64.zip -o work/runtime.zip
    python -B build.py

The builder verifies SHA-256 before extraction and creates output and the Windows ZIP. Extract the whole release ZIP on Windows 11 x64 and launch the application. Python is bundled in that release. Run the executable with --check-library to check the bundled library and presets without opening the UI. Exit code 0 means success.

To run engine tests, copy source/test*.py, source/BuiltIn and source/Licenses plus windows/src/*.py into a fresh test directory. In that directory run python -B -m unittest. Windows-specific simulation tests use a macOS development host.

## Build macOS arm64

Use Apple Silicon with Xcode command line tools and python.org universal Python 3.12 installed in /Library/Frameworks. From the extracted root run

    mkdir -p work
    cd source
    bash release.sh output

Keep the platform directories together. Use a new extraction for each build. Review the platform quick-start guides and license notices before distribution.
