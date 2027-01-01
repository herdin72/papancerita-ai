#!/usr/bin/env python3
"""PapanCerita AI — Gemini New Year Hackathon prototype.

Agen workflow konten animasi pendek Indonesia:
ide 1 kalimat -> hook -> naskah dialog -> storyboard per adegan
(prompt visual siap tempel ke generator gambar/video) -> caption -> QC.

Jalan TANPA API key (mock mode deterministik). Kalau env GEMINI_API_KEY
terisi, pipeline yang sama memanggil Gemini API (free tier cukup untuk
prototipe teks ringan). Key hanya dibaca dari environment / secret store,
tidak pernah ditulis ke file atau dikirim ke browser.
"""
import json
import os
import re
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
PORT = int(os.environ.get("PORT", "8765"))
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")

SHEETS = {
    "Asep": {"name": "Asep", "look": "pria 30-an, kaos hijau, peci hitam, senyum lebar",
             "voice": "ceria, logat Sunda ringan"},
    "Siti": {"name": "Siti", "look": "wanita 20-an, hijab kuning, daster batik cokelat",
             "voice": "lembut, sabar, suka menganalogikan"},
    "Rina": {"name": "Rina", "look": "ibu 30-an, rambut sanggul, baju biru muda",
             "voice": "hangat, tegas sayang"},
    "Budi": {"name": "Budi", "look": "bapak 40-an, kemeja biru, celana cokelat",
             "voice": "kalem, humor kering"},
    "Aibou": {"name": "Aibou", "look": "anak perempuan 7 tahun, rambut bob, kaos merah",
              "voice": "polos, penasaran"},
    "Nara": {"name": "Nara", "look": "gadis 16 tahun, hoodie ungu, senter kecil",
             "voice": "berani, berbisik saat tegang"},
    "Bimo": {"name": "Bimo", "look": "pemuda 17 tahun, jaket denim, topi terbalik",
             "voice": "gugup lucu"},
}

CATEGORIES = {
    "edukasi": {"label": "Edukasi kampung", "cast": ["Asep", "Siti"],
                "setting": "teras rumah kampung, siang cerah"},
    "keluarga": {"label": "Animasi keluarga", "cast": ["Rina", "Budi", "Aibou"],
                 "setting": "dapur rumah sederhana, pagi hangat"},
    "fakta": {"label": "Fakta unik", "cast": ["Asep", "Siti"],
              "setting": "warung kopi kampung, sore santai"},
    "horor": {"label": "Horor ringan", "cast": ["Nara", "Bimo"],
              "setting": "jalan kampung sepi, malam berkabut tipis"},
}

# ---------------------------------------------------------------- mock engine
def _clean_idea(idea: str) -> str:
    idea = re.sub(r"\s+", " ", (idea or "").strip())
    return idea[:240] or "sebuah kejadian lucu di kampung"


