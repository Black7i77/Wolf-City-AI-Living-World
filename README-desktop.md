# Wolf City AI v0.6.3 — Neural Horizons

Desktop distribution for 64-bit Windows and Linux. Download the matching asset from the GitHub Releases page, not the automatically generated source ZIP. The build workflow runs on each platform separately and creates a **draft** release only after both build jobs succeed. A maintainer must review and publish it.

## Windows

Download `Wolf-City-AI-Windows-x64.exe` and double-click. No Python or compilers needed. The executable is unsigned; Windows may show a reputation warning. Verify the source and SHA256 checksum before running. The Windows version uses the existing Pillow fallback, not the Linux native libraries. Performance may differ.

## Linux

Download `Wolf-City-AI-Linux-x86_64.AppImage`, mark it executable in file properties and open it. Alternatively:

```sh
chmod +x Wolf-City-AI-Linux-x86_64.AppImage
./Wolf-City-AI-Linux-x86_64.AppImage
```

If FUSE is unavailable, try `./Wolf-City-AI-Linux-x86_64.AppImage --appimage-extract-and-run`. Modern 64-bit desktop Linux required; compatibility with every distribution is not guaranteed. Built on Ubuntu 22.04 with the existing Rust and C++ native libraries.

The app uses the existing Evergreen Harbour save path (`${XDG_DATA_HOME:-$HOME/.local/share}/wolf-living-world/evergreen-v06.sqlite3`), including on Windows for compatibility with the source version. Never run two instances against the same database. The first launch can copy a compatible v0.4 save if one exists; it never overwrites the existing v0.6 save. Time zone is detected locally; optional `WOLF_CITY_TZ` override remains supported. Desktop packaging does not change the simulation itself.

## Maintainer

Push the packaging files to the existing repository, then push the `v0.6.3` tag. Alternatively run **Wolf City desktop builds** manually under Actions to generate test artifacts without a release. The workflow tests the source and validates a rendered preview from each packaged build. It does not exercise the full interactive GUI. Test the actual downloads on target computers before publishing the draft. If a draft already exists, the release creation step refuses to replace it; review its assets manually. GitHub Actions must be enabled and the workflow token allowed to create releases. No personal save files or local build outputs should be committed.
