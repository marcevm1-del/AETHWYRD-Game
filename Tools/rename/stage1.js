// AETHWYRD rename, stage 1 (see 13_Production/studio/RENAME_PLAN.md).
// Renames the docs, the atlas and the Blender packages, and rewrites the names that no compiler reads.
// Re-runnable: run `node Tools/rename/stage1.js` on a clean tree; it prints every file it changed.
// It never touches what the plan keeps: story flag ids, Blender stored property and operator names,
// asset catalog paths, "Ascendant" monsters, code names (Stage 2)
// and absolute folder paths (Stage 3).
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..', '..');
const git = (...args) => execFileSync('git', ['-c', 'safe.directory=*', ...args], { cwd: ROOT, encoding: 'utf8' });

// 1. File and folder moves (git mv keeps history; no Unity assets here, so no .meta files).
const MOVES = [
  ['02_Lore/life_in_aetheria.md', '02_Lore/life_in_aethwyrd.md'],
  ['Tools/atlas/aetheria_atlas.html', 'Tools/atlas/aethwyrd_atlas.html'],
  ['13_Production/Project_Ascend_Next_Steps.docx', '13_Production/AETHWYRD_Next_Steps.docx'],
  ['13_Production/Project_Ascend_Next_Steps.pdf', '13_Production/AETHWYRD_Next_Steps.pdf'],
  ...['animation', 'buildings', 'characters', 'creatures', 'terrain'].map(p => [`Tools/blender/ascend_${p}`, `Tools/blender/aethwyrd_${p}`]),
];
const moved = [];
for (const [from, to] of MOVES) {
  if (fs.existsSync(path.join(ROOT, from)) && !fs.existsSync(path.join(ROOT, to))) { git('mv', from, to); moved.push(`${from} -> ${to}`); }
}

