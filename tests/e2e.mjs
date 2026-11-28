// Tests de bout en bout — Playwright + Chrome en émulation mobile.
// ATTENTION : simulation d'écran iPhone dans Chromium, PAS un test sur Safari iOS réel.
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
const require = createRequire(import.meta.url);
const { chromium, devices } = require(process.env.PW || '/home/claude/.npm-global/lib/node_modules/playwright');

const PORT = 8765, BASE = `http://localhost:${PORT}/`;
const server = spawn('python3', ['-m', 'http.server', String(PORT)], { cwd: new URL('..', import.meta.url).pathname, stdio: 'ignore' });
await new Promise(r => setTimeout(r, 800));
mkdirSync('docs/captures', { recursive: true });
const results = []; let failed = 0;
const check = async (name, fn) => {
  try { await fn(); results.push(`✅ ${name}`); }
  catch (e) { failed++; results.push(`❌ ${name} — ${e.message.split('\n')[0]}`); await globalThis.__page?.screenshot({ path: `/tmp/fail-${failed}.png` }).catch(() => {}); }
};
const assert = (c, m) => { if (!c) throw new Error(m); };

const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const VIEWPORTS = [
  ['iPhone SE (375×667)', devices['iPhone SE']],
  ['iPhone 15 (393×852)', devices['iPhone 15']],
  ['iPhone 15 Pro Max (430×932)', devices['iPhone 15 Pro Max']],
  ['iPad Mini (768×1024)', devices['iPad Mini']],
  ['Ordinateur (1280×800)', { viewport: { width: 1280, height: 800 } }],
];

async function newPage(dev) {
  const { defaultBrowserType, ...opts } = dev;
  const ctx = await browser.newContext({ ...opts, acceptDownloads: true });
  const page = await ctx.newPage(); globalThis.__page = page;
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  return { ctx, page, errors };
}
const go = async (page, hash) => { await page.goto(BASE + 'index.html' + hash); await page.waitForFunction(h => document.body.dataset.ready === h, hash, { timeout: 8000 }); await page.waitForTimeout(120); };

