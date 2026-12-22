// Vá phần trình duyệt còn thiếu để GLTFExporter chạy trong Node
import { createCanvas, ImageData as ID } from '@napi-rs/canvas';
const mk = (w = 300, h = 150) => { const c = createCanvas(w, h);
  c.toBlob = (cb, mime = 'image/png') => cb(new Blob([c.toBuffer(mime === 'image/jpeg' ? 'image/jpeg' : 'image/png')], { type: mime })); Object.defineProperty(c, 'data', { value: undefined }); c.style = {}; /* napi có hàm data() làm GLTFExporter hiểu nhầm là DataTexture */ c.addEventListener = () => {}; return c; };
globalThis.ImageData ??= ID;
globalThis.document ??= { createElement: t => t === 'canvas' ? mk() : { style: {}, addEventListener() {} }, createElementNS: (_, t) => t === 'canvas' ? mk() : { style: {}, addEventListener() {} } };
globalThis.window ??= globalThis; globalThis.self ??= globalThis;
globalThis.HTMLCanvasElement ??= mk(1, 1).constructor;
globalThis.FileReader ??= class { readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend?.(); this.onload?.(); }); }
  readAsDataURL(b) { b.arrayBuffer().then(r => { this.result = `data:${b.type};base64,` + Buffer.from(r).toString('base64'); this.onloadend?.(); this.onload?.(); }); } };
