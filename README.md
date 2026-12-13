# 1 Blue Paw, 9 Prints, 0 Confessions

[![make.fun bounty](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/banggipalok-coder/cat-innocent-bluepaw/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/banggipalok-coder/cat-innocent-bluepaw/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

Entry for the make.fun bounty **One Image: The Cat Is Innocent** — one
single-frame image, no caption, the joke carried by one visual clue.

## The gag

A large orange cat sits bolt upright in the middle of the frame, front
paws neatly together, half-lidded eyes glancing pointedly away — the
picture of innocence. The one clue that gives it away: its left front
paw is bright cobalt blue, and a trail of 9 blue paw prints curves
across the floor from a tipped-over paint can and its spill straight
to that paw. 1 blue paw, 9 prints, 0 confessions. The cat is unharmed;
only the floor suffered.

The cat fills the frame and the blue trail is high-contrast, so the
story reads even at thumbnail size. There is no text in the image.

## Run it

```bash
python3 main.py
```

Requires Python 3 with Pillow. The program draws the scene
procedurally (every shape comes from code in `main.py`) and writes
`entry.png` next to itself and to `/output/entry.png` when that
directory is writable.

## Determinism and size

- Output: `entry.png`, 1024×1024 PNG, well under 1 MiB.
- Fully deterministic: fixed coordinates only, no randomness, no
  network. Running it twice produces byte-identical files.
- `entry.png` in this repo is the rendered result of `main.py`.
