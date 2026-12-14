#!/usr/bin/env node
// explainer3d CLI: wraps Blender + Remotion so one command makes a short.
import {spawn, spawnSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const rel = (...p) => path.join(ROOT, ...p);
const c = {g: (s) => `\x1b[32m${s}\x1b[0m`, y: (s) => `\x1b[33m${s}\x1b[0m`, r: (s) => `\x1b[31m${s}\x1b[0m`, d: (s) => `\x1b[90m${s}\x1b[0m`};
const die = (msg) => {
  console.error(c.r('✖ ' + msg));
  process.exit(1);
};

// ---------------------------------------------------------------- helpers
function findBlender() {
  if (process.env.BLENDER_PATH) return process.env.BLENDER_PATH;
  const candidates = [];
  if (process.platform === 'win32') {
    for (const base of ['C:/Program Files/Blender Foundation', 'C:/Program Files (x86)/Steam/steamapps/common']) {
      if (!fs.existsSync(base)) continue;
      for (const d of fs.readdirSync(base).filter((d) => /blender/i.test(d)).sort().reverse()) {
        candidates.push(path.join(base, d, 'blender.exe'));
      }
    }
  } else if (process.platform === 'darwin') {
    candidates.push('/Applications/Blender.app/Contents/MacOS/Blender');
  }
  const found = candidates.find((p) => fs.existsSync(p));
  if (found) return found;
  const which = spawnSync(process.platform === 'win32' ? 'where' : 'which', ['blender'], {encoding: 'utf8'});
  if (which.status === 0) return which.stdout.split(/\r?\n/)[0].trim();
  return null;
}

function loadShort(slug) {
  const file = rel('shorts', slug, 'short.json');
  if (!fs.existsSync(file)) die(`no short called "${slug}" (expected shorts/${slug}/short.json). Make one: npm run new ${slug}`);
  return JSON.parse(fs.readFileSync(file, 'utf8'));
}

function framesOnDisk(slug, shot) {
  const dir = rel('public', 'shots', slug, shot);
  if (!fs.existsSync(dir)) return 0;
  // drop empty placeholder files left by a killed render so they get redone
  for (const f of fs.readdirSync(dir)) {
    const p = path.join(dir, f);
    if (fs.statSync(p).size === 0) fs.rmSync(p);
  }
  // count both .jpg and .png files rendered by Blender
  return fs.readdirSync(dir).filter((f) => f.endsWith('.jpg') || f.endsWith('.png')).length;
}

function runBlender(args, label, total) {
  const blender = findBlender();
  if (!blender) die('Blender not found. Install it from blender.org or set BLENDER_PATH.');
  return new Promise((resolve, reject) => {
    const p = spawn(blender, ['-b', '--python-exit-code', '1', '-P', rel('blender', 'render.py'), '--', ...args], {cwd: ROOT});
    const tail = [];
    let done = 0;
    const onData = (buf) => {
      for (const line of buf.toString().split(/\r?\n/)) {
        if (!line.trim()) continue;
        tail.push(line);
        if (tail.length > 40) tail.shift();
        if (/Saved: /.test(line) && total) {
          done++;
          process.stdout.write(`\r  ${label}: ${c.y(`${done}/${total}`)} new frames rendered   `);
        }
        if (/^STILL /.test(line)) console.log(c.g(`  ✔ ${line.slice(6)}`));
      }
    };
    p.stdout.on('data', onData);
    p.stderr.on('data', onData);
    p.on('close', (code) => {
      if (total) process.stdout.write('\n');
      if (code === 0 && !tail.some((l) => /Traceback/.test(l))) return resolve();
      console.error(c.r(`\n  Blender failed on ${label}. Last output:`));
      console.error(c.d(tail.join('\n')));
      reject(new Error('blender failed'));
    });
  });
}

function remotion(args) {
  // run Remotion's CLI with this same Node: no shell, works the same on every OS
  const cli = rel('node_modules', '@remotion', 'cli', 'remotion-cli.js');
  const r = spawnSync(process.execPath, [cli, ...args], {cwd: ROOT, stdio: 'inherit'});
  if (r.status !== 0) die('Remotion render failed (see above).');
}

// ---------------------------------------------------------------- commands
async function shots(slug, only) {
  const short = loadShort(slug);
  const list = only.length ? short.shots.filter((s) => only.includes(s.name)) : short.shots;
  if (!list.length) die(`no matching shots. Shots in ${slug}: ${short.shots.map((s) => s.name).join(', ')}`);
  for (const shot of list) {
    const have = framesOnDisk(slug, shot.name);
    if (have >= shot.frames) {
      console.log(c.g(`  ✔ ${shot.name}: all ${shot.frames} frames already rendered`));
      continue;
    }
    console.log(`  ▶ ${shot.name}: ${have}/${shot.frames} done, rendering the rest…`);
    await runBlender(['--short', slug, '--shot', shot.name], shot.name, shot.frames - have);
    console.log(c.g(`  ✔ ${shot.name}: ${framesOnDisk(slug, shot.name)}/${shot.frames}`));
  }
}

async function still(slug, shot, frame = '1', percent = '50') {
  const short = loadShort(slug);
  if (!short.shots.some((s) => s.name === shot)) die(`shot "${shot}" not in ${slug}`);
  fs.mkdirSync(rel('out', 'stills'), {recursive: true});
  await runBlender(['--short', slug, '--shot', shot, '--still', String(frame), '--percent', String(percent)], shot);
}

function video(slug, gif) {
  const short = loadShort(slug);
  for (const s of short.shots) {
    const have = framesOnDisk(slug, s.name);
    if (have < s.frames) die(`shot "${s.name}" only has ${have}/${s.frames} frames. Run: npm run shots ${slug}`);
  }
  fs.mkdirSync(rel('out'), {recursive: true});
  remotion(['render', slug, `out/${slug}.mp4`]);
  console.log(c.g(`\n  ✔ out/${slug}.mp4`));
  if (gif) {
    remotion(['render', slug, `out/${slug}.gif`, '--codec=gif', '--every-nth-frame=3', '--scale=0.3']);
    console.log(c.g(`  ✔ out/${slug}.gif`));
  }
}

function newShort(slug) {
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(slug)) die('slug must be lowercase-with-dashes, like why-cats-purr');
  const dir = rel('shorts', slug);
  if (fs.existsSync(dir)) die(`shorts/${slug} already exists`);
  fs.cpSync(rel('shorts', '_template'), dir, {recursive: true});
  const reg = rel('src', 'shorts.ts');
  const id = slug.replace(/-([a-z0-9])/g, (_, ch) => ch.toUpperCase()).replace(/^(\d)/, '_$1');
  let src = fs.readFileSync(reg, 'utf8');
  src = src.replace(/(\nexport const SHORTS)/, `import ${id} from '../shorts/${slug}/short.json';\n$1`);
  src = src.replace(/\n};\s*$/, `\n  '${slug}': ${id},\n};\n`);
  fs.writeFileSync(reg, src);
  console.log(c.g(`  ✔ created shorts/${slug}/ (short.json + scenes.py) and registered it`));
  console.log(`  next: edit them, then ${c.y(`npm run still ${slug} intro 40`)} to preview a frame`);
}

