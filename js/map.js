// Leonida Explorer — carte interactive (pan / zoom / pincement, marqueurs, regroupement).
// Coordonnées normalisées : {x, y} entre 0 et 1, relatives à l'image de carte importée.
// Aucune carte du jeu n'est fournie : l'image vient de l'utilisateur (voir docs/CARTE.md).

export class LeonidaMap {
  constructor(root, { onMarker, onTap, onViewChange } = {}) {
    this.root = root; this.onMarker = onMarker; this.onTap = onTap; this.onViewChange = onViewChange;
    this.view = { x: 0, y: 0, k: 1 };
    this.markers = []; this.position = null;
    root.classList.add('lmap');
    root.innerHTML = '<div class="lmap-stage"><img class="lmap-img" alt="Carte de Leonida importée" draggable="false"></div><div class="lmap-layer"></div>';
    this.stage = root.querySelector('.lmap-stage');
    this.img = root.querySelector('.lmap-img');
    this.layer = root.querySelector('.lmap-layer');
    this.pointers = new Map();
    this.#bind();
  }

  async setImage(url) {
    await new Promise((res, rej) => { this.img.onload = res; this.img.onerror = rej; this.img.src = url; });
    this.w = this.img.naturalWidth; this.h = this.img.naturalHeight;
    this.stage.style.width = this.w + 'px'; this.stage.style.height = this.h + 'px';
    if (!this.restored) this.fit();
    this.render();
  }

  fit() {
    const r = this.root.getBoundingClientRect();
    const k = Math.min(r.width / this.w, r.height / this.h) || 1;
    this.minK = k * 0.8; this.maxK = Math.max(k * 12, 2);
    this.view = { k, x: (r.width - this.w * k) / 2, y: (r.height - this.h * k) / 2 };
  }

  restore(v) { if (v) { this.view = { ...v }; this.restored = true; } }

  setMarkers(list) { this.markers = list; this.render(); }
  setPosition(p) { this.position = p; this.render(); }

  centerOn(pt, k) {
    const r = this.root.getBoundingClientRect();
    if (k) this.view.k = k;
    this.view.x = r.width / 2 - pt.x * this.w * this.view.k;
    this.view.y = r.height / 2 - pt.y * this.h * this.view.k;
    this.render(true);
  }

  toNorm(clientX, clientY) {
    const r = this.root.getBoundingClientRect();
    return { x: (clientX - r.left - this.view.x) / (this.w * this.view.k), y: (clientY - r.top - this.view.y) / (this.h * this.view.k) };
  }

  zoomAt(factor, cx, cy) {
    const r = this.root.getBoundingClientRect();
    const k = Math.min(this.maxK || 8, Math.max(this.minK || 0.1, this.view.k * factor));
    const px = cx - r.left, py = cy - r.top;
    this.view.x = px - (px - this.view.x) * (k / this.view.k);
    this.view.y = py - (py - this.view.y) * (k / this.view.k);
    this.view.k = k;
    this.render(true);
  }

  render(changed) {
    if (!this.w) return;
    const { x, y, k } = this.view;
    this.stage.style.transform = `translate(${x}px, ${y}px) scale(${k})`;
    // regroupement : grille de 44 px à l'écran
    const cell = 44, groups = new Map();
    for (const m of this.markers) {
      const sx = x + m.x * this.w * k, sy = y + m.y * this.h * k;
      const key = `${Math.round(sx / cell)}:${Math.round(sy / cell)}`;
      const g = groups.get(key) || { sx: 0, sy: 0, items: [] };
      g.sx += sx; g.sy += sy; g.items.push(m); groups.set(key, g);
    }
    const html = [];
    for (const g of groups.values()) {
      const sx = g.sx / g.items.length, sy = g.sy / g.items.length;
      if (g.items.length === 1) {
        const m = g.items[0];
        html.push(`<button class="lmark pin ${m.cls || ''}" data-id="${m.id}" style="transform:translate(${sx}px,${sy}px) rotate(-45deg)" aria-label="${m.label}"><span>${m.glyph || ''}</span></button>`);
      } else {
        html.push(`<button class="lmark cluster" data-cluster="${g.items.map(i => i.id).join(',')}" style="transform:translate(${sx}px,${sy}px)" aria-label="${g.items.length} marqueurs"><span>${g.items.length}</span></button>`);
      }
    }
    if (this.position) {
      const sx = x + this.position.x * this.w * k, sy = y + this.position.y * this.h * k;
      html.push(`<div class="lmark me" style="transform:translate(${sx}px,${sy}px)" aria-label="Ma position"></div>`);
    }
    this.layer.innerHTML = html.join('');
    if (changed) { clearTimeout(this.vt); this.vt = setTimeout(() => this.onViewChange?.(this.view), 300); }
  }

  #bind() {
    const el = this.root;
    let moved = false, start = null, lastDist = 0, lastTap = 0;
    el.addEventListener('pointerdown', e => {
      el.setPointerCapture?.(e.pointerId);
      this.pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      moved = false; start = { x: e.clientX, y: e.clientY, t: Date.now(), target: e.target };
      if (this.pointers.size === 2) lastDist = this.#dist();
    });
    el.addEventListener('pointermove', e => {
      const p = this.pointers.get(e.pointerId); if (!p) return;
      const dx = e.clientX - p.x, dy = e.clientY - p.y;
      if (Math.hypot(e.clientX - start.x, e.clientY - start.y) > 6) moved = true;
      p.x = e.clientX; p.y = e.clientY;
      if (this.pointers.size === 1) { this.view.x += dx; this.view.y += dy; this.render(true); }
      else if (this.pointers.size === 2) {
        const d = this.#dist(), c = this.#center();
        if (lastDist) this.zoomAt(d / lastDist, c.x, c.y);
        lastDist = d;
      }
    });
    const end = e => {
      this.pointers.delete(e.pointerId);
      if (this.pointers.size < 2) lastDist = 0;
      if (!moved && start && this.pointers.size === 0) {
        const now = Date.now();
        const t = this.captureTaps?.() ? null : start.target.closest?.('.lmark');
        if (t?.dataset.id) this.onMarker?.([t.dataset.id]);
        else if (t?.dataset.cluster) {
          const ids = t.dataset.cluster.split(',');
          this.zoomAt(2, e.clientX, e.clientY); this.onMarker?.(ids);
        } else if (now - lastTap < 300) this.zoomAt(2, e.clientX, e.clientY);
        else this.onTap?.(this.toNorm(e.clientX, e.clientY), now - start.t > 500);
        lastTap = now;
      }
    };
    el.addEventListener('pointerup', end);
    el.addEventListener('pointercancel', end);
    el.addEventListener('wheel', e => { e.preventDefault(); this.zoomAt(e.deltaY < 0 ? 1.15 : 1 / 1.15, e.clientX, e.clientY); }, { passive: false });
    // Safari iOS : empêcher le zoom natif de la page pendant le pincement
    el.addEventListener('gesturestart', e => e.preventDefault());
    window.addEventListener('resize', () => this.render());
  }
  #dist() { const [a, b] = [...this.pointers.values()]; return Math.hypot(a.x - b.x, a.y - b.y); }
  #center() { const [a, b] = [...this.pointers.values()]; return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }; }
}
