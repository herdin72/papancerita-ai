# Pitch — PapanCerita AI

## Satu kalimat
PapanCerita AI mengubah ide satu kalimat menjadi paket produksi animasi
pendek Indonesia yang lengkap — hook, naskah, storyboard, prompt visual,
caption, dan QC — dalam hitungan detik, ditenagai Gemini API.

## Masalah
Kreator animasi/klip pendek Indonesia posting 2–4 video sehari di banyak
akun. Yang paling makan waktu bukan render, tapi tahap sebelum produksi:
mencari hook, menulis dialog yang natural, memecah adegan, menulis prompt
visual yang konsisten, caption, lalu QC. Satu video bisa 1–2 jam persiapan;
yang posting tiap hari akhirnya kehabisan ide atau asal posting.

## Solusi
Agen workflow satu pintu: kreator menulis ide ("kenapa garam dulu dipakai
jadi gaji"), memilih kategori/durasi/platform/nada, dan Gemini menyusun
paket produksinya sebagai JSON terstruktur yang langsung dirender jadi
kartu storyboard. Setiap adegan berisi dialog Indonesia, arahan kamera,
dan prompt visual bahasa Inggris siap tempel ke generator gambar/video
dengan gaya dan karakter yang konsisten. Terakhir agen memberi caption
dan checklist QC sebelum posting.

## Kenapa Gemini
- Bahasa Indonesia natural + pemahaman konteks kampung/analoginya kuat.
- Output JSON terstruktur (`responseMimeType: application/json`) membuat
  hasil agen langsung bisa dipakai UI/pipeline, bukan teks bebas.
- Free tier cukup untuk kreator kecil: biaya per paket produksi mendekati nol.

## Yang sudah jalan (prototipe)
- Web app lokal tanpa dependensi, mock mode deterministik untuk demo offline.
- Jalur Gemini API siap: key dari environment/secret, fallback mock otomatis
  bila API gagal — demo tidak pernah mati.
- Preset kategori nyata: edukasi kampung, animasi keluarga, fakta unik,
  horor ringan. Unduh hasil sebagai JSON/Markdown, salin prompt per adegan.

## Berikutnya
- Multi-agen sejati: penulis hook, penulis naskah, sutradara storyboard,
  dan QC sebagai panggilan Gemini terpisah yang saling mengoreksi.
- Ingatan karakter: character sheet konsisten lintas episode.
- Jadwal posting multi-akun + pengingat slot.
- Evaluasi hook dari performa video sebelumnya.

## Catatan jujur
Aplikasi hackathon sudah APPROVED (1 Jan 2027). Format submit final hanya
terlihat peserta approved setelah login; paket submit disiapkan di
SUBMISSION.md. Prototipe dibangun Rp0, tanpa wajah/data pribadi siapa pun.