def mock_generate(idea, category="edukasi", duration=45, platform="YouTube Shorts", tone="lucu"):
    cat = CATEGORIES.get(category, CATEGORIES["edukasi"])
    cast, setting = cat["cast"], cat["setting"]
    a, b = cast[0], cast[1]
    third = cast[2] if len(cast) > 2 else None
    topic = _clean_idea(idea)
    n_scenes = 4 if duration <= 30 else 5 if duration <= 45 else 6
    per = round(duration / n_scenes, 1)

    hook = f"\"{topic.capitalize()}... tapi kok endingnya begini?!\""
    beats = [
        ("Pembuka / hook", f"{a} menatap kamera, kaget.", f"{a}: \"Lho, {topic}? Kok bisa?!\"",
         "close-up wajah kaget, zoom cepat"),
        ("Masalah muncul", f"{b} datang membawa masalahnya.", f"{b}: \"Tenang, ini ada penjelasannya. Dengerin dulu.\"",
         "medium shot dua karakter"),
        ("Penjelasan inti", f"{b} menjelaskan dengan analogi kampung sederhana.",
         f"{b}: \"Bayangin aja kayak antre di warung. Yang sabar, yang dapat duluan.\"",
         "over-shoulder, papan tulis kecil"),
        ("Bukti / contoh", f"{a} mencoba sendiri dan berhasil.",
         f"{a}: \"Oh! Ternyata gampang. Kenapa nggak dari tadi?\"",
         "wide shot, gerakan komedi ringan"),
        ("Punchline", f"{third or b} memberi komentar penutup yang mengena.",
         f"{third or b}: \"Makanya, jangan panik dulu. Cek dulu, baru komentar.\"",
         "close-up senyum, freeze frame"),
        ("Penutup / CTA", "Semua karakter melambai ke kamera.",
         f"{a}: \"Besok kita bahas yang lebih aneh lagi. Jangan ketinggalan!\"",
         "wide shot, teks penutup muncul"),
    ][:n_scenes]

    scenes = []
    for i, (title, action, dialogue, camera) in enumerate(beats, 1):
        scenes.append({
            "scene": i,
            "title": title,
            "duration_sec": per,
            "setting": setting,
            "action": action,
            "dialogue": dialogue,
            "camera": camera,
            "visual_prompt_en": (
                f"2D chibi animation still, Indonesian village, {setting}, "
                + "; ".join(f"{SHEETS[c]['name']} ({SHEETS[c]['look']})" for c in cast)
                + f", same character design in every scene, {action} "
                f"{camera}, bright colors, clean line art, vertical 9:16, no text"
            ),
            "subtitle_id": dialogue.split(": ", 1)[-1].strip('"'),
        })

    return {
        "mode": "mock",
        "title": topic.capitalize()[:60],
        "category": cat["label"],
        "platform": platform,
        "duration_sec": duration,
        "tone": tone,
        "hook": hook,
        "logline": f"{a} dan {b} membongkar soal {topic} dengan analogi kampung yang gampang dicerna dalam {duration} detik.",
        "cast": cast,
        "character_sheet": [SHEETS[c] for c in cast],
        "scenes": scenes,
        "caption": f"{hook} 😱\n{topic.capitalize()} ternyata sesederhana itu. Simpan biar nggak lupa!",
        "hashtags": ["#animasiindonesia", "#edukasi", "#faktaunik", "#shorts"],
        "qc_checklist": [
            "Hook muncul di 2 detik pertama",
            "Dialog bahasa Indonesia sehari-hari, tidak kaku",
            "Desain karakter konsisten di semua adegan",
            "Subtitle terbaca di layar HP (maks 2 baris)",
            "Harga/angka yang disebut realistis dan dalam rupiah",
            "Tidak ada wajah/data pribadi orang asli",
            "Akun & jenis konten sesuai sebelum posting",
        ],
        "pipeline": ["Ide", "Hook", "Naskah", "Storyboard", "Caption", "QC"],
    }


# ---------------------------------------------------------------- Gemini path
GEMINI_PROMPT = """Kamu agen workflow konten animasi pendek Indonesia.
Buat paket produksi dari ide berikut. Balas HANYA JSON valid, tanpa markdown,
dengan skema persis:
{"title":str,"hook":str,"logline":str,"cast":[str],
 "character_sheet":[{"name":str,"look":str,"voice":str}],
 "scenes":[{"scene":int,"title":str,"duration_sec":number,"setting":str,
   "action":str,"dialogue":str,"camera":str,"visual_prompt_en":str,"subtitle_id":str}],
 "caption":str,"hashtags":[str],"qc_checklist":[str]}
Aturan: dialog Bahasa Indonesia natural; hook di adegan 1; jumlah adegan
menyesuaikan durasi (30dtk=4, 45dtk=5, 60dtk=6); visual_prompt_en bahasa
Inggris, gaya 2D chibi, vertikal 9:16, tanpa teks di gambar, sebutkan
ciri visual karakter dari character_sheet di tiap prompt agar konsisten; tanpa wajah
atau data pribadi orang asli.
Ide: {idea}
Kategori: {category} | Durasi: {duration} detik | Platform: {platform} | Nada: {tone}
"""


