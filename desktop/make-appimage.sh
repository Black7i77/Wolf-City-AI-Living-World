#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
root="$PWD/desktop-build"
app="$root/WolfCity.AppDir"
mkdir -p "$app/usr/bin" "$root/release"
cp -a "$root/dist/Wolf-City-AI/." "$app/usr/bin/"
cp "$root/wolf-city.png" "$app/wolf-city.png"
cat > "$app/AppRun" <<'EOF'
#!/bin/sh
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec "$HERE/usr/bin/Wolf-City-AI" "$@"
EOF
chmod +x "$app/AppRun"
cat > "$app/wolf-city.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Wolf City AI
Comment=Real-time autonomous city simulation
Exec=Wolf-City-AI
Icon=wolf-city
Terminal=false
Categories=Game;Simulation;
EOF
curl --fail --location --retry 3 -o "$root/appimagetool" \
  https://github.com/AppImage/appimagetool/releases/download/1.9.1/appimagetool-x86_64.AppImage
chmod +x "$root/appimagetool"
ARCH=x86_64 APPIMAGE_EXTRACT_AND_RUN=1 "$root/appimagetool" --no-appstream "$app" "$root/release/Wolf-City-AI-Linux-x86_64.AppImage"
chmod +x "$root/release/Wolf-City-AI-Linux-x86_64.AppImage"
