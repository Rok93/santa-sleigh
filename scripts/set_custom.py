#!/usr/bin/env python3
"""Installs your own frames as the `nion` character.

    python3 scripts/set_custom.py path/to/frames.json

The file is a JSON list of frames; a frame is a list of rows; a row is a list of
[color, text] segments, where color is "#RRGGBB" or null and text is braille characters.
Every frame needs the same number of rows and every row the same number of characters.
Checks the file, then writes it into the CUSTOM line of hooks/sleigh.tsx.
"""
import json
import pathlib
import sys

PREFIX = 'const CUSTOM: Frames = '


def check(frames):
    if not isinstance(frames, list) or not frames:
        return 'expected a non-empty list of frames'
    sizes = set()
    for n, frame in enumerate(frames):
        if not isinstance(frame, list) or not frame:
            return f'frame {n}: expected a non-empty list of rows'
        for row in frame:
            for seg in row if isinstance(row, list) else [None]:
                ok = (isinstance(seg, list) and len(seg) == 2 and isinstance(seg[1], str)
                      and (seg[0] is None or isinstance(seg[0], str)))
                if not ok:
                    return f'frame {n}: every segment must be [color or null, text]'
            sizes.add((len(frame), sum(len(text) for _, text in row)))
    if len(sizes) != 1:
        return f'frames differ in size (rows, cells): {sorted(sizes)}'
    return None


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    frames = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))
    error = check(frames)
    if error:
        sys.exit(f'Not installed: {error}')
    target = pathlib.Path(__file__).resolve().parent.parent / 'hooks' / 'sleigh.tsx'
    lines = target.read_text(encoding='utf-8').split('\n')
    hits = [i for i, line in enumerate(lines) if line.startswith(PREFIX)]
    if len(hits) != 1:
        sys.exit(f'Not installed: expected one "{PREFIX}" line in {target}')
    lines[hits[0]] = PREFIX + json.dumps(frames, ensure_ascii=False, separators=(',', ':'))
    target.write_text('\n'.join(lines), encoding='utf-8')
    rows = len(frames[0])
    cells = sum(len(text) for _, text in frames[0][0])
    print(f'Installed {len(frames)} frames, {cells} cells x {rows} rows, as the `nion` character.')
