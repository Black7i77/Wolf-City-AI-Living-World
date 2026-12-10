"""Run on the target OS; PyInstaller does not cross-compile."""
import os
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
ASSET = ROOT/'assets/horizons-4k.jpg'
OUT = ROOT/'desktop-build'
OUT.mkdir(exist_ok=True)
with Image.open(ASSET) as source:
    icon = ImageOps.fit(source.convert('RGB'), (256,256), centering=(.39,.48))
    icon.save(OUT/'wolf-city.png')
    icon.save(OUT/'wolf-city.ico', sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])

windows = sys.platform == 'win32'
if not windows and not sys.platform.startswith('linux'):
    raise SystemExit('Only Windows and Linux builds are supported.')
args = [sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean',
        '--name', 'Wolf-City-AI', '--paths', str(ROOT),
        '--distpath', str(OUT/'dist'), '--workpath', str(OUT/'work'),
        '--specpath', str(OUT), '--collect-data', 'tzdata',
        '--add-data', f'{ASSET}:assets']
if windows:
    args += ['--onefile','--windowed','--icon',str(OUT/'wolf-city.ico')]
else:
    args += ['--onedir']
    for name in ('libwolf_graphics.so','libwolf_lighting.so'):
        library = ROOT/'native'/name
        if not library.is_file():
            raise SystemExit(f'Missing native library: {library}; run bash build-native.sh')
        args += ['--add-binary',f'{library}:native']
args += [str(ROOT/'desktop/launch.py')]
subprocess.run(args, check=True)
