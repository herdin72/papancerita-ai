#!/usr/bin/env python3
"""Build single-file Cloudflare Worker from static/ assets. No secrets embedded."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
html = (ROOT/"static/index.html").read_text()
css = (ROOT/"static/style.css").read_text()
js = (ROOT/"static/app.js").read_text()
html = html.replace('<link rel="stylesheet" href="/style.css">', f"<style>{css}</style>")
html = html.replace('<script src="/app.js"></script>', f"<script>{js}</script>")

worker = r'''
const HTML = __HTML__;
const SHEETS = {
 Asep:{name:"Asep",look:"pria 30-an, kaos hijau, peci hitam, senyum lebar",voice:"ceria, logat Sunda ringan"},
 Siti:{name:"Siti",look:"wanita 20-an, hijab kuning, daster batik cokelat",voice:"lembut, sabar, suka menganalogikan"},
 Rina:{name:"Rina",look:"ibu 30-an, rambut sanggul, baju biru muda",voice:"hangat, tegas sayang"},
 Budi:{name:"Budi",look:"bapak 40-an, kemeja biru, celana cokelat",voice:"kalem, humor kering"},
 Aibou:{name:"Aibou",look:"anak perempuan 7 tahun, rambut bob, kaos merah",voice:"polos, penasaran"},
 Nara:{name:"Nara",look:"gadis 16 tahun, hoodie ungu, senter kecil",voice:"berani, berbisik saat tegang"},
 Bimo:{name:"Bimo",look:"pemuda 17 tahun, jaket denim, topi terbalik",voice:"gugup lucu"}};
const CATS = {
 edukasi:{label:"Edukasi kampung",cast:["Asep","Siti"],setting:"teras rumah kampung, siang cerah"},
 keluarga:{label:"Animasi keluarga",cast:["Rina","Budi","Aibou"],setting:"dapur rumah sederhana, pagi hangat"},
 fakta:{label:"Fakta unik",cast:["Asep","Siti"],setting:"warung kopi kampung, sore santai"},
 horor:{label:"Horor ringan",cast:["Nara","Bimo"],setting:"jalan kampung sepi, malam berkabut tipis"}};
const clean = s => String(s||"").replace(/\s+/g," ").trim().slice(0,240) || "sebuah kejadian lucu di kampung";
const cap = s => s.charAt(0).toUpperCase()+s.slice(1);
function mock(p){
 const cat=CATS[p.category]||CATS.edukasi, cast=cat.cast, a=cast[0], b=cast[1], third=cast[2]||b;
 const topic=clean(p.idea), dur=Math.min(120,Math.max(15,+p.duration||45));
 const n=dur<=30?4:dur<=45?5:6, per=Math.round(dur/n*10)/10;
 const hook=`"${cap(topic)}... tapi kok endingnya begini?!"`;
 const beats=[
  ["Pembuka / hook",`${a} menatap kamera, kaget.`,`${a}: "Lho, ${topic}? Kok bisa?!"`,"close-up wajah kaget, zoom cepat"],
  ["Masalah muncul",`${b} datang membawa masalahnya.`,`${b}: "Tenang, ini ada penjelasannya. Dengerin dulu."`,"medium shot dua karakter"],
  ["Penjelasan inti",`${b} menjelaskan dengan analogi kampung sederhana.`,`${b}: "Bayangin aja kayak antre di warung. Yang sabar, yang dapat duluan."`,"over-shoulder, papan tulis kecil"],
  ["Bukti / contoh",`${a} mencoba sendiri dan berhasil.`,`${a}: "Oh! Ternyata gampang. Kenapa nggak dari tadi?"`,"wide shot, gerakan komedi ringan"],
  ["Punchline",`${third} memberi komentar penutup yang mengena.`,`${third}: "Makanya, jangan panik dulu. Cek dulu, baru komentar."`,"close-up senyum, freeze frame"],
  ["Penutup / CTA","Semua karakter melambai ke kamera.",`${a}: "Besok kita bahas yang lebih aneh lagi. Jangan ketinggalan!"`,"wide shot, teks penutup muncul"]
 ].slice(0,n);
 const scenes=beats.map((x,i)=>({scene:i+1,title:x[0],duration_sec:per,setting:cat.setting,action:x[1],dialogue:x[2],camera:x[3],
  visual_prompt_en:`2D chibi animation still, Indonesian village, ${cat.setting}, `+cast.map(c=>`${SHEETS[c].name} (${SHEETS[c].look})`).join("; ")+`, same character design in every scene, ${x[1]} ${x[3]}, bright colors, clean line art, vertical 9:16, no text`,
  subtitle_id:x[2].split(": ").slice(1).join(": ").replace(/^"|"$/g,"")}));
 return {mode:"mock",title:cap(topic).slice(0,60),category:cat.label,platform:p.platform||"YouTube Shorts",duration_sec:dur,tone:p.tone||"lucu",hook,
  logline:`${a} dan ${b} membongkar soal ${topic} dengan analogi kampung yang gampang dicerna dalam ${dur} detik.`,
  cast,character_sheet:cast.map(c=>SHEETS[c]),scenes,
  caption:`${hook} 😱\n${cap(topic)} ternyata sesederhana itu. Simpan biar nggak lupa!`,
  hashtags:["#animasiindonesia","#edukasi","#faktaunik","#shorts"],
  qc_checklist:["Hook muncul di 2 detik pertama","Dialog bahasa Indonesia sehari-hari, tidak kaku","Desain karakter konsisten di semua adegan","Subtitle terbaca di layar HP (maks 2 baris)","Harga/angka yang disebut realistis dan dalam rupiah","Tidak ada wajah/data pribadi orang asli","Akun & jenis konten sesuai sebelum posting"],
  pipeline:["Ide","Hook","Naskah","Storyboard","Caption","QC"]};
}
async function gemini(p, env){
 const model = env.GEMINI_MODEL || "gemini-3.5-flash-lite";
 const prompt = `Kamu agen workflow konten animasi pendek Indonesia. Buat paket produksi dari ide berikut. Balas HANYA JSON valid, tanpa markdown, skema persis: {"title":str,"hook":str,"logline":str,"cast":[str],"character_sheet":[{"name":str,"look":str,"voice":str}],"scenes":[{"scene":int,"title":str,"duration_sec":number,"setting":str,"action":str,"dialogue":str,"camera":str,"visual_prompt_en":str,"subtitle_id":str}],"caption":str,"hashtags":[str],"qc_checklist":[str]} Aturan: dialog Bahasa Indonesia natural; hook adegan 1; adegan 30dtk=4,45dtk=5,60dtk=6; visual_prompt_en Inggris, 2D chibi, vertikal 9:16, tanpa teks, sebut ciri visual karakter tiap prompt; tanpa wajah/data pribadi orang asli. Ide: ${clean(p.idea)} Kategori: ${p.category} | Durasi: ${p.duration} detik | Platform: ${p.platform} | Nada: ${p.tone}`;
 let out=null, lastErr=null;
 for(let attempt=0; attempt<3 && !out; attempt++){
  try{
   const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`,{
    method:"POST",headers:{"Content-Type":"application/json","x-goog-api-key":env.GEMINI_API_KEY},
    body:JSON.stringify({contents:[{parts:[{text:prompt}]}],generationConfig:{responseMimeType:"application/json",temperature:0.7,maxOutputTokens:8192}})});
   if(!r.ok) throw new Error("Gemini HTTP "+r.status);
   const data=await r.json();
   const text=(data.candidates?.[0]?.content?.parts||[]).map(x=>x.text||"").join("")
    .replace(/^```(?:json)?\s*/i,"").replace(/\s*```$/,"").trim();
   const parsed=JSON.parse(text);
   if(!parsed.title||!parsed.hook||!parsed.scenes?.length||!parsed.scenes.every(s=>s.dialogue&&s.visual_prompt_en)) throw new Error("skema tidak valid");
   out=parsed;
  }catch(e){ lastErr=e; }
 }
 if(!out) throw lastErr||new Error("Gemini gagal");
 out.character_sheet??=[]; out.caption??=out.hook; out.hashtags??=["#animasiindonesia","#shorts"];
 out.qc_checklist??=["Hook di 2 detik pertama","Subtitle terbaca di HP","Karakter konsisten antar adegan"];
 return {...out,mode:"gemini",model,category:p.category,platform:p.platform,duration_sec:+p.duration||45,tone:p.tone,pipeline:["Ide","Hook","Naskah","Storyboard","Caption","QC"]};
}
const json=(o,s=200)=>new Response(JSON.stringify(o),{status:s,headers:{"Content-Type":"application/json; charset=utf-8","Cache-Control":"no-store"}});
export default { async fetch(req, env){
 const url=new URL(req.url);
 if(url.pathname==="/"||url.pathname==="/index.html")
  return new Response(HTML,{headers:{"Content-Type":"text/html; charset=utf-8"}});
 if(url.pathname==="/api/health")
  return json({ok:true,mode:env.GEMINI_API_KEY?"gemini":"mock",model:env.GEMINI_MODEL||"gemini-3.5-flash-lite",app:"PapanCerita AI"});
 if(url.pathname==="/api/generate"&&req.method==="POST"){
  let p={}; try{p=await req.json();}catch{}
  p={idea:p.idea||"",category:p.category||"edukasi",duration:p.duration||45,platform:p.platform||"YouTube Shorts",tone:p.tone||"lucu"};
  if(env.GEMINI_API_KEY){ try{return json(await gemini(p,env));}
   catch(e){const m=mock(p);m.note=`Gemini API gagal (${e.message}), menampilkan mock.`;return json(m);} }
  return json(mock(p));
 }
 return json({error:"not found"},404);
}};
'''
out = worker.replace("__HTML__", json.dumps(html))
Path(__file__).with_name("worker.js").write_text(out)
print("worker.js", len(out), "bytes")
