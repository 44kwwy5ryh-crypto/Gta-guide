// Leonida Explorer — interface (vanilla JS, modules ES, aucune étape de build).
import * as DB from './db.js';
import * as EN from './engine.js';
import { icon } from './icons.js';
import { LeonidaMap } from './map.js';

export const APP_VERSION = '1.3.0';
const $ = (s, r = document) => r.querySelector(s);
const esc = s => (s ?? '').toString().replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fmtDate = d => d ? new Date(d).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric' }) : '—';

const S = { base: null, guide: null, settings: null, progress: {}, overrides: [], ctx: null, filters: {}, query: '', sort: 'priority', map: null, placing: null, mapPosMode: false };

// ---------------------------------------------------------------- chargement
async function loadBase() {
  const r = await fetch('data/guide.json', { cache: 'no-cache' }).catch(() => null) || await caches.match('data/guide.json');
  if (!r || !r.ok) throw new Error('Guide introuvable');
  return r.json();
}

function mergeGuide(base, overrides) {
  const g = structuredClone(base);
  const byId = new Map(g.entries.map((e, i) => [e.id, i]));
  for (const o of overrides) {
    if (o.type === 'source') { const i = g.sources.findIndex(s => s.id === o.data.id); i >= 0 ? g.sources[i] = o.data : g.sources.push(o.data); continue; }
    if (o.type === 'category') { g.categories.push(o.data); continue; }
    if (o.type === 'subcategory') { g.subcategories.push(o.data); continue; }
    const data = { ...(byId.has(o.id) ? g.entries[byId.get(o.id)] : {}), ...o.data, id: o.id, archived: !!o.archived, pending: !!o.pending, _override: o.origin || 'admin' };
    if (byId.has(o.id)) g.entries[byId.get(o.id)] = data; else { byId.set(o.id, g.entries.length); g.entries.push(data); }
  }
  return g;
}

function rebuild() {
  S.guide = mergeGuide(S.base, S.overrides);
  S.ctx = EN.buildContext(S.guide, S.settings, S.progress);
}

async function reloadUserData() {
  [S.settings, S.progress, S.overrides] = await Promise.all([DB.loadSettings(), DB.loadProgress(), DB.getAll('overrides')]);
  rebuild();
}

// ---------------------------------------------------------------- composants
const progressBar = (done, total, cls = '') => {
  const p = total ? Math.round(done / total * 100) : 0;
  return `<div class="bar ${cls}" role="progressbar" aria-valuenow="${p}" aria-valuemin="0" aria-valuemax="100"><i style="width:${p}%"></i></div>`;
};
const statusBadge = s => `<span class="badge st-${s}">${EN.STATUS_LABELS[s] || s}</span>`;
const catIcon = id => icon(S.ctx.cats[id]?.icon || 'info');

function entryCard(e) {
  const ctx = S.ctx;
  if (EN.visibility(e, ctx) === 'masked') {
    const ch = e.requiredChapter || (e.storyMission && ctx.missions[e.storyMission]?.chapterId?.slice(2));
    return `<div class="card masked" data-reveal="${e.id}">${icon('lock')}<div class="c-body"><b>Contenu masqué</b><small>${ch ? `Chapitre ${esc(ch)} · ` : ''}anti-spoiler actif — toucher pour révéler</small></div></div>`;
  }
  const p = EN.progressOf(e, ctx), av = EN.availability(e, ctx), fav = ctx.progress[e.id]?.favorite;
  const tracked = EN.isTracked(e);
  return `<div class="card ${p.status === 'done' ? 'is-done' : ''}" data-open="${e.id}">
    <span class="c-ico cat-${e.categoryId}">${catIcon(e.categoryId)}</span>
    <div class="c-body"><b>${esc(EN.displayTitle(e))}</b>
      <small>${[e.region, ctx.subs[e.subcategoryId]?.nameFr].filter(Boolean).map(esc).join(' · ')}</small>
      <div class="c-tags">${statusBadge(e.verificationStatus)}${e.missable ? '<span class="badge miss">Manquable</span>' : ''}${av !== 'now' && tracked ? `<span class="badge av-${av}">${EN.AVAIL_LABELS[av]}</span>` : ''}${e.pending ? '<span class="badge pend">Non validée</span>' : ''}${fav ? `<span class="badge fav">${icon('heart')}</span>` : ''}${p.status === 'doing' ? '<span class="badge doing">En cours</span>' : ''}</div>
    </div>
    ${tracked ? `<button class="c-check ${p.status === 'done' ? 'on' : ''}" data-toggle="${e.id}" aria-label="${p.status === 'done' ? 'Décocher' : 'Marquer terminé'}">${icon('check')}</button>` : ''}
  </div>`;
}
const list = arr => arr.length ? `<div class="list">${arr.map(entryCard).join('')}</div>` : '<p class="empty">Rien à afficher ici pour l\'instant.</p>';

function toast(msg) {
  const t = document.createElement('div'); t.className = 'toast'; t.textContent = msg;
  document.body.append(t); setTimeout(() => t.classList.add('show'), 10);
  setTimeout(() => { t.classList.remove('show'); setTimeout(() => t.remove(), 300); }, 2200);
}

function sheet(html, { onClose } = {}) {
  closeSheet();
  const w = document.createElement('div'); w.className = 'sheet-wrap';
  w.innerHTML = `<div class="sheet" role="dialog" aria-modal="true"><div class="grab"></div>${html}</div>`;
  w.addEventListener('click', e => { if (e.target === w || e.target.closest('[data-close]')) { closeSheet(); onClose?.(); } });
  document.body.append(w); requestAnimationFrame(() => w.classList.add('open'));
  return w.querySelector('.sheet');
}
// Dialogues intégrés (remplacent confirm/prompt, bloqués dans certains cadres et peu élégants sur iOS).
function ask(msg, { ok = 'Confirmer', danger = false } = {}) {
  return new Promise(res => {
    let done = false; const fin = v => { if (!done) { done = true; res(v); } };
    const el = sheet(`<h2>${esc(msg)}</h2><div class="btns"><button class="btn ghost" data-close>Annuler</button><button class="btn ${danger ? 'danger' : ''}" id="askOk">${esc(ok)}</button></div>`, { onClose: () => fin(false) });
    el.querySelector('#askOk').onclick = () => { fin(true); closeSheet(); };
  });
}
function askText(msg) {
  return new Promise(res => {
    let done = false; const fin = v => { if (!done) { done = true; res(v); } };
    const el = sheet(`<h2>${esc(msg)}</h2><textarea id="askTx" rows="4"></textarea><div class="btns"><button class="btn ghost" data-close>Annuler</button><button class="btn" id="askOk">Envoyer</button></div>`, { onClose: () => fin(null) });
    el.querySelector('#askOk').onclick = () => { fin(el.querySelector('#askTx').value.trim() || null); closeSheet(); };
  });
}
function info(title, msg) { sheet(`<h2>${esc(title)}</h2><p>${esc(msg)}</p><div class="btns"><button class="btn" data-close>OK</button></div>`); }

function closeSheet() { document.querySelectorAll('.sheet-wrap').forEach(w => w.remove()); }

function download(name, obj, type = 'application/json') {
  const blob = new Blob([typeof obj === 'string' ? obj : JSON.stringify(obj, null, 1)], { type });
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}
const pickFile = accept => new Promise(res => {
  const i = document.createElement('input'); i.type = 'file'; i.accept = accept;
  i.onchange = () => res(i.files[0]); i.click();
});

// ---------------------------------------------------------------- actions
async function setProgress(id, patch, silent) {
  const r = await DB.updateProgress(id, patch);
  if (r) S.progress[id] = r; else delete S.progress[id];
  S.ctx = EN.buildContext(S.guide, S.settings, S.progress);
  if (!silent) render();
}
async function setSetting(k, v, rerender = true) {
  S.settings[k] = v; await DB.saveSetting(k, v);
  S.ctx = EN.buildContext(S.guide, S.settings, S.progress);
  if (rerender) render();
}
async function toggleDone(id) {
  const e = S.ctx.byId[id], p = EN.progressOf(e, S.ctx);
  const next = p.status === 'done' ? (p.derived ? 'todo' : null) : 'done';
  await setProgress(id, { status: next });
  toast(next === 'done' ? 'Découverte terminée ✓' : 'Découverte décochée');
}
async function reveal(id) {
  if (!await ask('Révéler ce contenu ? Il peut contenir des spoilers.', { ok: 'Révéler' })) return;
  await setSetting('revealed', [...new Set([...(S.settings.revealed || []), id])]);
}

// ---------------------------------------------------------------- vues
const views = {};

function todoList(ctx, n = 8) {
  const r = EN.recommend(ctx), seen = new Set(), out = [];
  for (const id of ['before-next', 'trophies', 'side', 'near', 'secrets', 'vehicles', 'weapons'])
    for (const e of r.sections.find(s => s.id === id)?.items || []) if (!seen.has(e.id) && e.kind !== 'property' && !(e.kind === 'trophy' && e.missable)) { seen.add(e.id); out.push(e); }
  return out.slice(0, n);
}
function todoRow(e) {
  const where = [e.region, e.locationName].filter(Boolean)[0];
  return `<div class="todo" data-open="${e.id}"><button class="c-check" data-toggle="${e.id}" aria-label="Marquer terminé">${icon('check')}</button>
    <div class="c-body"><b>${esc(EN.displayTitle(e))}</b><small>${e.missable ? '<span class="dot-miss">Manquable</span> · ' : ''}${esc(where || S.ctx.cats[e.categoryId]?.nameFr || '')}</small></div>${icon('chevron')}</div>`;
}