def gemini_generate(idea, category, duration, platform, tone):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return None
    url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
           f"{GEMINI_MODEL}:generateContent")
    body = json.dumps({
        "contents": [{"parts": [{"text": GEMINI_PROMPT.format(
            idea=_clean_idea(idea), category=category, duration=duration,
            platform=platform, tone=tone)}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.8},
    }).encode()
    req = urllib.request.Request(url, data=body, headers={
        "Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read())
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    out = json.loads(text)
    scenes = out.get("scenes") or []
    if not (out.get("title") and out.get("hook") and scenes
            and all(sc.get("dialogue") and sc.get("visual_prompt_en") for sc in scenes)):
        raise ValueError("output Gemini tidak sesuai skema")
    out.setdefault("character_sheet", [])
    out.setdefault("caption", out["hook"])
    out.setdefault("hashtags", ["#animasiindonesia", "#shorts"])
    out.setdefault("qc_checklist", ["Hook di 2 detik pertama",
                                    "Subtitle terbaca di HP",
                                    "Karakter konsisten antar adegan"])
    out.update({"mode": "gemini", "model": GEMINI_MODEL, "category": category,
                "platform": platform, "duration_sec": duration, "tone": tone,
                "pipeline": ["Ide", "Hook", "Naskah", "Storyboard", "Caption", "QC"]})
    return out


def generate(payload):
    idea = payload.get("idea", "")
    category = payload.get("category", "edukasi")
    duration = min(120, max(15, int(payload.get("duration", 45))))
    platform = payload.get("platform", "YouTube Shorts")
    tone = payload.get("tone", "lucu")
    if os.environ.get("GEMINI_API_KEY"):
        try:
            result = gemini_generate(idea, category, duration, platform, tone)
            if result:
                return result
        except Exception as exc:  # fallback jujur, demo tidak boleh mati
            result = mock_generate(idea, category, duration, platform, tone)
            result["note"] = f"Gemini API gagal ({type(exc).__name__}), menampilkan mock."
            return result
    return mock_generate(idea, category, duration, platform, tone)


# ---------------------------------------------------------------- HTTP server
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, body, ctype="application/json"):
        raw = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            return self._send(200, (STATIC / "index.html").read_bytes(), "text/html; charset=utf-8")
        if self.path == "/api/health":
            return self._send(200, json.dumps({
                "ok": True,
                "mode": "gemini" if os.environ.get("GEMINI_API_KEY") else "mock",
                "model": GEMINI_MODEL}))
        name = Path(self.path).name
        f = STATIC / name
        if f.is_file() and f.suffix in (".css", ".js"):
            ctype = "text/css" if f.suffix == ".css" else "text/javascript"
            return self._send(200, f.read_bytes(), ctype + "; charset=utf-8")
        return self._send(404, json.dumps({"error": "not found"}))

    def do_POST(self):
        if self.path != "/api/generate":
            return self._send(404, json.dumps({"error": "not found"}))
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length) or b"{}")
            result = generate(payload)
            return self._send(200, json.dumps(result, ensure_ascii=False))
        except Exception as exc:
            return self._send(400, json.dumps({"error": str(exc)}))


if __name__ == "__main__":
    import sys
    if "--mock-demo" in sys.argv:
        print(json.dumps(mock_generate(
            "kenapa garam dulu dipakai jadi gaji", "fakta", 45),
            ensure_ascii=False, indent=2))
    else:
        mode = "GEMINI" if os.environ.get("GEMINI_API_KEY") else "MOCK (tanpa key)"
        print(f"PapanCerita AI jalan di http://localhost:{PORT}  mode={mode}")
        ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
