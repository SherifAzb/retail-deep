"""Optional: download the Cairo font so the app does not depend on Google Fonts.

    python scripts/get_font.py

Saves static/fonts/Cairo.ttf (ui.py picks it up automatically; .streamlit/config.toml serves it).
If the download fails, get "Cairo" from https://fonts.google.com/specimen/Cairo and save the variable font
as static/fonts/Cairo.woff2 or Cairo.ttf. Without the file the app uses Google Fonts, then system fonts.
"""
import os
import sys
import urllib.request

URL = 'https://github.com/google/fonts/raw/main/ofl/cairo/Cairo%5Bslnt%2Cwght%5D.ttf'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'static', 'fonts', 'Cairo.ttf')


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    try:
        req = urllib.request.Request(URL, headers={'User-Agent': 'retaildeep-font-fetch'})
        data = urllib.request.urlopen(req, timeout=30).read()
        if len(data) < 50_000 or data[:4] not in (b'\x00\x01\x00\x00', b'OTTO', b'true'):
            raise ValueError('downloaded file does not look like a font')
    except Exception as e:
        sys.exit(f'Download failed ({e}).\nSee the instructions at the top of this file.')
    with open(OUT, 'wb') as f:
        f.write(data)
    print(f'Saved {os.path.normpath(OUT)} ({len(data) // 1024} KB)')


if __name__ == '__main__':
    main()
