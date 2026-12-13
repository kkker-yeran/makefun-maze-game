# Labyrinth of Lanterns — dossier

## The game
A complete, original maze game in a single `index.html`. You are a
lantern-bearer lost in a procedurally generated labyrinth. Explore to light
up the fogged corridors and fill in your explorer's map, find the golden
key, collect gems along the way, and escape through the glowing exit gate —
which stays locked until you hold the key. Every level is a brand-new maze,
growing from 11×11 up to 31×31.

Open `index.html` in any desktop browser. It runs fully offline from its own
static file: no network requests, no external assets, no build step.

## How to play
1. Explore — corridors near you light up and your minimap fills in.
2. Pick up the **golden key** (+100). The exit gate is then marked on your map.
3. Grab **gems** (+50 each) if you dare to detour.
4. Reach the **exit gate** to finish the level. Without the key it is locked.

## Controls
- **WASD / arrow keys** — move one cell (walls block you, with a soft thud).
- **Mouse click** a neighbouring cell to step there, or click any explored
  cell and the lantern-bearer pathfinds to it step by step (BFS).
  Clicking unexplored fog is refused — you must walk closer first.
- **P / Esc** pause, **R** restart level, **N** new maze.
- Buttons for restart / pause / new maze / help / sound toggle.

## Features
- Procedural mazes (iterative recursive backtracker + extra loop walls so
  there are shortcuts and dead-end choices, not one forced corridor).
- Key placement far from both start and exit; exit placed far from start.
- Fog of war (radius-2 diamond reveal) and a **minimap that fills in as you
  explore**; the exit appears on it once seen, or once you hold the key.
- HUD: level, score, **timer**, **step counter**, gems collected, key status,
  explored percentage with progress bar.
- Scoring: escape 500 + speed bonus (up to 600) + few-steps bonus (up to
  400); gems +50, key +100. Win overlay breaks the score down, then offers
  the next, larger level.
- Breadcrumb trail, lantern glow, animated movement, glowing walls, gradient
  UI, pause / help / victory overlays, optional WebAudio blips (no audio files).
- Difficulty ramps: maze size 11×11 → 31×31, more gems per level.

## Levels & scoring
| Level | Maze | Gems |
|---|---|---|
| 1 | 11×11 | 5 |
| 2 | 13×13 | 6 |
| 3 | 15×15 | 7 |
| … | +2 per level | +1 per level |
| 11+ | 31×31 | 12 (cap) |

## Technical notes
- `index.html`: single file, embedded CSS/JS, Canvas 2D rendering, zero
  dependencies, zero network requests. Maze generation, BFS pathfinding and
  fog-of-war are all original code with comments.
- `main.py`: pure-standard-library preview renderer. Hand-written PNG encoder
  (zlib + struct), procedural maze, 5×7 dot-matrix font, no PIL and no
  embedded images. Writes a deterministic 1024×1024 `entry.png`
  (`--output` supported, mode 0644); `--variant 0|1|2` renders the three
  screenshot states in `screenshots/` (levels 1, 3 and 6 with different
  HUD / explored-map states).
- Screenshots show the visible maze, the marked exit gate, the explored-map
  minimap filling in, and the timer / step counters in the HUD.

## Files
- `index.html` — the game.
- `main.py` — preview/screenshot renderer (`python3 main.py --output entry.png`).
- `screenshots/` — three 1024×1024 PNG states of play.
- `DOSSIER.md` — this file. `README.md`, `LICENSE` as usual.