// ------------------------------------------------ parcours fonctionnel complet (iPhone 15)
{
  const { ctx, page, errors } = await newPage(devices['iPhone 15']);
  let lastDialog = '';
  page.on('dialog', d => { lastDialog = d.message(); d.accept().catch(() => {}); });
  await check('Démarrage de l\'application', async () => {
    await go(page, '#/home');
    assert(await page.locator('.topbar .brand').isVisible(), 'titre absent');
    assert((await page.locator('#nav a').count()) === 3, '3 onglets attendus');
  });
  await check('Initialisation : 37 %, chapitre 2, prochaine = Afternoon Delight, checklist', async () => {
    const t = await page.locator('#main').innerText();
    assert(t.includes('Jeu 37 %'), '37 %'); assert(t.includes('Délits et délices'), 'prochaine mission'); assert(t.includes('Chapitre 2'), 'chapitre');
    assert(await page.locator('.todo').count() >= 5, 'checklist'); assert(t.includes('Avant « Heurts de départ »'), 'alerte non-retour');
  });
  await check('Navigation : Maintenant, Catégories, Carte (lien GTABase)', async () => {
    assert((await page.locator('#nav a[data-tab=gtabase]').getAttribute('href')).startsWith('https://www.gtabase.com/gta-6/map/'), 'lien carte');
    for (const tab of ['guide', 'home']) {
      await page.click(`#nav a[data-tab=${tab}]`); await page.waitForTimeout(120);
      assert(await page.locator(`#nav a[data-tab=${tab}].on`).count() === 1, tab);
    }
  });
  await check('Affichage des catégories (15)', async () => {
    await go(page, '#/guide'); assert((await page.locator('.tile').count()) === 16, 'tuiles');
  });
  await check('Recherche tolérante (« kingpin bowlnig »)', async () => {
    await page.fill('#q', 'kingpin bowlnig'); await page.waitForTimeout(500);
    assert((await page.locator('.card b', { hasText: 'Kingpin' }).count()) > 0, 'résultat');
  });
  await check('Ouverture d\'une fiche', async () => {
    await go(page, '#/entry/ms-kingpin');
    assert((await page.locator('.d-head h1').innerText()).includes('Kingpin'), 'titre');
    assert(await page.locator('.steps li').count() >= 5, 'étapes');
    assert((await page.locator('.srcs li').count()) >= 3, 'sources');
  });
  await check('Validation d\'une découverte + favori + note', async () => {
    await page.click('[data-status=done]'); await page.waitForTimeout(200);
    await page.click('[data-fav]'); await page.waitForTimeout(200);
    await page.click('details.more > summary');
    await page.fill('#note', 'Prendre une bombe collante'); await page.waitForTimeout(700);
    assert(await page.locator('[data-status=done].on').count() === 1, 'terminé');
  });
  await check('Conservation après actualisation', async () => {
    await page.reload(); await page.waitForSelector('.d-head');
    assert(await page.locator('[data-status=done].on').count() === 1, 'statut perdu');
    assert(await page.locator('[data-fav].on').count() === 1, 'favori perdu');
    assert((await page.inputValue('#note')) === 'Prendre une bombe collante', 'note perdue');
  });
  await check('Modification d\'une découverte (terminé → en cours)', async () => {
    await page.click('details.more > summary'); await page.click('[data-status=doing]'); await page.waitForTimeout(200);
    assert(await page.locator('[data-status=doing].on').count() === 1, 'en cours');
  });
  await check('Conservation après fermeture (nouvel onglet, même profil)', async () => {
    const p2 = await ctx.newPage(); await p2.goto(BASE + 'index.html#/me/favoris'); await p2.waitForSelector('.list, .empty');
    assert((await p2.locator('.card b', { hasText: 'Kingpin' }).count()) === 1, 'favori absent'); await p2.close();
  });
  await check('Mes découvertes : en cours, notes, statistiques', async () => {
    await go(page, '#/me/doing'); assert(await page.locator('.card').count() >= 1, 'en cours');
    await go(page, '#/me/notes'); assert(await page.locator('.card').count() >= 1, 'notes');
    await go(page, '#/me/stats'); assert((await page.locator('.kpis').innerText()).includes('Trophées'), 'kpis');
  });
  await check('Filtres combinés (manquable + accessible)', async () => {
    await go(page, '#/guide'); await page.click('#openFilters'); await page.waitForTimeout(300);
    await page.click('text=Accessible maintenant'); await page.click('.sheet .tog:has-text("Manquable")');
    await page.click('.sheet [data-close]'); await page.waitForTimeout(300);
    const n = await page.locator('.card').count(); assert(n > 0 && n < 40, `résultats: ${n}`);
    assert(await page.locator('.card .badge.miss').count() === n, 'tous manquables');
    await page.click('#fClear'); await page.waitForTimeout(200);
    assert(await page.locator('#fClear').count() === 0, 'filtres non effacés');
  });
  await check('Compteur de progression mis à jour', async () => {
    await go(page, '#/me/stats');
    const done = Number((await page.locator('.kpis div:nth-child(2) b').innerText()));
    await go(page, '#/entry/my-ufo'); await page.click('[data-status=done]'); await page.waitForTimeout(200);
    await go(page, '#/me/stats');
    assert(Number(await page.locator('.kpis div:nth-child(2) b').innerText()) === done + 1, 'incrément');
  });
  await check('Anti-spoiler : Checking Out masqué puis visible en mode libre', async () => {
    await go(page, '#/entry/mp-checking-out'); assert(await page.locator('.masked-full').count() === 1, 'pas masqué');
    await go(page, '#/settings'); await page.check('input[name=spoil][value=libre]'); await page.waitForTimeout(200);
    await go(page, '#/entry/mp-checking-out'); assert(await page.locator('.masked-full').count() === 0, 'toujours masqué');
    await go(page, '#/settings'); await page.check('input[name=spoil][value=exploration]'); await page.waitForTimeout(200);
  });
  await check('Solution de mission principale repliée par défaut', async () => {
    await go(page, '#/entry/mp-afternoon-delight');
    assert(!(await page.locator('details.spoil').getAttribute('open')), 'ouverte');
    assert(!(await page.locator('.steps li').first().isVisible()), 'étapes visibles');
  });
  await check('« Que faire maintenant ? »', async () => {
    await go(page, '#/now'); const t = await page.locator('#main').innerText();
    assert(t.includes('Avant ta prochaine mission'), 'section'); assert(t.includes('Point de non-retour'), 'non-retour');
  });
  let exported;
  await check('Exportation JSON', async () => {
    await go(page, '#/settings');
    const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#exp')]);
    exported = await dl.path(); const data = JSON.parse(readFileSync(exported, 'utf8'));
    assert(data.format === 'leonida-explorer-backup' && data.progress.length >= 2, 'contenu');
  });
  await check('Effacement puis importation JSON (restauration)', async () => {
    await page.click('#reset'); await page.click('#askOk'); await page.waitForTimeout(400);
    await go(page, '#/me/favoris'); assert(await page.locator('.card').count() === 0, 'non effacé');
    await go(page, '#/settings');
    const [fc] = await Promise.all([page.waitForEvent('filechooser'), page.click('#imp')]);
    await fc.setFiles(exported); await page.click('#askOk'); await page.waitForTimeout(800);
    await go(page, '#/me/favoris'); assert(await page.locator('.card').count() === 1, 'favori non restauré');
  });
  await check('Import d\'un fichier invalide refusé', async () => {
    writeFileSync('/tmp/bad.json', JSON.stringify({ format: 'autre' }));
    await go(page, '#/settings'); lastDialog = '';
    const [fc] = await Promise.all([page.waitForEvent('filechooser'), page.click('#imp')]);
    await fc.setFiles('/tmp/bad.json'); await page.waitForTimeout(600);
    assert((await page.locator('.sheet').innerText()).includes('refusé'), 'pas de message');
  });
  await check('Signaler une erreur (dialogue intégré)', async () => {
    await go(page, '#/entry/my-ufo'); await page.click('details.more > summary'); await page.click('#report'); await page.fill('#askTx', 'Heure à vérifier'); await page.click('#askOk'); await page.waitForTimeout(300);
    const n = await page.evaluate(() => new Promise(r => { const q = indexedDB.open('leonida-explorer'); q.onsuccess = () => { const g = q.result.transaction('reports').objectStore('reports').count(); g.onsuccess = () => r(g.result); }; }));
    assert(n === 1, `signalements: ${n}`);
  });
  await check('Anti-spoiler : révéler une fiche masquée', async () => {
    await go(page, '#/entry/mp-checking-out'); await page.click('[data-reveal]'); await page.click('#askOk'); await page.waitForTimeout(300);
    assert(await page.locator('.masked-full').count() === 0, 'toujours masqué');
  });
  await check('Administration : création d\'une fiche', async () => {
    await go(page, '#/admin/edit');
    await page.fill('[name=id]', 'test-fiche'); await page.fill('[name=titleFr]', 'Fiche de test'); await page.fill('textarea[name=description]', 'Créée par le test');
    await page.click('#aForm [type=submit]'); await page.waitForTimeout(500);
    assert((await page.locator('.d-head h1').innerText()) === 'Fiche de test', 'non créée');
  });
  await check('Administration : import CSV → file de validation', async () => {
    await go(page, '#/admin');
    const [fc] = await Promise.all([page.waitForEvent('filechooser'), page.click('#aImport')]);
    await fc.setFiles('data/import-template.csv'); await page.waitForTimeout(500);
    assert((await page.locator('.sheet').innerText()).includes('1'), 'import'); await page.click('.sheet [data-close]');
    await page.waitForTimeout(300); assert(await page.locator('[data-approve]').count() === 1, 'file de validation');
  });
  await check('Carte : état vide honnête puis import d\'une image', async () => {
    await go(page, '#/map'); assert(await page.locator('#mapEmpty').isVisible(), 'état vide');
    const [fc] = await Promise.all([page.waitForEvent('filechooser'), page.click('#mImport')]);
    await fc.setFiles('icons/icon-512.png'); await page.waitForTimeout(800);
    assert(await page.locator('.lmap-img').isVisible(), 'image');
  });
  await check('Carte : placer une fiche, marqueur, ouverture depuis le marqueur', async () => {
    await go(page, '#/map?place=ms-kingpin'); await page.waitForTimeout(600);
    const box = await page.locator('#mapRoot').boundingBox();
    await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2); await page.waitForTimeout(500);
    assert(await page.locator('.lmark[data-id=ms-kingpin]').count() === 1, 'marqueur');
    await page.locator('.lmark[data-id=ms-kingpin]').click(); await page.waitForTimeout(400);
    assert((await page.locator('.sheet').innerText()).includes('Kingpin'), 'popup');
    await page.locator('.sheet [data-toggle]').click(); await page.waitForTimeout(300);
    assert(await page.locator('.lmark[data-id=ms-kingpin].done').count() === 1, 'apparence terminée');
  });
  await check('Carte : marquer un lieu (bouton +) puis le retrouver dans le guide', async () => {
    await go(page, '#/map'); await page.waitForTimeout(500);
    await page.click('#mAdd'); const box = await page.locator('#mapRoot').boundingBox();
    await page.mouse.click(box.x + box.width * 0.35, box.y + box.height * 0.55); await page.waitForTimeout(300);
    await page.fill('#pinF [name=name]', 'Bar du port'); await page.click('#pinF button:not([type=button])'); await page.waitForTimeout(400);
    assert(await page.locator('.lmark.cat-lieux').count() === 1, 'marqueur perso');
    await go(page, '#/guide/lieux'); assert((await page.locator('.card b', { hasText: 'Bar du port' }).count()) === 1, 'fiche perso');
  });
  await check('Lien vers la carte GTABase', async () => {
    await go(page, '#/entry/aq-golden-pendant');
    assert((await page.locator('a.ext[href*="gtabase.com/gta-6/map/?feature=treasure"]').count()) === 1, 'lien filtré');
  });
  await check('Carte : zoom molette et dernière position conservée', async () => {
    await page.keyboard.press('Escape'); await go(page, '#/map');
    const box = await page.locator('#mapRoot').boundingBox();
    await page.mouse.move(box.x + 100, box.y + 100); await page.mouse.wheel(0, -400); await page.waitForTimeout(600);
    const before = await page.evaluate(() => window.__leonida.settings.mapView?.k);
    await go(page, '#/home'); await go(page, '#/map'); await page.waitForTimeout(500);
    const after = await page.evaluate(() => window.__leonida.map.view.k);
    assert(before && Math.abs(before - after) < 1e-6, `${before} vs ${after}`);
  });
  await check('Manifeste PWA valide', async () => {
    const m = await (await page.request.get(BASE + 'manifest.webmanifest')).json();
    assert(m.display === 'standalone' && m.icons.length >= 3 && m.lang === 'fr' && m.start_url, 'champs');
    for (const i of m.icons) assert((await page.request.get(BASE + i.src)).ok(), i.src);
  });
  await check('Service worker actif', async () => {
    await go(page, '#/home');
    const ok = await page.evaluate(async () => { const r = await navigator.serviceWorker.ready; return !!r.active; });
    assert(ok, 'pas actif');
  });
  await check('Fonctionnement hors ligne (rechargement sans réseau)', async () => {
    await page.reload(); await page.waitForTimeout(500);
    await ctx.setOffline(true);
    await page.reload(); await page.waitForSelector('#nav a', { timeout: 5000 });
    await go(page, '#/entry/my-ufo'); assert((await page.locator('.d-head h1').innerText()).length > 3, 'fiche hors ligne');
    await ctx.setOffline(false);
  });
  await check('Aucune erreur JavaScript', async () => { assert(errors.length === 0, errors.join(' | ')); });
  await ctx.close();
}

