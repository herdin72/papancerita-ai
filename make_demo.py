#!/usr/bin/env python3
"""Render video demo PapanCerita AI (slide dari output mock asli + VO + subtitle EN).

Butuh: Pillow, ffmpeg, edge-tts (pip install edge-tts) untuk voice-over
Bahasa Indonesia. Tanpa edge-tts, video tetap jadi dengan musik + subtitle.
Output: demo/papancerita-demo.mp4 + subtitle .srt (EN & ID).
"""
import json
import subprocess
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from app import mock_generate  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "demo"
OUT.mkdir(exist_ok=True)
W, H = 1280, 720
BG, CARD, INK, MUT, ACC, GRN = "#101418", "#1a2129", "#eef2f5", "#9fb2c3", "#f5b301", "#9fd3a8"
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
def font(size, bold=False):
    return ImageFont.truetype(F % ("-Bold" if bold else ""), size)

data = mock_generate("kenapa garam dulu dipakai jadi gaji", "fakta", 45)
horor = mock_generate("kentongan ronda bunyi sendiri tengah malam", "horor", 45)

def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if draw.textlength(cur + " " + w, font=fnt) <= width:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def slide(title, body_lines, sub_en, accent=ACC):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=accent)
    d.text((64, 48), "PapanCerita AI", font=font(30, True), fill=MUT)
    y = 120
    for line in wrap(d, title, font(52, True), W - 128):
        d.text((64, y), line, font=font(52, True), fill=INK); y += 64
    y += 18
    for text, size, color, bold in body_lines:
        for line in wrap(d, text, font(size, bold), W - 160):
            d.text((80, y), line, font=font(size, bold), fill=color); y += size + 12
        y += 10
    # subtitle Inggris terbakar
    d.rectangle([0, H - 92, W, H], fill="#000000")
    lines = wrap(d, sub_en, font(30, True), W - 160)
    sy = H - 92 + (92 - len(lines) * 38) // 2
    for line in lines:
        tw = d.textlength(line, font=font(30, True))
        d.text(((W - tw) / 2, sy), line, font=font(30, True), fill="#ffffff"); sy += 38
    return img

sc = data["scenes"]
SLIDES = [
    ("Posting animasi tiap hari itu berat.",
     [("Bukan rendernya — persiapannya: hook, naskah, storyboard, caption, QC.", 34, MUT, False),
      ("Satu video bisa makan 1–2 jam sebelum produksi dimulai.", 34, MUT, False)],
     "Posting animation every day is hard. Not the rendering — the preparation.",
     "Posting animasi tiap hari itu berat. Bukan rendernya, tapi persiapannya. "
     "Hook, naskah, storyboard, caption, sampai QC."),
    ("Cukup satu kalimat ide.",
     [("Ide: “kenapa garam dulu dipakai jadi gaji”", 38, ACC, True),
      ("Kategori: Fakta unik · Durasi: 45 detik · YouTube Shorts · Nada: lucu", 30, MUT, False),
      ("[ Buat paket produksi ]", 34, GRN, True)],
     "Meet PapanCerita AI. One sentence of an idea is enough.",
     "Kenalin PapanCerita AI. Cukup satu kalimat ide, pilih kategori dan durasi, lalu klik tombolnya."),
    ("Agen Gemini menyusun semuanya.",
     [("Ide  →  Hook  →  Naskah  →  Storyboard  →  Caption  →  QC", 36, ACC, True),
      (f"Hook: {data['hook']}", 32, INK, False),
      ("Output JSON terstruktur dari Gemini API, langsung jadi kartu storyboard.", 30, MUT, False)],
     "The Gemini agent builds the hook, script, storyboard, caption and QC.",
     "Agen Gemini menyusun hook, naskah, storyboard, caption, sampai QC. "
     "Hasilnya JSON terstruktur, langsung jadi kartu storyboard."),
    ("Tiap adegan siap diproduksi.",
     [(f"Adegan 1 · {sc[0]['title']} · {sc[0]['duration_sec']} dtk", 32, ACC, True),
      (sc[0]["dialogue"], 34, INK, False),
      (f"Kamera: {sc[0]['camera']}", 28, MUT, False),
      (f"Adegan 3 · {sc[2]['title']}", 32, ACC, True),
      (sc[2]["dialogue"], 34, INK, False)],
     "Every scene has natural Indonesian dialogue and camera direction.",
     "Tiap adegan ada dialog Indonesia yang natural, arahan kamera, dan durasi yang pas."),
    ("Prompt visual siap tempel.",
     [(sc[0]["visual_prompt_en"][:230] + "…", 27, GRN, False),
      ("Character sheet membuat Asep & Siti konsisten di semua adegan.", 30, MUT, False),
      ("[ Salin prompt visual ]   [ Salin semua prompt ]", 30, ACC, True)],
     "Copy-ready visual prompts, with consistent characters in every scene.",
     "Prompt visual bahasa Inggris siap tempel ke generator gambar, "
     "karakternya konsisten berkat character sheet."),
    ("Caption + QC juga jadi.",
     [(data["caption"].replace("\n", " "), 32, INK, False),
      (" ".join(data["hashtags"]), 30, ACC, False),
      ("QC: hook 2 detik pertama ✓ · subtitle terbaca di HP ✓ · akun & jenis konten ✓", 28, MUT, False),
      ("Unduh JSON / Markdown untuk pipeline produksi.", 28, MUT, False)],
     "Caption, hashtags and a QC checklist — then just produce and post.",
     "Caption, hashtag, dan checklist QC juga jadi. Tinggal produksi dan posting."),
    ("Ganti kategori, hasil menyesuaikan.",
     [(f"Ide baru: “kentongan ronda bunyi sendiri tengah malam”", 34, ACC, True),
      (f"Hook: {horor['hook']}", 32, INK, False),
      ("Edukasi kampung · animasi keluarga · fakta unik · horor ringan", 30, MUT, False)],
     "Switch category and the whole package adapts in seconds.",
     "Ganti kategori ke horor ringan, seluruh paket menyesuaikan. "
     "Dari ide ke storyboard, hitungan detik."),
    ("PapanCerita AI",
     [("Biar kreator kecil Indonesia bisa posting tiap hari tanpa kehabisan tenaga.", 36, INK, False),
      ("Dibangun dengan Gemini API · mode mock gratis untuk demo offline", 30, MUT, False),
      ("Gemini New Year Virtual Hackathon — Google DeepMind × Cerebral Valley", 28, ACC, True)],
     "PapanCerita AI — built with the Gemini API.",
     "PapanCerita AI, biar kreator kecil Indonesia bisa posting tiap hari "
     "tanpa kehabisan tenaga. Dibangun dengan Gemini API."),
]

