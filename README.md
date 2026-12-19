# Wolf City AI Living World v0.5 — Christmas Magic
## Evergreen Harbour

An upgraded independent coastal city built on the v0.4 hybrid engine. Willow Bay is unchanged. Original procedural pixel art, real Australian local time (Australia/Sydney), no network or mining, and no Unity/Godot.

### Linux quick start

Install native compilers if needed (Kali/Debian):

```sh
sudo apt install g++ rustc python3-venv
bash run.sh
```

`run.sh` compiles two shared libraries from local source using `build-native.sh`, creates a Python virtual environment and installs Pygame/Pillow/tzdata if missing. A missing compiler selects the respective fallback; a compiler error stops the build with the error visible. No prebuilt binaries are shipped. Python 3.10+ is required. If your default Python cannot install Pygame, use an already supported interpreter via `PYTHON=/path/to/python bash run.sh`.

The startup console and footer show which native components are active. Rust graphics means the clipped tile compositor is active, not a complete Rust graphics engine. C++ lighting performs ambient tinting and warm local streetlamp glow. Pillow still creates and scales original pixel sprites, draws the UI and handles the fallback. Pygame displays the final frame. All three layers communicate via a small C ABI using Python ctypes.

### Controls

WASD/arrows pan, mouse wheel or +/- zoom, Home fits the city, click a visible citizen or residential block to inspect a resident (click again to cycle through residents), N/P cycles citizens including sleepers, L toggles steady lights, F5 saves, Escape exits. Rendering targets 20 FPS; real calendar and traffic are independent of that limit. Growth begins every five real minutes, construction lasts one minute. The fresh city has 160 citizens and 80 completed blocks, with new construction already underway.

### Citizen intelligence

Each citizen has stable kindness, sociability, creativity, confidence and ambition scores. Sociability and ambition influence their activity choices; kindness and sociability influence encounters. Creativity and confidence are stored as deterministic traits for future uses. Every simulated hour, citizens at the same destination may meet, build a bond and eventually become friends. Unpartnered adult friends may start dating after at least three real days of acquaintance; married couples require at least seven additional days dating and a strong bond, and then share a home. Encounters and milestones are probabilistic, not guaranteed on a specific day. Existing simulated couples and friends may exchange gifts on Christmas Day if they have funds. Relationships and partner IDs persist in SQLite. Birthdays increment age. Babies, parent-child relationships, breakups, individual dialogue and neural models are not implemented. Citizens are not conscious.

### Christmas and save data

December 1–25: gently animated coloured roof lights, wreaths, gifts, decorated trees and glowing golden stars. Festive plazas replace park centerpieces during this period. The animation layer uses C++ additive light blending when available, with a matching Pillow fallback. At very distant zoom levels the tiny lights are omitted. Press L for steady lights; this does not change the calendar. December 25: falling snow, snow-covered roofs and holiday activity automatically. Snow coverage is calendar-driven, not a physical accumulation simulation. No F9 toggle. Offline catch-up is capped at the latest 24 hours; nothing runs in the background while closed. Default save: `${XDG_DATA_HOME:-$HOME/.local/share}/wolf-living-world/evergreen-v04.sqlite3`. v0.5 loads the same Evergreen Harbour database as v0.4; close v0.4 before launching and make a backup of the database if desired. The existing schema is compatible, and the new optional life-event list defaults to empty on older saves. Willow Bay remains separate. Do not point `--save` at an old city file.

### Testing

```sh
bash build-native.sh
.venv/bin/python -m unittest -v test_world test_hybrid test_christmas
.venv/bin/python main.py --preview christmas.png --date 2026-12-25T22:00:00
```

The date override is preview-only; it never changes saved data. In the build environment, 29 tests passed and the Rust-native test was skipped because rustc was unavailable. C++ was compiled and exercised in actual rendered frames. Tests also verify calendar dates, animation phases, steady-light mode, clipped colored glow, fallback parity, sleeping resident selection and life-event persistence. The citizen inspector now reports actual scheduled activity, wake-up time, job, relationships, friends, personality highlights, birthday and money. The newest social milestone remains visible separately from the rolling construction journal. Pygame interactive window and full three-language build still need testing on Linux with the compilers installed. No real laptop temperature measurements have been made. Art is an incremental improvement over v0.3, not yet the highly detailed concept-art target. The existing traffic system is destination-based; intersection control remains basic.

Original code and documentation are [source-available under the Wolf-City-AI-Living-World Non-Commercial Licence 1.0](LICENSE). Free personal and educational use, modification and sharing are permitted for non-commercial purposes with attribution. Commercial use, including resale and internal business use, requires prior written permission. Third-party terms and earlier grants remain in force. [Previous licence](https://github.com/Black7i77/Wolf-City-AI-Living-World/blob/2ea802d006b8cd6db67898bbad618a4ed8ec88fb/LICENSE).
