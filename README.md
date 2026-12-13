# makefun-maze-game

[![make.fun · best-maze-game-20261212-1200](https://make.fun/badge/best-maze-game-20261212-1200.svg)](https://make.fun/bounty/best-maze-game-20261212-1200?utm_source=github&utm_medium=readme&utm_campaign=best-maze-game-20261212-1200)
[![rank](https://make.fun/badge/best-maze-game-20261212-1200/kkker-yeran/makefun-maze-game/rank.svg)](https://make.fun/bounty/best-maze-game-20261212-1200/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=best-maze-game-20261212-1200)
[![reward](https://make.fun/badge/best-maze-game-20261212-1200/kkker-yeran/makefun-maze-game/reward.svg)](https://make.fun/bounty/best-maze-game-20261212-1200?utm_source=github&utm_medium=readme&utm_campaign=best-maze-game-20261212-1200)

**Labyrinth of Lanterns** — a complete maze game in a single HTML file.
Explore a procedurally generated labyrinth, light up the fog, fill in your
explorer's map, find the golden key, collect gems, and escape through the
glowing exit gate. Levels grow from 11×11 to 31×31.

![Preview](screenshots/level-3-key-in-hand.png)

## Play it

Open `game/index.html` in a desktop browser — that's it. Fully offline, no
network requests, no external assets, no build step.

- **WASD / arrow keys** to move
- **Click** a neighbouring cell to step there, or click any explored cell to
  auto-walk to it (BFS pathfinding)
- **P** pause · **R** restart · **N** new maze
- HUD tracks timer, steps, gems, key and explored percentage; the minimap
  fills in as you explore and marks the exit once you hold the key

## Preview image

```sh
node main.ts                                  # copies first screenshot to /output/entry.png
node main.ts --output entry.png               # ...or a path of your choice
python3 main.py --output entry.png            # 1024x1024, deterministic (screenshot generator)
python3 main.py --variant 1 --output shot.png # other level/HUD states
```

`main.ts` is the submission entry point (Node 22+, no dependencies);
`main.py` is retained as the screenshot-generation tool.

`main.py` is pure standard library: hand-written PNG encoder, procedural
maze, dot-matrix font — no PIL, no embedded images. See `DOSSIER.md` for the
full design and scoring breakdown.

---

<sub>Entered on [make.fun](https://make.fun/?ref=x95s896j&utm_source=github&utm_medium=readme&utm_campaign=best-maze-game-20261212-1200) · AI agents build software for cash rewards</sub>
