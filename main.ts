// news-image-20261205 — copy-only runner.
//
// The grader's pinned Node image has no python3 / Pillow / fonts, so this
// entrypoint does NO drawing: it only validates the committed entry.png and
// copies it byte-for-byte to the output directory, then reads the output back
// and verifies byte-identity + sha256. Pure Node stdlib: no shell-outs,
// no network, no python.
import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const SRC = join(dirname(fileURLToPath(import.meta.url)), "entry.png");
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const OUT = join(OUT_DIR, "entry.png");
const MAX_BYTES = 1_048_576; // competition cap: poster must be <= 1 MiB

const src = readFileSync(SRC);
if (src.length === 0 || src.length > MAX_BYTES) {
  throw new Error(`entry.png size ${src.length} out of range (1..${MAX_BYTES})`);
}

// PNG signature: 89 50 4E 47 0D 0A 1A 0A
const SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!src.subarray(0, 8).equals(SIG)) {
  throw new Error("entry.png: bad PNG signature");
}

// IHDR: first chunk must be IHDR, 13 bytes, 1024x1024, 8-bit, RGB/RGBA.
const ihdrLen = src.readUInt32BE(8);
const ihdrType = src.subarray(12, 16).toString("ascii");
if (ihdrType !== "IHDR" || ihdrLen !== 13) {
  throw new Error("entry.png: bad IHDR chunk");
}
const width = src.readUInt32BE(16);
const height = src.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  throw new Error(`entry.png: ${width}x${height}, want 1024x1024`);
}
const bitDepth = src[24];
const colorType = src[25];
if (bitDepth !== 8 || (colorType !== 2 && colorType !== 6)) {
  throw new Error(`entry.png: bitDepth ${bitDepth} colorType ${colorType}`);
}

// IEND: the file must end with a complete zero-length IEND chunk and
// nothing after it, so a truncated poster can never pass as valid.
const iendLen = src.readUInt32BE(src.length - 12);
const iendType = src.subarray(src.length - 8, src.length - 4).toString("ascii");
if (iendLen !== 0 || iendType !== "IEND") {
  throw new Error("entry.png: missing or incomplete IEND chunk (truncated file?)");
}

mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SRC, OUT);

const out = readFileSync(OUT);
if (!out.equals(src)) {
  throw new Error("output entry.png is not byte-identical to the committed poster");
}
const sha = createHash("sha256").update(out).digest("hex");
console.log(`OK entry.png ${out.length} bytes sha256 ${sha}`);
