import { api, uploadFile } from './api.js';
import { Voice, support } from './voice.js';

// ------------------------------------------------------------ helpers
const $ = (sel, root = document) => root.querySelector(sel);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const MONTHS_EN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const MONTHS_HI = ['जनवरी', 'फ़रवरी', 'मार्च', 'अप्रैल', 'मई', 'जून', 'जुलाई', 'अगस्त', 'सितंबर', 'अक्टूबर', 'नवंबर', 'दिसंबर'];
const DAYS_EN = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const REL_EN = { 'पत्नी': 'wife', 'पति': 'husband', 'बेटा': 'son', 'बेटी': 'daughter', 'भाई': 'brother', 'बहन': 'sister', 'बहू': 'daughter-in-law', 'माँ': 'mother', 'पिता': 'father', 'सास': 'mother-in-law', 'ससुर': 'father-in-law', 'देवर': 'brother-in-law', 'भाभी': 'sister-in-law' };
const STATUS = {
  green: { hi: 'काम मिला', en: 'Work given' },
  amber: { hi: 'इंतज़ार', en: 'Waiting' },
  red: { hi: 'देर', en: 'Overdue' },
  grey: { hi: 'अधूरी', en: 'Incomplete' },
};
const STATE_LABEL = {
  CONSENT: 'Consent', REQUEST: 'Request', ASK: 'Asking one field', READBACK: 'Read-back', WHICH_WRONG: 'What is wrong?',
  FIELD_CONFIRM: 'Confirming a correction', ANYTHING_ELSE: 'Anything else?', PAUSE_OFFER: 'Farm-season check',
  SHARE: 'Proof saved', CALLBACK: 'Incomplete — callback?', JOBCARD_PHOTO: 'Job card photo', CHECKIN_ASK: 'Check-in call',
  CHECKIN_DAYS: 'Check-in: days worked', ENDED: 'Call ended',
};

function parseISO(d) { const [y, m, day] = d.split('-').map(Number); return new Date(y, m - 1, day); }
function fmtDateEn(iso) { if (!iso) return '—'; const d = parseISO(iso); return `${DAYS_EN[d.getDay()]}, ${d.getDate()} ${MONTHS_EN[d.getMonth()]} ${d.getFullYear()}`; }
function fmtDateHi(iso) { if (!iso) return '—'; const d = parseISO(iso); return `${d.getDate()} ${MONTHS_HI[d.getMonth()]}`; }
// Server times are IST wall-clock strings ("2026-11-29T10:30:00+05:30"): show them as-is,
// whatever time zone the viewer's browser is in.
function partsOf(iso) {
  const m = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(iso || '');
  return m ? { y: +m[1], mo: +m[2] - 1, d: +m[3], h: m[4], mi: m[5] } : null;
}
function fmtDT(iso) {
  const p = partsOf(iso);
  return p ? `${p.d} ${MONTHS_EN[p.mo]} ${p.y}, ${p.h}:${p.mi}` : '—';
}
function namesText(names, withRoman = true) {
  if (!names || !names.length) return '—';
  const main = names.map((n) => (n.rel ? `${esc(n.name)} (${esc(n.rel)})` : esc(n.name))).join(', ');
  if (!withRoman) return main;
  const roman = names.map((n) => (n.rel ? `${esc(n.roman)} (${REL_EN[n.rel] || esc(n.rel)})` : esc(n.roman))).join(', ');
  return roman && roman !== main ? `${main}<span class="rom">${roman}</span>` : main;
}

const prefs = (() => {
  const defaults = { autoListen: true, subs: 'roman', rate: 0.95 };
  let stored = {};
  try { stored = JSON.parse(localStorage.getItem('kkr-prefs') || '{}'); } catch { stored = {}; }
  const p = { ...defaults, ...stored };
  p.save = () => { try { localStorage.setItem('kkr-prefs', JSON.stringify({ autoListen: p.autoListen, subs: p.subs, rate: p.rate })); } catch { /* storage may be blocked */ } };
  return p;
})();

let toastTimer;
function toast(msg, warn = false, ms = 4200) {
  const t = $('#toast');
  t.textContent = msg;
  t.className = `toast${warn ? ' warn' : ''}`;
  t.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { t.hidden = true; }, ms);
}

// ------------------------------------------------------------ state
const S = {
  config: null,
  lang: 'hi',
  callId: null,
  kind: 'request',
  ended: true,
  busy: false,
  listening: false,
  skipSpeech: false,
  forceListen: false,
  gen: 0,
  rid: null,
  request: null,
  lastFields: {},
  timer: null,
  started: 0,
  notices: new Set(),
};
let voice;

// ------------------------------------------------------------ boot
async function boot() {
  try {
    S.config = await api('/api/config');
  } catch {
    toast('Cannot reach the server.', true);
    return;
  }
  const mode = S.config.voice;
  voice = new Voice({
    mode,
    getRate: () => prefs.rate,
    onLevel: (rms) => { $('#mic-level').style.transform = `scale(${Math.min(1, rms * 9).toFixed(3)})`; },
    onInterim: (fin, inter) => renderCaller(fin, inter),
    onNotice: (msg) => { if (!S.notices.has(msg)) { S.notices.add(msg); toast(msg, true, 6000); } },
  });
  renderModes();
  $('#caller-id').value = S.config.settings.caller_id || '';
  const hints = [];
  if (!support.secure) hints.push('Microphone needs https:// or http://localhost — open the app at http://localhost:8080.');
  if (mode === 'browser' && !support.recognition) hints.push('This browser has no speech recognition: use Chrome, or type replies in the helper box.');
  if (hints.length) $('#precall-hint').textContent = hints.join(' ');
  bindUI();
  applyPrefsToForm();
}