// ------------------------------------------------ migration IndexedDB v1 → v2
{
  const { ctx, page, errors } = await newPage(devices['iPhone 15']);
  await check('Migration de la base locale v1 → v2 sans perte', async () => {
    await page.goto(BASE + 'tests/blank.html');
    await page.evaluate(() => new Promise((res, rej) => {
      const r = indexedDB.open('leonida-explorer', 1);
      r.onupgradeneeded = () => { const db = r.result; for (const s of ['progress', 'settings', 'overrides', 'media']) db.createObjectStore(s, { keyPath: s === 'settings' ? 'key' : 'id' }); };
      r.onsuccess = () => { const t = r.result.transaction('progress', 'readwrite'); t.objectStore('progress').put({ id: 'my-ufo', status: 'done' }); t.oncomplete = () => { r.result.close(); res(); }; };
      r.onerror = rej;
    }));
    await go(page, '#/entry/my-ufo');
    assert(await page.locator('[data-status=done].on').count() === 1, 'progression perdue');
    const stores = await page.evaluate(() => new Promise(res => { const r = indexedDB.open('leonida-explorer'); r.onsuccess = () => res([r.result.version, [...r.result.objectStoreNames]]); }));
    assert(stores[0] === 2 && stores[1].includes('reports') && stores[1].includes('meta'), JSON.stringify(stores));
    assert(errors.length === 0, errors.join(' | '));
  });
  await ctx.close();
}

