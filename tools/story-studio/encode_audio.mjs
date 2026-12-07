/**
 * Encode the synthesised WAV beds to MP3 (96 kbps mono) with lamejs.
 *   node tools/story-studio/encode_audio.mjs /tmp/ss-audio-wav story-studio/assets/audio
 */
import { readFileSync, writeFileSync, readdirSync, mkdirSync } from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const lameSrc = readFileSync('/tmp/package/lame.all.js', 'utf8');
// lame.all.js expects `lamejs` to land on the global scope
new Function('self', 'window', 'exports', 'module', lameSrc + '\n;globalThis.__lamejs = lamejs;')({}, {}, {}, {});

const src = process.argv[2] || '/tmp/ss-audio-wav';
const out = process.argv[3] || 'story-studio/assets/audio';
mkdirSync(out, { recursive: true });

function parseWav(buf) {
  const channels = buf.readUInt16LE(22);
  const sr = buf.readUInt32LE(24);
  const bits = buf.readUInt16LE(34);
  let off = 12;
  while (off < buf.length - 8) {
    const id = buf.toString('ascii', off, off + 4);
    const size = buf.readUInt32LE(off + 4);
    if (id === 'data') {
      const data = buf.subarray(off + 8, off + 8 + size);
      return { channels, sr, bits, data };
    }
    off += 8 + size + (size % 2);
  }
  throw new Error('no data chunk');
}

for (const file of readdirSync(src).filter((f) => f.endsWith('.wav')).sort()) {
  const { sr, bits, data } = parseWav(readFileSync(path.join(src, file)));
  if (bits !== 16) throw new Error('expected 16-bit');
  const samples = new Int16Array(data.buffer, data.byteOffset, Math.floor(data.length / 2));
  const enc = new globalThis.__lamejs.Mp3Encoder(1, sr, 96);
  const chunks = [];
  const block = 1152;
  for (let i = 0; i < samples.length; i += block) {
    const b = enc.encodeBuffer(samples.subarray(i, Math.min(i + block, samples.length)));
    if (b.length) chunks.push(Buffer.from(b));
  }
  const tail = enc.flush();
  if (tail.length) chunks.push(Buffer.from(tail));
  const mp3 = Buffer.concat(chunks);
  const dest = path.join(out, file.replace(/\.wav$/, '.mp3'));
  writeFileSync(dest, mp3);
  console.log(file.replace(/\.wav$/, '.mp3'), (mp3.length / 1024).toFixed(1) + ' KB');
}
