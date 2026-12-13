// Labyrinth of Lanterns — make.fun entry point.
//
// The playable game lives in game/index.html (open it in a browser).
// This program is the deterministic submission entry: it copies the
// first screenshot (sorted by filename) from screenshots/ to the
// output path, defaulting to /output/entry.png. Use --output <path>
// to override, e.g. `node main.ts --output /tmp/entry.png`.
//
// Written in plain JavaScript-compatible TypeScript with no external
// dependencies, so Node 22+ can run it directly without a build step.

import { chmodSync, copyFileSync, mkdirSync, readFileSync, readdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));

// Parse the optional --output argument (both "--output path" and
// "--output=path" forms are accepted).
function parseOutput(argv) {
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--output" && argv[i + 1]) return argv[i + 1];
    if (argv[i].startsWith("--output=")) return argv[i].slice("--output=".length);
  }
  return "/output/entry.png";
}

// Pick the first PNG in screenshots/ deterministically (filename sort).
function firstScreenshot() {
  const dir = join(here, "screenshots");
  const pngs = readdirSync(dir)
    .filter((name) => name.toLowerCase().endsWith(".png"))
    .sort();
  if (pngs.length === 0) {
    throw new Error(`no PNG screenshots found in ${dir}`);
  }
  return join(dir, pngs[0]);
}

const output = parseOutput(process.argv.slice(2));
const source = firstScreenshot();

// Sanity-check the 8-byte PNG signature before copying, so a corrupt
// or misnamed screenshot fails loudly instead of shipping silently.
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const head = readFileSync(source).subarray(0, PNG_SIGNATURE.length);
if (head.length !== PNG_SIGNATURE.length || !PNG_SIGNATURE.every((b, i) => head[i] === b)) {
  throw new Error(`${source} does not start with a valid PNG signature`);
}

// Create the parent directory, copy the file, and make it readable.
mkdirSync(dirname(output), { recursive: true });
copyFileSync(source, output);
chmodSync(output, 0o644);

const bytes = statSync(output).size;
console.log(`wrote ${output} (${bytes} bytes) from ${source}`);