views.home = () => {
  const ctx = S.ctx, st = EN.stats(ctx);
  const next = S.settings.nextMissionId;
  const todo = todoList(ctx);
  const resume = S.settings.lastView && ctx.byId[S.settings.lastView];
  const pnr = ctx.byId['mq-fin-ch2'];
  const showPnr = pnr && S.settings.chapter === 2 && !EN.isDone(pnr, ctx);
  return `
  <header class="topbar"><span class="brand">LEONIDA <i>EXPLORER</i></span>
    <a class="ibtn" href="#/me/stats" aria-label="Mes découvertes">${icon('star')}</a><a class="ibtn" href="#/settings" aria-label="Réglages">${icon('settings')}</a></header>
  <a class="mission" href="#/settings"><small>Chapitre ${S.settings.chapter} · ta prochaine mission</small><b>${esc(next ? EN.missionLabel(next, ctx) : '—')}</b>
    <span class="pills"><span>Jeu ${S.settings.gamePercent} %</span><span>Exploré ${st.percent} %</span></span></a>
  ${showPnr ? `<a class="alert-card" href="#/entry/mq-fin-ch2">${icon('alert')}<span><b>Avant « Heurts de départ »</b><small>Dernière mission du chapitre : prépare 15 000 $ et finis ce qui est manquable.</small></span>${icon('chevron')}</a>` : ''}
  <h2>À faire maintenant</h2>
  ${todo.length ? `<div class="todos">${todo.map(todoRow).join('')}</div>` : '<p class="empty">Tout est fait pour ton stade de progression 🎉</p>'}
  <a class="more-link" href="#/now">Plus d'idées ${icon('chevron')}</a>
  ${resume ? `<a class="resume" href="#/entry/${resume.id}">${icon('refresh')} Reprendre : ${esc(EN.displayTitle(resume))}</a>` : ''}`;
};

function catGrid() {
  const st = EN.stats(S.ctx);
  return `<div class="grid">${S.guide.categories.map(c => {
    const g = c.id === 'manquables' ? { total: S.guide.entries.filter(e => e.missable && EN.isTracked(e)).length, done: S.guide.entries.filter(e => e.missable && EN.isDone(e, S.ctx)).length } : (st.byCategory[c.id] || { total: 0, done: 0 });
    const n = S.guide.entries.filter(e => e.categoryId === c.id && !e.archived).length;
    return `<a class="tile cat-${c.id}" href="#/guide/${c.id}">${icon(c.icon)}<b>${esc(c.nameFr)}</b>${g.total ? `<small>${g.done}/${g.total}</small>${progressBar(g.done, g.total)}` : `<small>${n} astuce(s)</small>`}</a>`;
  }).join('')}</div>`;
}

function filterSummary() {
  const f = S.filters, n = Object.values(f).filter(v => Array.isArray(v) ? v.length : v).length;
  return n ? `<span class="pill">${n}</span>` : '';
}

views.guide = (catId, subId) => {
  const ctx = S.ctx;
  const f = { ...S.filters, category: catId || S.filters.category, subcategory: subId };
  const active = S.query || Object.values(S.filters).some(v => Array.isArray(v) ? v.length : v) || catId;
  let body;
  if (!active) body = `<h1 class="pagetitle">Catégories</h1><div class="maprow"><a class="chip" href="${GTABASE_MAP}" target="_blank" rel="noopener">${icon('map')} Carte détaillée GTABase</a><a class="chip" href="#/map">${icon('map-pin')} Ma carte perso</a></div>` + catGrid();
  else {
    let pool = EN.applyFilters(S.guide.entries, f, ctx);
    pool = S.query ? EN.search(pool, S.query, ctx).map(r => r.e) : EN.sortEntries(pool, S.sort, ctx);
    const cat = ctx.cats[catId];
    const subs = catId && catId !== 'manquables' ? S.guide.subcategories.filter(s => s.categoryId === catId) : [];
    const st = EN.stats(ctx);
    body = `${cat ? `<div class="cat-head cat-${cat.id}">${icon(cat.icon)}<div><h1>${esc(cat.nameFr)}</h1><small>${pool.length} fiche(s)</small></div></div>` : `<p class="count">${pool.length} résultat(s)</p>`}
      ${catId === 'manquables' ? '<p class="note">Catégorie transversale : tout ce qui peut devenir inaccessible, toutes catégories confondues.</p>' : ''}
      ${catId === 'trophees' ? `<div class="panel">${icon('trophy')} Platine : <b>${st.trophies.done}/${st.trophies.total}</b>${progressBar(st.trophies.done, st.trophies.total)}<small class="muted">Aucun trophée en ligne : les 55 trophées sont solo.</small></div>` : ''}
      ${subs.length ? `<div class="chips">${['', ...subs.map(s => s.id)].map(s => `<a class="chip ${(subId || '') === s ? 'on' : ''}" href="#/guide/${catId}${s ? '/' + s : ''}">${s ? esc(ctx.subs[s].nameFr) : 'Tout'}</a>`).join('')}</div>` : ''}
      ${list(pool)}`;
  }
  return `<div class="searchbar"><div class="sb">${icon('search')}<input id="q" type="search" placeholder="Rechercher (FR, EN, lieu, récompense…)" value="${esc(S.query)}" autocomplete="off" aria-label="Recherche"></div>
    <button class="ibtn" id="openFilters" aria-label="Filtres">${icon('filter')}${filterSummary()}</button></div>
    ${catId || S.query ? `<div class="sortrow"><a href="#/guide" class="link">${icon('back')} Toutes les catégories</a></div>` : ''}
    ${filterSummary() ? `<div class="factive">Filtres actifs <button class="link" id="fClear">Tout effacer</button></div>` : ''}
    <div id="results">${body}</div>`;
};

function openFilters() {
  const f = S.filters, regions = [...new Set(S.guide.entries.map(e => e.region).filter(Boolean))].sort();
  const chk = (group, val, label) => `<label class="tog"><input type="checkbox" data-fg="${group}" value="${val}" ${(f[group] || []).includes(val) ? 'checked' : ''}><span>${label}</span></label>`;
  const sel = (k, opts, label) => `<label class="fld">${label}<select data-fs="${k}"><option value="">Tous</option>${opts.map(([v, l]) => `<option value="${esc(v)}" ${f[k] == v ? 'selected' : ''}>${esc(l)}</option>`).join('')}</select></label>`;
  const el = sheet(`<h2>Filtres</h2>
    <label class="fld">Trier par<select data-sort>${[['priority', 'Priorité'], ['name', 'Nom'], ['proximity', 'Proximité'], ['difficulty', 'Difficulté'], ['reward', 'Récompense'], ['date', 'Date d\'ajout']].map(([v, l]) => `<option value="${v}" ${S.sort === v ? 'selected' : ''}>${l}</option>`).join('')}</select></label>
    <h3>Disponibilité</h3><div class="togs">${chk('avail', 'now', 'Accessible maintenant')}${chk('avail', 'later', 'À débloquer')}${chk('avail', 'unknown', 'Conditions inconnues')}</div>
    <h3>Ma progression</h3><div class="togs">${chk('progress', 'none', 'Non commencé')}${chk('progress', 'todo', 'À faire')}${chk('progress', 'doing', 'En cours')}${chk('progress', 'done', 'Terminé')}</div>
    <div class="togs"><label class="tog"><input type="checkbox" data-fb="favorites" ${f.favorites ? 'checked' : ''}><span>Favoris</span></label><label class="tog"><input type="checkbox" data-fb="missable" ${f.missable ? 'checked' : ''}><span>Manquable</span></label><label class="tog"><input type="checkbox" data-fb="hideDone" ${f.hideDone ? 'checked' : ''}><span>Masquer terminés</span></label></div>
    <h3>Fiabilité</h3><div class="togs">${Object.entries(EN.STATUS_LABELS).map(([k, l]) => chk('verification', k, l)).join('')}</div>
    ${sel('region', regions.map(r => [r, r]), 'Région')}
    ${sel('chapter', S.guide.chapters.map(c => [c.number, `Chapitre ${c.number}`]), 'Chapitre')}
    ${sel('character', [['Jason', 'Jason'], ['Lucia', 'Lucia']], 'Personnage')}
    ${sel('difficulty', [[1, 'Facile'], [2, 'Moyenne'], [3, 'Difficile']], 'Difficulté')}
    ${sel('reward', [['argent', 'Argent'], ['vehicule', 'Véhicule'], ['arme', 'Arme'], ['trophee', 'Trophée'], ['tenue', 'Tenue'], ['objet', 'Objet'], ['mission', 'Mission'], ['lieu', 'Lieu'], ['equipement', 'Équipement'], ['autre', 'Autre']], 'Type de récompense')}
    <div class="btns"><button class="btn ghost" id="fReset">Réinitialiser</button><button class="btn" data-close>Appliquer</button></div>`, { onClose: render });
  el.addEventListener('change', e => {
    const t = e.target;
    if (t.dataset.fg) { const g = t.dataset.fg; const s = new Set(f[g] || []); t.checked ? s.add(t.value) : s.delete(t.value); f[g] = [...s]; }
    if (t.dataset.fb) f[t.dataset.fb] = t.checked;
    if (t.dataset.fs) f[t.dataset.fs] = t.value || null;
    if (t.dataset.sort !== undefined) S.sort = t.value;
  });
  el.querySelector('#fReset').onclick = () => { S.filters = {}; closeSheet(); render(); };
}

