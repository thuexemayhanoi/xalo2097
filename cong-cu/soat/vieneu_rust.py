"""Đọc lời thoại bằng VieNeu-TTS-Rust (CPU, có cảm xúc). Dùng: vieneu_rust.py setup [--model base|q8] | lines lines.json --out DIR [--model base|q8]

lines.json: [{"id": "SC25-B05-L02", "text": "...", "voice": "Thiện Minh", "emotion": "gian", "strength": 0.7, "slot": 6.67, "seed": 2026, "speed": 1.0}]
Chỉ id, text, voice là bắt buộc. Ra DIR/<id>.wav (48 kHz) và DIR/report.json.
"""
import argparse, hashlib, platform, re, shutil, sys, tarfile, tempfile, urllib.request, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import *

VERSION = "0.2.8"
URL = f"https://github.com/vuisme/VieNeu-TTS-Rust/releases/download/v{VERSION}/"
PACKS = {  # SHA-256 trong SHA256SUMS.txt của bản phát hành v0.2.8
    ("Linux", "x86_64"): ("vieneu-linux-x86_64.tar.gz", "1388cd14ff746dd03c66ecc4c476dfe82ece663bac98a085bf3e64e357c6e9b0"),
    ("Linux", "aarch64"): ("vieneu-linux-arm64.tar.gz", "8ef62e2daf77f5139ab1fd66a20347827ae634af3768cdca79c414889d80d241"),
    ("Darwin", "arm64"): ("vieneu-macos-arm64.tar.gz", "3b3bfd1f91216053a8e8fc42df4d4283537ec5fc56fd5cd152c68b287b3ba000"),
    ("Darwin", "x86_64"): ("vieneu-macos-x86_64.tar.gz", "8a7a3c345bd61aaf1d4e90129efab9a9d4277ab6084730c21cdac445d0b4fc89"),
    ("Windows", "AMD64"): ("vieneu-windows-x86_64.zip", "423584f9bcc2980082a29f7d098656a8e3cd611370a0b3bd26f3bf688db1f360"),
}
# vieneu tải model từ nhánh "main" của HuggingFace, không ghim được, nên kiểm SHA-256 của bản đã thử (30/12/2026).
MODELS = {
    "base": {"vieneu-tts-v3-turbo/update/model.safetensors": "119003a9e121760d1c3b9b50bd675bfde8d5f3de2b12641cf97a17d3883a5da7",
             "moss-audio-tokenizer-nano/model-00001-of-00001.safetensors": "34d9880d805eecb21bde975202b1c256dbd0eb98c8680b9d3aeffd2bc6ac2f67"},
    "q8": {"vieneu-tts-v3-turbo/gguf/vieneu-v3-turbo-q8_0.gguf": "a60569e5d7dd6f24cbb7bb2e7c472bb988ad19563a4e78f0cc67cc53fd189bb4"},
}
G2P = {"sea_g2p.bin": "4346e690d0711ebc5231e7a42c5c88aaf6e40377e894b4617c018fd81c6f4096"}
# 8 giọng repo Rust tự thêm, không có trong VieNeu-TTS gốc và không nêu nguồn: không dùng cho phim kiếm tiền.
BLOCKED = {"Bảo Trang", "Gia Huy", "Hà My", "Hữu Đức", "Kim Oanh", "Mai Chi", "Quang Minh", "Tiến Đạt"}
EMOTIONS = {"neutral", "vui", "buon", "gian", "gap_gap", "thi_tham", "ke_chuyen", "kinh_di", "trang_trong"}
HOME = Path(os.environ.get("VIENEU_RUST_HOME", Path.home() / ".cache/xalo2097" / f"vieneu-rust-{VERSION}"))
EXE = HOME / ("vieneu.exe" if os.name == "nt" else "vieneu")


def sha(p):
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def check_models(model):
    for rel, want in {**G2P, **MODELS[model]}.items():
        p = HOME / "models" / rel
        if not p.exists():
            die(f"chưa có model {model}: chạy setup --model {model}")
        if sha(p) != want:
            die(f"{p} khác bản đã thử. Tác giả có thể đã đổi model: thử lại, rồi mới sửa SHA-256 trong script")


