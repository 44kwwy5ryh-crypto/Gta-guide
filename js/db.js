// Leonida Explorer — données personnelles (IndexedDB natif, sans dépendance).
// Les données du guide (data/guide.json) ne sont JAMAIS écrites ici : une mise à jour du guide
// n'écrase donc pas la progression. Les modifications d'administration vivent dans "overrides".

const DB_NAME = 'leonida-explorer';
export const DB_VERSION = 2;
export const EXPORT_FORMAT = 'leonida-explorer-backup';
export const EXPORT_VERSION = 2;

const STORES = ['progress', 'settings', 'overrides', 'media', 'reports', 'meta'];

// Migrations de schéma : chaque palier ne s'exécute qu'une fois.
const MIGRATIONS = {
  1(db) {
    db.createObjectStore('progress', { keyPath: 'id' });   // {id, status, favorite, note, updatedAt}
    db.createObjectStore('settings', { keyPath: 'key' });  // {key, value}
    db.createObjectStore('overrides', { keyPath: 'id' });  // fiche créée/modifiée par l'admin
    db.createObjectStore('media', { keyPath: 'id' });      // images ajoutées par l'utilisateur (Blob)
  },
  2(db) {
    db.createObjectStore('reports', { keyPath: 'id' });    // signalements d'erreurs
    db.createObjectStore('meta', { keyPath: 'key' });      // version de contenu vue, etc.
  },
};

let dbp = null;
export function openDB(idb = globalThis.indexedDB) {
  if (dbp) return dbp;
  dbp = new Promise((resolve, reject) => {
    const req = idb.open(DB_NAME, DB_VERSION);
    req.onupgradeneeded = ev => {
      const db = req.result;
      for (let v = ev.oldVersion + 1; v <= DB_VERSION; v++) MIGRATIONS[v]?.(db);
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
  return dbp;
}

function tx(store, mode, fn) {
  return openDB().then(db => new Promise((resolve, reject) => {
    const t = db.transaction(store, mode);
    const s = t.objectStore(store);
    let result;
    Promise.resolve(fn(s)).then(r => { result = r; });
    t.oncomplete = () => resolve(result);
    t.onerror = () => reject(t.error);
    t.onabort = () => reject(t.error);
  }));
}
const reqP = r => new Promise((res, rej) => { r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); });

export const getAll = store => tx(store, 'readonly', s => reqP(s.getAll()));
export const get = (store, key) => tx(store, 'readonly', s => reqP(s.get(key)));
export const put = (store, val) => tx(store, 'readwrite', s => reqP(s.put(val)));
export const del = (store, key) => tx(store, 'readwrite', s => reqP(s.delete(key)));
export const clear = store => tx(store, 'readwrite', s => reqP(s.clear()));

// ---------------------------------------------------------------- réglages
export const DEFAULT_SETTINGS = {
  gamePercent: 37, chapter: 2, lastMissionId: 'ch2-coffee-break', nextMissionId: 'ch2-afternoon-delight',
  character: 'Jason & Lucia', region: 'Port Gellhorn', spoilerMode: 'exploration', timeAvailable: 30,
  revealed: [], hideDone: false, lastView: null, mapView: null, mapPosition: null, reduceMotion: false,
};

export async function loadSettings() {
  const rows = await getAll('settings');
  const s = { ...DEFAULT_SETTINGS };
  for (const r of rows) s[r.key] = r.value;
  return s;
}
export const saveSetting = (key, value) => put('settings', { key, value });

// ---------------------------------------------------------------- progression
export async function loadProgress() {
  const rows = await getAll('progress');
  return Object.fromEntries(rows.map(r => [r.id, r]));
}
export async function updateProgress(id, patch) {
  const cur = (await get('progress', id)) || { id };
  const next = { ...cur, ...patch, id, updatedAt: new Date().toISOString() };
  if (!next.status && !next.favorite && !next.note) { await del('progress', id); return null; }
  await put('progress', next);
  return next;
}

// ---------------------------------------------------------------- export / import
async function blobToDataURL(b) {
  return new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(r.result); r.onerror = rej; r.readAsDataURL(b); });
}
async function dataURLToBlob(u) { return (await fetch(u)).blob(); }

export async function exportAll({ includeMedia = true } = {}) {
  const media = includeMedia ? await Promise.all((await getAll('media')).map(async m => ({ ...m, blob: undefined, dataURL: await blobToDataURL(m.blob) }))) : [];
  return {
    format: EXPORT_FORMAT, version: EXPORT_VERSION, exportedAt: new Date().toISOString(),
    progress: await getAll('progress'), settings: await getAll('settings'),
    overrides: await getAll('overrides'), reports: await getAll('reports'), media,
  };
}

// Migration des sauvegardes d'anciennes versions vers le format courant.
export function migrateBackup(data) {
  const d = { ...data };
  if (!d.version || d.version < 2) { d.reports ||= []; d.media ||= []; d.version = 2; }
  return d;
}

export function validateBackup(data) {
  const errors = [];
  if (!data || typeof data !== 'object') return ['Fichier illisible'];
  if (data.format !== EXPORT_FORMAT) errors.push('Ce fichier n\'est pas une sauvegarde Leonida Explorer');
  if (data.version > EXPORT_VERSION) errors.push(`Sauvegarde créée par une version plus récente (v${data.version})`);
  for (const k of ['progress', 'settings', 'overrides']) if (data[k] && !Array.isArray(data[k])) errors.push(`« ${k} » doit être une liste`);
  for (const p of data.progress || []) {
    if (!p.id) { errors.push('Entrée de progression sans identifiant'); break; }
    if (p.status && !['todo', 'doing', 'done'].includes(p.status)) { errors.push(`Statut invalide : ${p.status}`); break; }
  }
  return errors;
}

export async function importAll(raw, { merge = false } = {}) {
  const data = migrateBackup(raw);
  const errors = validateBackup(data);
  if (errors.length) throw new Error(errors.join(' · '));
  for (const s of ['progress', 'settings', 'overrides', 'reports', 'media']) if (!merge) await clear(s);
  for (const p of data.progress || []) await put('progress', p);
  for (const s of data.settings || []) await put('settings', s);
  for (const o of data.overrides || []) await put('overrides', o);
  for (const r of data.reports || []) await put('reports', r);
  for (const m of data.media || []) if (m.dataURL) await put('media', { ...m, dataURL: undefined, blob: await dataURLToBlob(m.dataURL) });
  return { progress: (data.progress || []).length, overrides: (data.overrides || []).length };
}

export async function requestPersistence() {
  try { return await navigator.storage?.persist?.(); } catch { return false; }
}