def tts(text, path):
    """Voice-over Indonesia: gTTS, fallback edge-tts, fallback tanpa VO."""
    try:
        sys.path.insert(0, "/tmp/tts")
        from gtts import gTTS
        gTTS(text, lang="id").save(str(path))
        if path.exists() and path.stat().st_size > 1000:
            return True
    except Exception as e:
        print("gTTS gagal, coba edge-tts:", e)
    try:
        subprocess.run([sys.executable, "-m", "edge_tts", "--voice", "id-ID-GadisNeural",
                        "--rate=+8%", "--text", text, "--write-media", str(path)],
                       check=True, capture_output=True, timeout=120,
                       env={"PYTHONPATH": "/tmp/tts", "PATH": "/usr/bin:/bin:/usr/local/bin"})
        return path.exists() and path.stat().st_size > 1000
    except Exception as e:
        print("TTS gagal, lanjut tanpa VO:", e)
        return False

def dur(path):
    out = subprocess.check_output(["ffprobe", "-v", "quiet", "-show_entries",
        "format=duration", "-of", "csv=p=0", str(path)])
    return float(out)

def srt_time(t):
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")

segments, t = [], 0.0
for i, (title, body, sub_en, vo) in enumerate(SLIDES):
    png = OUT / f"slide-{i}.png"
    slide(title, body, sub_en).save(png)
    mp3 = OUT / f"vo-{i}.mp3"
    if tts(vo, mp3):
        d = dur(mp3) + 0.7
    else:
        mp3, d = None, max(6.0, len(vo) / 13)
    segments.append((png, mp3, d, sub_en, vo, t))
    t += d
    print(f"slide {i}: {d:.1f}s")

# musik latar lembut (sine pad) di bawah VO
total = t
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
    "-i", f"sine=frequency=220:duration={total}", "-f", "lavfi",
    "-i", f"sine=frequency=330:duration={total}", "-filter_complex",
    "[0][1]amix=inputs=2,volume=0.04,afade=t=out:st=%f:d=2" % max(0, total - 2),
    str(OUT / "music.wav")], check=True)

inputs, fc = [], []
for i, (png, mp3, d, *_rest) in enumerate(segments):
    inputs += ["-loop", "1", "-t", f"{d:.2f}", "-i", str(png)]
n = len(segments)
fc.append("".join(f"[{i}:v]" for i in range(n)) + f"concat=n={n}:v=1:a=0,fps=30[v]")
audio_parts = []
for i, (png, mp3, d, *_rest) in enumerate(segments):
    if mp3:
        inputs += ["-i", str(mp3)]
        idx = n + len(audio_parts)
        fc.append(f"[{idx}:a]adelay={int(segments[i][5]*1000)}|{int(segments[i][5]*1000)},"
                  f"apad=whole_dur={total:.2f}[a{i}]")
        audio_parts.append(f"[a{i}]")
inputs += ["-i", str(OUT / "music.wav")]
music_idx = n + len(audio_parts)
fc.append(f"[{music_idx}:a]apad=whole_dur={total:.2f}[mus]")
mix = "".join(audio_parts) + "[mus]"
fc.append(f"{mix}amix=inputs={len(audio_parts)+1}:duration=first:normalize=0[a]")

subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc),
    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-shortest", str(OUT / "papancerita-demo.mp4")], check=True)

for name, idx in (("en", 3), ("id", 4)):
    with open(OUT / f"papancerita-demo.{name}.srt", "w") as f:
        for i, seg in enumerate(segments, 1):
            f.write(f"{i}\n{srt_time(seg[5])} --> {srt_time(seg[5] + seg[2])}\n{seg[idx]}\n\n")
print(f"OK demo {total:.1f} detik -> {OUT/'papancerita-demo.mp4'}")
