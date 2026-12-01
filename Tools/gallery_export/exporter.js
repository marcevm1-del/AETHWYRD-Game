/* AETHWYRD gallery -> GLB exporter (runs inside export_gallery.html).
   URL: export_gallery.html?export=1&ids=a,b,c   or  ?export=1&from=0&to=100   or ?export=1&hero=1
   Each model is built with the gallery's own builders, its toon materials are baked to vertex colours
   (COLOR_0, linear), outline hulls / glow sprites are dropped, and the GLB plus a JSON sidecar are POSTed
   to serve_export.py, which writes them to E:/Ideas/_gallery/export/. */
(function () {
  'use strict';
  const Q = new URLSearchParams(location.search);
  if (!Q.has('export')) return;
  const say = (o) => fetch('/log', { method: 'POST', body: JSON.stringify(o) });
  const save = (path, data) => fetch('/save/' + path, { method: 'POST', body: data });
  const lin = (c) => (c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));

  function imageData(tex) {
    const img = tex.image; if (!img) return null;
    if (img.__px) return img.__px;
    let c = img;
    if (!(img instanceof HTMLCanvasElement)) { c = document.createElement('canvas'); c.width = img.width; c.height = img.height; c.getContext('2d').drawImage(img, 0, 0); }
    const d = c.getContext('2d').getImageData(0, 0, c.width, c.height);
    img.__px = { w: c.width, h: c.height, d: d.data };
    return img.__px;
  }

  /* Split every triangle into 4 until there are at least `want` triangles. Non-indexed in, non-indexed out. */
  function subdivide(g, want) {
    let pos = Array.from(g.attributes.position.array), uv = Array.from(g.attributes.uv.array);
    while (pos.length / 9 < want) {
      const P = [], U = [];
      for (let t = 0; t < pos.length / 9; t++) {
        const p = [0, 1, 2].map(k => pos.slice(t * 9 + k * 3, t * 9 + k * 3 + 3)), u = [0, 1, 2].map(k => uv.slice(t * 6 + k * 2, t * 6 + k * 2 + 2));
        const mp = (a, b) => a.map((v, i) => (v + b[i]) / 2);
        const p01 = mp(p[0], p[1]), p12 = mp(p[1], p[2]), p20 = mp(p[2], p[0]), u01 = mp(u[0], u[1]), u12 = mp(u[1], u[2]), u20 = mp(u[2], u[0]);
        for (const [a, b, c, ua, ub, uc] of [[p[0], p01, p20, u[0], u01, u20], [p01, p[1], p12, u01, u[1], u12], [p20, p12, p[2], u20, u12, u[2]], [p01, p12, p20, u01, u12, u20]]) { P.push(...a, ...b, ...c); U.push(...ua, ...ub, ...uc); }
      }
      pos = P; uv = U;
    }
    const out = new THREE.BufferGeometry();
    out.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    out.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    out.computeVertexNormals();
    return out;
  }

  function nearest(pal, s) { let b = pal[0], bd = 1e9; for (const c of pal) { const d = (c[0] - s[0]) ** 2 + (c[1] - s[1]) ** 2 + (c[2] - s[2]) ** 2; if (d < bd) { bd = d; b = c; } } return b; }
  function palette(px, k) {
    if (px.__pal) return px.__pal;
    const S = []; for (let i = 0; i < px.d.length; i += 16) if (px.d[i + 3] > 128) S.push([px.d[i], px.d[i + 1], px.d[i + 2]]);
    if (!S.length) return (px.__pal = [[255, 255, 255]]);
    // deterministic k-means: seeds spread over luminance order
    const L = S.slice().sort((a, b) => (a[0] + a[1] + a[2]) - (b[0] + b[1] + b[2]));
    let C = Array.from({ length: Math.min(k, L.length) }, (_, i) => L[Math.floor((i + 0.5) / k * L.length)].slice());
    for (let it = 0; it < 12; it++) {
      const acc = C.map(() => [0, 0, 0, 0]);
      for (const s of S) { const c = nearest(C, s), j = C.indexOf(c); acc[j][0] += s[0]; acc[j][1] += s[1]; acc[j][2] += s[2]; acc[j][3]++; }
      C = C.map((c, j) => acc[j][3] ? [acc[j][0] / acc[j][3], acc[j][1] / acc[j][3], acc[j][2] / acc[j][3]] : c);
    }
    return (px.__pal = C.map(c => c.map(Math.round)));
  }

  /* Texture -> vertex colour; faces whose texels are mostly transparent are removed. */
  function bakeTextured(m) {
    const mat = m.material, px = imageData(mat.map);
    let g = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone();
    if (!px || !g.attributes.uv) return false;
    g = subdivide(g, 4096);
    // One flat colour per face, sampled at its centre and snapped to a small cel palette (k-means over the
    // opaque texels), so Blender can merge each colour region back into a few large polygons.
    const flipY = mat.map.flipY !== false, tint = mat.color || new THREE.Color(1, 1, 1);
    const texel = (u, v) => { const x = Math.min(px.w - 1, Math.max(0, Math.round(u * (px.w - 1)))), y = Math.min(px.h - 1, Math.max(0, Math.round((flipY ? 1 - v : v) * (px.h - 1)))), o = (y * px.w + x) * 4; return [px.d[o], px.d[o + 1], px.d[o + 2], px.d[o + 3]]; };
    const pal = palette(px, 6);
    const uv = g.attributes.uv, pa = g.attributes.position.array, P = [], C = [];
    for (let t = 0; t < uv.count / 3; t++) {
      const u = (uv.getX(t * 3) + uv.getX(t * 3 + 1) + uv.getX(t * 3 + 2)) / 3, v = (uv.getY(t * 3) + uv.getY(t * 3 + 1) + uv.getY(t * 3 + 2)) / 3;
      const s = texel(u, v);
      if (s[3] / 255 * (mat.opacity ?? 1) < 0.5) continue;
      const c = nearest(pal, s);
      const rgb = [lin(c[0] / 255) * tint.r, lin(c[1] / 255) * tint.g, lin(c[2] / 255) * tint.b];
      for (let k = 0; k < 3; k++) { const i = t * 3 + k; P.push(pa[i * 3], pa[i * 3 + 1], pa[i * 3 + 2]); C.push(...rgb); }
    }
    if (!P.length) return false;
    const out = new THREE.BufferGeometry();
    out.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    out.setAttribute('color', new THREE.Float32BufferAttribute(C, 3));
    out.computeVertexNormals();
    m.geometry = out;
    m.material = new THREE.MeshStandardMaterial({ color: 0xffffff, vertexColors: true, side: THREE.DoubleSide, name: 'decal' });
    m.userData = { tag: 'decal', alpha: 1, glow: false, double: true };
    return true;
  }

  /* Toon ShaderMaterial -> vertex colour (the same base colour the gallery's fragment shader computes before lighting). */
  function bakeToon(m) {
    const u = m.material.uniforms, o = (m.material.userData && m.material.userData.o) || {};
    const g = m.geometry.clone();
    const n = g.attributes.position.count, src = g.attributes.color;
    const col = new Float32Array(n * 3);
    const c = u.uColor.value, tip = u.uTip.value, e = u.uEmis.value, ei = u.uEI.value, grad = u.uGrad.value > 0.5;
    for (let i = 0; i < n; i++) {
      const vr = src ? src.getX(i) : 1, vg = src ? src.getY(i) : 1, vb = src ? src.getZ(i) : 1;
      let r, gg, b;
      if (grad) { r = c.r + (tip.r - c.r) * vr; gg = c.g + (tip.g - c.g) * vr; b = c.b + (tip.b - c.b) * vr; }
      else { r = c.r * vr; gg = c.g * vg; b = c.b * vb; }
      r = Math.min(1, r + e.r * ei); gg = Math.min(1, gg + e.g * ei); b = Math.min(1, b + e.b * ei);
      col[i * 3] = lin(r); col[i * 3 + 1] = lin(gg); col[i * 3 + 2] = lin(b);
    }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    g.deleteAttribute('onorm');
    for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'color', 'uv'].includes(k)) g.deleteAttribute(k);
    m.geometry = g;
    const alpha = u.uAlpha.value;
    const glow = !!o.glow || (ei > 0.5 && c.r + c.g + c.b < 0.05);
    m.material = new THREE.MeshStandardMaterial({ color: 0xffffff, vertexColors: true, transparent: alpha < 1, opacity: alpha, side: m.material.side, name: (o.tag || 'part') });
    m.userData = { tag: o.tag || 'part', alpha: +alpha.toFixed(3), glow, double: m.material.side === THREE.DoubleSide };
    return true;
  }

  function bakeBasic(m) {
    const mat = m.material, g = m.geometry.clone(), n = g.attributes.position.count, col = new Float32Array(n * 3);
    const c = mat.color || new THREE.Color(1, 1, 1);
    for (let i = 0; i < n; i++) { col[i * 3] = lin(c.r); col[i * 3 + 1] = lin(c.g); col[i * 3 + 2] = lin(c.b); }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'color', 'uv'].includes(k)) g.deleteAttribute(k);
    m.geometry = g;
    const alpha = mat.opacity ?? 1;
    m.material = new THREE.MeshStandardMaterial({ color: 0xffffff, vertexColors: true, transparent: alpha < 1, opacity: alpha, side: mat.side, name: 'basic' });
    m.userData = { tag: 'basic', alpha, glow: mat.blending === THREE.AdditiveBlending, double: mat.side === THREE.DoubleSide };
    return true;
  }

  /* Returns counts; mutates the tree. */
  function prepare(root) {
    const drop = [], stats = { meshes: 0, dropped: 0, decals: 0, tris: 0 };
    root.traverse(o => {
      if (o.isSprite || o.isPoints || o.isLine || (o.userData && o.userData.hull)) { drop.push(o); return; }
      if (!o.isMesh) return;
      if (!o.visible) { drop.push(o); return; }
      let ok = false;
      try {
        if (o.material && o.material.isShaderMaterial && o.material.uniforms && o.material.uniforms.uColor && !o.material.uniforms.uPx) ok = bakeToon(o);
        else if (o.material && o.material.map) { ok = bakeTextured(o); if (ok) stats.decals++; }
        else if (o.material && !o.material.isShaderMaterial) ok = bakeBasic(o);
      } catch (e) { ok = false; }
      if (!ok) drop.push(o); else { stats.meshes++; }
    });
    drop.forEach(o => { if (o.parent) o.parent.remove(o); });
    stats.dropped = drop.length;
    root.updateMatrixWorld(true);
    root.traverse(o => { if (o.isMesh) { const g = o.geometry; stats.tris += (g.index ? g.index.count : g.attributes.position.count) / 3; } });
    stats.tris = Math.round(stats.tris);
    return stats;
  }

  function toGLB(root) {
    return new Promise((res, rej) => {
      try { new THREE.GLTFExporter().parse(root, r => res(r), { binary: true, onlyVisible: true, includeCustomExtensions: false }); } catch (e) { rej(e); }
    });
  }

  const wp = (o) => { const v = new THREE.Vector3(); o.getWorldPosition(v); return v.toArray().map(x => +x.toFixed(5)); };

  async function exportEntity(e) {
    const kit = new Kit();
    const sp = e.sp;
    let api, via;
    // Hand-made gallery builders that the gallery itself files as concepts but that are a species' design.
    const EXTRA = { mon_forest_wolf: 'forest_wolf' };
    const extra = sp && EXTRA[sp.id] ? ENTITIES.find(x => x.id === EXTRA[sp.id] && x.concept) : null;
    if (extra) { api = extra.build(kit, {}); via = 'handmade:' + extra.id; }
    else if (e.handmade) { api = e.build(kit, {}); via = 'handmade:' + (e.legacyId || e.id); }
    else { api = GEN.build(kit, sp, {}); via = 'GEN.build' + (e.model ? ' (MLIB ' + e.model + ' skipped)' : ''); }
    const root = api.root;
    root.updateMatrixWorld(true);
    if (api.update) { try { api.update(1.3, 0.016, { pose: 0, act: 0, t: 1.3 }); } catch (err) { } }
    const scene = new THREE.Scene(); scene.add(root); root.updateMatrixWorld(true);
    let bones = null;
    if (root.userData.__rigB) {
      bones = Object.values(root.userData.__rigB).map(b => {
        const h = b.h.clone(), t = b.t.clone(); root.localToWorld(h); root.localToWorld(t);
        return [b.n, b.p, h.toArray().map(x => +x.toFixed(5)), t.toArray().map(x => +x.toFixed(5))];
      });
      delete root.userData.__rigB;
    }
    const stats = prepare(root);
    root.userData = {};
    const glb = await toGLB(scene);
    const id = sp ? sp.id : e.id;
    await save('glb/' + id + '.glb', glb);
    const meta = { id, name: e.name, family: e.family, rig: sp ? sp.g : null, sizeM: sp ? sp.sz : null, via, model: e.model || null, handmade: !!e.handmade || !!extra,legacyId: e.legacyId || null, stats, bones };
    await save('meta/' + id + '.json', JSON.stringify(meta));
    root.traverse(o => { if (o.geometry) o.geometry.dispose(); });
    return meta;
  }

  async function exportHero(fem) {
    const kit = new Kit();
    const api = buildHero2(kit, fem);
    const root = api.root, J = root.userData.J;
    try { api.update(1.3, 0.016, { pose: 0, act: 0, t: 1.3 }); } catch (err) { }
    // Rest pose: every joint straight, arms raised to a T, no sword (the game's sword is its own model).
    for (const k of ['hips', 'spine', 'chest', 'neck', 'head']) { J[k].rotation.set(0, 0, 0); J[k].position.x = J[k].position.x; J[k].scale.set(1, 1, 1); }
    J.hips.position.x = 0;
    for (const sd of [1, -1]) {
      const a = J.arms[sd], l = J.legs[sd];
      for (const k of ['shd', 'elb', 'wr']) a[k].rotation.set(0, 0, 0);
      a.shd.rotation.z = sd * Math.PI / 2;
      for (const k of ['hip', 'knee', 'ank']) l[k].rotation.set(0, 0, 0);
    }
    J.locks.forEach(g => g.rotation.set(0, 0, 0));
    J.sheath.parent.remove(J.sheath); J.swordDrawn.parent.remove(J.swordDrawn);
    const names = { hips: J.hips, spine: J.spine, chest: J.chest, neck: J.neck, head: J.head, headC: J.headC };
    for (const sd of [1, -1]) {
      const s = sd > 0 ? 'L' : 'R', a = J.arms[sd], l = J.legs[sd];
      Object.assign(names, { ['shd' + s]: a.shd, ['elb' + s]: a.elb, ['wr' + s]: a.wr, ['hand' + s]: a.hand, ['fing' + s]: a.fing, ['thumb' + s]: a.thumb, ['hip' + s]: l.hip, ['knee' + s]: l.knee, ['ank' + s]: l.ank });
      a.fingers.forEach((f, i) => { names['finger' + i + s] = f; });
    }
    J.locks.forEach((g, i) => { names['lock' + i] = g; });
    names.cloak = J.cloakMesh;
    for (const [k, o] of Object.entries(names)) if (o) o.name = 'J_' + k;
    const scene = new THREE.Scene(); scene.add(root); root.updateMatrixWorld(true);
    const joints = {}; for (const [k, o] of Object.entries(names)) if (o) joints[k] = wp(o);
    const stats = prepare(root);
    const glb = await toGLB(scene);
    const id = fem ? 'hero_f' : 'hero_m';
    await save('glb/' + id + '.glb', glb);
    await save('meta/' + id + '.json', JSON.stringify({ id, via: 'buildHero2(kit, ' + fem + ')', heightM: fem ? 1.64 : 1.76, joints, stats }));
    return { id, stats };
  }

  async function run() {
    for (let i = 0; i < 200 && !document.body.classList.contains('ready'); i++) await new Promise(r => setTimeout(r, 100));
    const t0 = performance.now();
    if (Q.get('hero')) {
      for (const fem of [false, true]) { try { const r = await exportHero(fem); await say({ ok: true, ...r }); } catch (e) { await say({ ok: false, id: fem ? 'hero_f' : 'hero_m', err: String(e && e.stack || e) }); } }
    }
    let list = ENTITIES.filter(e => e.cat === 'monster' && e.sp && !e.concept);
    if (Q.get('ids')) { const want = Q.get('ids').split(','); list = list.filter(e => want.includes(e.id)); }
    if (Q.get('from')) list = list.slice(+Q.get('from'), +(Q.get('to') || list.length));
    if (Q.get('none')) list = [];
    for (const e of list) {
      try { const m = await exportEntity(e); await say({ ok: true, id: m.id, via: m.via, stats: m.stats }); }
      catch (err) { await say({ ok: false, id: e.id, err: String(err && err.stack || err) }); }
      await new Promise(r => setTimeout(r, 0));
    }
    await say({ done: true, count: list.length, ms: Math.round(performance.now() - t0), total: ENTITIES.filter(e => e.cat === 'monster' && e.sp && !e.concept).length });
    document.title = 'EXPORT DONE';
  }
  window.__exportRun = run;
  setTimeout(run, 300);
})();
