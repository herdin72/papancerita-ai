# Paket Submit — PapanCerita AI (format resmi Participant Guide)

Status: aplikasi Herdin **APPROVED**. Deadline **11 Jan 2027 14:59 WIB**
(10 Jan 23:59 PT). Semua materi Inggris / subtitle Inggris. Solo.
Indonesia tidak termasuk wilayah terlarang (Italy, Quebec, Crimea, Cuba,
Iran, Syria, North Korea, Sudan, Belarus, Russia, wilayah sanksi AS).

## 1. Project title & one-line pitch (maks 150 karakter — ini 140)

PapanCerita AI: one idea sentence becomes an Indonesian short-animation production package — hook, script, storyboard, prompts, caption, QC.

## 2. Project description (English, for judges)

Indonesian short-form animation creators post 2–4 videos a day across
several accounts. The bottleneck is not rendering, it is preparation:
finding a hook, writing natural Indonesian dialogue, breaking scenes,
writing consistent visual prompts, captions, and QC. One video can take
1–2 hours of prep; daily creators burn out or post whatever.

PapanCerita AI is a one-door workflow agent. The creator types one
sentence ("why was salt once used as salary?"), picks a category
(village education, family animation, fun facts, light horror), duration,
platform and tone. Gemini returns a structured JSON production package:
a 2-second hook, a logline, a character sheet that keeps the cast
consistent across scenes, per-scene Indonesian dialogue with camera
direction, copy-ready English visual prompts for image/video generators
(2D chibi, vertical 9:16), caption + hashtags, and a pre-posting QC
checklist. Results download as JSON/Markdown for the production pipeline.

Built entirely during the hackathon window (Dec 31 – Jan 10) as a
dependency-free app: Python locally, and a single-file Cloudflare Worker
for the public live URL. It runs in a deterministic mock mode for offline
demos and switches to the Gemini API when a key is provided via
environment/secret; if the API fails it falls back to mock with an honest
note in the UI, so the demo never dies. No real faces or personal data
are used.

## 3. Live working app URL (publik, tanpa paywall)

https://papancerita-ai.aibou72.workers.dev

Health check: https://papancerita-ai.aibou72.workers.dev/api/health
Deploy 1 Jan 2027 di Cloudflare Workers akun Herdin, gratis tanpa kartu.
**Catatan jujur (1 Jan 2027):** live app masih mode mock karena secret
`GEMINI_API_KEY` belum dipasang di Worker. Key Gemini Herdin tersimpan
di Secure Vault (connector custom.gemini) dan terbukti hidup lewat
connector (HTTP 200, model `gemini-3.5-flash-lite`), tetapi nilai key
tidak pernah bisa dibaca keluar dari vault, jadi Muse tidak bisa
memindahkannya ke Cloudflare. Herdin perlu memasang key yang sama
langsung di dashboard Cloudflare (Workers → papancerita-ai → Settings
→ Variables and Secrets → Add secret `GEMINI_API_KEY`), tanpa lewat
chat. Aturan resmi: proyek yang gagal verifikasi Gemini API
didiskualifikasi, jadi secret itu WAJIB dipasang dan dites 1× generate
mode Gemini (health = `mode: gemini`) sebelum submit final.

## 4. Public GitHub repository

https://github.com/herdin72/papancerita-ai

Sudah terbit publik 1 Jan 2027, isi bersih tanpa key/secret.

## 5. Demo video 1–2 menit (publik)

https://youtu.be/xPpNhquEA2c

Sudah publik 1 Jan 2027 di channel kampanye @herdinmursyidan4738
(bukan @aibou_72). Durasi 81 detik, 1280×720, VO Bahasa Indonesia,
subtitle Inggris terbakar (memenuhi syarat English / subtitled in
English). File lokal: `demo/papancerita-demo.mp4` + subtitle
`demo/papancerita-demo.en.srt` / `.id.srt`.

## 6. How you used the Gemini API and Google tools (150–300 kata)

PapanCerita AI calls the Gemini API at runtime on every generation.
When a creator submits one idea sentence, the server builds a strict
production prompt and calls `generateContent` on `gemini-3.5-flash-lite`
(configurable via `GEMINI_MODEL`) with
`responseMimeType: application/json`, so Gemini returns a structured
package instead of free text: a two-second hook, logline, character
sheet, scene-by-scene Indonesian dialogue with camera direction,
copy-ready English visual prompts, caption, hashtags, and a QC
checklist. The server validates the JSON schema before rendering it as
storyboard cards, and every visual prompt repeats the character-sheet
traits so the cast stays consistent across scenes — the hardest part of
short-animation production. We chose Gemini for three reasons: natural
Bahasa Indonesia with local village analogies that small creators
actually speak, reliable structured JSON output the UI can render
directly, and a free tier in Google AI Studio that keeps the cost per
production package near zero. The API key is read only from an
environment variable or Cloudflare Worker secret, never committed and
never sent to the browser. For resilience, the same pipeline includes
a deterministic mock mode for offline demos; if the API is unavailable
the app falls back to mock and says so honestly in the UI. The public
live app runs as a single-file Cloudflare Worker; the identical logic
also runs locally as a dependency-free Python server. No third-party
starter code or pre-existing project was reused; everything was built
during the hackathon window.

_(Hitungan kata paragraf di atas: 236 kata, di dalam syarat 150–300.)_

## 7. Team members

Solo — Herdin Mursyidan (Indonesia), handle aibou_72.

## 8. Eligibility and Official Rules confirmation

Centang di form saat submit: solo, usia dewasa, Indonesia (bukan wilayah
terlarang), karya baru dibangun selama hackathon, repo + live app publik
tanpa paywall, demo hanya menampilkan fitur yang dibangun selama acara.

## Checklist sebelum klik submit

- [x] Live app URL publik jalan (Cloudflare Workers, gratis)
- [ ] Herdin pasang secret `GEMINI_API_KEY` di dashboard Cloudflare
      (key vault tidak bisa dibaca keluar oleh Muse), lalu Muse tes
      generate mode Gemini asli sampai health = gemini
- [x] Repo publik https://github.com/herdin72/papancerita-ai terbit
- [x] Video demo 81 detik publik: https://youtu.be/xPpNhquEA2c
- [ ] Tempel pitch/deskripsi/penjelasan Gemini di atas ke form
- [ ] Submit sebelum 11 Jan 2027 14:59 WIB, simpan bukti konfirmasi
