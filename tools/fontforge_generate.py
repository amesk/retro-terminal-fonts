#!/usr/bin/env python3
"""Run inside FontForge's embedded Python to convert BDF to TTF.

Usage:
  fontforge -lang=py -script tools/fontforge_generate.py input.bdf output.ttf
"""

import sys
import fontforge


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: fontforge -lang=py -script fontforge_generate.py input.bdf output.ttf")
    source, destination = sys.argv[1:]
    font = fontforge.open(source)
    font.familyname = "Retro Terminal Fonts"
    font.fontname = "RetroTerminalFonts"
    font.fullname = "Retro Terminal Fonts"
    font.weight = "Regular"
    font.generate(destination)
    print("Generated", destination)


if __name__ == "__main__":
    main()
