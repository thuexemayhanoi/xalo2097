// Danh sách mô hình chuyển từ repo cũ. ma = món trong Excel dùng được làm nền V1. dai = chiều dài thật (m) khi nguồn không theo mét.
import fs from 'node:fs'; import * as THREE from 'three';
import { makeDumpTruck, makeFlatbedTruck } from './xaythenao3d/kit/truck.js'; import { makeTowerCrane, setCrane } from './xaythenao3d/kit/crane.js';
import { makeWorker, setWorkerPose } from './xaythenao3d/kit/worker.js'; import { makeScaffold } from './xaythenao3d/kit/scaffold.js'; import { makeTerrain } from './xaythenao3d/kit/terrain.js';
import cityBlocks from './xaythenao3d/props/city_blocks.js'; import ship from './xaythenao3d/props/ship.js'; import lineTraffic from './xaythenao3d/props/line_traffic.js'; import tbm from './xaythenao3d/props/tbm.js';
import buildTunnel from './xaythenao3d/builders/tunnel.js'; import buildBridge from './xaythenao3d/builders/bridge.js'; import buildLinear from './xaythenao3d/builders/linear.js'; import buildDam from './xaythenao3d/builders/dam.js';
import buildStation from './xaythenao3d/builders/station.js'; import buildCruise from './xaythenao3d/builders/cruiseship.js';
import { buildShipDraft } from './bian-daiduong/engine/draft-ships.js'; import { buildSetDraft } from './bian-daiduong/engine/draft-sets.js'; import { buildHumanDraft } from './bian-daiduong/engine/draft-humans.js'; import { buildPilotSupplement } from './bian-daiduong/engine/draft-pilot-supplements.js';
const X = 'xaythenao3d', B = 'bian-daiduong', J = id => JSON.parse(fs.readFileSync(new URL(`./bian-daiduong/assets/${id}.json`, import.meta.url))), P = Math.PI;
const ctx = { t: 1.2, progress: 1, dt: 0 }, up = a => { a.update?.({ ...ctx, building: a.building }); return a; };
const tau = (id, dai, ma) => ({ ma, nguon: `${B}/${id}`, dai: dai ?? J(id).length_m, dung: () => buildShipDraft(J(id)) });
const nguoi = (id, ma) => ({ ma, nguon: `${B}/${id}`, dai: 1.75, dung: () => { const a = buildHumanDraft(J(id)); a.update?.(1); return a; } });
const canh = (id, ma) => ({ ma, nguon: `${B}/${id}`, giuCao: true, dung: () => { const a = buildSetDraft(J(id)); a.update?.(1); return a; } });
const duong = { x0: -60, x1: 60, y: 0 }, xe = (kind, o) => up(Object.assign(lineTraffic({ building: { roadway: duong, track: { ...duong, z: [0] } }, kind, margin: 2, showFrom: 0, seed: 5, ...o })));
const tauHoa = (kind, cars) => { const r = { x0: -900, x1: 900, y: 0 }, b = { roadway: r, track: { ...r, z: [0] } }; let best = null, max = 0; // tìm thời điểm cả đoàn nằm trong đoạn ray
  for (let t = 0; t < 60; t += 2) { const a = lineTraffic({ building: b, kind, cars, margin: 2, showFrom: 0, speed: 22, seed: 5 }); a.update({ t, progress: 1, building: b }); let n = 0; const m = new THREE.Matrix4(); a.group.traverse(o => { if (o.isInstancedMesh) for (let i = 0; i < o.count; i++) { o.getMatrixAt(i, m); if (Math.abs(m.determinant()) > 1e-9) n++; } }); if (n > max) { max = n; best = a; } } if (best) best.group.visible = true; return best; };
