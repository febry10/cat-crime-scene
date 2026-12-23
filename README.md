# Cat Crime Scene: Wordless Comedy

[![make.fun · u-luna-dev-cat-crime-scene-wordless-comedy-f642adae](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)
[![rank](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/febry10/cat-crime-scene/rank.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)
[![reward](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/febry10/cat-crime-scene/reward.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)

A make.fun bounty entry: a program that draws one wordless comic
illustration of a house cat sitting proudly beside an overturned
flowerpot, pretending nothing happened.

## The gag (no words needed)

A ginger tabby sits bolt upright, chest puffed out, chin lifted,
staring straight at you with big round innocent eyes — *who, me?*
Beside it lies the evidence: a terracotta flowerpot knocked on its
side, soil spilled in a lumpy trail across the floor, the plant
splayed out with a fallen pink flower, and a line of muddy paw
prints marching from the spill straight to the cat's paws. The
finishing touches give the lie away: a leaf stuck on the cat's head
and a smudge of soil on one front paw.

## How it runs

```sh
python3 main.py        # writes /output/entry.png (1024x1024, PNG)
```

Pure Python standard library only — the PNG is encoded by hand
with `zlib`/`struct`, and every shape is drawn by a small built-in
rasterizer (2x supersampling, downsampled for smooth edges). No
external packages, no network, no text in the image.

## Entry

- Competition: [Cat Crime Scene: Wordless Comedy](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)
- Output: `/output/entry.png`, 1024x1024, well under the 1 MiB cap
- License: MIT