// 2. Text rewrites.
const TEXT_EXT = new Set(['.md', '.js', '.py', '.json', '.html', '.yml', '.yaml', '.txt', '.cs', '.ps1', '.cmd', '.sh', '.csv', '.tsv', '.toml', '']);
// History: describes what was true at the time. Only path renames (links) are applied there.
const HISTORY = [/^CHANGELOG\.md$/, /^13_Production\/progress_log\.md$/, /^\d{4}-\d{2}-\d{2}\.md$/, /^reports\//, /^research_notes\//,
  /^13_Production\/aethwyrd_migration_report\.md$/, /^13_Production\/canon_keeper_rename_audit_2026-11-08\.md$/, /^13_Production\/studio\/RENAME_PLAN\.md$/,
  /^Name Changer$/, /^upgrade v\d+$/, /^13_Production\/handover\/handover_(?!latest)/, /^Tools\/rename\//];
// Never rewritten at all: the generated vault (rebuilt by build_vault.js) and the provenance registry.
const SKIP = [/^ideas\//, /blender_assets\.cats\.txt$/, /^Art\/Generation\/monster_models\.json$/, /^Tools\/rename\//, /^13_Production\/studio\/RENAME_PLAN\.md$/];
// Code and machine-path areas: prose is left for Stage 2 (code) and Stage 3 (folders).
const NO_PROSE = [/^Game\//, /^Code\//, /^Tools\/pc\//, /\.cs$/, /\.asmdef$/, /\.ps1$/, /\.sh$/, /\.cmd$/];

// Path renames: applied everywhere (including history) so no link breaks.
const PATH_RULES = [
  [/life_in_aetheria/g, 'life_in_aethwyrd'],
  [/Life In Aetheria/g, 'Life In Aethwyrd'],
  [/aetheria_atlas/g, 'aethwyrd_atlas'],
  [/Project_Ascend_Next_Steps/g, 'AETHWYRD_Next_Steps'],
  [/\bascend_(animation|buildings|characters|creatures|terrain)\b/g, 'aethwyrd_$1'],
];

// Env vars read by Node and Python tools: the new name first, the old one as a fallback.
const ENV_RULES_PY = [
  [/if os\.environ\.get\("ASCEND_CHARACTERS_DIR"\):([^\n]*)\n(\s+)sys\.path\.insert\(0, os\.environ\["ASCEND_CHARACTERS_DIR"\]\)/g,
    '_chars_dir = os.environ.get("AETHWYRD_CHARACTERS_DIR") or os.environ.get("ASCEND_CHARACTERS_DIR")  # old name still read\nif _chars_dir:$1\n$2sys.path.insert(0, _chars_dir)'],
  [/(?<!or )os\.environ\.get\("ASCEND_BLENDER", /g, 'os.environ.get("AETHWYRD_BLENDER") or os.environ.get("ASCEND_BLENDER", '],
  [/\bASCEND_ROOT\b/g, 'AETHWYRD_ROOT'],
];
const ENV_RULES_JS = [
  [/(?<!\|\| )process\.env\.ASCEND_(CHROME|DOTNET)\b/g, 'process.env.AETHWYRD_$1 || process.env.ASCEND_$1'],
];
// Messages and docs that name those env vars (not the C#-only ones, which are Stage 2).
// Quoted names and process.env.X are the fallback reads and stay.
const ENV_TEXT = [[/(?<![".])\bASCEND_(CHARACTERS_DIR|BLENDER|CHROME|DOTNET)\b/g, 'AETHWYRD_$1']];

// Prose: "Ascend" as the game's name. Kept: catalog paths ("Ascend Creatures ▸", "Ascend Buildings/"),
// Unity menu paths ("Ascend ▸", "Ascend →", "Ascend/"), code names ("Ascend.Core"), "Project Ascend" and "Ascendant".
const PROSE_COMMON = [
  [/\*\*Ascend\*\* sidebar/g, '**Aethwyrd** sidebar'],
  [/Sidebar( \(N\))? > Ascend\b/g, 'Sidebar$1 > Aethwyrd'],
  [/Ascend sidebar/g, 'Aethwyrd sidebar'],
  [/\[Ascend\]/g, '[Aethwyrd]'],
  [/bl_category = "Ascend"/g, 'bl_category = "Aethwyrd"'],
  [/Sidebar ▸ Ascend ▸/g, 'Sidebar ▸ Aethwyrd ▸'],
  [/\bAscend (Creatures|Buildings|Characters)\b(?! ?[▸/]|-)/g, 'Aethwyrd $1'],
];
const PROSE_WORD = /(?<![-_\w./])(?<!Project )Ascend\b(?![/\w-]|\.\w| ?[▸→]| (Creatures|Buildings) ?[▸/-])/g;

const changed = [];
const files = git('ls-files', '-z').split('\0').filter(Boolean);
for (const f of files) {
  if (SKIP.some(r => r.test(f))) continue;
  if (!TEXT_EXT.has(path.extname(f).toLowerCase())) continue;
  const abs = path.join(ROOT, f);
  if (!fs.existsSync(abs)) continue;
  const buf = fs.readFileSync(abs);
  if (buf.includes(0)) continue; // binary
  const before = buf.toString('utf8');
  let s = before;
  for (const [re, to] of PATH_RULES) s = s.replace(re, to);
  if (!HISTORY.some(r => r.test(f))) {
    if (f.endsWith('.py') && !NO_PROSE.some(r => r.test(f))) for (const [re, to] of ENV_RULES_PY) s = s.replace(re, to);
    if (f.endsWith('.js') && !NO_PROSE.some(r => r.test(f))) for (const [re, to] of ENV_RULES_JS) s = s.replace(re, to);
    if (!/\.cs$/.test(f)) for (const [re, to] of ENV_TEXT) s = s.replace(re, to);
    if (!NO_PROSE.some(r => r.test(f))) {
      for (const [re, to] of PROSE_COMMON) s = s.replace(re, to);
      s = s.replace(PROSE_WORD, f.endsWith('.py') ? 'Aethwyrd' : 'AETHWYRD');
    }
  }
  if (s !== before) { fs.writeFileSync(abs, s); changed.push(f); }
}

// 2b. Two files skipped above get one exact change each: the model registry's provider (only the vault reads it, for
// display; it names the same tool under its new name) and the catalogs file's header comment (catalog lines and UUIDs untouched).
for (const [rel, from, to] of [
  ['Art/Generation/monster_models.json', /"provider": "ascend_creatures"/g, '"provider": "aethwyrd_creatures"'],
  ['Art/Blender/BuildingLibrary/blender_assets.cats.txt', /^# Written by Tools\/blender\/ascend_buildings\//m, '# Written by Tools/blender/aethwyrd_buildings/'],
]) {
  const abs = path.join(ROOT, rel);
  if (!fs.existsSync(abs)) continue;
  const before = fs.readFileSync(abs, 'utf8');
  const after = before.replace(from, to);
  if (after !== before) { fs.writeFileSync(abs, after); changed.push(rel); }
}

// 3. package.json name and the .gitignore line for new preserve folders.
const pkgPath = path.join(ROOT, 'package.json');
const pkg = fs.readFileSync(pkgPath, 'utf8');
if (pkg.includes('"project-ascend-data"')) { fs.writeFileSync(pkgPath, pkg.replace('"project-ascend-data"', '"aethwyrd-data"')); if (!changed.includes('package.json')) changed.push('package.json'); }
const giPath = path.join(ROOT, '.gitignore');
const gi = fs.readFileSync(giPath, 'utf8');
if (!gi.includes('_aethwyrd_ideas_preserve_')) { fs.writeFileSync(giPath, gi.replace('ideas/_ascend_ideas_preserve_*/', 'ideas/_ascend_ideas_preserve_*/\nideas/_aethwyrd_ideas_preserve_*/')); changed.push('.gitignore'); }

console.log(`moved ${moved.length}:`); moved.forEach(m => console.log('  ' + m));
console.log(`rewrote ${changed.length} files:`); changed.forEach(c => console.log('  ' + c));
