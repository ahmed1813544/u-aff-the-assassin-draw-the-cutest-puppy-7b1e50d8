# Draw the Cutest Puppy

[![Bounty](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![Rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/ahmed1813544/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![Reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/ahmed1813544/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

A [make.fun](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8) bounty entry:
a program that draws **one cute puppy** entirely with code and writes it to
`/output/entry.png`.

## The puppy

A golden puppy face, drawn from scratch with shapes, pixels and procedural
drawing — no photo, no copied artwork, no network:

- Big glossy eyes with highlights and little eyelashes
- Long floppy ears with inner-ear shading
- Pink nose, happy smile and a tongue sticking out
- Blush cheeks, a red bow, a red collar with a gold tag, and two front paws
- A warm cream-to-peach background with a soft glow, floating hearts and paw
  prints

## How it works

`main.py` is pure Python 3.13 standard library (`math`, `struct`, `zlib` —
no PIL, no pip packages). It includes:

- a small software rasterizer (ellipses, polygons, rounded rectangles, thick
  lines and arcs) rendering at 2x supersampling for smooth edges, then
  box-downsampled to 900x900;
- a hand-rolled PNG encoder (filter 0, fixed zlib level).

The drawing is fully deterministic: fixed geometry, fixed colours, no
randomness, no timestamps. Running it twice writes byte-identical output.

## Run it

```sh
python3 main.py
# writes /output/entry.png (900x900, ~39 KB)
```

## Files

- `main.py` — the entrypoint; draws the puppy and writes the PNG
- `STRATEGY.md` — how the image was designed to win the cuteness vote
- `LICENSE` — MIT