views.entry = id => {
  const ctx = S.ctx, e = ctx.byId[id];
  if (!e) return '<p class="empty">Fiche introuvable.</p>';
  if (EN.visibility(e, ctx) === 'masked') return `<div class="masked-full">${icon('lock', 'big')}<h2>Contenu masqué</h2><p>Cette fiche concerne une partie de l'histoire que tu n'as pas encore atteinte.</p><button class="btn" data-reveal="${id}">Révéler quand même</button></div>`;
  if (S.settings.lastView !== id) setSetting('lastView', id, false);
  const p = EN.progressOf(e, ctx), rec = ctx.progress[id] || {};
  const av = EN.availability(e, ctx), cat = ctx.cats[e.categoryId];
  const srcs = (e.sources || []).map(s => S.guide.sources.find(x => x.id === s)).filter(Boolean);
  const steps = e.walkthroughSteps || [];
  const isStory = e.kind === 'story';
  const tracked = EN.isTracked(e);
  const where = [e.region, e.locationName].filter(Boolean).join(' — ');
  const conds = [
    ['Chapitre', e.requiredChapter], ['Après la mission', (e.requiredMissions || []).map(m => EN.missionLabel(m, ctx)).join(', ')],
    ['Personnage', e.requiredCharacter], ['Heure', e.requiredTime], ['Météo', e.requiredWeather], ['Équipement', e.requiredEquipment],
    ['Argent', e.requiredMoney != null ? `${e.requiredMoney.toLocaleString('fr-FR')} $` : null], ['Autres conditions', e.prerequisites]].filter(([, v]) => v);
  const stepsHtml = steps.length ? `<ol class="steps">${steps.map(s => `<li>${esc(s.text)}${s.warning ? `<div class="warn">${icon('alert')} ${esc(s.warning)}</div>` : ''}</li>`).join('')}</ol>` : '<p class="muted">Pas encore de solution pas à pas fiable.</p>';
  const media = (S.mediaCache || {})[id] || [];
  const attention = [e.missable ? (e.missableConditions || 'Peut devenir inaccessible.') : null, ...(e.warnings || [])].filter(Boolean);
  return `<div class="detail">
    <a class="back" href="javascript:history.back()">${icon('back')} Retour</a>
    <div class="d-head cat-${e.categoryId}">
      <span class="d-ico">${catIcon(e.categoryId)}</span>
      <h1>${esc(EN.displayTitle(e))}</h1>
      <div class="c-tags">${statusBadge(e.verificationStatus)}${e.missable ? '<span class="badge miss">Manquable</span>' : ''}${av === 'later' ? '<span class="badge av-later">Pas encore accessible</span>' : ''}${e.estimatedDuration ? `<span class="badge">${icon('clock')} ~${e.estimatedDuration} min</span>` : ''}</div>
    </div>
    ${tracked ? `<div class="main-acts"><button class="bigdone ${p.status === 'done' ? 'on' : ''}" data-status="done">${icon('check')} ${p.status === 'done' ? 'Terminé' : 'Marquer terminé'}</button><button class="act heart ${rec.favorite ? 'on fav' : ''}" data-fav aria-label="Favori">${icon('heart')}</button></div>` : ''}
    ${e.description ? `<p class="lead">${esc(e.description)}</p>` : ''}
    ${attention.length ? `<section class="blk missable"><h3>${icon('alert')} Attention</h3>${attention.map(a => `<p>${esc(a)}</p>`).join('')}</section>` : ''}
    ${where || e.coordinates ? `<section class="blk"><h3>${icon('map-pin')} Où</h3><p>${esc(where || 'Position placée sur ta carte')}</p>${e.coordinates ? `<a class="link" href="#/map?focus=${id}">Voir sur ma carte</a>` : ''}${gtabaseLink(e)}</section>` : ''}
    <section class="blk"><h3>${icon('flag')} Quoi faire</h3>${isStory ? `<details class="spoil"><summary>${icon('eye')} Afficher la solution</summary>${stepsHtml}</details>` : stepsHtml}</section>
    ${e.rewards?.length ? `<section class="blk"><h3>${icon('trophy')} Récompense</h3><ul class="rewards">${e.rewards.map(r => `<li>${esc(r.value || r.type)}</li>`).join('')}</ul></section>` : ''}
    <details class="more"><summary>Plus de détails</summary>
      ${media.length ? `<div class="gallery">${media.map(m => `<img src="${m.url}" alt="Image ajoutée" loading="lazy">`).join('')}</div>` : ''}
      ${p.derived ? '<p class="muted">Terminé d\'après ta dernière mission.</p>' : ''}
      ${tracked ? `<div class="btns">${['todo', 'doing'].map(s => `<button class="btn ghost sm ${p.status === s ? 'on' : ''}" data-status="${s}">${EN.PROGRESS_LABELS[s]}</button>`).join('')}</div>` : ''}
      ${e.divergence ? `<section class="blk diverge"><h3>Les sources ne sont pas d'accord</h3><p>${esc(e.divergence)}</p></section>` : ''}
      ${conds.length ? `<section class="blk"><h3>Conditions</h3><dl>${conds.map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join('')}</dl></section>` : ''}
      ${e.completionConditions ? `<section class="blk"><h3>Comment savoir que c'est fait</h3><p>${esc(e.completionConditions)}</p></section>` : ''}
      ${e.tips?.length ? `<section class="blk"><h3>Conseils</h3><ul>${e.tips.map(t => `<li>${esc(t)}</li>`).join('')}</ul></section>` : ''}
      ${e.relatedEntries?.length ? `<section class="blk"><h3>À voir aussi</h3>${list(e.relatedEntries.map(r => ctx.byId[r]).filter(Boolean))}</section>` : ''}
      <section class="blk"><h3>Sources</h3>${srcs.length ? `<ul class="srcs">${srcs.map(s => `<li>${s.url ? `<a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.title)} ${icon('external')}</a>` : `<span>${esc(s.title)}</span>`}<small>fiabilité ${esc(s.reliability)} · vérifiée le ${fmtDate(s.verifiedAt || e.lastVerifiedAt)}</small></li>`).join('')}</ul>` : '<p class="muted">Aucune source.</p>'}</section>
      <section class="blk"><h3>Ma note</h3><textarea id="note" rows="3" placeholder="Note personnelle…">${esc(rec.note || '')}</textarea></section>
      <div class="btns"><a class="btn ghost sm" href="#/map?place=${id}">${icon('target')} ${e.coordinates ? 'Déplacer' : 'Placer'} sur ma carte</a><button class="btn ghost sm" id="addImg">${icon('image')} Image</button><button class="btn ghost sm" id="report">${icon('alert')} Signaler</button><a class="btn ghost sm" href="#/admin/edit/${id}">${icon('edit')} Modifier</a></div>
      <p class="id">${esc(cat?.nameFr)} · ${e.titleFr && e.titleEn ? `nom original : ${esc(e.titleEn)} · ` : ''}ID ${esc(e.id)} · ${esc(e.gameVersion || '')}</p>
    </details>
  </div>`;
};

views.now = () => {
  const ctx = S.ctx, r = EN.recommend(ctx);
  const regions = [...new Set(S.guide.entries.map(e => e.region).filter(Boolean))].sort();
  return `<a class="back" href="#/home">${icon('back')} Accueil</a><h1>Que faire maintenant ?</h1>
    <p class="note">Suggestions calculées à partir de ta dernière mission (${esc(EN.missionLabel(S.settings.lastMissionId, ctx))}), ton chapitre, tes favoris, ta région et les contenus manquables. Moteur de règles local, sans IA.</p>
    <div class="panel inline"><label class="fld">Ma région actuelle<select id="nowRegion"><option value="">—</option>${regions.map(x => `<option ${x === S.settings.region ? 'selected' : ''}>${esc(x)}</option>`).join('')}</select></label>
    <label class="fld">Temps disponible<select id="nowTime">${[15, 30, 60, 120].map(t => `<option value="${t}" ${t == S.settings.timeAvailable ? 'selected' : ''}>${t} min</option>`).join('')}</select></label></div>
    <h2>${icon('route')} Circuit de ${r.circuit.minutes} min</h2>${r.circuit.items.length ? `<p class="muted">${r.circuit.total} min estimées · ${r.circuit.items.length} étapes${S.settings.region ? ' dans ta région' : ''}</p>${list(r.circuit.items)}` : '<p class="empty">Pas assez de fiches avec une durée documentée pour composer un circuit ici.</p>'}
    ${r.sections.map(s => `<h2>${esc(s.title)}</h2>${s.hint ? `<p class="muted">${esc(s.hint)}</p>` : ''}${s.items.length ? list(s.items) : ''}`).join('')}`;
};

views.me = tab => {
  const ctx = S.ctx, st = EN.stats(ctx);
  tab ||= 'favoris';
  const tabs = [['favoris', 'Favoris'], ['todo', 'À faire'], ['doing', 'En cours'], ['done', 'Terminées'], ['notes', 'Notes'], ['stats', 'Statistiques']];
  const E = S.guide.entries;
  let body;
  if (tab === 'favoris') body = list(E.filter(e => ctx.progress[e.id]?.favorite));
  else if (['todo', 'doing', 'done'].includes(tab)) body = list(E.filter(e => EN.progressOf(e, ctx).status === tab && EN.visibility(e, ctx) === 'visible'));
  else if (tab === 'notes') body = list(E.filter(e => ctx.progress[e.id]?.note)) ;
  else {
    const rows = (obj, label) => Object.entries(obj).sort((a, b) => b[1].total - a[1].total).map(([k, v]) => `<div class="srow"><span>${esc(label(k))}</span><small>${v.done}/${v.total}</small>${progressBar(v.done, v.total)}</div>`).join('');
    const colls = S.guide.subcategories.filter(s => s.categoryId === 'collections' || s.categoryId === 'aquatique');
    body = `<div class="kpis"><div><b>${st.total}</b><small>Découvertes connues</small></div><div><b>${st.done}</b><small>Terminées</small></div><div><b>${st.remaining}</b><small>Restantes</small></div><div><b>${st.percent}%</b><small>Exploration</small></div><div><b>${st.trophies.done}/${st.trophies.total}</b><small>Trophées</small></div><div><b>${st.missableOpen}</b><small>Manquables ouverts</small></div></div>
      <p class="note">Le pourcentage d'exploration est celui de l'application, pas le pourcentage officiel du jeu (${S.settings.gamePercent} %).</p>
      <h3>${icon('trophy')} Vers le platine</h3>${progressBar(st.trophies.done, st.trophies.total, 'big')}
      <h3>Par catégorie</h3>${rows(st.byCategory, k => ctx.cats[k]?.nameFr || k)}
      <h3>Par collection</h3>${colls.map(s => { const v = st.bySubcategory[s.id] || { done: 0, total: 0 }; return `<div class="srow"><span>${esc(s.nameFr)}</span><small>${v.done}/${v.total}</small>${progressBar(v.done, v.total)}</div>`; }).join('')}
      <h3>Par région</h3>${rows(st.byRegion, k => k)}
      <h3>Dernières découvertes</h3>${list(st.recent.map(r => r.e))}`;
  }
  return `<h1>Mes découvertes</h1><div class="chips scroll">${tabs.map(([k, l]) => `<a class="chip ${k === tab ? 'on' : ''}" href="#/me/${k}">${l}</a>`).join('')}</div>${body}`;
};

views.settings = () => {
  const s = S.settings, ctx = S.ctx, chap = S.guide.chapters.find(c => c.number == s.chapter);
  const opts = chap ? chap.missionIds.map(id => [id, EN.missionLabel(id, ctx)]) : [];
  const regions = [...new Set(S.guide.entries.map(e => e.region).filter(Boolean))].sort();
  const nextOpts = S.guide.missions.filter(m => ctx.midx[m.id] > ctx.lastIdx).slice(0, 3).map(m => [m.id, EN.missionLabel(m.id, ctx)]);
  return `<h1>Réglages</h1>
  <section class="panel form"><h3>Ma partie</h3>
    <label class="fld">Progression officielle du jeu (%)<input type="number" min="0" max="100" step="0.1" id="sPercent" value="${s.gamePercent}"></label>
    <label class="fld">Chapitre actuel<select id="sChapter">${S.guide.chapters.map(c => `<option value="${c.number}" ${c.number == s.chapter ? 'selected' : ''}>Chapitre ${c.number}${c.number <= s.chapter || s.spoilerMode === 'libre' ? ' — ' + esc(c.titleFr || c.titleEn) : ''}</option>`).join('')}</select></label>
    <label class="fld">Dernière mission terminée<select id="sLast"><option value="">Aucune dans ce chapitre</option>${opts.map(([v, l]) => `<option value="${v}" ${v === s.lastMissionId ? 'selected' : ''}>${esc(l)}</option>`).join('')}</select></label>
    <label class="fld">Prochaine mission<select id="sNext"><option value="">—</option>${nextOpts.map(([v, l]) => `<option value="${v}" ${v === s.nextMissionId ? 'selected' : ''}>${esc(l)}</option>`).join('')}</select></label>
    <label class="fld">Personnage actuel<select id="sChar">${['Jason & Lucia', 'Jason', 'Lucia'].map(c => `<option ${c === s.character ? 'selected' : ''}>${c}</option>`).join('')}</select></label>
    <label class="fld">Région actuelle<select id="sRegion"><option value="">—</option>${regions.map(r => `<option ${r === s.region ? 'selected' : ''}>${esc(r)}</option>`).join('')}</select></label>
    ${chap && !chap.orderVerified ? `<p class="muted">Ordre des missions de ce chapitre à vérifier : ${esc(chap.note)}</p>` : ''}
  </section>
  <section class="panel form"><h3>${icon('shield')} Anti-spoiler</h3>
    ${[['strict', 'Strict', 'Masque tout contenu narratif futur, titres compris.'], ['exploration', 'Exploration (par défaut)', 'Secrets et activités accessibles visibles ; missions principales futures masquées.'], ['libre', 'Libre', 'Tout est affiché.']].map(([v, l, d]) => `<label class="radio"><input type="radio" name="spoil" value="${v}" ${s.spoilerMode === v ? 'checked' : ''}><span><b>${l}</b><small>${d}</small></span></label>`).join('')}
    ${s.revealed?.length ? `<button class="btn ghost" id="unreveal">Re-masquer ${s.revealed.length} fiche(s) révélée(s)</button>` : ''}
  </section>
  <section class="panel form"><h3>Affichage</h3>
    <label class="tog"><input type="checkbox" id="sMotion" ${s.reduceMotion ? 'checked' : ''}><span>Réduire les animations</span></label>
  </section>
  <section class="panel form"><h3>${icon('download')} Sauvegarde</h3>
    <p class="muted" id="persist">Stockage local (IndexedDB) sur cet appareil.</p>
    <div class="btns"><button class="btn" id="exp">${icon('download')} Exporter (JSON)</button><button class="btn ghost" id="imp">${icon('upload')} Restaurer</button></div>
    <p class="muted">Pense à exporter régulièrement : effacer les données de Safari supprime la progression.</p>
  </section>
  <section class="panel links">
    <a href="#/news">${icon('sparkles')} Nouveautés et journal</a>
    <a href="#/sources">${icon('book')} Sources (${S.guide.sources.length})</a>
    <a href="#/admin">${icon('edit')} Administration du guide</a>
    <a href="#/about">${icon('info')} À propos</a>
  </section>
  <p class="ver">Leonida Explorer v${APP_VERSION} · Guide ${esc(S.guide.contentVersion)} (mis à jour le ${fmtDate(S.guide.generatedAt)})<br>${esc(S.guide.gameVersion)}</p>
  <button class="btn danger" id="reset">Effacer toutes mes données</button>`;
};

views.sources = () => {
  const used = {}; for (const e of S.guide.entries) for (const s of e.sources || []) used[s] = (used[s] || 0) + 1;
  return `<a class="back" href="#/settings">${icon('back')} Réglages</a><h1>Sources</h1>
  <p class="note">Toutes les informations ont été reformulées en français. Statut « Confirmée » = au moins deux sources indépendantes concordantes. Les liens mènent aux guides originaux.</p>
  <ul class="srcs">${S.guide.sources.map(s => `<li><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.title)} ${icon('external')}</a><small>${esc(s.type)} · fiabilité ${esc(s.reliability)} · ${used[s.id] || 0} fiche(s) · vérifiée le ${fmtDate(s.verifiedAt)}</small></li>`).join('')}</ul>`;
};

views.news = () => `<a class="back" href="#/settings">${icon('back')} Réglages</a><h1>Nouveautés</h1>
  <p class="note">Aucun service de collecte automatique n'est configuré. Les nouveautés arrivent quand le fichier du guide est mis à jour (voir README) ou quand tu ajoutes des fiches dans l'administration.</p>
  <button class="btn ghost" id="checkUpd">${icon('refresh')} Vérifier les mises à jour</button>
  ${S.guide.contentUpdates.slice().reverse().map(u => `<div class="panel news"><b>${esc(u.title)}</b><small>${fmtDate(u.date)} · ${esc(u.type)} · v${esc(u.version)}</small><p>${esc(u.summary)}</p></div>`).join('')}
  ${S.overrides.filter(o => o.type === 'entry' || !o.type).length ? `<h2>Mes ajouts locaux</h2>${list(S.overrides.filter(o => !o.type || o.type === 'entry').map(o => S.ctx.byId[o.id]).filter(Boolean))}` : ''}`;

views.about = () => `<a class="back" href="#/settings">${icon('back')} Réglages</a><h1>À propos</h1>
  <div class="panel"><p>Leonida Explorer est un guide compagnon personnel et non officiel de Grand Theft Auto VI. Il n'est ni affilié à Rockstar Games ni approuvé par Rockstar Games ou Take-Two Interactive. Les noms de missions, véhicules et lieux sont cités à des fins de référence.</p>
  <p>Aucune capture d'écran du jeu n'est incluse : seules les images que tu ajoutes toi-même sont affichées. Aucune carte du jeu n'est fournie, car aucune carte sous licence réutilisable n'a été trouvée. Tu peux importer la tienne.</p>
  <p>Tes données restent sur ton appareil (IndexedDB). Aucune connexion, aucun compte, aucun traceur.</p></div>`;

// ---------------------------------------------------------------- carte
views.map = () => `<div class="mapwrap"><div id="mapRoot"></div>
  <div class="map-top"><button class="ibtn" id="mAdd" aria-label="Marquer un lieu">${icon('plus')}</button><button class="ibtn" id="mPos" aria-label="Ma position">${icon('user')}</button><button class="ibtn" id="mFilters" aria-label="Filtres et légende">${icon('filter')}</button></div>
  <div class="map-hint" id="mHint" hidden></div>
  <div id="mapEmpty" class="map-empty" hidden>
    <a class="cta" href="https://www.gtabase.com/gta-6/map/" target="_blank" rel="noopener">${icon('map')}<span><b>Carte complète GTABase</b><small>Tous les lieux déjà repérés : planques, magasins, collectibles, armes, garages… S'ouvre dans Safari.</small></span>${icon('external')}</a>
    <p class="muted">Carte communautaire de GTABase.com (site externe). Crée un compte gratuit chez eux pour cocher ce que tu as trouvé directement sur leur carte.</p>
    <h2>Ou : ta propre carte dans l'app</h2>
    <p>Rockstar offre la carte officielle de Leonida en téléchargement gratuit. Installe-la ici en deux étapes, elle restera sur ton téléphone.</p>
    <ol class="howto">
      <li><b>Télécharge la carte officielle</b><span>Sur la page Rockstar, ouvre « Leonida Map », prends la plus grande taille, puis enregistre l'image dans Photos.</span><a class="btn" href="https://www.rockstargames.com/VI/downloads" target="_blank" rel="noopener">${icon('external')} Ouvrir la page Rockstar</a></li>
      <li><b>Importe-la</b><span>Choisis l'image depuis Photos ou Fichiers.</span><button class="btn" id="mImport">${icon('upload')} Importer la carte</button></li>
      <li><b>Marque tes lieux</b><span>Appui long sur la carte (ou bouton +) pour noter un intérieur, un secret ou un objet trouvé. Astuce : dans le jeu, les bâtiments où l'on peut entrer sont d'un bleu plus foncé sur la carte.</span></li>
    </ol>
  </div></div>`;

// Filtres GTABase vérifiés (URL vues dans nos sources) ; sinon carte générale.
function gtabaseLink(e) {
  const f = e.kind === 'treasure' ? 'treasure' : (e.kind === 'vehicle' && e.subcategoryId === 'vehicules--vehicules-remarquables') ? 'standout-vehicle' : null;
  return `<a class="link ext" href="https://www.gtabase.com/gta-6/map/${f ? `?feature=${f}` : ''}" target="_blank" rel="noopener">Chercher sur la carte GTABase ${icon('external')}</a>`;
}

const PIN_TYPES = [['lieux--interieurs-accessibles', 'Intérieur accessible', 'home'], ['lieux--secrets-curiosites', 'Secret / curiosité', 'eye'], ['lieux--objets-collectibles', 'Objet / collectible', 'star'], ['lieux--autres', 'Autre', 'map-pin']];
function addPin(pt) {
  const el = sheet(`<h2>Marquer ce lieu</h2><form id="pinF" class="form">
    <label class="fld">Nom<input name="name" required placeholder="ex. Bar avec billard, toit accessible…"></label>
    <div class="togs">${PIN_TYPES.map(([v, l], i) => `<label class="tog"><input type="radio" name="type" value="${v}" ${i === 0 ? 'checked' : ''}><span>${l}</span></label>`).join('')}</div>
    <label class="fld">Note (facultatif)<input name="note"></label>
    <div class="btns"><button class="btn ghost" type="button" data-close>Annuler</button><button class="btn">${icon('check')} Enregistrer</button></div></form>`);
  el.querySelector('[name=name]').focus();
  el.querySelector('#pinF').onsubmit = async ev => {
    ev.preventDefault();
    const d = Object.fromEntries(new FormData(ev.target));
    const id = `perso-${Date.now().toString(36)}`;
    const e = EN.normalizeImported({ id, titleFr: d.name.trim(), categoryId: 'lieux', subcategoryId: d.type, description: d.note || '', verificationStatus: 'confirmee', sources: ['perso'], kind: 'place', region: S.settings.region || null, coordinates: { x: +pt.x.toFixed(4), y: +pt.y.toFixed(4), userPlaced: true } });
    await DB.put('overrides', { id, type: 'entry', origin: 'pin', data: e });
    S.overrides = await DB.getAll('overrides'); rebuild();
    closeSheet(); S.map?.setMarkers(markerList()); toast('Lieu ajouté');
  };
}

function regionList() {
  const st = EN.stats(S.ctx).byRegion;
  return `<div class="list">${Object.entries(st).filter(([k]) => k !== 'Non renseigné').sort((a, b) => b[1].total - a[1].total).map(([r, v]) => `<button class="card" data-region="${esc(r)}">${icon('map-pin')}<div class="c-body"><b>${esc(r)}</b><small>${v.done}/${v.total} découvertes</small>${progressBar(v.done, v.total)}</div>${icon('chevron')}</button>`).join('')}</div>`;
}

const MAP_F = { hideDone: false, missable: false, favorites: false, unverified: false, category: '' };
function markerList() {
  const ctx = S.ctx;
  return S.guide.entries.filter(e => e.coordinates && EN.visibility(e, ctx) === 'visible' && !e.archived)
    .filter(e => !MAP_F.category || e.categoryId === MAP_F.category)
    .filter(e => !MAP_F.hideDone || !EN.isDone(e, ctx))
    .filter(e => !MAP_F.missable || e.missable)
    .filter(e => !MAP_F.favorites || ctx.progress[e.id]?.favorite)
    .filter(e => !MAP_F.unverified || !['confirmee'].includes(e.verificationStatus))
    .map(e => ({ id: e.id, x: e.coordinates.x, y: e.coordinates.y, label: EN.displayTitle(e),
      cls: `cat-${e.categoryId} ${EN.isDone(e, ctx) ? 'done' : ''} ${e.missable ? 'miss' : ''} ${e.verificationStatus !== 'confirmee' ? 'unv' : ''}`,
      glyph: EN.isDone(e, ctx) ? '✓' : '' }));
}

async function mountMap(params) {
  S.placing = null; S.addMode = false; S.mapPosMode = false;
  const root = $('#mapRoot');
  const img = await DB.get('media', 'map-image');
  if (!img) { $('#mapEmpty').hidden = false; root.hidden = true; $('.map-top').hidden = true; return; }
  if (!S.settings.mapHintSeen) { hint('Astuce : appui long sur la carte pour marquer un lieu.'); setSetting('mapHintSeen', true, false); setTimeout(() => { const h = $('#mHint'); if (h && !S.placing) h.hidden = true; }, 5000); }
  S.map = new LeonidaMap(root, {
    onMarker: ids => mapPopup(ids),
    onTap: async (pt, long) => {
      if (pt.x < 0 || pt.y < 0 || pt.x > 1 || pt.y > 1) return;
      if (S.placing) {
        const e = S.ctx.byId[S.placing];
        await saveOverride(S.placing, { coordinates: { x: +pt.x.toFixed(4), y: +pt.y.toFixed(4), userPlaced: true } }, e);
        toast('Position enregistrée'); S.placing = null; $('#mHint').hidden = true; S.map.setMarkers(markerList());
      } else if (S.mapPosMode) {
        await setSetting('mapPosition', pt, false); S.map.setPosition(pt); S.mapPosMode = false; $('#mPos').classList.remove('on'); $('#mHint').hidden = true; nearby();
      } else if (S.addMode || long) {
        S.addMode = false; $('#mAdd')?.classList.remove('on'); $('#mHint').hidden = true; addPin(pt);
      }
    },
    onViewChange: v => setSetting('mapView', v, false),
  });
  S.map.captureTaps = () => !!(S.addMode || S.mapPosMode || S.placing);
  S.map.restore(S.settings.mapView);
  await S.map.setImage(URL.createObjectURL(img.blob));
  S.map.setMarkers(markerList()); S.map.setPosition(S.settings.mapPosition);
  if (params.get('place')) { S.placing = params.get('place'); hint(`Touche la carte pour placer « ${EN.displayTitle(S.ctx.byId[S.placing])} »`); }
  if (params.get('focus')) { const e = S.ctx.byId[params.get('focus')]; if (e?.coordinates) { S.map.centerOn(e.coordinates, S.map.view.k * 2); mapPopup([e.id]); } }
}
function hint(t) { const h = $('#mHint'); h.textContent = t; h.hidden = false; }
function mapPopup(ids) {
  const items = ids.map(i => S.ctx.byId[i]).filter(Boolean);
  const el = sheet(`<h2>${items.length > 1 ? `${items.length} découvertes` : esc(EN.displayTitle(items[0]))}</h2>${list(items)}<div class="btns"><button class="btn ghost" data-close>Fermer</button></div>`);
  bindCards(el);
}
function nearby() {
  const pos = S.settings.mapPosition;
  if (!pos) { toast('Touche « Ma position » puis la carte'); return; }
  const near = S.guide.entries.filter(e => e.coordinates && EN.visibility(e, S.ctx) === 'visible' && !EN.isDone(e, S.ctx))
    .map(e => ({ e, d: Math.hypot(e.coordinates.x - pos.x, e.coordinates.y - pos.y) })).filter(x => x.d < 0.08).sort((a, b) => a.d - b.d);
  const el = sheet(`<h2>Autour de moi</h2><p class="muted">Position choisie à la main sur ta carte (le GPS du téléphone n'est pas utilisé, la PS5 n'expose pas ta position).</p>${list(near.map(x => x.e))}<div class="btns"><button class="btn ghost" data-close>Fermer</button></div>`);
  bindCards(el);
}

async function saveOverride(id, patch, base, extra = {}) {
  const cur = S.overrides.find(o => o.id === id);
  const rec = { id, type: 'entry', origin: cur?.origin || (base && S.base.entries.some(e => e.id === id) ? 'admin-edit' : 'admin'), ...cur, ...extra, data: { ...(cur?.data || {}), ...patch, updatedAt: new Date().toISOString().slice(0, 10) } };
  await DB.put('overrides', rec);
  S.overrides = await DB.getAll('overrides'); rebuild();
}

// ---------------------------------------------------------------- administration
views.admin = (sub, id) => {
  const ctx = S.ctx;
  if (sub === 'edit') return adminForm(id ? ctx.byId[id] : null);
  const pending = S.guide.entries.filter(e => e.pending);
  const dups = EN.findDuplicates(S.guide.entries);
  return `<a class="back" href="#/settings">${icon('back')} Réglages</a><h1>Administration</h1>
  <p class="note">Les modifications sont stockées localement et superposées au guide officiel de l'app : une mise à jour du guide ne les efface pas.</p>
  <div class="btns col"><a class="btn" href="#/admin/edit">${icon('plus')} Créer une fiche</a>
    <button class="btn ghost" id="aImport">${icon('upload')} Importer des fiches (JSON ou CSV)</button>
    <button class="btn ghost" id="aExport">${icon('download')} Exporter la base de connaissances</button>
    <button class="btn ghost" id="aSource">${icon('book')} Ajouter une source</button>
    <button class="btn ghost" id="aCat">${icon('layers')} Ajouter une catégorie / sous-catégorie</button>
    <a class="btn ghost" href="data/import-template.csv" download>${icon('download')} Modèle CSV</a></div>
  <h2>File de validation (${pending.length})</h2><p class="muted">Les fiches importées restent « non validées » tant que tu ne les approuves pas.</p>
  ${pending.map(e => `<div class="card">${icon('alert')}<div class="c-body"><b>${esc(EN.displayTitle(e))}</b><small>${EN.STATUS_LABELS[e.verificationStatus]}</small></div><button class="btn sm" data-approve="${e.id}">Valider</button><button class="btn sm ghost" data-reject="${e.id}">Rejeter</button></div>`).join('') || '<p class="empty">Vide.</p>'}
  <h2>Doublons possibles (${dups.length})</h2>${dups.map(([a, b]) => `<p><a href="#/entry/${a}">${esc(a)}</a> ↔ <a href="#/entry/${b}">${esc(b)}</a></p>`).join('') || '<p class="empty">Aucun doublon détecté.</p>'}
  <h2>Signalements</h2><div id="reports"></div>
  <h2>Modifications locales (${S.overrides.length})</h2>${S.overrides.map(o => `<div class="card"><div class="c-body"><b>${esc(o.data?.titleFr || o.data?.titleEn || o.data?.title || o.data?.nameFr || o.id)}</b><small>${esc(o.type || 'entry')} · ${esc(o.origin || '')}${o.archived ? ' · archivée' : ''}</small></div><button class="btn sm ghost" data-undo="${esc(o.id)}">Annuler</button></div>`).join('') || '<p class="empty">Aucune.</p>'}`;
};

function adminForm(e) {
  const isNew = !e; e ||= EN.normalizeImported({ id: '', verificationStatus: 'a_verifier', categoryId: S.guide.categories[0].id });
  const f = (k, label, v, type = 'text') => `<label class="fld">${label}<input name="${k}" type="${type}" value="${esc(v ?? '')}"></label>`;
  const subs = S.guide.subcategories;
  return `<a class="back" href="javascript:history.back()">${icon('back')} Retour</a><h1>${isNew ? 'Nouvelle fiche' : 'Modifier la fiche'}</h1>
  <form id="aForm" class="panel form">
    ${f('id', 'Identifiant permanent (minuscules, tirets)', e.id)}${!isNew ? '<p class="muted">L\'identifiant ne change jamais, même si le titre change.</p>' : ''}
    ${f('titleFr', 'Nom français', e.titleFr)}${f('titleEn', 'Nom original anglais', e.titleEn)}
    <label class="fld">Catégorie<select name="categoryId">${S.guide.categories.map(c => `<option value="${c.id}" ${c.id === e.categoryId ? 'selected' : ''}>${esc(c.nameFr)}</option>`).join('')}</select></label>
    <label class="fld">Sous-catégorie<select name="subcategoryId"><option value="">—</option>${subs.map(s => `<option value="${s.id}" data-cat="${s.categoryId}" ${s.id === e.subcategoryId ? 'selected' : ''}>${esc(S.ctx.cats[s.categoryId]?.nameFr)} › ${esc(s.nameFr)}</option>`).join('')}</select></label>
    <label class="fld">Description<textarea name="description" rows="3">${esc(e.description)}</textarea></label>
    ${f('region', 'Région', e.region)}${f('locationName', 'Lieu / repères', e.locationName)}
    ${f('x', 'Coordonnée x (0–1, sur ta carte)', e.coordinates?.x, 'number')}${f('y', 'Coordonnée y (0–1)', e.coordinates?.y, 'number')}
    ${f('requiredChapter', 'Chapitre requis', e.requiredChapter, 'number')}
    <label class="fld">Mission préalable<select name="requiredMission"><option value="">—</option>${S.guide.missions.map(m => `<option value="${m.id}" ${(e.requiredMissions || [])[0] === m.id ? 'selected' : ''}>${esc(m.chapterId.toUpperCase())} · ${esc(EN.missionLabel(m.id, S.ctx))}</option>`).join('')}</select></label>
    ${f('requiredCharacter', 'Personnage', e.requiredCharacter)}${f('requiredTime', 'Heure dans le jeu', e.requiredTime)}${f('requiredEquipment', 'Équipement', e.requiredEquipment)}${f('requiredMoney', 'Argent requis ($)', e.requiredMoney, 'number')}
    <label class="fld">Étapes (une par ligne)<textarea name="steps" rows="5">${esc((e.walkthroughSteps || []).map(s => s.text).join('\n'))}</textarea></label>
    <label class="fld">Récompenses (type: valeur, une par ligne)<textarea name="rewards" rows="3">${esc((e.rewards || []).map(r => `${r.type}: ${r.value || ''}`).join('\n'))}</textarea></label>
    ${f('completionConditions', 'Conditions de réussite', e.completionConditions)}
    ${f('difficulty', 'Difficulté (1–3)', e.difficulty, 'number')}${f('estimatedDuration', 'Durée estimée (min)', e.estimatedDuration, 'number')}
    <label class="tog"><input type="checkbox" name="missable" ${e.missable ? 'checked' : ''}><span>Manquable</span></label>
    ${f('missableConditions', 'Conditions de perte', e.missableConditions)}
    <label class="fld">Niveau de spoiler<select name="spoilerLevel">${[[0, 'Aucun'], [1, 'Léger'], [2, 'Narratif']].map(([v, l]) => `<option value="${v}" ${e.spoilerLevel == v ? 'selected' : ''}>${l}</option>`).join('')}</select></label>
    <label class="fld">Statut de vérification<select name="verificationStatus">${Object.entries(EN.STATUS_LABELS).map(([v, l]) => `<option value="${v}" ${e.verificationStatus === v ? 'selected' : ''}>${l}</option>`).join('')}</select></label>
    <label class="fld">Sources (identifiants séparés par des virgules)<input name="sources" value="${esc((e.sources || []).join(', '))}" list="srcList"></label>
    <datalist id="srcList">${S.guide.sources.map(s => `<option value="${s.id}">${esc(s.title)}</option>`).join('')}</datalist>
    ${f('divergence', 'Divergences entre sources', e.divergence)}
    <p class="err" id="aErr"></p>
    <div class="btns"><button class="btn" type="submit">${icon('check')} Enregistrer</button>${!isNew ? `<button class="btn ghost" type="button" id="aArchive">${e.archived ? 'Désarchiver' : 'Archiver'}</button>` : ''}</div>
  </form>`;
}

function readForm(form) {
  const d = Object.fromEntries(new FormData(form));
  const num = v => v === '' || v == null ? null : Number(v);
  const out = {
    id: d.id.trim(), titleFr: d.titleFr || null, titleEn: d.titleEn || null, categoryId: d.categoryId, subcategoryId: d.subcategoryId || null,
    description: d.description, region: d.region || null, locationName: d.locationName || null,
    coordinates: d.x !== '' && d.y !== '' ? { x: Number(d.x), y: Number(d.y) } : null,
    requiredChapter: num(d.requiredChapter), requiredMissions: d.requiredMission ? [d.requiredMission] : [],
    requiredCharacter: d.requiredCharacter || null, requiredTime: d.requiredTime || null, requiredEquipment: d.requiredEquipment || null, requiredMoney: num(d.requiredMoney),
    walkthroughSteps: d.steps.split('\n').map(t => t.trim()).filter(Boolean).map(text => ({ text })),
    rewards: d.rewards.split('\n').map(t => t.trim()).filter(Boolean).map(l => { const [t, ...v] = l.split(':'); return { type: t.trim(), value: v.join(':').trim() || null }; }),
    completionConditions: d.completionConditions || null, difficulty: num(d.difficulty), estimatedDuration: num(d.estimatedDuration),
    missable: !!d.missable, missableConditions: d.missableConditions || null, spoilerLevel: Number(d.spoilerLevel) || 0,
    verificationStatus: d.verificationStatus, sources: d.sources.split(',').map(s => s.trim()).filter(Boolean), divergence: d.divergence || null,
  };
  return out;
}

async function importEntries() {
  const file = await pickFile('.json,.csv,application/json,text/csv');
  if (!file) return;
  const text = await file.text();
  let rows;
  try { rows = file.name.endsWith('.csv') ? EN.parseCSV(text) : (JSON.parse(text).entries || JSON.parse(text)); }
  catch { return toast('Fichier illisible'); }
  if (!Array.isArray(rows)) return toast('Format attendu : liste de fiches');
  const ok = [], bad = [];
  for (const r of rows) {
    const e = EN.normalizeImported(r);
    const errs = EN.validateEntry(e, S.guide);
    errs.length ? bad.push(`${r.id || '?'} : ${errs.join(', ')}`) : ok.push(e);
  }
  for (const e of ok) await DB.put('overrides', { id: e.id, type: 'entry', origin: 'import', pending: true, data: e });
  S.overrides = await DB.getAll('overrides'); rebuild();
  sheet(`<h2>Import terminé</h2><p><b>${ok.length}</b> fiche(s) ajoutée(s) à la file de validation.</p>${bad.length ? `<p class="err">${bad.length} rejetée(s) :</p><ul class="small">${bad.slice(0, 30).map(b => `<li>${esc(b)}</li>`).join('')}</ul>` : ''}<div class="btns"><button class="btn" data-close>OK</button></div>`, { onClose: render });
}

// ---------------------------------------------------------------- routeur & liaison
const GTABASE_MAP = 'https://www.gtabase.com/gta-6/map/';
const NAV = [['home', 'Maintenant', 'compass'], ['guide', 'Catégories', 'layers'], ['gtabase', 'Carte', 'map']];
function route() {
  const [path, qs] = (location.hash.slice(2) || 'home').split('?');
  const [view, a, b] = path.split('/');
  return { view: views[view] ? view : 'home', a, b, params: new URLSearchParams(qs || '') };
}

async function render() {
  closeSheet();
  const r = route();
  const main = $('#main');
  const tab = { entry: 'guide', map: 'guide', now: 'home', me: 'home', settings: 'home', sources: 'home', news: 'home', admin: 'home', about: 'home' }[r.view] || r.view;
  document.querySelectorAll('.nav a').forEach(a => a.classList.toggle('on', a.dataset.tab === tab));
  if (r.view === 'entry') {
    const m = await DB.getAll('media');
    S.mediaCache = {}; for (const x of m) if (x.entryId) (S.mediaCache[x.entryId] ||= []).push({ url: URL.createObjectURL(x.blob) });
  }
  const scrollKey = location.hash;
  main.innerHTML = views[r.view](r.a, r.b);
  main.className = `view-${r.view}`;
  bind(r);
  document.body.dataset.ready = location.hash;
  if (S.lastHash !== scrollKey) { window.scrollTo(0, 0); S.lastHash = scrollKey; }
}

function bindCards(root) {
  root.querySelectorAll('[data-open]').forEach(el => el.addEventListener('click', ev => { if (ev.target.closest('[data-toggle]')) return; closeSheet(); location.hash = `#/entry/${el.dataset.open}`; }));
  root.querySelectorAll('[data-toggle]').forEach(el => el.addEventListener('click', ev => { ev.stopPropagation(); toggleDone(el.dataset.toggle); }));
  root.querySelectorAll('[data-reveal]').forEach(el => el.addEventListener('click', () => reveal(el.dataset.reveal)));
}

