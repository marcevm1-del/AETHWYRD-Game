// Checks the find-anything guide (Tools/vault/build_guide.js): every path FIND_ANYTHING.md links to exists,
// and every generated README's links resolve too. Run by `npm run build`.
'use strict';
const fs = require('fs');
const path = require('path');
const { MARKER } = require('./build_guide');

const ROOT = path.join(__dirname, '..', '..');
const linkRe = /\]\(([^)\s]+)\)/g;
const problems = [];
function check(file) {
  const text = fs.readFileSync(path.join(ROOT, file), 'utf8');
  let n = 0;
  for (const m of text.matchAll(linkRe)) {
    const target = m[1];
    if (/^[a-z]+:/i.test(target) || target.startsWith('#')) continue;
    const rel = decodeURIComponent(target.split('#')[0]);
    n++;
    if (!fs.existsSync(path.join(ROOT, path.dirname(file), rel))) problems.push(`${file}: ${target}`);
  }
  return n;
}

if (!fs.existsSync(path.join(ROOT, 'FIND_ANYTHING.md'))) { console.error('FIND_ANYTHING.md is missing: run npm run vault'); process.exit(1); }
const total = check('FIND_ANYTHING.md');
if (total < 40) problems.push(`FIND_ANYTHING.md has only ${total} links; expected the full map`);
for (const want of ['see where the project stands', 'play or see the game', 'read the story', 'change a monster', 'find a quest', 'find the world map', 'find music and art', 'run the checks', 'find the build'])
  if (!fs.readFileSync(path.join(ROOT, 'FIND_ANYTHING.md'), 'utf8').includes(`...${want}`)) problems.push(`FIND_ANYTHING.md lacks "I want to ${want}"`);

// Generated READMEs (only the ones with the marker; hand-written ones are not ours to check).
const readmes = [];
(function walk(dir) {
  for (const e of fs.readdirSync(path.join(ROOT, dir), { withFileTypes: true })) {
    const rel = dir ? `${dir}/${e.name}` : e.name;
    if (e.name.startsWith('.') || ['node_modules', 'ideas', 'obj', 'bin'].includes(e.name) || /^Game\/(Library|Temp|Logs|Builds|UserSettings)$/.test(rel)) continue;
    if (e.isDirectory()) walk(rel);
    else if (e.name === 'README.md' && fs.readFileSync(path.join(ROOT, rel), 'utf8').startsWith(MARKER)) readmes.push(rel);
  }
})('');
let readmeLinks = 0;
for (const r of readmes) readmeLinks += check(r);

if (problems.length) { console.error(`find-anything guide: ${problems.length} broken links\n  ` + problems.slice(0, 40).join('\n  ')); process.exit(1); }
console.log(`find-anything guide OK: FIND_ANYTHING.md ${total} links, ${readmes.length} generated READMEs with ${readmeLinks} links, all exist`);