def setup(a):
    if not EXE.exists():
        name, want = PACKS.get((platform.system(), platform.machine())) or die(f"chưa có gói cho {platform.system()} {platform.machine()}")
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / name
            urllib.request.urlretrieve(URL + name, f)
            if sha(f) != want:
                die(f"SHA-256 của {name} không khớp, không giải nén")
            if name.endswith(".zip"):
                zipfile.ZipFile(f).extractall(Path(t) / "x")
            else:
                tarfile.open(f).extractall(Path(t) / "x", filter="data")
            src = next((Path(t) / "x").rglob(EXE.name)).parent
            HOME.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(src, HOME, symlinks=True, dirs_exist_ok=True)
    subprocess.run([str(EXE), "download", "--model", a.model], check=True, stdout=subprocess.DEVNULL)
    check_models(a.model)
    print(f"Sẵn sàng: {EXE} (model {a.model})")


def lines(a):
    L = load_json(a.lines)
    presets = {v for v in load_json(HOME / "assets/voices_v3_turbo.json")["presets"]} if EXE.exists() else die("chưa cài: chạy setup")
    seen = set()
    for l in L:
        i = str(l.get("id", ""))
        if not re.fullmatch(r"[\w.-]+", i) or i in seen: die(f"id sai hoặc trùng: {i!r}")
        seen.add(i)
        if not str(l.get("text", "")).strip() or len(l["text"]) > 600: die(f"{i}: text phải có 1–600 ký tự")
        if l.get("voice") in BLOCKED: die(f"{i}: giọng {l['voice']} chưa rõ nguồn, không dùng")
        if l.get("voice") not in presets: die(f"{i}: không có giọng {l.get('voice')!r} (ghi tên có dấu, ví dụ Thiện Minh)")
        if l.get("emotion", "neutral") not in EMOTIONS: die(f"{i}: cảm xúc phải thuộc {sorted(EMOTIONS)}")
        if not 0 <= float(l.get("strength", .7)) <= 1: die(f"{i}: strength 0–1. Trên 1 giọng lệch khỏi nhân vật")
    check_models(a.model)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    R = Report("vieneu_rust"); rows = []
    with tempfile.TemporaryDirectory() as t:
        # Mỗi câu một request: gộp nhiều câu thì đổi một câu làm đổi luôn các câu sau.
        reqs = []
        for k, l in enumerate(L):
            (Path(t) / str(k)).mkdir()
            reqs.append({"id": str(k), "directory": str(Path(t) / str(k)), "scenes": [{
                "narration": l["text"], "voice": l["voice"], "emotion": l.get("emotion", "neutral"),
                "emotionStrength": float(l.get("strength", .7))}],
                "options": {"seed": int(l.get("seed", 2026)), "speed": float(l.get("speed", 1))}})
        p = subprocess.run([str(EXE), "worker", "--model", a.model], input="".join(json.dumps(r, ensure_ascii=False) + "\n" for r in reqs),
                           capture_output=True, text=True, encoding="utf-8")
        ev = [json.loads(x) for x in p.stdout.splitlines() if x.startswith("{")]
        for k, l in enumerate(L):
            mine = [e for e in ev if e.get("id") == str(k)]; w = Path(t) / str(k) / "scene-0.wav"
            err = next((e for e in mine if e["event"] == "error"), None)
            if err or not w.exists():
                R.err(f"{l['id']}: không đọc được. {err or p.stderr[-300:]}"); continue
            shutil.copy(w, out / f"{l['id']}.wav")
            tm = next(e for e in mine if e["event"] == "timing")
            rows.append({"id": l["id"], "voice": l["voice"], "emotion": l.get("emotion", "neutral"), "seconds": round(tm["seconds"], 2), "synth_s": round(tm["synthesisMs"] / 1000, 2)})
            if l.get("slot") and tm["seconds"] > l["slot"]: R.warn(f"{l['id']}: file dài {tm['seconds']:.2f}s, shot {l['slot']}s; cắt lặng đầu cuối rồi đo lại")
    tot = sum(r["seconds"] for r in rows)
    R.data = {"engine": f"VieNeu-TTS-Rust {VERSION}", "model": a.model, "lines": rows, "audio_s": round(tot, 1),
              "rtf": round(sum(r["synth_s"] for r in rows) / tot, 2) if tot else None, "note": "chạy cong-cu/quay/nghe_lai.py, rồi nghe lại cảm xúc và thanh điệu"}
    R.done(out / "report.json")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    p = s.add_parser("setup"); p.add_argument("--model", choices=MODELS, default="base"); p.set_defaults(f=setup)
    p = s.add_parser("lines"); p.add_argument("lines"); p.add_argument("--out", required=True); p.add_argument("--model", choices=MODELS, default="base"); p.set_defaults(f=lines)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