function doctor() {
  const ok = (b, msg, fix) => console.log(b ? c.g(`  ✔ ${msg}`) : c.r(`  ✖ ${msg}${fix ? c.d(`  → ${fix}`) : ''}`));
  const major = Number(process.versions.node.split('.')[0]);
  ok(major >= 18, `Node ${process.versions.node}`, 'install Node 18+');
  ok(fs.existsSync(rel('node_modules', 'remotion')), 'Remotion installed', 'npm install');
  const b = findBlender();
  if (b) {
    const v = spawnSync(b, ['-b', '--version'], {encoding: 'utf8'});
    const line = (v.stdout || '').split(/\r?\n/).find((l) => /^Blender \d/.test(l)) || 'unknown version';
    const ver = Number((line.match(/Blender (\d+\.\d+)/) || [])[1] || 0);
    ok(ver >= 4.2, `${line.replace(/\s*\(hash.*$/, '').trim()} at ${b}`, 'Blender 4.2+ recommended');
  } else ok(false, 'Blender', 'install from blender.org or set BLENDER_PATH');
}

const HELP = `
${c.g('explainer3d')}: 3D explainer shorts with Blender + Remotion

  npm run make <slug>              render all 3D shots, then the final mp4
  npm run shots <slug> [shot...]   render 3D shots only (resumable, skips done frames)
  npm run still <slug> <shot> [frame]  quick preview frame -> out/stills/
  npm run video <slug> [--gif]     put captions on + export out/<slug>.mp4
  npm run new <slug>               start a new short from the template
  npm run doctor                   check Node, Remotion and Blender
  npm run dev                      open Remotion Studio to preview
`;

const [cmd, ...rest] = process.argv.slice(2);
const flags = rest.filter((a) => a.startsWith('--'));
const pos = rest.filter((a) => !a.startsWith('--'));
const need = (n, usage) => pos.length >= n || die(`usage: npm run ${usage}`);

try {
  switch (cmd) {
    case 'make':
      need(1, 'make <slug>');
      await shots(pos[0], []);
      video(pos[0], flags.includes('--gif'));
      break;
    case 'shots':
      need(1, 'shots <slug> [shot...]');
      await shots(pos[0], pos.slice(1));
      break;
    case 'still':
      need(2, 'still <slug> <shot> [frame]');
      await still(pos[0], pos[1], pos[2]);
      break;
    case 'video':
      need(1, 'video <slug> [--gif]');
      video(pos[0], flags.includes('--gif'));
      break;
    case 'new':
      need(1, 'new <slug>');
      newShort(pos[0]);
      break;
    case 'doctor':
      doctor();
      break;
    default:
      console.log(HELP);
  }
} catch (e) {
  if (e.message !== 'blender failed') console.error(e);
  process.exit(1);
}
