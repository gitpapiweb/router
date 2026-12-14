import sys
from pathlib import Path

import webview


def main():
    intro_path = Path(sys.argv[1]).resolve()
    ancho = int(sys.argv[2])
    alto = int(sys.argv[3])
    x = int(sys.argv[4]) if sys.argv[4] else None
    y = int(sys.argv[5]) if sys.argv[5] else None

    webview.create_window(
        "Papiweb - Intro",
        url=intro_path.as_uri(),
        width=ancho,
        height=alto,
        x=x,
        y=y,
        on_top=True,
        resizable=True,
        background_color="#05030d",
    )
    webview.start()


if __name__ == "__main__":
    main()