function renderModes() {
  const c = S.config;
  const voiceLabel = c.voice === 'sarvam' ? 'Sarvam AI' : 'Browser';
  const ex = c.extractor === 'rules' ? 'Rules' : `LLM · ${c.extractor}`;
  $('#modes').innerHTML = `<span class="mode">Voice <b>${voiceLabel}</b></span><span class="mode">Extract <b>${esc(ex)}</b></span>`
    + (c.demo_today ? `<span class="mode">Demo date <b>${esc(c.today)}</b></span>` : '');
}

// ------------------------------------------------------------ navigation
function show(view) {
  for (const v of ['call', 'dash', 'settings']) {
    $(`#view-${v}`).hidden = v !== view;
    $(`#tab-${v}`).classList.toggle('is-active', v === view);
  }
  if (view === 'dash') loadDash();
  if (view === 'settings') loadSettings();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function bindUI() {
  document.querySelectorAll('.tab').forEach((b) => b.addEventListener('click', () => show(b.dataset.view)));
  document.querySelectorAll('[data-goto]').forEach((b) => b.addEventListener('click', () => show(b.dataset.goto)));
  document.querySelectorAll('#lang-seg button').forEach((b) => b.addEventListener('click', () => {
    S.lang = b.dataset.lang;
    document.querySelectorAll('#lang-seg button').forEach((x) => x.setAttribute('aria-checked', String(x === b)));
  }));
  $('#dial-btn').addEventListener('click', () => startCall({ kind: 'request' }));
  $('#again-btn').addEventListener('click', resetToPrecall);
  $('#mic-btn').addEventListener('click', onMic);
  $('#hangup-btn').addEventListener('click', hangup);
  $('#lang-chip').addEventListener('click', switchLanguage);
  $('#sub-chip').addEventListener('click', () => {
    prefs.subs = { roman: 'en', en: 'off', off: 'roman' }[prefs.subs];
    prefs.save();
    $('#opt-subs').value = prefs.subs;
    renderSubChip();
    if (S.lastMsg) renderAgent(S.lastMsg);
  });
  renderSubChip();
  $('#say-form').addEventListener('submit', (e) => {
    e.preventDefault();
    const t = $('#say-input').value.trim();
    if (!t) return;
    $('#say-input').value = '';
    sendText(t);
  });
  $('#sim-unclear').addEventListener('click', () => interruptAnd(() => sendTurn({ transcript: '', event: 'unclear' })));
  $('#sim-silence').addEventListener('click', () => interruptAnd(() => sendTurn({ event: 'no_speech' })));
  $('#say-delete').addEventListener('click', () => sendText('मेरा डेटा हटाओ'));
  $('#photo-input').addEventListener('change', onPhoto);
  $('#add-samples').addEventListener('click', async () => { await api('/api/samples', { method: 'POST' }); loadDash(); });
  $('#clear-samples').addEventListener('click', async () => { await api('/api/samples', { method: 'DELETE' }); loadDash(); });
  $('#settings-form').addEventListener('submit', saveSettings);
  $('#reset-settings').addEventListener('click', async () => {
    const s = await api('/api/settings/reset', { method: 'POST' });
    S.config.settings = s;
    fillSettings(s);
    $('#save-note').textContent = 'Reset to the sample settings.';
  });
  $('#opt-autolisten').addEventListener('change', (e) => { prefs.autoListen = e.target.checked; prefs.save(); });
  $('#opt-subs').addEventListener('change', (e) => { prefs.subs = e.target.value; prefs.save(); renderSubChip(); });
  $('#opt-rate').addEventListener('input', (e) => { prefs.rate = Number(e.target.value); prefs.save(); });
}

function renderSubChip() {
  $('#sub-chip').textContent = { roman: 'Aa Hinglish', en: 'Aa English', off: 'Aa off' }[prefs.subs];
}

// ------------------------------------------------------------ the call
function resetToPrecall() {
  $('#aftercall').hidden = true;
  $('#incall').hidden = true;
  $('#precall').hidden = false;
  S.callId = null;
  S.ended = true;
}

async function startCall({ kind = 'request', requestId = null, which = null } = {}) {
  show('call');
  await voice.unlock();
  const micOk = await voice.openMic();
  if (!micOk && S.config.voice === 'sarvam') {
    toast('Microphone blocked — Sarvam mode needs the mic. Use the helper box to type.', true, 7000);
  } else if (!micOk && support.recognition) {
    toast('Microphone permission not given. You can still type in the helper box.', true, 6000);
  }
  let resp;
  try {
    resp = await api('/api/calls', {
      method: 'POST',
      body: kind === 'checkin'
        ? { kind, request_id: requestId, which }
        : { kind, lang: S.lang, caller_id: $('#caller-id').value.trim() || null },
    });
  } catch (e) {
    toast(`Could not start the call: ${e.message}`, true);
    return;
  }
  S.callId = resp.call_id;
  S.kind = kind;
  S.ended = false;
  S.rid = kind === 'checkin' ? requestId : null;
  S.request = resp.request || null;
  S.lastFields = {};
  S.lastMsg = null;
  $('#precall').hidden = true;
  $('#aftercall').hidden = true;
  $('#incall').hidden = false;
  $('#incall').classList.remove('ended');
  $('#receipt-slot').innerHTML = '';
  $('#log-list').innerHTML = '';
  $('#caller-text').innerHTML = '<span class="muted">…</span>';
  $('#readback').hidden = kind === 'checkin';
  $('#call-caller').textContent = kind === 'checkin' ? (resp.request?.phone || '') : resp.fields.phone || '';
  S.started = Date.now();
  clearInterval(S.timer);
  S.timer = setInterval(() => {
    const s = Math.floor((Date.now() - S.started) / 1000);
    $('#call-timer').textContent = `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
  }, 500);
  if (kind === 'checkin' && resp.request) {
    $('#receipt-slot').innerHTML = `<p class="eyebrow">Simulated ${which === 'before' ? '5-days-before' : 'due-date'} check-in call · ${esc(resp.request.id)}</p>`;
  }
  await handle(resp);
}

function interruptAnd(fn) {
  if (S.ended || !S.callId) return;
  S.gen++; // stop whatever the current response was doing (speaking, then auto-listening)
  if (S.listening) voice.abort();
  if (voice.speaking) voice.cancelSpeech();
  setTimeout(fn, 30);
}

async function handle(resp) {
  const gen = ++S.gen;
  S.lang = resp.lang;
  $('#lang-chip').textContent = S.lang === 'od' ? 'ଓଡ଼ିଆ' : 'हिंदी';
  $('#call-state').textContent = STATE_LABEL[resp.state] || resp.state;
  if (S.kind === 'request') renderFields(resp.fields, resp.focus);
  renderSuggestions(resp.suggestions || []);
  if (resp.request) S.request = resp.request;
  const photoBtn = $('#photo-btn');
  photoBtn.classList.toggle('is-offered', !!(resp.offer_photo || resp.await_photo));
  if (resp.offer_photo || resp.await_photo) $('#helper').open = true;
  if (resp.start_recording) voice.startRecording();
  if (resp.receipt) {
    S.rid = resp.receipt.id;
    S.request = resp.receipt;
    $('#receipt-slot').innerHTML = receiptHTML(resp.receipt, { live: true });
    bindReceipt($('#receipt-slot'), resp.receipt);
  }
  if (resp.checkpoint_audio && resp.request_id) checkpointAudio(resp.request_id);
  if (resp.sms) toast(`SMS sent to ${resp.sms.phone}: ${resp.sms.text}`, false, 7000);

  S.skipSpeech = false;
  S.forceListen = false;
  for (const m of resp.agent || []) {
    renderAgent(m);
    logLine('agent', m.text, prefs.subs === 'en' ? m.en : (m.roman || m.en));
    if (gen !== S.gen) return;
    if (S.skipSpeech) continue;
    setMic('speaking');
    $('#agent-card').classList.add('is-speaking');
    await voice.speak(m.speak || m.text, m.lang);
    $('#agent-card').classList.remove('is-speaking');
    if (gen !== S.gen && !resp.ended) return;
  }
  if (resp.ended) { await finishCall(resp); return; }
  setMic('idle');
  const wantListen = resp.listen && !resp.await_photo && (prefs.autoListen || S.forceListen);
  S.skipSpeech = false;
  S.forceListen = false;
  if (wantListen) listenTurn();
}

function renderAgent(m) {
  S.lastMsg = m;
  const el = $('#agent-text');
  el.textContent = m.text;
  el.setAttribute('lang', m.lang === 'od' ? 'or' : 'hi');
  const sub = prefs.subs === 'off' ? '' : (prefs.subs === 'en' ? m.en : (m.roman || m.en));
  $('#agent-sub').textContent = sub || '';
}

function renderCaller(fin, inter) {
  $('#caller-text').innerHTML = `${esc(fin)} <span class="interim">${esc(inter)}</span>`.trim() || '<span class="muted">…</span>';
}

function setMic(state) {
  const m = $('#mic-btn');
  m.dataset.state = state;
  const cap = {
    idle: 'टैप करके बोलें · Tap to talk',
    listening: 'बोलिए… · Listening — stops after 1.5 s of quiet',
    speaking: 'बोल रहे हैं · Speaking — tap to interrupt',
    thinking: 'समझ रहे हैं… · Processing',
    off: 'कॉल ख़त्म · Call ended',
  }[state];
  $('#mic-caption').textContent = cap || '';
}

function onMic() {
  if (S.ended || !S.callId) return;
  if (voice.speaking) { S.skipSpeech = true; S.forceListen = true; voice.cancelSpeech(); return; }
  if (S.listening) { voice.stopListening(); return; }
  if (!S.busy) listenTurn();
}

async function listenTurn() {
  if (S.ended || S.listening || S.busy) return;
  S.listening = true;
  setMic('listening');
  renderCaller('', '');
  const r = await voice.listen(S.lang);
  S.listening = false;
  if (S.ended) return;
  if (r.event === 'aborted') { setMic('idle'); return; }
  if (r.event === 'unsupported') {
    setMic('idle');
    toast('No speech recognition in this browser — use Chrome, or type in the helper box.', true, 7000);
    $('#helper').open = true;
    return;
  }
  if (r.event === 'error') {
    setMic('idle');
    const msg = {
      mic_blocked: 'Microphone is blocked. Allow it in the address bar, or type in the helper box.',
      no_mic: 'No microphone found. Type in the helper box instead.',
      network: 'Speech recognition needs internet (Chrome uses Google’s service). Type in the helper box, or try again.',
      stt: 'Speech-to-text failed. Tap the mic to try again.',
    }[r.error] || 'Could not listen. Tap the mic to try again.';
    toast(msg, true, 7000);
    $('#helper').open = true;
    return;
  }
  await sendTurn({
    transcript: r.transcript || '', confidence: r.confidence ?? null, peak: r.peak ?? null,
    event: r.event || null, stt_lang: r.stt_lang || null, stt_prob: r.stt_prob ?? null,
  });
}

async function sendText(text) {
  if (S.ended || !S.callId) { toast('Start a call first.'); return; }
  interruptAnd(() => { renderCaller(text, ''); sendTurn({ transcript: text }); });
}

async function sendTurn(body) {
  if (S.busy || S.ended) return;
  S.busy = true;
  setMic('thinking');
  if (body.transcript) logLine('caller', body.transcript);
  else if (body.event) logLine('caller', body.event === 'no_speech' ? '(silence)' : '(unclear audio)');
  let resp;
  try {
    resp = await api(`/api/calls/${S.callId}/turn`, { method: 'POST', body });
  } catch (e) {
    S.busy = false;
    setMic('idle');
    toast(`Server error: ${e.message}`, true);
    return;
  }
  S.busy = false;
  try {
    await handle(resp);
  } catch (e) {
    setMic('idle');
    toast(`Something went wrong on this screen: ${e.message}`, true);
  }
}

async function switchLanguage() {
  if (S.ended || !S.callId || S.busy) return;
  const next = S.lang === 'hi' ? 'od' : 'hi';
  interruptAnd(async () => {
    S.busy = true;
    try {
      const resp = await api(`/api/calls/${S.callId}/language`, { method: 'POST', body: { lang: next } });
      S.busy = false;
      await handle(resp);
    } catch (e) { S.busy = false; toast(e.message, true); }
  });
}

async function onPhoto(e) {
  const file = e.target.files && e.target.files[0];
  e.target.value = '';
  if (!file || S.ended || !S.callId) return;
  interruptAnd(async () => {
    S.busy = true;
    try {
      const resp = await uploadFile(`/api/calls/${S.callId}/photo`, file);
      S.busy = false;
      logLine('caller', '📷 job card photo');
      await handle(resp);
    } catch (err) { S.busy = false; toast(`Photo upload failed: ${err.message}`, true); }
  });
}

async function checkpointAudio(rid) {
  const blob = await voice.stopRecording();
  if (!S.ended) voice.startRecording();
  if (!blob) return;
  try {
    const ext = blob.type.includes('mp4') ? 'm4a' : (blob.type.includes('ogg') ? 'ogg' : 'webm');
    const rec = await uploadFile(`/api/requests/${rid}/audio`, new File([blob], `call.${ext}`, { type: blob.type }));
    S.request = rec;
  } catch { /* the receipt is saved even if the audio upload fails */ }
}

async function hangup() {
  if (S.ended || !S.callId) return;
  if (S.listening) voice.abort();
  voice.cancelSpeech();
  try {
    const resp = await api(`/api/calls/${S.callId}/hangup`, { method: 'POST' });
    await finishCall(resp);
  } catch (e) { toast(e.message, true); }
}

async function finishCall(resp) {
  S.ended = true;
  clearInterval(S.timer);
  setMic('off');
  $('#incall').classList.add('ended');
  $('#call-state').textContent = 'Call ended';
  if (resp.deleted) {
    voice.stopRecordingDiscard();
  } else if (S.rid && S.kind === 'request') {
    const blob = await voice.stopRecording();
    if (blob) {
      try {
        const ext = blob.type.includes('mp4') ? 'm4a' : (blob.type.includes('ogg') ? 'ogg' : 'webm');
        await uploadFile(`/api/requests/${S.rid}/audio`, new File([blob], `call-end.${ext}`, { type: blob.type }));
      } catch { /* ignore */ }
    }
  } else {
    voice.stopRecordingDiscard();
  }
  let rec = null;
  if (S.rid && !resp.deleted) {
    try { rec = await api(`/api/requests/${S.rid}`); } catch { rec = null; }
  }
  $('#incall').hidden = true;
  $('#aftercall').hidden = false;
  const after = $('#after-receipt');
  if (resp.deleted) {
    $('#after-eyebrow').textContent = 'Call ended · nothing saved';
    after.innerHTML = `<div class="empty-state">${resp.agent?.some((m) => m.key === 'data_deleted')
      ? 'सारा डेटा हटा दिया गया। All data for this caller was deleted.'
      : 'कुछ भी सेव नहीं हुआ। Nothing was saved for this call.'}${resp.sms ? `<p class="small">SMS: ${esc(resp.sms.text)}</p>` : ''}</div>`;
  } else if (rec) {
    $('#after-eyebrow').textContent = S.kind === 'checkin' ? 'Check-in call ended' : 'Call ended';
    after.innerHTML = (resp.allowance?.url
      ? `<div class="empty-state"><b>बेरोज़गारी भत्ते का आवेदन तैयार</b><br>Allowance request drafted — <a href="${esc(resp.allowance.url)}" target="_blank" rel="noopener">open PDF</a>. The union / block office contacts were given; no money was promised.</div>`
      : '') + receiptHTML(rec, { live: false });
    bindReceipt(after, rec);
  } else {
    $('#after-eyebrow').textContent = 'Call ended';
    after.innerHTML = `<div class="empty-state">No request was recorded.${resp.sms ? `<p class="small">SMS: ${esc(resp.sms.text)}</p>` : ''}</div>`;
  }
}

// ------------------------------------------------------------ read-back panel
const FIELD_META = [
  ['names', '👤', 'Names · <span class="dv">नाम</span>'],
  ['job_card', '🪪', 'Job card · <span class="dv">जॉब कार्ड</span>'],
  ['village', '🏠', 'Village · <span class="dv">गाँव</span>'],
  ['start_date', '📅', 'From · <span class="dv">किस तारीख़ से</span>'],
  ['days', '⏳', 'Days · <span class="dv">कितने दिन</span>'],
  ['phone', '📞', 'Phone · caller ID'],
];

function jobCardBoxes(groups) {
  return `<div class="boxes">${groups.map((g) => {
    if (g.startsWith('/')) return `<span class="slash">/</span><span>${[...g.slice(1)].map((c) => `<b>${esc(c)}</b>`).join('')}</span>`;
    return `<span>${[...g].map((c) => `<b>${esc(c)}</b>`).join('')}</span>`;
  }).join('')}</div>`;
}

function fieldValue(key, f) {
  switch (key) {
    case 'names': return f.names?.length ? namesText(f.names) : null;
    case 'job_card':
      if (f.job_card) return jobCardBoxes(f.job_card_groups || []);
      return f.job_card_photo ? '📷 फ़ोटो से जाँचा जाएगा<span class="rom">photo attached — to be checked</span>' : null;
    case 'village': return f.village ? `${esc(f.village)}${f.village_roman && f.village_roman !== f.village ? `<span class="rom">${esc(f.village_roman)}</span>` : ''}` : null;
    case 'start_date': return f.start_date ? `${esc(f.start_date_hi)}<span class="rom">${esc(f.start_date_en)}</span>` : null;
    case 'days': return f.days ? `${f.days} दिन<span class="rom">${f.days} days</span>` : null;
    case 'phone': return f.phone ? `<span class="mono">${esc(f.phone)}</span>` : null;
    default: return null;
  }
}

function renderFields(f, focus) {
  if (!f) return;
  $('#rb-list').innerHTML = FIELD_META.map(([key, icon, label]) => {
    const val = fieldValue(key, f);
    const raw = JSON.stringify(f[key] ?? null) + (key === 'job_card' ? String(f.job_card_photo) : '');
    const isNew = val && S.lastFields[key] !== undefined && S.lastFields[key] !== raw;
    S.lastFields[key] = raw;
    const isFocus = focus === key || (focus === 'all' && key !== 'phone');
    return `<div class="rb-row${isFocus ? ' is-focus' : ''}${isNew ? ' is-new' : ''}">
      <span class="rb-icon" aria-hidden="true">${icon}</span>
      <div><dt>${label}</dt>${val ? `<dd>${val}</dd>` : '<dd class="empty">abhi nahi · not yet</dd>'}</div></div>`;
  }).join('');
}

function renderSuggestions(list) {
  $('#suggestions').innerHTML = list.map((s, i) => `<button type="button" data-i="${i}" lang="hi">${esc(s.text)}<small>${esc(s.en || '')}</small></button>`).join('')
    || '<span class="muted small">Speak, or type below.</span>';
  $('#suggestions').querySelectorAll('button').forEach((b) => b.addEventListener('click', () => sendText(list[Number(b.dataset.i)].text)));
}

function logLine(who, text, sub) {
  const li = document.createElement('li');
  li.className = who;
  li.innerHTML = `<span class="who">${who === 'agent' ? 'Kaam Ki Rasid' : 'Caller'}</span>${esc(text)}${sub ? `<span class="en">${esc(sub)}</span>` : ''}`;
  $('#log-list').appendChild(li);
}

// ------------------------------------------------------------ receipt
function receiptHTML(r, { live }) {
  const color = r.color || 'amber';
  const now = new Date();
  const cp = partsOf(r.created_at) || { y: now.getFullYear(), mo: now.getMonth(), d: now.getDate(), h: '00', mi: '00' };
  const stampDate = `${String(cp.d).padStart(2, '0')} ${MONTHS_EN[cp.mo].toUpperCase()} ${cp.y}`;
  const incomplete = r.display_status === 'incomplete';
  let due = '';
  if (r.display_status === 'work_given') {
    due = `<div class="due is-green"><div class="due-count">✓</div><div class="due-text"><b>काम मिला</b> · work given${r.days_worked ? ` — ${r.days_worked} days logged` : ''}</div></div>`;
  } else if (r.display_status === 'overdue' && r.days_left >= 0) {
    due = `<div class="due is-red"><div class="due-count">!</div><div class="due-text"><b>काम नहीं मिला</b> · no work at the due-date check-in.
      ${r.urls?.allowance_pdf ? `<a href="${esc(r.urls.allowance_pdf)}" target="_blank" rel="noopener">Allowance request PDF</a>` : ''}</div></div>`;
  } else if (!incomplete && r.due_date) {
    const total = Math.max(1, Math.round((parseISO(r.due_date) - new Date(cp.y, cp.mo, cp.d)) / 86400000));
    const left = r.days_left;
    const pct = Math.max(0, Math.min(100, ((total - Math.max(0, left)) / total) * 100));
    due = `<div class="due"><div class="due-count" style="color:var(--${left < 0 ? 'red' : 'ink'})">${Math.abs(left)}</div>
      <div class="due-text">${left < 0 ? 'दिन देर · days overdue' : 'दिन बाकी · days left'}<br><b>${fmtDateHi(r.due_date)} तक काम</b> · work due by ${fmtDateEn(r.due_date)}
      <div class="due-bar"><i style="width:${pct}%"></i></div></div></div>`;
  }
  const pdf = r.urls?.application_pdf;
  const png = r.urls?.application_png;
  const time = `${cp.h}:${cp.mi}`;
  const wa = pdf ? `<div class="wa"><a class="wa-bubble" href="${esc(pdf)}" target="_blank" rel="noopener">
      ${png ? `<img class="wa-thumb" src="${esc(png)}" alt="Application PDF preview">` : ''}
      <div class="wa-file"><span class="wa-pdf">PDF</span><div><div class="wa-name">${esc(r.id)}-aavedan.pdf</div><div class="wa-sub">1 page · PDF · आवेदन</div></div></div>
      <div class="wa-time">${time}<span class="ticks">✓✓</span></div></a></div>` : '';
  const audio = (r.urls?.audio || []).map((u) => `<audio controls preload="none" src="${esc(u)}"></audio>`).join('');
  return `<article class="receipt" data-rid="${esc(r.id)}">
    <div class="stamp-mark">${incomplete ? 'अधूरी' : 'दर्ज'}<strong>${esc(r.id)}</strong>${stampDate}</div>
    <div class="receipt-head"><div><div class="receipt-kicker">Receipt · <span class="dv">रसीद</span> ${r.sample ? '<span class="tag">sample</span>' : ''}</div>
      <h3 class="receipt-title">${incomplete ? 'अधूरी माँग' : 'काम की माँग दर्ज'}</h3></div>
      <span class="pill pill-${color}">${STATUS[color].hi} · ${STATUS[color].en}</span></div>
    <div class="receipt-id" style="margin-top:10px">${esc(r.id)}</div>
    <p class="receipt-meta">दर्ज · Recorded ${fmtDT(r.created_at)} IST · <span class="mono">${esc(r.phone || '')}</span></p>
    <dl class="receipt-rows">
      <dt>नाम · Names</dt><dd>${namesText(r.names, false)}</dd>
      <dt>गाँव · Village</dt><dd>${esc(r.village || '—')}</dd>
      <dt>से · From</dt><dd>${r.start_date ? `${fmtDateHi(r.start_date)} · ${fmtDateEn(r.start_date)}` : '—'}</dd>
      <dt>दिन · Days</dt><dd>${r.days ?? '—'}</dd>
      <dt>जॉब कार्ड</dt><dd class="mono">${esc(r.job_card || (r.job_card_photo ? 'photo — to check' : '—'))}</dd>
    </dl>
    ${due}${wa}
    ${incomplete ? `<p class="union-line">${r.callback_requested ? '📞 Union volunteer callback requested.' : 'No callback requested.'}</p>` : ''}
    <div class="receipt-actions">
      ${pdf ? `<button class="btn btn-ink btn-sm" type="button" data-act="share">Share PDF</button>
      <a class="btn btn-line btn-sm" href="${esc(pdf)}" download>Download</a>
      <label class="btn btn-stamp btn-sm">📷 Stamped copy<input type="file" accept="image/*" capture="environment" hidden data-act="stamped"></label>` : ''}
    </div>
    ${r.urls?.stamped_photo ? `<div class="stamped-ok"><img src="${esc(r.urls.stamped_photo)}" alt="">✓ पंचायत की मोहर वाली कॉपी सेव · stamped copy saved</div>` : ''}
    ${incomplete ? '' : `<p class="union-line">${r.shared_with_union ? '📤 Copy shared with the workers’ union.' : (live ? 'Union copy: waiting for your answer…' : 'Union copy: not shared.')}</p>`}
    ${audio ? `<div class="audio-row">${audio}</div>` : ''}
  </article>`;
}

function bindReceipt(root, r) {
  const share = root.querySelector('[data-act="share"]');
  if (share) share.addEventListener('click', () => sharePdf(r));
  const st = root.querySelector('[data-act="stamped"]');
  if (st) st.addEventListener('change', async (e) => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    try {
      const rec = await uploadFile(`/api/requests/${r.id}/stamped`, file);
      toast('मोहर वाली कॉपी सेव हो गई · Stamped copy saved');
      const art = root.querySelector('.receipt');
      art.outerHTML = receiptHTML(rec, { live: !S.ended });
      bindReceipt(root, rec);
    } catch (err) { toast(`Upload failed: ${err.message}`, true); }
  });
}

async function sharePdf(r) {
  const url = r.urls?.application_pdf;
  if (!url) return;
  try {
    const blob = await (await fetch(url)).blob();
    const file = new File([blob], `${r.id}-aavedan.pdf`, { type: 'application/pdf' });
    if (navigator.canShare && navigator.canShare({ files: [file] })) {
      await navigator.share({ files: [file], title: `काम की रसीद ${r.id}`, text: `काम की माँग — रसीद नंबर ${r.id}` });
      return;
    }
  } catch (e) {
    if (e && e.name === 'AbortError') return;
  }
  window.open(url, '_blank', 'noopener');
}

// ------------------------------------------------------------ dashboard
async function loadDash() {
  let data;
  try { data = await api('/api/requests'); } catch (e) { toast(e.message, true); return; }
  const reqs = data.requests;
  const counts = { green: 0, amber: 0, red: 0, grey: 0 };
  reqs.forEach((r) => { counts[r.color] = (counts[r.color] || 0) + 1; });
  $('#totals').innerHTML = ['amber', 'red', 'green', 'grey'].map((c) => `<span class="pill pill-${c}">${counts[c]} ${STATUS[c].en}</span>`).join('');
  $('#village-table').innerHTML = data.villages.length ? `<table class="vtable"><thead><tr><th>Village</th><th>Total</th><th>Waiting</th><th>Overdue</th><th>Given</th></tr></thead><tbody>
    ${data.villages.map((v) => `<tr><td>${esc(v.village)}${v.village_roman && v.village_roman !== v.village ? `<small>${esc(v.village_roman)}</small>` : ''}</td>
      <td class="n">${v.total}</td><td class="n">${v.waiting || 0}</td><td class="n ${v.overdue ? 'red' : ''}">${v.overdue || 0}</td><td class="n green">${v.work_given || 0}</td></tr>`).join('')}
    </tbody></table>` : '<div class="empty-state">No requests yet.</div>';
  $('#req-list').innerHTML = reqs.length ? reqs.map(reqCard).join('') : '<div class="empty-state">No receipts yet — make a call.</div>';
  $('#req-list').querySelectorAll('[data-checkin]').forEach((b) => b.addEventListener('click', () => startCall({ kind: 'checkin', requestId: b.dataset.rid, which: b.dataset.checkin })));
  $('#req-list').querySelectorAll('[data-del]').forEach((b) => b.addEventListener('click', async () => {
    if (!window.confirm(`Delete ${b.dataset.del} and its recording?`)) return;
    await api(`/api/requests/${b.dataset.del}`, { method: 'DELETE' });
    loadDash();
  }));
  $('#sms-list').innerHTML = data.sms.length ? data.sms.map((s) => `<li>${esc(s.text)}<small>${esc(s.phone)} · ${esc(s.reason)} · ${fmtDT(s.created_at)}</small></li>`).join('')
    : '<li class="muted">No SMS yet.</li>';
}

function reqCard(r) {
  const incomplete = r.display_status === 'incomplete';
  const left = r.days_left;
  let tail = '';
  if (r.color === 'green') tail = ' · given';
  else if (r.color === 'red' && left >= 0) tail = ' · no work (check-in)';
  else if (left != null) tail = left < 0 ? ` · ${-left}d late` : ` · ${left}d left`;
  const dueTxt = r.due_date ? `${fmtDateEn(r.due_date)}${tail}` : '—';
  const checkin = (which, iso, label) => `<button class="btn btn-line" type="button" data-checkin="${which}" data-rid="${esc(r.id)}">📞 ${label} <small>${iso ? fmtDateEn(iso) : ''}</small></button>`;
  return `<article class="req ${r.color}">
    <div class="req-top"><span class="req-id">${esc(r.id)}</span><span class="pill pill-${r.color}">${STATUS[r.color].hi} · ${STATUS[r.color].en}</span>
      ${r.sample ? '<span class="tag">sample</span>' : ''}${r.extractor === 'llm' ? '<span class="tag">LLM</span>' : ''}</div>
    <p class="req-names">${namesText(r.names, false)} <small>${esc(r.names.map((n) => n.roman).join(', '))}</small></p>
    <dl class="req-meta">
      <div><dt>Village</dt><dd>${esc(r.village || '—')}</dd></div>
      <div><dt>From · days</dt><dd>${r.start_date ? fmtDateHi(r.start_date) : '—'} · ${r.days ?? '—'}</dd></div>
      <div><dt>Work due</dt><dd>${esc(dueTxt)}</dd></div>
    </dl>
    <div class="req-flags">
      <span>📞 <span class="mono">${esc(r.phone || '')}</span></span>
      ${r.shared_with_union ? '<span>📤 union copy</span>' : ''}${r.urls.stamped_photo ? '<span>🟥 stamped</span>' : ''}
      ${r.days_worked ? `<span>✔ ${r.days_worked} days worked</span>` : ''}${r.callback_requested ? '<span>☎ callback requested</span>' : ''}
      ${r.incomplete_reason ? `<span>⚠ stopped at: ${esc(r.incomplete_reason)}</span>` : ''}
    </div>
    <div class="req-actions">
      ${incomplete ? '' : checkin('before', r.checkin_before, '5 days before') + checkin('due', r.checkin_due, 'Due date')}
      ${r.urls.application_pdf ? `<a class="btn btn-line" href="${esc(r.urls.application_pdf)}" target="_blank" rel="noopener">आवेदन PDF</a>` : ''}
      ${r.urls.allowance_pdf ? `<a class="btn btn-stamp" href="${esc(r.urls.allowance_pdf)}" target="_blank" rel="noopener">भत्ता PDF</a>` : ''}
      <button class="btn btn-line" type="button" data-del="${esc(r.id)}" aria-label="Delete ${esc(r.id)}">🗑</button>
    </div>
    ${(r.urls.audio || []).map((u) => `<audio controls preload="none" src="${esc(u)}"></audio>`).join('')}
  </article>`;
}

// ------------------------------------------------------------ settings
function applyPrefsToForm() {
  $('#opt-autolisten').checked = prefs.autoListen;
  $('#opt-subs').value = prefs.subs;
  $('#opt-rate').value = prefs.rate;
}

async function loadSettings() {
  const [cfg, s] = await Promise.all([api('/api/config'), api('/api/settings')]);
  S.config = cfg;
  $('#status-grid').innerHTML = `
    <div class="status"><small>Voice in &amp; out</small><b>${cfg.voice === 'sarvam' ? 'Sarvam AI' : 'Browser'}</b><small>${cfg.voice === 'sarvam' ? 'saaras STT · bulbul TTS' : 'Chrome hi-IN / or-IN · no key needed'}</small></div>
    <div class="status"><small>Field extraction</small><b>${cfg.extractor === 'rules' ? 'Rules' : 'LLM'}</b><small>${cfg.extractor === 'rules' ? 'set SARVAM_API_KEY or LLM_API_KEY for an LLM' : esc(cfg.extractor) + ' + rule validation'}</small></div>
    <div class="status"><small>Today</small><b class="mono">${esc(cfg.today)}</b><small>${cfg.demo_today ? 'DEMO_TODAY is set' : 'Asia/Kolkata'}</small></div>
    <div class="status"><small>Data</small><b>On this server</b><small>SQLite + files in the Docker volume</small></div>`;
  fillSettings(s);
  applyPrefsToForm();
}

function fillSettings(s) {
  $('#s-caller').value = s.caller_id || '';
  $('#s-state').value = s.default_state || 'Bihar';
  $('#s-helpline').value = s.helpline || '';
  $('#s-union-name').value = s.union?.name || '';
  $('#s-union-phone').value = s.union?.phone || '';
  $('#s-block-name').value = s.block_office?.name || '';
  $('#s-block-phone').value = s.block_office?.phone || '';
  const pw = s.pause_windows || {};
  $('#pause-editor').innerHTML = Object.keys(pw).map((state) => `<div class="pause-state" data-state="${esc(state)}"><h4>${esc(state)}</h4>
    ${pw[state].map((w) => pauseRow(w)).join('')}
    <button class="btn btn-line btn-sm" type="button" data-add="${esc(state)}">+ window</button></div>`).join('');
  $('#pause-editor').querySelectorAll('[data-add]').forEach((b) => b.addEventListener('click', () => {
    b.insertAdjacentHTML('beforebegin', pauseRow({ from: '', to: '', label: 'SAMPLE' }));
    bindPauseRows();
  }));
  bindPauseRows();
}

function pauseRow(w) {
  return `<div class="pause-row"><input class="input mono" placeholder="MM-DD" value="${esc(w.from)}" data-k="from" aria-label="From">
    <input class="input mono" placeholder="MM-DD" value="${esc(w.to)}" data-k="to" aria-label="To">
    <input class="input" value="${esc(w.label || '')}" data-k="label" aria-label="Label">
    <button type="button" data-rm aria-label="Remove">✕</button></div>`;
}

function bindPauseRows() {
  $('#pause-editor').querySelectorAll('[data-rm]').forEach((b) => { b.onclick = () => b.closest('.pause-row').remove(); });
}

async function saveSettings(e) {
  e.preventDefault();
  const pause = {};
  $('#pause-editor').querySelectorAll('.pause-state').forEach((st) => {
    pause[st.dataset.state] = [...st.querySelectorAll('.pause-row')].map((row) => ({
      from: row.querySelector('[data-k="from"]').value.trim(),
      to: row.querySelector('[data-k="to"]').value.trim(),
      label: row.querySelector('[data-k="label"]').value.trim(),
    })).filter((w) => w.from && w.to);
  });
  const body = {
    caller_id: $('#s-caller').value.trim(),
    default_state: $('#s-state').value,
    helpline: $('#s-helpline').value.trim(),
    union: { name: $('#s-union-name').value.trim(), phone: $('#s-union-phone').value.trim() },
    block_office: { name: $('#s-block-name').value.trim(), phone: $('#s-block-phone').value.trim() },
    pause_windows: pause,
  };
  try {
    const s = await api('/api/settings', { method: 'PUT', body });
    S.config.settings = s;
    $('#caller-id').value = s.caller_id || '';
    $('#save-note').textContent = 'Saved.';
  } catch (err) {
    $('#save-note').textContent = '';
    toast(err.message, true);
  }
}

boot();
