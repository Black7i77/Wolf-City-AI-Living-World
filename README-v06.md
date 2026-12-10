# Wolf City AI — v0.6 Neural Horizons
An add-on for the v0.5 Evergreen Harbour source tree (Black7i77/Wolf-City-AI-Living-World).

Close the current city application. Unzip all files into its existing repository root (the folder containing main.py, world.py and pixel.py). No existing source files are replaced. If v0.5 dependencies aren't installed yet, follow its original README/run.sh first. On Linux:

    .venv/bin/python -m unittest -v test_horizons
    .venv/bin/python horizons.py --preview horizons-preview.png
    .venv/bin/python horizons.py

The launcher copies the original Evergreen Harbour SQLite database into evergreen-v06.sqlite3 only on the first launch if the original exists. It never replaces an existing v0.6 database. Existing original buildings, citizens and IDs remain intact; if there is no original database, a fresh city is created. The optional --save flag overrides this default: use only a compatible Evergreen Harbour database and a separate copy if you want to preserve it. The original application retains its v0.5 window title and existing controls. Maximize the window for the wide side panel. The preview renders a fresh sample city without modifying a save. No GitHub writes have been made.

The new construction policy scores housing, retail, employment and green-space demand; chooses compatible neighboring sites; varies development using seeded pseudorandom choices; and records the architectural plan, reason and timestamp in the existing block dictionary. Architecture names are planning labels, not a new set of custom rendered sprites. Current pixel art is unchanged. The existing five-minute growth schedule, sixty-second construction, citizen routines, traffic, real Sydney calendar, and 24-hour maximum offline catch-up remain in effect. No continuous background service is added. The right side displays demand estimates, the newest construction decision, and saved plan count. The panoramic artwork is a concept illustration, not a live view of the simulated city; it is darkened at night. It is upscaled to 3840 x 2160 from the generated image, not native 4K detail. The engine is rule-based AI, not an LLM or conscious agents.

Five isolated tests cover growth, repeatability, many non-overlapping developments, database copying and panel composition. The existing full Pygame/native engine was not available in the build container, so integration and interactive rendering on the target device still need testing. The patch was written against the repository source read from main. No dependencies beyond the original app's Pillow/Pygame stack are added.