const tho = (pose, ao) => { const w = makeWorker({ shirt: ao }); try { setWorkerPose(w, pose, .3); } catch {} return w; };
const bo = (g, ten) => { g.traverse(o => { if (ten(o)) o.visible = false; }); return g; };
export const DANH_SACH = {
  xe_ben: { ma: ['MAY-017', 'MAY-039'], nguon: X + '/kit/truck', dung: () => makeDumpTruck({ tilt: .25 }) },
  xe_san_phang: { ma: ['MAY-009', 'MAY-018', 'MAY-019', 'MAY-020', 'MAY-022'], nguon: X + '/kit/truck', dung: () => makeFlatbedTruck() },
  can_truc_thap: { ma: ['MAY-035', 'MAY-059'], nguon: X + '/kit/crane', dung: () => { const c = makeTowerCrane(); setCrane(c, { slewDeg: 20 }); return c; } },
  gian_giao: { ma: ['CANH-015', 'CANH-017', 'CANH-037'], nguon: X + '/kit/scaffold', dung: () => makeScaffold() },
  nguoi_dung: { ma: ['NGUOI-021', 'NGUOI-023', 'NGUOI-028'], nguon: X + '/kit/worker', dung: () => tho('stand', 0x55616b) },
  nguoi_keo: { ma: ['NGUOI-021', 'NGUOI-028'], nguon: X + '/kit/worker', dung: () => tho('pull', 0x7a5a3a) },
  dia_hinh_sa_mac: { ma: ['CANH-024', 'CANH-041'], nguon: X + '/kit/terrain', giuCao: true, dung: () => makeTerrain({ type: 'desert', size: 1200, segments: 120, flatRadius: 40 }) },
  dia_hinh_nui_da: { ma: ['CANH-011', 'CANH-038'], nguon: X + '/kit/terrain', giuCao: true, dung: () => makeTerrain({ type: 'rock', size: 1200, segments: 120, flatRadius: 30, seed: 8 }) },
  pho_cao_tang: { ma: ['CANH-004', 'CANH-005', 'CANH-018'], nguon: X + '/props/city_blocks', giuCao: true, dung: () => up(cityBlocks({ inner: 60, outer: 620, lit: .35, trees: false, heightScale: 1.5, seed: 9 })) },
  pho_can_ho: { ma: ['CANH-008', 'CANH-033'], nguon: X + '/props/city_blocks', giuCao: true, dung: () => up(cityBlocks({ inner: 60, outer: 460, style: 'residential', empty: true, trees: false, seed: 5 })) },
  pho_nha_thap: { ma: ['CANH-001', 'CANH-016', 'CANH-023'], nguon: X + '/props/city_blocks', giuCao: true, dung: () => up(cityBlocks({ inner: 30, outer: 260, cell: 70, road: 14, style: 'low', trees: false, seed: 7 })) },
  dong_xe_con: { ma: ['MAY-021', 'DAOCU-093', 'DAOCU-094'], nguon: X + '/props/line_traffic', xoay: -P / 2, dung: () => xe('cars', { lanes: [-1.8, 1.8], perLane: 5 }) },
  tau_cao_toc: { ma: ['MAY-068', 'CANH-030'], nguon: X + '/props/line_traffic', xoay: -P / 2, dung: () => tauHoa('hsr', 4) },
  tau_hoa_cu: { ma: ['MAY-064', 'MAY-065'], nguon: X + '/props/line_traffic', xoay: -P / 2, dung: () => tauHoa('old', 4) },
  may_dao_ham: { ma: ['MAY-057'], nguon: X + '/props/tbm', xoay: -P / 2, dung: () => { const b = buildTunnel({ L: 200, D: 60, bottom: -40, surface: 0, bores: [{ id: 'a', R: 3.4, y: -20, z: 0, lining: { lag: 9 }, drives: [{ from: -60, to: 60, start: 0, end: 1 }] }] }); const t = tbm({ building: b, bore: 'a', drive: 0, backup: 24, conveyor: false }); t.update?.({ t: 1, progress: .5, building: b }); return t; } },
  cau_can: { ma: ['CANH-006', 'CANH-008', 'CANH-027'], nguon: X + '/builders/bridge', dung: () => buildBridge({ type: 'boxgirder', spans: [40, 60, 60, 40], deckY: 14, width: 24, lanes: 6, ground: [[-400, 0], [400, 0]] }) },
  duong_sat_tren_cao: { ma: ['CANH-027'], nguon: X + '/builders/linear', giuCao: true, dung: () => buildLinear({ kind: 'hsr', length: 400, sections: [{ kind: 'viaduct', len: 400, height: 12 }] }) },
  xa_lo_tren_cao: { ma: ['CANH-006', 'CANH-010', 'CANH-019'], nguon: X + '/builders/linear', giuCao: true, dung: () => buildLinear({ kind: 'expressway', lanes: 8, length: 400, sections: [{ kind: 'viaduct', len: 400, height: 9 }] }) },
  dap_thuy_dien: { ma: ['CANH-014', 'CANH-033'], nguon: X + '/builders/dam', dung: () => buildDam({ type: 'gravity', length: 420, height: 70, crestWidth: 10, baseWidth: 52, riverWidth: 220, spillway: { x0: -60, x1: 60, drop: 10, piers: 6 } }) },
  tau_hang: { ma: ['CANH-026', 'MAY-063'], nguon: X + '/props/ship', xoay: -P / 2, dung: () => up(ship({ kind: 'cargo' })) },
  tau_keo: { ma: ['MAY-038'], nguon: X + '/props/ship', xoay: -P / 2, dung: () => up(ship({ kind: 'tug' })) },
  tau_cau: { ma: ['MAY-066', 'CANH-035'], nguon: X + '/props/ship', xoay: -P / 2, dung: () => up(ship({ kind: 'craneship' })) },
  xa_lan: { ma: ['CANH-026', 'CANH-035'], nguon: X + '/props/ship', xoay: -P / 2, dung: () => up(ship({ kind: 'barge' })) },
  tau_trong_u_kho: { ma: ['CANH-015'], nguon: X + '/builders/cruiseship', dung: () => { const c = buildCruise({ length: 180, beam: 28, hullH: 16, decks: 4 }); c.setProgress(.55); return c; } },
  tram_vu_tru: { ma: ['MAY-075', 'DAOCU-148'], nguon: X + '/builders/station', dung: () => { const s = buildStation({}); bo(s.group, o => o.isMesh && o.geometry?.parameters?.radius > 1000); return s; } },
  chien_ham: tau('PT026', 120, ['MAY-063']), tau_nghien_cuu: tau('PT014', null, ['CANH-026', 'CANH-035']), robot_lan: tau('PT012', null, ['MAY-051']), tau_lan: tau('PT013', null, ['MAY-072']), phao_song_am: tau('PT017', null, ['DAOCU-138']), mo_neo_la_ban: tau('PT025', null, ['DAOCU-071', 'DAOCU-106']), bo_do_lan_cung: tau('PT016', 2.2, ['DAOCU-144', 'NGUOI-019']),
  tho_lan: nguoi('NG001', ['NGUOI-019']), ky_thuat_vien: nguoi('NG002', ['NGUOI-029', 'NGUOI-009']), nguoi_ao_lien_quan: nguoi('NG006', ['NGUOI-004', 'NGUOI-029']), thuy_thu: nguoi('NG008', ['NGUOI-027']),
  bien_bang: canh('BC019', ['CANH-012', 'VL-038']), bien_bao: canh('BC020', ['CANH-028', 'KX-021']), nui_ngam: canh('BC025', ['CANH-011', 'CANH-038']),
  ghenh_da_ven_bien: { ma: ['CANH-034', 'CANH-036'], nguon: B + '/XP002', giuCao: true, dung: () => { const a = buildPilotSupplement(J('XP002')); a.update?.(1); return a; } },
};
