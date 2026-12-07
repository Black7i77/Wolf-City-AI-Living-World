# Wolf AI Living World v0.3 — Neon Horizons

A peaceful, offline, real-time pixel-art civilisation by Wolf Studio. Python/Pygame with a custom Pillow renderer; no Godot, Unity, cloud AI, or copied commercial game assets. The graphics are drawn from live world data, not a static concept image.

## Run on Linux

Close v0.2 before upgrading. Extract this folder and run `bash run.sh`. Python 3.12 or 3.13 is recommended if your current Python has no compatible Pygame wheel. The launcher installs dependencies on the first run (internet may be needed); gameplay is offline. If needed use `PYTHON=python3.13 bash run.sh`.

Controls: WASD/arrows to pan; mouse wheel or +/- to zoom; Home to fit the city; click an outdoor citizen to inspect; F5 to save; Esc to exit. Resize/maximise the window as desired.

## New in v0.3

- 80 initial completed city blocks, 160 citizens and an active construction project. An existing town may have more blocks/people.
- High-detail, 192-pixel procedural tiles with multiple homes per block, colourful shop awnings, towers, parks, blossoms, coastline piers, and snowy variants.
- Live minimap, district labels, city dashboard and zoomable 1440x900 internal view.
- Traffic travels between different destinations on a connected road graph, pauses after arrival, and chooses another route. The old repeating per-tile car animation has been removed. Basic same-lane following is included; vehicles can still overlap at junctions and do not simulate full traffic laws or parking.
- Construction has visible stages; the city still starts projects every five real minutes, with one-minute construction. This deliberately speeds up building relative to real life while retaining the actual calendar clock.
- Automatic December 25 snow and festive decorations; New Year and Easter calendar events. No snow toggle.

## Save migration

Default saves are under `${XDG_DATA_HOME:-$HOME/.local/share}/wolf-living-world/`. On first launch, v0.3 copies the v0.2 database (or v0.1 if no v0.2 exists) with SQLite backup to `world-v03.sqlite3`. Existing block indices, citizen records and history are retained; additional districts and residents are introduced during migration. Original databases are not modified. Keep backups of important saves. For a separate test city use `bash run.sh --save /tmp/wolf-test-v03.sqlite3`.

## Test and inspect

`python -m unittest -v` after installing dependencies. For render-only previews without changing the save:

```
python main.py --preview day.png --date 2026-12-07T12:15:00
python main.py --preview christmas.png --date 2026-12-25T12:15:00
```

15 automated tests cover calendar, save/restore, simulated migration, growth, agent schedules, route connectivity, traffic trip completion, camera and rendered frames. The interactive Pygame window was not tested in the packaging environment because Pygame was unavailable there.

## Limitations

This is a playable early prototype, not the full illustrated metropolis. The renderer still uses a regular street grid. Railways, stadiums, complex bridges, organic terrain, true parking and traffic lights remain future work. Citizens have rule-based schedules and decisions, not neural AI. Cars are independent simulation agents, not yet tied to named citizens. Vehicle movement state resets each launch; the city, people and events persist. Offline catch-up remains capped at 24 hours. Rendering performance on very large worlds has not been established.

The goal is a cosy virtual place that celebrates special occasions alongside the player, as an enjoyable activity rather than a replacement for human connection.
