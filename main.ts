import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { createHash } from "node:crypto";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR;
if (!outDir) {
  console.error("MAKEFUN_OUTPUT_DIR is not set");
  process.exit(1);
}

const b64 = readFileSync(join(here, "entry.b64"), "utf8").trim();
const png = Buffer.from(b64, "base64");

const SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!png.subarray(0, 8).equals(SIG)) {
  console.error("bad PNG signature");
  process.exit(1);
}

let off = 8;
let sawIEND = false;
let sawIHDR = false;
while (off + 8 <= png.length) {
  const len = png.readUInt32BE(off);
  const type = png.toString("ascii", off + 4, off + 8);
  if (off + 12 + len > png.length) {
    console.error("truncated chunk " + type);
    process.exit(1);
  }
  if (type === "IHDR") {
    sawIHDR = true;
    const w = png.readUInt32BE(off + 8);
    const h = png.readUInt32BE(off + 12);
    if (w !== 1024 || h !== 1024 || len !== 13) {
      console.error("unexpected IHDR " + w + "x" + h);
      process.exit(1);
    }
  }
  if (type === "IEND") {
    sawIEND = true;
    off += 12 + len;
    break;
  }
  off += 12 + len;
}
if (!sawIHDR || !sawIEND || off !== png.length) {
  console.error("bad PNG structure");
  process.exit(1);
}

mkdirSync(outDir, { recursive: true });
writeFileSync(join(outDir, "entry.png"), png);
console.log(
  "entry.png",
  png.length,
  "bytes, sha256",
  createHash("sha256").update(png).digest("hex")
);
