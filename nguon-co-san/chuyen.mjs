// node chuyen.mjs [tên...]  → nguon-co-san/glb/<tên>.glb  (mét, mặt trước -Y sau khi vào Blender, đáy chạm đất)
import './moi-truong.mjs';
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import * as THREE from 'three'; import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { DANH_SACH } from './danh-sach.mjs';
const HERE = path.dirname(fileURLToPath(import.meta.url)), OUT = path.join(HERE, 'glb'); fs.mkdirSync(OUT, { recursive: true });
const MAX_INST = 6000;
function gon(root) { // bỏ vật ẩn, tách InstancedMesh, đổi vật liệu về PBR thường
  root.updateMatrixWorld(true); const out = new THREE.Group(), mats = new Map(), m4 = new THREE.Matrix4(), col = new THREE.Color(); let bo = 0;
  const vl = (m, c) => { const base = Array.isArray(m) ? m[0] : m, hex = (c ? base.color.clone().multiply(c) : base.color ?? new THREE.Color(1, 1, 1)).getHex(), k = base.uuid + hex;
    if (!mats.has(k)) { const n = new THREE.MeshStandardMaterial({ color: hex, roughness: base.roughness ?? .8, metalness: base.metalness ?? 0, transparent: !!base.transparent, opacity: base.opacity ?? 1, vertexColors: !!base.vertexColors, side: base.side ?? 0, map: base.map?.image?.width ? base.map : null });
      if (base.emissive && base.emissive.getHex()) { n.emissive.copy(base.emissive); n.emissiveIntensity = base.emissiveIntensity ?? 1; } if (base.isMeshBasicMaterial && !base.transparent) { n.emissive.setHex(hex); n.emissiveIntensity = .6; }
      n.name = base.name || 'mau_' + hex.toString(16).padStart(6, '0'); mats.set(k, n); } return mats.get(k); };
  const hien = o => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
  root.traverse(o => { if (!o.isMesh || !o.geometry?.attributes?.position || !hien(o)) return; const m0 = Array.isArray(o.material) ? o.material[0] : o.material; if (m0?.side === THREE.BackSide && m0.color?.getHex() === 0xff9a3c) return; /* lớp tô mặt cắt của phim cũ */ const g = o.geometry; for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', 'color'].includes(k)) g.deleteAttribute(k); g.morphAttributes = {};
    if (g.attributes.color && g.attributes.color.itemSize > 4) g.deleteAttribute('color');
    if (g.index && g.drawRange.count !== Infinity && g.drawRange.count === 0) return;
    if (Array.isArray(o.material) && g.groups.length > 1) { const src = g.index ? g.toNonIndexed() : g; for (const gr of g.groups) { const mm = o.material[gr.materialIndex]; if (!mm || mm.visible === false) continue; const ng = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(src.attributes)) ng.setAttribute(k, new THREE.BufferAttribute(a.array.slice(gr.start * a.itemSize, (gr.start + gr.count) * a.itemSize), a.itemSize, a.normalized)); if (!ng.attributes.position.count) continue;
        const put = (M, c) => { const x = new THREE.Mesh(ng, vl(mm, c)); x.applyMatrix4(M); out.add(x); };
        if (o.isInstancedMesh) for (let i = 0; i < Math.min(o.count, MAX_INST); i++) { o.getMatrixAt(i, m4); m4.premultiply(o.matrixWorld); if (Math.abs(m4.determinant()) < 1e-9) { bo++; continue; } if (o.instanceColor) o.getColorAt(i, col); put(m4, o.instanceColor ? col : null); } else put(o.matrixWorld); } return; }
    if (o.isInstancedMesh) { for (let i = 0; i < Math.min(o.count, MAX_INST); i++) { o.getMatrixAt(i, m4); m4.premultiply(o.matrixWorld); if (Math.abs(m4.determinant()) < 1e-9) { bo++; continue; } if (o.instanceColor) o.getColorAt(i, col); const x = new THREE.Mesh(g, vl(o.material, o.instanceColor ? col : null)); x.applyMatrix4(m4); out.add(x); } }
    else { const x = new THREE.Mesh(g, vl(o.material)); x.name = o.name; x.applyMatrix4(o.matrixWorld); out.add(x); } });
  return out; }
const chon = process.argv.slice(2), bc = [];
for (const [ten, d] of Object.entries(DANH_SACH)) { if (chon.length && !chon.includes(ten)) continue;
  try { const goc = await d.dung(); let g = gon(goc.group ?? goc); const box = new THREE.Box3().setFromObject(g); if (box.isEmpty() || !Number.isFinite(box.min.x + box.max.y)) throw Error('rỗng hoặc tọa độ hỏng'); const sz = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3());
    const k = d.dai ? d.dai / Math.max(sz.x, sz.y, sz.z) : 1, w = new THREE.Group(); w.name = ten; w.add(g); g.position.set(-c.x, d.giuCao ? 0 : -box.min.y, -c.z); w.scale.setScalar(k); if (d.xoay) w.rotation.y = d.xoay; w.updateMatrixWorld(true);
    let tri = 0, n = 0; g.traverse(o => { if (o.isMesh) { n++; tri += (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3; } });
    const buf = await new GLTFExporter().parseAsync(w, { binary: true, onlyVisible: true, maxTextureSize: 1024 }); fs.writeFileSync(path.join(OUT, ten + '.glb'), Buffer.from(buf));
    const r = { ten, ma: d.ma, nguon: d.nguon, met: [sz.x * k, sz.z * k, sz.y * k].map(v => +v.toFixed(1)), vat: n, tam_giac: Math.round(tri), mb: +(buf.byteLength / 1e6).toFixed(2) }; bc.push(r); console.log('OK ', JSON.stringify(r)); }
  catch (e) { bc.push({ ten, ma: d.ma, loi: String(e.message) }); console.log('LỖI', ten, e.stack?.split('\n').slice(0, 3).join(' | ')); } }
if (!chon.length) fs.writeFileSync(path.join(OUT, 'bao-cao.json'), JSON.stringify(bc, null, 1));