function bind(r) {
  const main = $('#main');
  bindCards(main);
  const on = (sel, ev, fn) => { const el = $(sel, main); if (el) el.addEventListener(ev, fn); };
  if (r.view === 'guide') {
    on('#q', 'input', ev => {
      S.query = ev.target.value; clearTimeout(S.qt);
      S.qt = setTimeout(() => { const pos = ev.target.selectionStart; render().then(() => { const q = $('#q'); q.focus(); q.setSelectionRange(pos, pos); }); }, 180);
    });
    on('#openFilters', 'click', openFilters);
    on('#fClear', 'click', () => { S.filters = {}; render(); });
  }
  if (r.view === 'entry') {
    const id = r.a;
    main.querySelectorAll('[data-status]').forEach(b => b.onclick = () => {
      const s = b.dataset.status, cur = EN.progressOf(S.ctx.byId[id], S.ctx).status;
      setProgress(id, { status: cur === s ? null : s }); toast(cur === s ? 'Statut retiré' : EN.PROGRESS_LABELS[s]);
    });
    on('[data-fav]', 'click', () => { const f = !S.ctx.progress[id]?.favorite; setProgress(id, { favorite: f }); toast(f ? 'Ajouté aux favoris' : 'Retiré des favoris'); });
    on('#note', 'input', ev => { clearTimeout(S.nt); S.nt = setTimeout(() => setProgress(id, { note: ev.target.value }, true), 400); });
    on('#report', 'click', async () => {
      const msg = await askText('Qu\'est-ce qui est incorrect ? (stocké localement, exportable depuis l\'administration)');
      if (msg) { await DB.put('reports', { id: `r-${Date.now()}`, entryId: id, message: msg, createdAt: new Date().toISOString() }); toast('Signalement enregistré'); }
    });
    on('#addImg', 'click', async () => {
      const f = await pickFile('image/*'); if (!f) return;
      await DB.put('media', { id: `m-${Date.now()}`, entryId: id, blob: f, name: f.name, addedAt: new Date().toISOString() });
      toast('Image ajoutée'); render();
    });
  }
  if (r.view === 'now') {
    on('#nowRegion', 'change', ev => setSetting('region', ev.target.value || null));
    on('#nowTime', 'change', ev => setSetting('timeAvailable', Number(ev.target.value)));
  }
  if (r.view === 'settings') {
    on('#sPercent', 'change', ev => setSetting('gamePercent', Math.max(0, Math.min(100, Number(ev.target.value) || 0))));
    on('#sChapter', 'change', async ev => {
      const n = Number(ev.target.value); await setSetting('chapter', n, false);
      const prevCh = S.guide.chapters.filter(c => c.number < n).at(-1);
      await setSetting('lastMissionId', prevCh ? prevCh.missionIds.at(-1) : null, false);
      autoNext(); render();
    });
    on('#sLast', 'change', async ev => { await setSetting('lastMissionId', ev.target.value || null, false); autoNext(); render(); });
    on('#sNext', 'change', ev => setSetting('nextMissionId', ev.target.value || null));
    on('#sChar', 'change', ev => setSetting('character', ev.target.value));
    on('#sRegion', 'change', ev => setSetting('region', ev.target.value || null));
    main.querySelectorAll('[name=spoil]').forEach(i => i.onchange = () => setSetting('spoilerMode', i.value));
    on('#unreveal', 'click', () => setSetting('revealed', []));
    on('#sMotion', 'change', ev => { setSetting('reduceMotion', ev.target.checked); document.documentElement.classList.toggle('reduce', ev.target.checked); });
    on('#exp', 'click', async () => { download(`leonida-sauvegarde-${new Date().toISOString().slice(0, 10)}.json`, await DB.exportAll()); toast('Sauvegarde exportée'); });
    on('#imp', 'click', async () => {
      const f = await pickFile('.json,application/json'); if (!f) return;
      try {
        const data = JSON.parse(await f.text());
        const errs = DB.validateBackup(DB.migrateBackup(data));
        if (errs.length) throw new Error(errs.join(' · '));
        if (!await ask('Remplacer tes données actuelles par cette sauvegarde ?', { ok: 'Restaurer' })) return;
        const r2 = await DB.importAll(data); await reloadUserData(); render();
        toast(`Restauré : ${r2.progress} découvertes`);
      } catch (err) { info('Import refusé', err.message); }
    });
    on('#reset', 'click', async () => {
      if (!await ask('Effacer définitivement progression, notes, favoris et réglages ?', { ok: 'Tout effacer', danger: true })) return;
      for (const s of ['progress', 'settings', 'overrides', 'media', 'reports']) await DB.clear(s);
      await reloadUserData(); render(); toast('Données effacées');
    });
    DB.requestPersistence().then(p => { const el = $('#persist'); if (el) el.textContent = p ? 'Stockage persistant accordé par le navigateur (IndexedDB).' : 'Stockage local (IndexedDB). Le navigateur n\'a pas garanti la persistance : exporte régulièrement.'; });
  }
  if (r.view === 'news') on('#checkUpd', 'click', checkUpdates);
  if (r.view === 'map') {
    on('#mImport', 'click', async () => { const f = await pickFile('image/*'); if (!f) return; await DB.put('media', { id: 'map-image', blob: f, name: f.name }); render(); });
    on('#mPos', 'click', ev => { S.mapPosMode = !S.mapPosMode; S.addMode = false; ev.currentTarget.classList.toggle('on', S.mapPosMode); if (S.mapPosMode) hint('Touche ta position approximative : je te montre ce qu\'il y a autour'); else $('#mHint').hidden = true; });
    on('#mAdd', 'click', ev => { S.addMode = !S.addMode; S.mapPosMode = false; ev.currentTarget.classList.toggle('on', S.addMode); if (S.addMode) hint('Touche l\'endroit à marquer'); else $('#mHint').hidden = true; });
    on('#mFilters', 'click', () => {
      const el = sheet(`<h2>Carte</h2><label class="fld">Afficher<select id="mfCat"><option value="">Tout</option>${S.guide.categories.map(c => `<option value="${c.id}" ${MAP_F.category === c.id ? 'selected' : ''}>${esc(c.nameFr)}</option>`).join('')}</select></label>
        <div class="togs">${[['hideDone', 'Masquer terminés'], ['missable', 'Manquables'], ['favorites', 'Favoris'], ['unverified', 'Non vérifiés']].map(([k, l]) => `<label class="tog"><input type="checkbox" data-mf="${k}" ${MAP_F[k] ? 'checked' : ''}><span>${l}</span></label>`).join('')}</div>
        <h3>Légende</h3><div class="legend"><div><span class="lmark demo"></span> Lieu ou découverte (couleur = catégorie)</div><div><span class="lmark demo done">✓</span> Terminé</div><div><span class="lmark demo miss"></span> Manquable</div><div><span class="lmark demo me"></span> Ma position</div></div>
        <p class="muted">${S.guide.entries.filter(e => e.coordinates).length} lieu(x) sur ta carte.</p>
        <a class="btn" href="${GTABASE_MAP}" target="_blank" rel="noopener">${icon('external')} Carte complète GTABase</a><div class="btns"><button class="btn ghost" id="mNear">${icon('compass')} Autour de moi</button><button class="btn ghost" id="mReplace">${icon('image')} Changer la carte</button><button class="btn" data-close>OK</button></div>`, { onClose: () => S.map?.setMarkers(markerList()) });
      el.addEventListener('change', ev => { if (ev.target.dataset.mf) MAP_F[ev.target.dataset.mf] = ev.target.checked; if (ev.target.id === 'mfCat') MAP_F.category = ev.target.value; });
      el.querySelector('#mNear').onclick = () => { closeSheet(); nearby(); };
      el.querySelector('#mReplace').onclick = async () => { const f = await pickFile('image/*'); if (!f) return; await DB.put('media', { id: 'map-image', blob: f, name: f.name }); await setSetting('mapView', null, false); closeSheet(); render(); };
    });
    main.querySelectorAll('[data-region]').forEach(b => b.onclick = () => { S.filters = { region: b.dataset.region }; S.query = ''; location.hash = '#/guide'; });
    mountMap(r.params);
  }
  if (r.view === 'admin') {
    on('#aExport', 'click', () => { const g = structuredClone(S.guide); g.entries = g.entries.map(({ _st, ...e }) => e); download(`leonida-base-${new Date().toISOString().slice(0, 10)}.json`, g); });
    on('#aImport', 'click', importEntries);
    on('#aSource', 'click', () => {
      const el = sheet(`<h2>Ajouter une source</h2><form id="sf" class="form"><label class="fld">Identifiant<input name="id" required pattern="[a-z0-9-]+"></label><label class="fld">Titre<input name="title" required></label><label class="fld">URL<input name="url" type="url" required></label><label class="fld">Type<input name="type" value="guide"></label><label class="fld">Fiabilité<select name="reliability"><option>haute</option><option selected>moyenne</option><option>faible</option></select></label><div class="btns"><button class="btn">Ajouter</button></div></form>`);
      el.querySelector('#sf').onsubmit = async ev => { ev.preventDefault(); const d = Object.fromEntries(new FormData(ev.target)); await DB.put('overrides', { id: `source:${d.id}`, type: 'source', data: { ...d, verifiedAt: new Date().toISOString().slice(0, 10) } }); S.overrides = await DB.getAll('overrides'); rebuild(); closeSheet(); toast('Source ajoutée'); render(); };
    });
    on('#aCat', 'click', () => {
      const el = sheet(`<h2>Catégorie ou sous-catégorie</h2><form id="cf" class="form"><label class="fld">Nom<input name="name" required></label><label class="fld">Rattacher à (laisser vide pour une catégorie)<select name="parent"><option value="">— nouvelle catégorie —</option>${S.guide.categories.map(c => `<option value="${c.id}">${esc(c.nameFr)}</option>`).join('')}</select></label><div class="btns"><button class="btn">Ajouter</button></div></form>`);
      el.querySelector('#cf').onsubmit = async ev => {
        ev.preventDefault(); const d = Object.fromEntries(new FormData(ev.target)); const sl = EN.norm(d.name).replace(/ /g, '-');
        if (d.parent) await DB.put('overrides', { id: `subcategory:${d.parent}--${sl}`, type: 'subcategory', data: { id: `${d.parent}--${sl}`, categoryId: d.parent, nameFr: d.name, order: 99 } });
        else await DB.put('overrides', { id: `category:${sl}`, type: 'category', data: { id: sl, nameFr: d.name, icon: 'layers', order: 99 } });
        S.overrides = await DB.getAll('overrides'); rebuild(); closeSheet(); render();
      };
    });
    main.querySelectorAll('[data-approve]').forEach(b => b.onclick = async () => { const o = S.overrides.find(x => x.id === b.dataset.approve); o.pending = false; await DB.put('overrides', o); await reloadUserData(); render(); });
    main.querySelectorAll('[data-reject]').forEach(b => b.onclick = async () => { await DB.del('overrides', b.dataset.reject); await reloadUserData(); render(); });
    main.querySelectorAll('[data-undo]').forEach(b => b.onclick = async () => { if (await ask('Annuler cette modification locale ?')) { await DB.del('overrides', b.dataset.undo); await reloadUserData(); render(); } });
    DB.getAll('reports').then(rs => { const el = $('#reports'); if (!el) return; el.innerHTML = rs.length ? `${rs.map(x => `<div class="card"><div class="c-body"><b><a href="#/entry/${esc(x.entryId)}">${esc(x.entryId)}</a></b><small>${esc(x.message)}</small></div><button class="btn sm ghost" data-delrep="${x.id}">${icon('trash')}</button></div>`).join('')}<button class="btn ghost" id="expRep">${icon('download')} Exporter les signalements</button>` : '<p class="empty">Aucun signalement.</p>';
      el.querySelectorAll('[data-delrep]').forEach(b => b.onclick = async () => { await DB.del('reports', b.dataset.delrep); render(); });
      const x = el.querySelector('#expRep'); if (x) x.onclick = () => download('leonida-signalements.json', rs); });
    const form = $('#aForm', main);
    if (form) {
      form.onsubmit = async ev => {
        ev.preventDefault();
        const d = readForm(form), base = S.ctx.byId[r.b];
        const errs = EN.validateEntry({ ...d, sources: d.sources }, S.guide);
        if (!r.b && S.ctx.byId[d.id]) errs.push('cet identifiant existe déjà');
        if (r.b && d.id !== r.b) errs.push('l\'identifiant d\'une fiche existante ne peut pas changer');
        if (errs.length) { $('#aErr').textContent = errs.join(' · '); return; }
        await saveOverride(d.id, r.b ? d : EN.normalizeImported(d), base);
        toast('Fiche enregistrée'); location.hash = `#/entry/${d.id}`;
      };
      on('#aArchive', 'click', async () => { const o = S.overrides.find(x => x.id === r.b); await saveOverride(r.b, {}, S.ctx.byId[r.b], { archived: !(o?.archived) }); toast('Statut d\'archivage modifié'); history.back(); });
    }
  }
}

