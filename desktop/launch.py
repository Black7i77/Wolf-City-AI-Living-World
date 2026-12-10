"""Packaged desktop entry point; original world engine remains unchanged."""
import os
import sys
import traceback
from pathlib import Path

os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

def run():
    try:
        import horizons
        horizons.main()
    except Exception:
        message = traceback.format_exc()
        # Use the same writable data root as the existing application.
        folder = Path(os.environ.get('XDG_DATA_HOME', str(Path.home()/'.local/share'))) / 'wolf-living-world'
        try:
            folder.mkdir(parents=True, exist_ok=True)
            log = folder/'desktop-error.log'
            log.write_text(message, encoding='utf-8')
            detail = f'Wolf City could not start. See {log}'
        except OSError:
            detail = message
        if sys.stderr is not None:
            print(message, file=sys.stderr)
        if sys.platform == 'win32' and not os.environ.get('GITHUB_ACTIONS'):
            import ctypes
            ctypes.windll.user32.MessageBoxW(None, detail, 'Wolf City AI', 0x10)
        raise SystemExit(1)

if __name__ == '__main__':
    run()
