import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as EN from '../js/engine.js';
import { migrateBackup, validateBackup, DEFAULT_SETTINGS } from '../js/db.js';

const guide = JSON.parse(readFileSync(new URL('../data/guide.json', import.meta.url)));
const ctxOf = (s = {}, p = {}) => EN.buildContext(guide, { ...DEFAULT_SETTINGS, ...s }, p);

test('le guide est cohérent (ids uniques, sources et liens valides)', () => {
  const ids = new Set();
  const srcIds = new Set(guide.sources.map(s => s.id));
  for (const e of guide.entries) {
    assert.ok(!ids.has(e.id), `doublon ${e.id}`); ids.add(e.id);
    assert.ok(e.sources.length > 0, `${e.id} sans source`);
    for (const s of e.sources) assert.ok(srcIds.has(s), `${e.id} -> source ${s}`);
    assert.ok(EN.STATUS_LABELS[e.verificationStatus], e.id);
    assert.equal(EN.validateEntry(e, guide).length, 0, `${e.id}: ${EN.validateEntry(e, guide)}`);
  }
  for (const e of guide.entries) for (const r of e.relatedEntries) assert.ok(ids.has(r), `${e.id} -> ${r}`);
});

test('55 trophées dont 1 platine, 2 or, 6 argent, 46 bronze', () => {
  const t = guide.entries.filter(e => e.kind === 'trophy');
  assert.equal(t.length, 55);
  const count = g => t.filter(e => e.description.startsWith(`Trophée ${g}`)).length;
  assert.deepEqual([count('platine'), count('or'), count('argent'), count('bronze')], [1, 2, 6, 46]);
});

test('checklist 100 % : 35 lignes', () => {
  assert.equal(guide.entries.filter(e => e.kind === 'checklist').length, 35);
});

test('aucune coordonnée inventée dans le guide initial', () => {
  assert.equal(guide.entries.filter(e => e.coordinates).length, 0);
});

test('normalisation et tolérance aux fautes', () => {
  assert.equal(EN.norm('Évènement à Port-Gellhorn'), 'evenement a port gellhorn');
  assert.ok(EN.lev1('bowling', 'bowlng'));
  assert.ok(EN.lev1('ovni', 'onvi'));
  assert.ok(!EN.lev1('bowling', 'bolwnig'));
});

test('recherche FR, EN, sans accents et avec faute', () => {
  const ctx = ctxOf({ spoilerMode: 'libre' });
  const top = q => EN.search(guide.entries, q, ctx)[0]?.e.id;
  assert.equal(top('afternoon delight'), 'mp-afternoon-delight');
  assert.equal(top('enlevement extraterrestre'), 'my-ufo');
  assert.equal(top('Gutterbal'), 'ar-gutterball');
  assert.ok(EN.search(guide.entries, 'kingpin bowlnig', ctx).some(r => r.e.id === 'ms-kingpin'));
  assert.ok(EN.search(guide.entries, '2008', ctx).some(r => r.e.id === 'mp-afternoon-delight'));
});

test('progression dérivée de la dernière mission', () => {
  const ctx = ctxOf();
  assert.ok(EN.isDone(ctx.byId['mp-coffee-break'], ctx), 'Coffee Break déjà faite');
  assert.ok(EN.isDone(ctx.byId['tr-trust'], ctx), 'Trust déjà obtenu (Breakfast Run)');
  assert.ok(!EN.isDone(ctx.byId['mp-afternoon-delight'], ctx));
  assert.equal(ctx.nextIdx, ctx.midx['ch2-afternoon-delight']);
});

test('disponibilité', () => {
  const ctx = ctxOf();
  assert.equal(EN.availability(ctx.byId['ms-kingpin'], ctx), 'now');
  assert.equal(EN.availability(ctx.byId['mp-checking-out'], ctx), 'later');
  assert.equal(EN.availability(ctx.byId['mq-ch1-recap'], ctx), 'past');
  assert.equal(EN.availability(ctx.byId['ve-thrax'], ctx), 'unknown');
});