function autoNext() {
  const idx = S.ctx.lastIdx;
  const n = S.guide.missions.filter(m => S.ctx.midx[m.id] > idx).sort((a, b) => S.ctx.midx[a.id] - S.ctx.midx[b.id])[0];
  S.settings.nextMissionId = n?.id || null; DB.saveSetting('nextMissionId', S.settings.nextMissionId);
  S.ctx = EN.buildContext(S.guide, S.settings, S.progress);
}

async function checkUpdates() {
  try {
    const r = await fetch('data/guide.json', { cache: 'reload' }); const g = await r.json();
    if (g.contentVersion !== S.base.contentVersion) { S.base = g; rebuild(); toast(`Guide mis à jour : ${g.contentVersion}`); render(); }
    else toast('Le guide est à jour');
    const reg = await navigator.serviceWorker?.getRegistration(); reg?.update();
  } catch { toast('Hors ligne : vérification impossible'); }
}

// ---------------------------------------------------------------- démarrage
async function boot() {
  $('#nav').innerHTML = NAV.map(([id, l, ic]) => id === 'gtabase'
    ? `<a href="${GTABASE_MAP}" target="_blank" rel="noopener" data-tab="${id}" aria-label="Carte détaillée GTABase (site externe)">${icon(ic)}<span>${l}</span></a>`
    : `<a href="#/${id}" data-tab="${id}">${icon(ic)}<span>${l}</span></a>`).join('');
  try {
    S.base = await loadBase();
    await reloadUserData();
    if (!S.settings.nextMissionId) autoNext();
    document.documentElement.classList.toggle('reduce', !!S.settings.reduceMotion);
    const seen = await DB.get('meta', 'contentVersion');
    if (seen && seen.value !== S.base.contentVersion) toast('Nouveau contenu dans le guide');
    await DB.put('meta', { key: 'contentVersion', value: S.base.contentVersion });
    window.addEventListener('hashchange', render);
    document.addEventListener('keydown', e => { if (e.key === 'Escape') closeSheet(); });
    await render();
  } catch (err) {
    console.error(err);
    $('#main').innerHTML = `<div class="masked-full">${icon('alert', 'big')}<h2>Chargement impossible</h2><p>${esc(err.message)}</p><button class="btn" onclick="location.reload()">Réessayer</button></div>`;
  }
  if ('serviceWorker' in navigator && location.protocol !== 'file:') {
    navigator.serviceWorker.register('sw.js').then(reg => {
      reg.addEventListener('updatefound', () => {
        const w = reg.installing;
        w?.addEventListener('statechange', () => {
          if (w.state === 'installed' && navigator.serviceWorker.controller) {
            const b = document.createElement('button'); b.className = 'update-banner'; b.textContent = 'Nouvelle version disponible — toucher pour mettre à jour (ta progression est conservée)';
            b.onclick = () => { w.postMessage('skipWaiting'); };
            document.body.append(b);
          }
        });
      });
    }).catch(() => {});
    // Recharger uniquement lors d'une MISE À JOUR (pas à la première installation).
    const hadController = !!navigator.serviceWorker.controller;
    let reloading = false;
    navigator.serviceWorker.addEventListener('controllerchange', () => { if (hadController && !reloading) { reloading = true; location.reload(); } });
  }
}
boot();
window.__leonida = S; // inspection / tests
