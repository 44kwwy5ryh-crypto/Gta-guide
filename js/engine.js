// Leonida Explorer — moteur pur (sans DOM) : progression, anti-spoiler, recherche, filtres,
// statistiques et recommandations. Testé sous Node (tests/engine.test.mjs).

export const STATUS_LABELS = {
  confirmee: 'Confirmée', probable: 'Probable', a_verifier: 'À vérifier', rumeur: 'Rumeur', refutee: 'Réfutée',
};
export const PROGRESS_LABELS = { todo: 'À faire', doing: 'En cours', done: 'Terminé' };
export const UNTRACKED_KINDS = new Set(['tip', 'info']);

// ---------------------------------------------------------------- texte
export function norm(s) {
  return (s || '').toString().normalize('NFD').replace(/[̀-ͯ]/g, '')
    .toLowerCase().replace(/[’']/g, '').replace(/[^a-z0-9$%]+/g, ' ').trim();
}

export function lev1(a, b) { // distance d'édition ≤ 1 (insertion, suppression, substitution, transposition)
  if (a === b) return true;
  const la = a.length, lb = b.length;
  if (Math.abs(la - lb) > 1) return false;
  let i = 0; while (i < la && i < lb && a[i] === b[i]) i++;
  if (la === lb) {
    if (a.slice(i + 1) === b.slice(i + 1)) return true;
    return a[i] === b[i + 1] && a[i + 1] === b[i] && a.slice(i + 2) === b.slice(i + 2);
  }
  return la > lb ? a.slice(i + 1) === b.slice(i) : a.slice(i) === b.slice(i + 1);
}

// ---------------------------------------------------------------- contexte
export function missionIndex(guide) {
  const chap = Object.fromEntries(guide.chapters.map(c => [c.id, c.number]));
  const idx = {};
  for (const m of guide.missions) idx[m.id] = chap[m.chapterId] * 100 + m.order;
  return idx;
}

export function buildContext(guide, settings, progress = {}) {
  const midx = missionIndex(guide);
  const lastIdx = settings.lastMissionId ? (midx[settings.lastMissionId] ?? 0) : (settings.chapter || 1) * 100;
  const nextIdx = Object.values(midx).filter(v => v > lastIdx).sort((a, b) => a - b)[0] ?? lastIdx;
  return {
    guide, settings, progress, midx, lastIdx, nextIdx,
    chapter: settings.chapter || 1,
    mode: settings.spoilerMode || 'exploration',
    revealed: new Set(settings.revealed || []),
    byId: Object.fromEntries(guide.entries.map(e => [e.id, e])),
    cats: Object.fromEntries(guide.categories.map(c => [c.id, c])),
    subs: Object.fromEntries(guide.subcategories.map(s => [s.id, s])),
    missions: Object.fromEntries(guide.missions.map(m => [m.id, m])),
  };
}

// ---------------------------------------------------------------- progression
export function derivedDone(e, ctx) {
  // Missions et trophées d'histoire déjà passés d'après la dernière mission renseignée.
  if (!e.storyMission) return false;
  const i = ctx.midx[e.storyMission];
  return i != null && i <= ctx.lastIdx;
}

export function progressOf(e, ctx) {
  const p = ctx.progress[e.id] || {};
  if (p.status) return { ...p, derived: false };
  if (derivedDone(e, ctx)) return { ...p, status: 'done', derived: true };
  return { ...p, status: p.status || null, derived: false };
}
export const isDone = (e, ctx) => progressOf(e, ctx).status === 'done';
export const isTracked = e => !UNTRACKED_KINDS.has(e.kind) && !e.archived;

// 'now' | 'later' | 'unknown' | 'past'
export function availability(e, ctx) {
  if (e.missable && e.requiredChapter && e.requiredChapter < ctx.chapter) return 'past';
  const chapterOk = e.requiredChapter == null || e.requiredChapter <= ctx.chapter;
  const reqs = e.requiredMissions || [];
  const missionsOk = reqs.every(m => (ctx.midx[m] ?? 0) <= ctx.lastIdx);
  if (!chapterOk || !missionsOk) return 'later';
  if (e.requiredChapter == null && reqs.length === 0 && !['tip', 'info', 'checklist', 'trophy'].includes(e.kind)) return 'unknown';
  return 'now';
}
export const AVAIL_LABELS = { now: 'Accessible', later: 'À débloquer', unknown: 'Conditions inconnues', past: 'Probablement manqué' };

// ---------------------------------------------------------------- anti-spoiler
// Renvoie 'visible' | 'masked'. Une fiche masquée apparaît comme une carte verrouillée.
export function visibility(e, ctx) {
  if (ctx.mode === 'libre' || ctx.revealed.has(e.id)) return 'visible';
  const lvl = e.spoilerLevel || 0;
  if (lvl === 0) return 'visible';
  const allow = ctx.mode === 'strict' ? ctx.lastIdx : ctx.nextIdx; // exploration : la prochaine mission reste visible
  if (e.storyMission) {
    const i = ctx.midx[e.storyMission];
    if (i != null && i > allow) return 'masked';
  }
  const chapterFuture = e.requiredChapter != null && e.requiredChapter > ctx.chapter;
  if (chapterFuture) return 'masked';
  if (ctx.mode === 'strict' && lvl >= 1) {
    const reqFuture = (e.requiredMissions || []).some(m => (ctx.midx[m] ?? 0) > ctx.lastIdx);
    if (reqFuture) return 'masked';
  }
  return 'visible';
}

export function missionLabel(missionId, ctx) {
  const m = ctx.missions[missionId];
  if (!m) return '—';
  const i = ctx.midx[missionId];
  const allow = ctx.mode === 'strict' ? ctx.lastIdx : ctx.nextIdx;
  if (ctx.mode !== 'libre' && i > allow) return `Mission n°${m.order} (nom masqué)`;
  return m.titleFr || m.titleEn;
}

export const displayTitle = e => e.titleFr || e.titleEn || e.id;

// ---------------------------------------------------------------- recherche
export function searchText(e, ctx) {
  const cat = ctx.cats[e.categoryId]?.nameFr, sub = ctx.subs[e.subcategoryId]?.nameFr;
  const rewards = (e.rewards || []).map(r => r.value).join(' ');
  const missions = (e.requiredMissions || []).map(m => ctx.missions[m]?.titleEn).join(' ');
  return norm([e.titleFr, e.titleEn, cat, sub, e.region, e.locationName, e.requiredCharacter,
    rewards, missions, (e.keywords || []).join(' '), e.description,
    (e.walkthroughSteps || []).map(x => x.text).join(' ')].join(' '));
}

export function search(entries, query, ctx) {
  const q = norm(query);
  if (!q) return entries.map(e => ({ e, score: 0 }));
  const terms = q.split(' ').filter(Boolean);
  const out = [];
  for (const e of entries) {
    const title = norm(`${e.titleFr || ''} ${e.titleEn || ''}`);
    const text = e._st || (e._st = searchText(e, ctx));
    const words = text.split(' ');
    let score = 0, ok = true;
    for (const t of terms) {
      if (title.includes(t)) score += 10;
      else if (text.includes(t)) score += 4;
      else if (t.length >= 4 && /^[a-z]+$/.test(t) && words.some(w => w.length >= 3 && lev1(w, t))) score += 2;
      else { ok = false; break; }
    }
    if (ok) out.push({ e, score: score + (title.startsWith(terms[0]) ? 5 : 0) });
  }
  return out.sort((a, b) => b.score - a.score);
}

// ---------------------------------------------------------------- filtres & tri
export function applyFilters(entries, f, ctx) {
  return entries.filter(e => {
    if (e.archived && !f.showArchived) return false;
    if (f.category && e.categoryId !== f.category && !(f.category === 'manquables' && e.missable)) return false;
    if (f.subcategory && e.subcategoryId !== f.subcategory) return false;
    const p = progressOf(e, ctx).status;
    if (f.progress?.length && !f.progress.includes(p || 'none')) return false;
    if (f.hideDone && p === 'done') return false;
    if (f.favorites && !ctx.progress[e.id]?.favorite) return false;
    if (f.missable && !e.missable) return false;
    if (f.avail?.length && !f.avail.includes(availability(e, ctx))) return false;
    if (f.verification?.length && !f.verification.includes(e.verificationStatus)) return false;
    if (f.region && norm(e.region) !== norm(f.region)) return false;
    if (f.chapter && e.requiredChapter !== Number(f.chapter)) return false;
    if (f.character && !norm(e.requiredCharacter).includes(norm(f.character))) return false;
    if (f.difficulty && e.difficulty !== Number(f.difficulty)) return false;
    if (f.reward && !(e.rewards || []).some(r => r.type === f.reward)) return false;
    return true;
  });
}

export function sortEntries(list, by, ctx) {
  const a = [...list];
  const region = norm(ctx.settings.region);
  const pos = ctx.settings.mapPosition;
  const dist = e => (pos && e.coordinates) ? Math.hypot(e.coordinates.x - pos.x, e.coordinates.y - pos.y)
    : (region && norm(e.region) === region ? 0.5 : 9);
  const cmp = {
    name: (x, y) => displayTitle(x).localeCompare(displayTitle(y), 'fr'),
    proximity: (x, y) => dist(x) - dist(y),
    difficulty: (x, y) => (x.difficulty ?? 9) - (y.difficulty ?? 9),
    reward: (x, y) => (y.rewards?.length || 0) - (x.rewards?.length || 0),
    date: (x, y) => (y.createdAt || '').localeCompare(x.createdAt || ''),
    priority: (x, y) => priorityScore(y, ctx) - priorityScore(x, ctx),
  }[by] || ((x, y) => priorityScore(y, ctx) - priorityScore(x, ctx));
  return a.sort(cmp);
}

// ---------------------------------------------------------------- recommandations
export function priorityScore(e, ctx) {
  let s = (e.priority || 0) * 10;
  const av = availability(e, ctx);
  if (av === 'now') s += 20; else if (av === 'later') s -= 40; else if (av === 'past') s -= 80;
  if (e.missable && av === 'now' && (e.requiredChapter == null || e.requiredChapter === ctx.chapter)) s += 40;
  if (ctx.progress[e.id]?.favorite) s += 15;
  if (ctx.progress[e.id]?.status === 'doing') s += 10;
  if (ctx.settings.region && norm(e.region) === norm(ctx.settings.region)) s += 20;
  if (e.verificationStatus === 'rumeur') s -= 30;
  return s;
}

function candidates(ctx) {
  return ctx.guide.entries.filter(e => isTracked(e) && !isDone(e, ctx) && visibility(e, ctx) === 'visible'
    && availability(e, ctx) === 'now' && e.verificationStatus !== 'refutee' && e.kind !== 'story');
}

export function recommend(ctx) {
  const pool = candidates(ctx).sort((a, b) => priorityScore(b, ctx) - priorityScore(a, ctx));
  const region = norm(ctx.settings.region);
  const time = Number(ctx.settings.timeAvailable) || 30;
  const take = (fn, n = 5) => pool.filter(fn).slice(0, n);
  const sections = [
    { id: 'before-next', title: 'Avant ta prochaine mission', hint: 'Contenus manquables du chapitre en cours',
      items: take(e => e.missable && (e.requiredChapter == null || e.requiredChapter === ctx.chapter), 8) },
    { id: 'trophies', title: 'Trophées faisables maintenant', items: take(e => e.kind === 'trophy' && (e.priority || 0) > 0, 6) },
    { id: 'side', title: 'Missions secondaires disponibles', items: take(e => e.kind === 'side') },
    { id: 'near', title: region ? `Autour de toi (${ctx.settings.region})` : 'Autour de toi',
      hint: region ? null : 'Renseigne ta région dans Réglages', items: region ? take(e => norm(e.region) === region, 8) : [] },
    { id: 'vehicles', title: 'Véhicules rares accessibles', items: take(e => e.kind === 'vehicle') },
    { id: 'weapons', title: 'Armes à récupérer', items: take(e => e.kind === 'weapon') },
    { id: 'secrets', title: 'Secrets & mystères', items: take(e => e.kind === 'secret' || e.kind === 'easter') },
    { id: 'quick', title: 'Moins de 15 minutes', hint: 'Uniquement les fiches dont la durée est documentée',
      items: take(e => e.estimatedDuration != null && e.estimatedDuration <= 15) },
  ];
  return { sections: sections.filter(s => s.items.length || s.hint), circuit: circuit(pool, ctx, time) };
}

export function circuit(pool, ctx, minutes = 30) {
  const region = norm(ctx.settings.region);
  const timed = pool.filter(e => e.estimatedDuration != null && (!region || norm(e.region) === region));
  const out = []; let total = 0;
  for (const e of timed) {
    if (total + e.estimatedDuration <= minutes) { out.push(e); total += e.estimatedDuration; }
  }
  return { minutes, total, items: out };
}

// ---------------------------------------------------------------- statistiques
export function stats(ctx) {
  const tracked = ctx.guide.entries.filter(isTracked);
  const done = tracked.filter(e => isDone(e, ctx));
  const group = key => {
    const m = {};
    for (const e of tracked) {
      const k = key(e) || 'Non renseigné';
      (m[k] ||= { total: 0, done: 0 }).total++;
      if (isDone(e, ctx)) m[k].done++;
    }
    return m;
  };
  const trophies = tracked.filter(e => e.kind === 'trophy');
  const missableOpen = tracked.filter(e => e.missable && !isDone(e, ctx) && availability(e, ctx) !== 'past');
  const recent = Object.entries(ctx.progress).filter(([, p]) => p.status === 'done')
    .map(([id, p]) => ({ e: ctx.byId[id], at: p.updatedAt })).filter(x => x.e)
    .sort((a, b) => (b.at || '').localeCompare(a.at || '')).slice(0, 8);
  return {
    total: tracked.length, done: done.length, remaining: tracked.length - done.length,
    percent: tracked.length ? Math.round(done.length / tracked.length * 1000) / 10 : 0,
    byCategory: group(e => e.categoryId), byRegion: group(e => e.region), bySubcategory: group(e => e.subcategoryId),
    trophies: { total: trophies.length, done: trophies.filter(e => isDone(e, ctx)).length },
    missableOpen: missableOpen.length, recent,
  };
}

// ---------------------------------------------------------------- import / validation
export const ENTRY_REQUIRED = ['id', 'categoryId', 'verificationStatus'];
export function validateEntry(e, guide) {
  const errors = [];
  for (const k of ENTRY_REQUIRED) if (!e[k]) errors.push(`champ « ${k} » manquant`);
  if (!e.titleFr && !e.titleEn) errors.push('titre (titleFr ou titleEn) manquant');
  if (e.verificationStatus && !STATUS_LABELS[e.verificationStatus]) errors.push(`statut inconnu « ${e.verificationStatus} »`);
  if (e.categoryId && guide && !guide.categories.some(c => c.id === e.categoryId)) errors.push(`catégorie inconnue « ${e.categoryId} »`);
  if (e.id && !/^[a-z0-9][a-z0-9-]*$/.test(e.id)) errors.push('id : minuscules, chiffres et tirets uniquement');
  if (e.coordinates && (typeof e.coordinates.x !== 'number' || typeof e.coordinates.y !== 'number')) errors.push('coordinates doit être {x, y} entre 0 et 1');
  if (e.verificationStatus === 'confirmee' && !(e.sources || []).length) errors.push('une fiche « confirmée » doit citer au moins une source');
  return errors;
}

export function findDuplicates(entries) {
  const seen = new Map(), dups = [];
  for (const e of entries) {
    for (const k of [norm(e.titleEn), norm(e.titleFr)].filter(Boolean)) {
      const key = `${e.categoryId}|${k}`;
      if (seen.has(key) && seen.get(key) !== e.id) dups.push([seen.get(key), e.id, k]);
      else seen.set(key, e.id);
    }
  }
  return dups;
}

export function parseCSV(text) {
  const rows = []; let row = [], cell = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"' && text[i + 1] === '"') { cell += '"'; i++; } else if (c === '"') q = false; else cell += c; }
    else if (c === '"') q = true;
    else if (c === ',' || c === ';') { row.push(cell); cell = ''; }
    else if (c === '\n' || c === '\r') { if (c === '\r' && text[i + 1] === '\n') i++; row.push(cell); rows.push(row); row = []; cell = ''; }
    else cell += c;
  }
  if (cell || row.length) { row.push(cell); rows.push(row); }
  const [head, ...body] = rows.filter(r => r.some(x => x.trim()));
  if (!head) return [];
  return body.map(r => {
    const o = {};
    head.forEach((h, i) => {
      const k = h.trim(), v = (r[i] ?? '').trim();
      if (!v) return;
      if (['sources', 'keywords', 'requiredMissions', 'relatedEntries'].includes(k)) o[k] = v.split('|').map(s => s.trim()).filter(Boolean);
      else if (['requiredChapter', 'difficulty', 'estimatedDuration', 'requiredMoney', 'priority', 'spoilerLevel'].includes(k)) o[k] = Number(v);
      else if (k === 'missable') o[k] = /^(1|true|oui|yes)$/i.test(v);
      else if (k === 'x' || k === 'y') { o.coordinates ||= {}; o.coordinates[k] = Number(v); }
      else if (k === 'steps') o.walkthroughSteps = v.split('|').map(t => ({ text: t.trim() }));
      else o[k] = v;
    });
    return o;
  });
}

export function normalizeImported(e, now = new Date().toISOString().slice(0, 10)) {
  return {
    titleFr: null, titleEn: null, description: '', region: null, locationName: null, coordinates: null,
    requiredChapter: null, requiredMissions: [], walkthroughSteps: [], rewards: [], sources: [], images: [],
    relatedEntries: [], keywords: [], tips: [], warnings: [], missable: false, spoilerLevel: 0, priority: 0,
    difficulty: null, estimatedDuration: null, kind: 'custom', createdAt: now, updatedAt: now, lastVerifiedAt: null,
    ...e,
  };
}
