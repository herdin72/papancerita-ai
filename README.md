# PapanCerita AI — Gemini New Year Hackathon

**Ide satu kalimat → paket produksi animasi pendek Indonesia yang siap dibuat.**
Untuk kreator animasi/klip Indonesia yang tiap hari harus posting tapi kehabisan
waktu di tahap ide → naskah → storyboard → caption → QC.

- Event: Gemini New Year Virtual Hackathon (Google DeepMind × Cerebral Valley)
- Deadline submit: **11 Jan 2027 14.59 WIB** · aplikasi Herdin: **APPROVED** 1 Jan 2027 (jangan daftar ulang)
- Hadiah total US$50.000 · tiket US$0 · wajib membangun dengan **Gemini API**
- Biaya prototipe: **Rp0** (mock mode / Gemini API free tier)

## Cara jalan (tanpa API key)

```bash
cd ~/workspace/gemini-hackathon-2027
python3 app.py            # buka http://localhost:8765
python3 app.py --mock-demo  # contoh output JSON di terminal
```

Tidak ada dependensi: Python 3 standar saja. Mock mode deterministik,
demo tidak akan mati gara-gara jaringan/kuota.

## Colok Gemini API (nanti, lewat secret)

Key **tidak pernah** ditulis ke file repo atau ditempel di chat. Simpan di
secret store / environment saat menjalankan:

```bash
GEMINI_MODEL=gemini-3.5-flash-lite python3 app.py  # GEMINI_API_KEY diisi dari secret store
```

- Model default `gemini-3.5-flash-lite` (cek ketersediaan free tier terbaru di
  AI Studio sebelum submit; ganti lewat env `GEMINI_MODEL` bila perlu).
- Kalau API gagal/kuota habis, app otomatis fallback ke mock dan menampilkan
  catatan jujur di UI — demo tetap jalan.
- `.env.example` hanya berisi nama variabel, bukan nilai.

## Yang dihasilkan agen

1. **Hook** 2 detik pertama + logline
2. **Naskah dialog** Bahasa Indonesia natural per adegan
3. **Storyboard**: setting, aksi, kamera, durasi per adegan
4. **Prompt visual bahasa Inggris** siap tempel ke generator gambar/video,
   gaya 2D chibi konsisten, vertikal 9:16
5. **Caption + hashtag** per platform
6. **Checklist QC** sebelum posting (hook, subtitle HP, konsistensi karakter,
   akun & jenis konten)

Preset kategori mengikuti workflow nyata kreator: edukasi kampung
(Asep & Siti), animasi keluarga (Rina, Budi, Aibou), fakta unik, horor ringan.
Tanpa wajah/data pribadi orang asli.

## English summary (for judges)

**PapanCerita AI** turns one sentence of an idea into a complete
production package for an Indonesian short animation: a 2-second hook,
natural Indonesian dialogue, a scene-by-scene storyboard with camera
direction, copy-ready English visual prompts (consistent characters via
a character sheet), caption + hashtags, and a pre-posting QC checklist.
Powered by the Gemini API with structured JSON output; runs free in a
deterministic mock mode for offline demos and falls back honestly if the
API is unavailable. Run it: `python3 app.py` → http://localhost:8765.
Demo video: `demo/papancerita-demo.mp4` (81s, Indonesian VO, burned-in
English subtitles). Submission text: `SUBMISSION.md`.
Live app: https://papancerita-ai.aibou72.workers.dev (Cloudflare Worker,
`cloudflare/worker.js`; mock mode until the `GEMINI_API_KEY` Worker
secret is set, then every generation calls the Gemini API at runtime).

## Struktur

```
app.py            server + mock engine + klien Gemini API (stdlib saja)
static/           UI satu halaman (HTML/CSS/JS)
PITCH.md          pitch 1 halaman untuk form submit
DEMO_SCRIPT.md    naskah demo video 60–90 detik
demo/             video demo 81 dtk + subtitle EN/ID
SUBMISSION.md     teks paket submit siap tempel
make_demo.py      render ulang video demo
samples/          contoh output mock
tests/            tes mock engine
```

## Tes

```bash
python3 -m pytest tests/ -q   # atau: python3 tests/test_mock.py
```
