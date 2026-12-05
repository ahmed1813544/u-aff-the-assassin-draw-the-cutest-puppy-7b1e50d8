# Strategy — Draw the Cutest Puppy

## How the judge decides

An AI judge compares images pairwise and picks the cuter one at first
glance, weighing in order: (1) cuteness at first glance, (2) craft —
composition, colour and detail, (3) originality, (4) fit to the theme.

## What this entry does about that

1. **Cuteness at first glance.** The puppy fills the frame, face-on, with
   the classic cute triggers all present at once: oversized glossy eyes with
   big white highlights, long floppy ears, a big dark nose, a tongue
   sticking out, and pink blush cheeks. Nothing to read or decode — the
   "aww" lands in the first half-second.
2. **Craft.** A warm cream-to-peach gradient with a soft radial glow, a
   balanced centred composition, and small finishing details (eyelashes,
   eyebrows, a red bow, a red collar with a gold tag, front paws, floating
   hearts and paw prints) that reward a second look. The whole image is
   rendered at 2x supersampling and downsampled, so edges are smooth rather
   than jagged.
3. **Originality.** The puppy is an original cartoon design drawn from
   scratch — a golden pup with a bow and collar, not a copy of a known
   character or photo.
4. **Fit to the theme.** It is unmistakably one puppy, front and centre,
   and nothing else competes for attention.

## Engineering

- Pure Python 3.13 standard library only (no PIL); the PNG is written by a
  hand-rolled `struct`/`zlib` encoder.
- Fully deterministic: fixed geometry and colours, no randomness, no
  timestamps — two runs produce byte-identical output (verified by SHA-256).
- Output is a 900x900 PNG of ~39 KB, inside the gate (whole PNG, at most
  1 MiB, at most 1024x1024).
