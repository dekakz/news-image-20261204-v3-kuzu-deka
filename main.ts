// news-image-20261204 v3 entrypoint (Node 22, stdlib only).
// Copies the pre-rendered entry.png to $MAKEFUN_OUTPUT_DIR/entry.png and
// reports the gate limits on stderr. Deterministic: no network, no clock.
// v3: 40 stories, 12 regions, 6 continents, 18 fields — every story dated 4 Dec.
import { copyFileSync, statSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const SRC = join(fileURLToPath(new URL(".", import.meta.url)), "entry.png");
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR;
if (!OUT_DIR) {
  console.error("MAKEFUN_OUTPUT_DIR is not set");
  process.exit(1);
}

const buf = readFileSync(SRC);
const PNG_SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!buf.subarray(0, 8).equals(PNG_SIG)) {
  console.error("entry.png is not a PNG file");
  process.exit(1);
}
if (buf.length > 1024 * 1024) {
  console.error(`entry.png is ${buf.length} bytes, over the 1 MiB gate`);
  process.exit(1);
}
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width > 1024 || height > 1024) {
  console.error(`entry.png is ${width}x${height}, over the 1024x1024 gate`);
  process.exit(1);
}

const DEST = join(OUT_DIR, "entry.png");
copyFileSync(SRC, DEST);
const size = statSync(DEST).size;
console.error(`copied entry.png (${size} bytes, ${width}x${height}) — within the gate limits`);