// ------------------------------------------------ affichage mobile multi-tailles + captures
for (const [name, dev] of VIEWPORTS) {
  const { ctx, page, errors } = await newPage(dev);
  await check(`Affichage ${name} : pas de défilement horizontal, zones tactiles ≥ 44 px`, async () => {
    for (const h of ['#/home', '#/guide', '#/guide/trophees', '#/entry/mp-afternoon-delight', '#/entry/ms-kingpin', '#/now', '#/me/stats', '#/settings', '#/map']) {
      await go(page, h);
      const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      assert(over <= 0, `${h} déborde de ${over}px`);
    }
    await go(page, '#/home');
    const small = await page.evaluate(() => [...document.querySelectorAll('#nav a, .c-check, .btn, .ibtn')].filter(el => { const r = el.getBoundingClientRect(); return r.width && (r.height < 44 && r.width < 44); }).length);
    assert(small === 0, `${small} cibles < 44 px`);
    assert(errors.length === 0, errors.join(' | '));
  });
  const slug = name.split(' (')[0].replace(/\W+/g, '-').toLowerCase();
  if (name.startsWith('iPhone 15 (') || name.startsWith('iPhone SE')) {
    for (const [h, n] of [['#/home', 'accueil'], ['#/guide', 'guide'], ['#/entry/mp-afternoon-delight', 'fiche'], ['#/now', 'que-faire'], ['#/guide/manquables', 'manquables'], ['#/settings', 'reglages'], ['#/map', 'carte']]) {
      await go(page, h); await page.waitForTimeout(250);
      await page.screenshot({ path: `docs/captures/${slug}-${n}.png`, fullPage: n === 'accueil' });
    }
  }
  await ctx.close();
}

await browser.close(); server.kill();
const report = `# Résultats des tests de bout en bout\n\nDate : ${new Date().toISOString()}\nNavigateur : Google Chrome (Chromium) en émulation d'appareils — **pas Safari iOS, pas un vrai iPhone**.\n\n${results.join('\n')}\n\n**${results.length - failed}/${results.length} réussis.**\n`;
writeFileSync('docs/RESULTATS-TESTS-E2E.md', report);
console.log(report);
process.exit(failed ? 1 : 0);
