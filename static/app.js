const $ = id => document.getElementById(id);
let last = null;

const esc = s => String(s ?? '').replace(/[&<>"']/g,
  c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

fetch('/api/health').then(r => r.json()).then(h => {
  $('mode').textContent = h.mode === 'gemini'
    ? `Mode Gemini API (${h.model})` : 'Mode mock — tanpa API key, gratis';
}).catch(() => $('mode').textContent = 'Mode mock');

document.querySelectorAll('.chip').forEach(chip => {
  chip.onclick = () => { $('idea').value = chip.dataset.idea;
    $('category').value = chip.dataset.category; $('idea').focus(); };
});

$('go').onclick = async () => {
  const steps = ['Ide','Hook','Naskah','Storyboard','Caption','QC'];
  const pipe = $('pipeline'); pipe.hidden = false;
  pipe.innerHTML = steps.map(s => `<span>${s}</span>`).join('');
  const chips = [...pipe.children];
  let i = 0; const timer = setInterval(() => {
    chips.forEach((c, j) => c.classList.toggle('on', j <= i)); i++;
    if (i >= steps.length) clearInterval(timer);
  }, 220);
  $('go').disabled = true; $('go').textContent = 'Agen lagi kerja…';
  const t0 = performance.now();
  try {
    const r = await fetch('/api/generate', {method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({idea: $('idea').value, category: $('category').value,
        duration: +$('duration').value, platform: $('platform').value, tone: $('tone').value})});
    last = await r.json();
    if (last.error) throw new Error(last.error);
    last._elapsed_sec = ((performance.now() - t0) / 1000).toFixed(1);
    render(last);
  } catch (e) {
    $('note').textContent = 'Gagal: ' + e.message;
    $('out').hidden = false;
  } finally {
    clearInterval(timer);
    chips.forEach(c => c.classList.add('on'));
    $('go').disabled = false; $('go').textContent = 'Buat paket produksi';
  }
};

function render(d) {
  $('out').hidden = false;
  $('title').textContent = d.title;
  $('hook').textContent = d.hook;
  $('logline').textContent = d.logline;
  $('meta').textContent =
    `${d.category} · ${d.duration_sec} detik · ${d.platform} · nada ${d.tone}` +
    ` · mode ${d.mode}${d.model ? ' (' + d.model + ')' : ''}` +
    (d._elapsed_sec ? ` · jadi dalam ${d._elapsed_sec} detik` : '');
  $('note').textContent = d.note || '';
  $('cast').innerHTML = (d.character_sheet || []).map(c =>
    `<li><strong>${esc(c.name)}</strong> — ${esc(c.look)} <em>(${esc(c.voice)})</em></li>`).join('')
    || (d.cast || []).map(c => `<li>${esc(c)}</li>`).join('');
  $('scenes').innerHTML = d.scenes.map(s => `
    <article class="scene">
      <h4>Adegan ${esc(s.scene)} · ${esc(s.title)} · ${esc(s.duration_sec)} dtk</h4>
      <p><strong>Setting:</strong> ${esc(s.setting)}<br><strong>Aksi:</strong> ${esc(s.action)}<br>
      <strong>Kamera:</strong> ${esc(s.camera)}</p>
      <p>💬 ${esc(s.dialogue)}</p>
      <p class="prompt">${esc(s.visual_prompt_en)}</p>
      <button class="ghost copy-one">Salin prompt visual</button>
    </article>`).join('');
  document.querySelectorAll('.copy-one').forEach((btn, idx) => {
    btn.onclick = () => copyText(d.scenes[idx].visual_prompt_en, btn);
  });
  $('caption').textContent = d.caption;
  $('tags').textContent = (d.hashtags || []).join(' ');
  $('qc').innerHTML = (d.qc_checklist || []).map(q => `<li>☐ ${esc(q)}</li>`).join('');
  $('out').scrollIntoView({behavior: 'smooth'});
}

async function copyText(text, btn) {
  try { await navigator.clipboard.writeText(text); }
  catch { const ta = document.createElement('textarea');
    ta.value = text; document.body.appendChild(ta); ta.select();
    document.execCommand('copy'); ta.remove(); }
  const old = btn.textContent; btn.textContent = 'Tersalin ✓';
  setTimeout(() => btn.textContent = old, 1500);
}

function download(name, text, type) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([text], {type})); a.download = name; a.click();
  URL.revokeObjectURL(a.href);
}
$('dl-json').onclick = () => last && download('papancerita.json', JSON.stringify(last, null, 2), 'application/json');
$('copy-all').onclick = e => last && copyText(
  last.scenes.map(s => `Adegan ${s.scene}: ${s.visual_prompt_en}`).join('\n\n'), e.target);
$('dl-md').onclick = () => {
  if (!last) return;
  const md = `# ${last.title}\n\n**Hook:** ${last.hook}\n\n${last.logline}\n\n` +
    `## Karakter\n` + (last.character_sheet || []).map(c =>
      `- **${c.name}** — ${c.look} (${c.voice})`).join('\n') + '\n\n' +
    last.scenes.map(s => `## Adegan ${s.scene} — ${s.title} (${s.duration_sec} dtk)\n- Setting: ${s.setting}\n- Aksi: ${s.action}\n- Dialog: ${s.dialogue}\n- Kamera: ${s.camera}\n- Prompt visual: ${s.visual_prompt_en}\n`).join('\n') +
    `\n## Caption\n${last.caption}\n${(last.hashtags||[]).join(' ')}\n\n## QC\n` +
    (last.qc_checklist || []).map(q => `- [ ] ${q}`).join('\n') + '\n';
  download('papancerita.md', md, 'text/markdown');
};