test('anti-spoiler : trois niveaux', () => {
  const ex = ctxOf({ spoilerMode: 'exploration' });
  assert.equal(EN.visibility(ex.byId['mp-afternoon-delight'], ex), 'visible', 'la prochaine mission reste visible');
  assert.equal(EN.visibility(ex.byId['mp-checking-out'], ex), 'masked');
  assert.equal(EN.visibility(ex.byId['tr-family'], ex), 'masked', 'trophée d\'histoire futur');
  assert.equal(EN.visibility(ex.byId['ms-kingpin'], ex), 'visible');
  assert.equal(EN.visibility(ex.byId['mq-yago'], ex), 'masked', 'contenu du chapitre 3');
  const st = ctxOf({ spoilerMode: 'strict' });
  assert.equal(EN.visibility(st.byId['mp-afternoon-delight'], st), 'masked');
  assert.equal(EN.missionLabel('ch2-afternoon-delight', st), 'Mission n°10 (nom masqué)');
  const li = ctxOf({ spoilerMode: 'libre' });
  assert.equal(EN.visibility(li.byId['tr-family'], li), 'visible');
  const rev = ctxOf({ revealed: ['mp-checking-out'] });
  assert.equal(EN.visibility(rev.byId['mp-checking-out'], rev), 'visible');
});

test('le point de non-retour est visible sans spoiler en mode exploration', () => {
  const ctx = ctxOf();
  assert.equal(EN.visibility(ctx.byId['mq-fin-ch2'], ctx), 'visible');
});

test('filtres combinables', () => {
  const ctx = ctxOf({}, { 'ms-kingpin': { id: 'ms-kingpin', favorite: true, status: 'doing' } });
  const r = EN.applyFilters(guide.entries, { favorites: true, progress: ['doing'], region: 'port gellhorn' }, ctx);
  assert.deepEqual(r.map(e => e.id), ['ms-kingpin']);
  const miss = EN.applyFilters(guide.entries, { category: 'manquables' }, ctx);
  assert.ok(miss.some(e => e.id === 'ms-impound'), 'catégorie transversale');
  const hidden = EN.applyFilters(guide.entries, { hideDone: true, category: 'missions-principales' }, ctx);
  assert.ok(!hidden.some(e => e.id === 'mp-coffee-break'));
});

test('recommandations : manquables du chapitre en tête, aucune fiche masquée', () => {
  const ctx = ctxOf();
  const r = EN.recommend(ctx);
  const before = r.sections.find(s => s.id === 'before-next');
  assert.ok(before.items.length > 0);
  assert.ok(before.items.some(e => e.id === 'mq-fin-ch2'));
  for (const s of r.sections) for (const e of s.items) assert.equal(EN.visibility(e, ctx), 'visible');
  assert.ok(r.circuit.total <= 30);
});

test('statistiques', () => {
  const ctx = ctxOf({}, { 'my-ufo': { id: 'my-ufo', status: 'done', updatedAt: '2026-11-28T10:00:00Z' } });
  const s = EN.stats(ctx);
  assert.ok(s.total > 150);
  assert.ok(s.done >= 10, 'missions dérivées + OVNI');
  assert.equal(s.recent[0].e.id, 'my-ufo');
  assert.equal(s.trophies.total, 55);
});

test('import CSV et validation', () => {
  const csv = readFileSync(new URL('../data/import-template.csv', import.meta.url), 'utf8');
  const rows = EN.parseCSV(csv);
  assert.equal(rows.length, 1);
  const e = EN.normalizeImported(rows[0]);
  assert.deepEqual(EN.validateEntry(e, guide), []);
  assert.deepEqual(e.sources, ['id-source-1', 'id-source-2']);
  assert.equal(e.walkthroughSteps.length, 2);
  assert.ok(EN.validateEntry({ id: 'Bad Id', categoryId: 'x', verificationStatus: 'confirmee' }, guide).length >= 3);
});

test('détection de doublons', () => {
  const d = EN.findDuplicates([...guide.entries, { ...guide.entries[0], id: 'copie' }]);
  assert.ok(d.some(x => x[1] === 'copie'));
  assert.equal(EN.findDuplicates(guide.entries).length, 0);
});

test('sauvegardes : migration v1 -> v2 et validation', () => {
  const v1 = { format: 'leonida-explorer-backup', version: 1, progress: [{ id: 'my-ufo', status: 'done' }], settings: [], overrides: [] };
  const m = migrateBackup(v1);
  assert.equal(m.version, 2); assert.deepEqual(m.reports, []);
  assert.deepEqual(validateBackup(m), []);
  assert.ok(validateBackup({ format: 'autre' }).length);
  assert.ok(validateBackup({ ...m, progress: [{ id: 'x', status: 'fini' }] }).length);
});
