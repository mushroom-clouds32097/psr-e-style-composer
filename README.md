<p align="center">
  <img src="assets/app_icon.png" width="96" alt="PSR-E Style Composer icon" />
</p>

# Yamaha PSR-E SFF1 Style Composer

Windows desktop application for composing **Yamaha PSR-E series Style File Format 1 (`.sty` / SFF1)** accompaniment styles from scratch (targeting 2-main entry/mid models such as the **PSR-E353**, **PSR-E373**, and **PSR-E473**).

Exports validated `.sty` files directly to your PC—ready to load via Yamaha Musicsoft Downloader or USB flash drive—while letting you monitor and audition chords live over USB-TO-HOST MIDI.

## Features

- **SFF1 Binary Engine (`src/sff1/`)** — Decoupled VLQ, chunk framing (`MThd`, `MTrk`, `CASM`, `CSEG`, `Sdec`, 27-byte `Ctab`), SMF0 parser/writer with strict same-tick sorting (`Meta → SysEx → CC → Program Change → Note Off → Note On`), PSR-E validator, inspector, diff, and CLI.
- **Drum Sequencer (Ch 9–10)** — 16-step-per-bar velocity grid labeled with GM/Yamaha drum note numbers.
- **Piano Roll (Ch 11–16)** — Move/resize notes, velocity shading, snap grid (`1/4`, `1/8`, `1/16`), and dynamic source-key chord guide highlighting (defaulting to C Major / CM7).
- **Voice Picker & 8-Channel Mixer** — Searchable dropdown backed by an external JSON/CSV Voice List (`data/voices_gm_psre.json`, swap in any PSR-E CSV/JSON via **Load Voices...**), plus `CC 7` volume, `CC 10` pan, `CC 91` reverb, `CC 93` chorus, mute, and solo.
- **Section Switcher & `CASM` Panel** — Switch/add/duplicate/remove sections (`Intro A`, `Main A`, `Fill In AA`, `Main B`, `Fill In BB`, `Ending A`) and edit 27-byte `Ctab` transposition rules per channel.
- **Random Pattern Generator** — One-click cohesive 2-main style generator across 8 musical templates (`Pop Rock`, `8-Beat Ballad`, `Funk Groove`, `Synth Pop`, `Bossa Latin`, `Classic Waltz` in `3/4`, `Country Beat`, `Swing Blues`) with matched tempos, meters, voices, and strict PSR-E validation.
- **Live Chord-Audition Simulator & MIDI In Tracking** — Quick chord buttons (`C`, `Dm`, `F`, `G7`, `Am`), custom root/type selector, and live **MIDI In** keyboard chord detection so playing chords on your connected PSR-E transposes the preview loop in real time via approximate `NTR`/`NTT` rules.

## Download (Windows Installer)

Grab the latest **`PSR-E_Style_Composer_Setup.exe`** from the [Releases](https://github.com/mushroom-clouds32097/psr-e-style-composer/releases) page—no Python installation required.

## Run from Source

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install PySide6 python-rtmidi pytest
.\.venv\Scripts\python.exe run_composer.py
```

*(On Windows you can also double-click `Start Composer.bat`.)*

## Tests & CLI

```powershell
# Run automated test suite (45 tests)
.\.venv\Scripts\python.exe -m pytest -v

# Phase 1 SFF1 CLI
$env:PYTHONPATH="src"
.\.venv\Scripts\python.exe -m sff1 inspect samples\starter_pop_rock.sty
.\.venv\Scripts\python.exe -m sff1 decode samples\starter_pop_rock.sty out.json
.\.venv\Scripts\python.exe -m sff1 encode out.json out.sty
.\.venv\Scripts\python.exe -m sff1 diff samples\starter_pop_rock.sty out.sty

# Check detected Windows MIDI output ports
.\.venv\Scripts\python.exe -m audio ports
```

## Rebuild Installer

```powershell
.\.venv\Scripts\python.exe scripts\generate_icon.py
.\.venv\Scripts\pyinstaller.exe --noconfirm --clean --onedir --windowed --name "PSR-E Style Composer" --icon "assets\app_icon.ico" --paths "src" --add-data "data\voices_gm_psre.json;data" --add-data "assets\app_icon.ico;assets" --add-data "assets\app_icon.png;assets" --hidden-import "rtmidi" --exclude-module "PySide6.QtWebEngineCore" --exclude-module "PySide6.QtWebEngineWidgets" --exclude-module "PySide6.QtWebEngineQuick" --exclude-module "PySide6.QtPdf" --exclude-module "PySide6.QtPdfWidgets" --exclude-module "PySide6.Qt3DCore" --exclude-module "PySide6.QtQml" --exclude-module "PySide6.QtQuick" run_composer.py
& "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" installer\setup.iss
```

## License

[MIT](LICENSE)
