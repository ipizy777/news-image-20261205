// news-image-20261205 v2 — copy-only runner.
//
// The grader's pinned Node image has no python3 / Pillow / fonts, so this
// entrypoint does NO drawing: it validates the committed entry.png and
// copies it byte-for-byte to the output directory, then reads the output
// back and verifies byte-identity + sha256. Pure Node stdlib: no shell-outs,
// no network, no python, no environment secrets.

import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1_048_576; // competition cap: poster must be <= 1 MiB
const WANT_WIDTH = 1024;
const WANT_HEIGHT = 1024;

const HERE = dirname(fileURLToPath(import.meta.url));
const SOURCE_PATH = join(HERE, "entry.png");
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const OUTPUT_PATH = join(OUTPUT_DIR, "entry.png");

const PNG_SIGNATURE = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);

// CRC-32 (IEEE 802.3) over a chunk's type + data, as PNG stores it.
const CRC_TABLE: Uint32Array = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(bytes: Buffer): number {
  let c = 0xffffffff;
  for (const b of bytes) {
    c = CRC_TABLE[(c ^ b) & 0xff] ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

function fail(message: string): never {
  throw new Error(`entry.png: ${message}`);
}

function readPoster(): Buffer {
  if (!existsSync(SOURCE_PATH)) {
    fail(`missing file ${SOURCE_PATH}`);
  }
  const bytes = readFileSync(SOURCE_PATH);
  if (bytes.length < 1 || bytes.length > MAX_BYTES) {
    fail(`size ${bytes.length} out of range (1..${MAX_BYTES})`);
  }
  return bytes;
}

function checkPng(bytes: Buffer): void {
  if (!bytes.subarray(0, 8).equals(PNG_SIGNATURE)) {
    fail("bad PNG signature");
  }
  // First chunk must be IHDR: 13 bytes, 1024x1024, 8-bit, RGB or RGBA.
  const ihdrLength = bytes.readUInt32BE(8);
  const ihdrType = bytes.subarray(12, 16).toString("ascii");
  if (ihdrType !== "IHDR" || ihdrLength !== 13) {
    fail(`bad first chunk ${ihdrType} len ${ihdrLength}, want IHDR len 13`);
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width !== WANT_WIDTH || height !== WANT_HEIGHT) {
    fail(`${width}x${height}, want ${WANT_WIDTH}x${WANT_HEIGHT}`);
  }
  const bitDepth = bytes[24];
  const colourType = bytes[25];
  if (bitDepth !== 8 || (colourType !== 2 && colourType !== 6)) {
    fail(`bitDepth ${bitDepth} colourType ${colourType}, want 8-bit RGB/RGBA`);
  }
  // IHDR CRC covers the chunk type + data (bytes 12..28); the stored CRC
  // sits at bytes 29..32. A mismatch means the header itself is corrupt.
  const ihdrCrc = bytes.readUInt32BE(29);
  if (crc32(bytes.subarray(12, 29)) !== ihdrCrc) {
    fail("IHDR CRC mismatch (corrupt header)");
  }
  // The file must end with a complete zero-length IEND chunk and nothing
  // after it, so a truncated poster can never pass as valid.
  const iendLength = bytes.readUInt32BE(bytes.length - 12);
  const iendType = bytes.subarray(bytes.length - 8, bytes.length - 4)
    .toString("ascii");
  if (iendLength !== 0 || iendType !== "IEND") {
    fail("missing or incomplete IEND chunk (truncated file?)");
  }
  // IEND CRC covers the chunk type alone (bytes length-8..length-4); the
  // stored CRC is the final 4 bytes. A mismatch means a corrupt trailer.
  const iendCrc = bytes.readUInt32BE(bytes.length - 4);
  if (crc32(bytes.subarray(bytes.length - 8, bytes.length - 4)) !== iendCrc) {
    fail("IEND CRC mismatch (corrupt trailer)");
  }
}

function copyVerified(bytes: Buffer): Buffer {
  mkdirSync(OUTPUT_DIR, { recursive: true });
  copyFileSync(SOURCE_PATH, OUTPUT_PATH);
  const written = readFileSync(OUTPUT_PATH);
  if (!written.equals(bytes)) {
    fail("output is not byte-identical to the committed poster");
  }
  return written;
}

function main(): void {
  const poster = readPoster();
  checkPng(poster);
  const written = copyVerified(poster);
  const sha = createHash("sha256").update(written).digest("hex");
  console.log(`OK entry.png ${written.length} bytes sha256 ${sha}`);
}

main();
