import { api, uploadFile } from './api.js?v=1.7.0';
import { Voice, support } from './voice.js?v=1.7.0';
import { t, lang as uiLang, HTML_LANG } from './i18n.js?v=1.7.0';  // v4-lang

// ------------------------------------------------------------ helpers
const $ = (sel, root = document) => root.querySelector(sel);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
// An icon from the sprite in index.html (decorative: the text next to it says the same).
const ic = (name) => `<svg class="ic" aria-hidden="true"><use href="#i-${name}"/></svg>`;
const uiText = (en, hi) => (S.uiLang === 'hi' ? hi : en);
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
  CHECKIN_DAYS: 'Check-in: days worked', DELETE_CONFIRM: 'Delete data? (confirming)', ENDED: 'Call ended',
  GRIEVANCE_OFFER: 'Complaint letter? (only if they say yes)',
  REFUSAL_OFFER: 'Block-office application? (only if they say yes)',
  RETURNING: 'Returning caller: name check', RETURNING_NEW: 'Returning caller: ask again?',
};
// The Act's clocks after the due date (rules.case_steps on the server)
const CHECKIN_LABEL = {
  before: '5 days before', due: 'Due date', enquiry: 'Complaint · 7 working days', resolve: 'Complaint · 15 days', wages: 'Wages',
};
const STEP_LABEL = {
  asked: ['माँग दर्ज', 'Asked'],
  refused: ['पंचायत ने मना किया', 'Panchayat refused it'],
  stamped: ['मोहर लगी', 'Dated receipt (stamp)'],
  card_added: ['कार्ड नंबर जुड़ा', 'Job card number added'],
  due: ['काम की तारीख़', 'Work due'],
  allowance: ['भत्ता', 'Allowance paid by'],
  grievance: ['शिकायत', 'Complaint filed'],
  enquiry: ['जाँच', 'Enquiry · 7 working days'],
  resolve: ['समाधान', 'Complaint resolved by · 15 days'],
  escalated: ['ज़िला स्तर', 'District letter'],  // v1.7.0: "Draft prepared" until the dispatch is recorded (stepEn)
  order: ['आदेश', 'Order on it'],
  appeal: ['अपील', 'Appeal filing deadline · 45 days'],
  appeal_decision: ['अपील पर फ़ैसला', 'Appeal decision due · 30 days'],
  wages: ['मज़दूरी', 'Wages by · 15 days'],
};
const STEP_MARK = { done: '✓', late: '!', next: '', later: '' };
const LETTER_NAME = {
  grievance: ['शिकायत', 'Complaint letter'], escalation: ['ज़िला स्तर', 'Letter to the district'],
  appeal: ['अपील', 'Appeal'], wages: ['मज़दूरी', 'Unpaid-wages complaint'],
  refusal: ['मना करने की शिकायत', 'Refusal complaint'], ombudsperson: ['लोकपाल', 'Letter to the Ombudsperson'],
  card_return: ['जॉब कार्ड वापसी', 'Return-the-card letter'],
};

function parseISO(d) { const [y, m, day] = d.split('-').map(Number); return new Date(y, m - 1, day); }
function fmtDateEn(iso) { if (!iso) return '—'; const d = parseISO(iso); return `${DAYS_EN[d.getDay()]}, ${d.getDate()} ${MONTHS_EN[d.getMonth()]} ${d.getFullYear()}`; }
function fmtDateShort(iso) {
  if (!iso) return '—';
  const d = parseISO(iso);
  const thisYear = (S.today || S.config?.today || '').slice(0, 4);
  return `${d.getDate()} ${MONTHS_EN[d.getMonth()]}${String(d.getFullYear()) === thisYear ? '' : ` ${d.getFullYear()}`}`;
}
// v4-lang: a date in a receipt's or call's own language ("14 డిసెంబర్"); month names come from /api/config
function langInfo(code) { return (S.config?.languages || []).find((l) => l.code === code) || null; }
function langLabel(code) { return langInfo(code)?.label || ({ hi: 'हिंदी', od: 'ଓଡ଼ିଆ', te: 'తెలుగు', kn: 'ಕನ್ನಡ' }[code] || code); }
function fmtDateLocal(iso, l) {
  if (!iso) return '—';
  const d = parseISO(iso);
  return `${d.getDate()} ${(langInfo(l)?.months || MONTHS_HI)[d.getMonth()]}`;
}
// "<span lang=te>…</span>": the right font and screen-reader voice for a word in the call's language
const inLang = (text, l) => `<span lang="${HTML_LANG[uiLang(l)]}">${esc(text)}</span>`;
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
  const main = names.map((n) => (n.rel ? `${esc(n.name)} (${esc(n.rel_local || n.rel)})` : esc(n.name))).join(', ');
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
  uiLang: (() => { try { return localStorage.getItem('kkr-ui-lang') === 'hi' ? 'hi' : 'en'; } catch { return 'en'; } })(),
  keys: '',      // keypad digits typed so far
  keypad: null,  // what the keypad can answer now: yes_no | days | start_date | job_card (phone.hint_for)
  lang: 'hi',      // the call's language: changes only when the caller asks out loud, or from the language menu
  pickLang: 'hi',  // v4-lang: the language picked for the next call (never taken from the last call)
  callId: null,
  kind: 'request',
  ended: true,
  busy: false,
  listening: false,
  skipSpeech: false,
  forceListen: false,
  hold: false,     // v1.5.0: the presenter pressed H: no listening (and so no silence counted) until H or the mic
  gen: 0,
  rid: null,
  request: null,
  lastFields: {},
  timer: null,
  started: 0,
  notices: new Set(),
  today: null,
  drafted: { allowance: null, letters: {} },  // PDFs drafted during the current call
};
let voice;

// ------------------------------------------------------------ boot
// Each browser gets its own sample caller ID, so "mera data hatao" from one device
// never touches receipts made on another. It keeps the "+91 90000" prefix of the other
// sample numbers, so it reads as a sample and not as someone's real phone number.
function deviceCallerId() {
  let id = '';
  try { id = localStorage.getItem('kkr-caller') || ''; } catch { /* storage may be blocked */ }
  if (!id) {
    let n;
    do { n = String(Math.floor(Math.random() * 100000)).padStart(5, '0'); }
    while (n === '00001' || n.startsWith('0099')); // the settings default and the SAMPLE receipts
    id = `+91 90000 ${n}`;
    saveCallerId(id);
  }
  return id;
}
function saveCallerId(id) { try { localStorage.setItem('kkr-caller', id); } catch { /* ignore */ } }

function askForPin() {
  const box = $('#login');
  if (!box.hidden) return new Promise((resolve) => box.addEventListener('kkr-signed-in', resolve, { once: true }));
  box.hidden = false;
  $('#login-err').textContent = '';
  $('#login-pin').value = '';
  setTimeout(() => $('#login-pin').focus(), 50);
  return new Promise((resolve) => {
    $('#login-form').onsubmit = async (e) => {
      e.preventDefault();
      try {
        await api('/api/login', { method: 'POST', body: { pin: $('#login-pin').value } });
        box.hidden = true;
        box.dispatchEvent(new Event('kkr-signed-in'));
        resolve();
      } catch (err) {
        $('#login-err').textContent = err.status === 429 ? err.message : 'Wrong PIN. Try again.';
      }
    };
  });
}

// v1.5.0: opened through a tunnel (or any address outside this computer's network) with no HELPER_PIN set: the
// server shows nothing, so say why and what to do instead of a page full of errors.
function showRemoteLocked() {
  document.querySelector('main')?.setAttribute('hidden', '');
  const box = document.createElement('section');
  box.className = 'remote-locked';
  box.setAttribute('role', 'alert');
  box.innerHTML = `<h1>This app is locked here</h1>
    <p>You opened it from outside the computer it runs on, and no helper PIN is set, so it shows no requests, names
    or recordings to this address.</p>
    <p>To use it from here: on the computer running the app, set <code>HELPER_PIN</code> in the <code>.env</code>
    file, restart the app, then open this page again and sign in with that PIN.</p>
    <p class="small">Receipt checks (the QR code on each receipt, <code>/v/…</code>) and the phone line keep working.</p>`;
  document.body.prepend(box);
}

async function boot() {
  try {
    S.config = await api('/api/config');
    if (S.config.remote_locked) { showRemoteLocked(); return; }
    if (S.config.auth && !S.config.signed_in) {
      await askForPin();
      S.config = await api('/api/config');
    }
  } catch {
    toast('Cannot reach the server.', true);
    return;
  }
  window.addEventListener('kkr-login-required', () => {
    askForPin().then(() => toast('Signed in. Please try that again.'));
  });
  const mode = S.config.voice;
  voice = new Voice({
    mode,
    getRate: () => prefs.rate,
    onLevel: (rms) => { $('#mic-level').style.transform = `scale(${Math.min(1, rms * 9).toFixed(3)})`; },
    onInterim: (fin, inter) => renderCaller(fin, inter),
    onNotice: (msg) => { if (!S.notices.has(msg)) { S.notices.add(msg); toast(msg, true, 6000); } },
    sarvamMs: Math.round(((Number(S.config.sarvam_timeout) || 6) + 2) * 1000),  // v1.5.0: the server's cap + 2 s
  });
  renderModes();
  $('#caller-id').value = deviceCallerId();
  $('#caller-id').addEventListener('change', () => saveCallerId($('#caller-id').value.trim()));
  const hints = [];
  if (!support.secure) hints.push('Microphone needs https:// or http://localhost — open the app at http://localhost:8080.');
  if (mode === 'browser' && !support.recognition) hints.push('This browser has no speech recognition: use Chrome, or type replies in the helper box.');
  if (hints.length) $('#precall-hint').textContent = hints.join(' ');
  bindUI();
  bindUiToggle();
  applyUiLanguage(false);
  renderLangSeg();  // v4-lang
  applyPrefsToForm();
}

function bindUiToggle() {
  const box = $('#ui-lang-toggle');
  if (!box) return;
  box.addEventListener('click', (e) => {
    const btn = e.target.closest('button[data-ui]');
    if (!btn || btn.dataset.ui === S.uiLang) return;
    S.uiLang = btn.dataset.ui === 'hi' ? 'hi' : 'en';
    try { localStorage.setItem('kkr-ui-lang', S.uiLang); } catch { /* ignore */ }
    applyUiLanguage(true);
  });
}

function applyUiLanguage(refreshViews = true) {
  const hi = S.uiLang === 'hi';
  document.documentElement.lang = hi ? 'hi' : 'en';
  document.documentElement.dataset.uiLang = S.uiLang;
  document.title = uiText('Kaam Ki Rasid', 'काम की रसीद');
  document.querySelectorAll('#ui-lang-toggle button[data-ui]').forEach((b) => {
    b.setAttribute('aria-pressed', String(b.dataset.ui === S.uiLang));
  });
  document.querySelectorAll('[data-en][data-hi]').forEach((el) => {
    el.textContent = hi ? el.dataset.hi : el.dataset.en;
  });
  if (S.config) renderModes();
  renderLangSeg();
  applyCallLang();
  renderKeypad();
  if (S.lastFields && Object.keys(S.lastFields).length && $('#readback') && !$('#incall').hidden) {
    renderSteps(S.kind === 'request' ? S.state : null);
  }
  if (!refreshViews) return;
  if (!$('#view-dash').hidden) loadDash();
  if (!$('#view-settings').hidden) loadSettings();
}

function renderModes() {
  const c = S.config;
  const voiceLabel = c.voice === 'sarvam'
    ? uiText('Sarvam AI voice', 'सर्वम AI आवाज़')
    : uiText('Browser voice', 'ब्राउज़र आवाज़');
  const ex = c.extractor === 'rules'
    ? uiText('Rule-based', 'नियम आधारित')
    : uiText(`AI · ${c.extractor}`, `AI · ${c.extractor}`);
  $('#modes').innerHTML = (c.demo_today ? `<span class="mode mode-demo" title="DEMO_TODAY">${uiText('Demo', 'डेमो')} <b>${esc(fmtDateShort(c.today))}</b></span>` : '')
    + `<span class="mode">${esc(voiceLabel)}</span><span class="mode">${esc(ex)}</span>`;
  const d = c.today ? parseISO(c.today) : new Date();
  const hsDate = $('#hs-date');
  if (hsDate) hsDate.textContent = `${DAYS_EN[d.getDay()]} ${d.getDate()} ${MONTHS_EN[d.getMonth()]}`;
}

function setNavOpen(open) {
  const nav = document.querySelector('[data-twostep-nav]');
  if (!nav) return;
  nav.dataset.navStatus = open ? 'active' : 'not-active';
  const btn = nav.querySelector('[data-nav-toggle="toggle"]');
  const panel = $('#nav-panel');
  if (btn) btn.setAttribute('aria-expanded', String(open));
  if (panel) panel.setAttribute('aria-hidden', String(!open));
}

function bindTwoStepNav() {
  const nav = document.querySelector('[data-twostep-nav]');
  if (!nav) return;
  nav.querySelectorAll('[data-nav-toggle]').forEach((el) => {
    el.addEventListener('click', () => {
      const mode = el.dataset.navToggle;
      setNavOpen(mode === 'toggle' ? nav.dataset.navStatus !== 'active' : false);
    });
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && nav.dataset.navStatus === 'active') setNavOpen(false);
  });
}

// ------------------------------------------------------------ navigation
function show(view, scrollTop = true) {
  setNavOpen(false);
  for (const v of ['call', 'dash', 'settings']) {
    $(`#view-${v}`).hidden = v !== view;
    $(`#tab-${v}`).classList.toggle('is-active', v === view);
  }
  if (view === 'dash') loadDash();
  if (view === 'settings') loadSettings();
  phoneWatch(view === 'dash');
  if (scrollTop) window.scrollTo({ top: 0, behavior: 'smooth' });
}

function bindUI() {
  bindTwoStepNav();
  document.querySelectorAll('.tab').forEach((b) => b.addEventListener('click', () => show(b.dataset.view)));
  document.querySelectorAll('[data-goto]').forEach((b) => b.addEventListener('click', (e) => {
    const href = b.getAttribute('href');
    if (href && href.startsWith('#') && href.length > 1) {
      e.preventDefault();
      show(b.dataset.goto, false);
      const target = $(href);
      if (target) target.scrollIntoView({ behavior: 'smooth' });
      return;
    }
    show(b.dataset.goto);
  }));
  bindLangSeg();  // v4-lang
  $('#dial-btn').addEventListener('click', () => startCall({ kind: 'request' }));
  $('#again-btn').addEventListener('click', resetToPrecall);
  $('#mic-btn').addEventListener('click', onMic);
  $('#hold-chip')?.addEventListener('click', () => setHold(!S.hold));
  document.addEventListener('keydown', onHoldKey);
  $('#hangup-btn').addEventListener('click', hangup);
  bindLangMenu();  // v4-lang
  $('#sub-chip').addEventListener('click', () => {
    prefs.subs = { roman: 'en', en: 'off', off: 'roman' }[prefs.subs];
    prefs.save();
    $('#opt-subs').value = prefs.subs;
    renderSubChip();
    if (S.lastMsg) renderAgent(S.lastMsg);
  });
  renderSubChip();
  $('#keypad-chip').addEventListener('click', () => {
    const k = $('#keypad');
    k.hidden = !k.hidden;
    $('#keypad-chip').setAttribute('aria-expanded', String(!k.hidden));
    renderKeypad();
  });
  document.querySelectorAll('#keypad [data-key]').forEach((b) => b.addEventListener('click', () => pressKey(b.dataset.key)));
  $('#say-form').addEventListener('submit', (e) => {
    e.preventDefault();
    const text = $('#say-input').value.trim();
    if (!text) return;
    $('#say-input').value = '';
    sendText(text);
  });
  $('#sim-unclear').addEventListener('click', () => interruptAnd(() => sendTurn({ transcript: '', event: 'unclear' })));
  $('#sim-silence').addEventListener('click', () => interruptAnd(() => sendTurn({ event: 'no_speech' })));
  $('#say-delete').addEventListener('click', () => sendText(t(S.lang, 'delete_phrase')));
  $('#photo-input').addEventListener('change', onPhoto);
  $('#add-samples').addEventListener('click', async () => { await api('/api/samples', { method: 'POST' }); loadDash(); });
  $('#clear-samples').addEventListener('click', async () => { await api('/api/samples', { method: 'DELETE' }); loadDash(); });
  $('#settings-form').addEventListener('submit', saveSettings);
  $('#dial-form').addEventListener('submit', dialWorker);
  $('#reset-settings').addEventListener('click', async () => {
    const s = await api('/api/settings/reset', { method: 'POST' });
    S.config = await api('/api/config');
    fillSettings(s);
    $('#save-note').textContent = 'Reset to the sample settings.';
  });
  $('#opt-autolisten').addEventListener('change', (e) => { prefs.autoListen = e.target.checked; prefs.save(); });
  $('#opt-subs').addEventListener('change', (e) => { prefs.subs = e.target.value; prefs.save(); renderSubChip(); });
  $('#opt-rate').addEventListener('input', (e) => { prefs.rate = Number(e.target.value); prefs.save(); });
}

function renderSubChip() {
  const on = S.uiLang === 'hi';
  const roman = S.callId && S.lang !== 'hi' ? uiText('Subtitles: English', 'उपशीर्षक: अंग्रेज़ी') : uiText('Subtitles: Hinglish', 'उपशीर्षक: हिंग्लिश');
  $('#sub-chip').textContent = { roman, en: uiText('Subtitles: English', 'उपशीर्षक: अंग्रेज़ी'), off: on ? 'उपशीर्षक: बंद' : 'Subtitles: Off' }[prefs.subs];
}

// ------------------------------------------------------------ v4-lang: languages
const LANG_NAMES = {
  hi: { en: 'Hindi', hi: 'हिन्दी' },
  od: { en: 'Odia', hi: 'उड़िया' },
  te: { en: 'Telugu', hi: 'तेलुगु' },
  kn: { en: 'Kannada', hi: 'कन्नड़' },
};

function letterName(k, l) { return [LETTER_NAME[k] ? t(l, `l_${k}`) : k, (LETTER_NAME[k] || [k, k])[1]]; }

function renderLangSeg() {
  const langs = S.config?.languages || [
    { code: 'hi', en: 'Hindi', html: 'hi' },
    { code: 'od', en: 'Odia', html: 'or' },
    { code: 'te', en: 'Telugu', html: 'te' },
    { code: 'kn', en: 'Kannada', html: 'kn' },
  ];
  if (!langs.some((l) => l.code === S.pickLang)) S.pickLang = langs[0].code;
  applyPickLang();
  $('#lang-seg').innerHTML = langs.map((l) => {
    const label = S.uiLang === 'hi' ? (LANG_NAMES[l.code]?.hi || l.label || l.en) : (l.en || LANG_NAMES[l.code]?.en || l.code);
    return `<button type="button" role="radio" data-lang="${esc(l.code)}" aria-checked="${l.code === S.pickLang}" tabindex="${l.code === S.pickLang ? 0 : -1}">${esc(label)}</button>`;
  }).join('');
}

function pickLanguage(code, focus = false) {
  S.pickLang = code;
  applyPickLang();
  document.querySelectorAll('#lang-seg button').forEach((x) => {
    const on = x.dataset.lang === code;
    x.setAttribute('aria-checked', String(on));
    x.tabIndex = on ? 0 : -1;
    if (on && focus) x.focus();
  });
}

function bindLangSeg() {
  const seg = $('#lang-seg');
  seg.addEventListener('click', (e) => { const b = e.target.closest('button[data-lang]'); if (b) pickLanguage(b.dataset.lang); });
  seg.addEventListener('keydown', (e) => {  // a radio group: the arrow keys move the choice
    const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
    if (!step) return;
    e.preventDefault();
    const codes = [...seg.querySelectorAll('button[data-lang]')].map((b) => b.dataset.lang);
    const i = codes.indexOf(S.pickLang);
    pickLanguage(codes[(i + step + codes.length) % codes.length], true);
  });
}

function applyPickLang() {
  const dl = $('#dial-btn .dial-label');
  if (dl) dl.textContent = uiText('Start Call', 'कॉल शुरू करें');
}

function renderLangMenu() {
  $('#lang-menu').innerHTML = (S.config?.languages || []).map((l) => `<button type="button" role="menuitemradio" data-lang="${esc(l.code)}"
    aria-checked="${l.code === S.lang}"${l.code === S.lang ? ' aria-current="true"' : ''}><span lang="${esc(l.html)}">${esc(l.label)}</span><small>${esc(l.en)}</small></button>`).join('');
}

function openLangMenu(open) {
  const menu = $('#lang-menu');
  const want = open ?? menu.hidden;
  if (want && (S.ended || !S.callId)) return;
  if (want) renderLangMenu();
  menu.hidden = !want;
  $('#lang-chip').setAttribute('aria-expanded', String(want));
  if (want) (menu.querySelector('[aria-checked="true"]') || menu.querySelector('button'))?.focus();
}

function bindLangMenu() {
  const chip = $('#lang-chip');
  const menu = $('#lang-menu');
  chip.addEventListener('click', () => openLangMenu());
  menu.addEventListener('click', (e) => {
    const b = e.target.closest('button[data-lang]');
    if (!b) return;
    openLangMenu(false);
    chip.focus();
    switchLanguage(b.dataset.lang);
  });
  menu.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' || e.key === 'Tab') { openLangMenu(false); if (e.key === 'Escape') chip.focus(); return; }
    const step = { ArrowDown: 1, ArrowUp: -1 }[e.key];
    if (!step) return;
    e.preventDefault();
    const items = [...menu.querySelectorAll('button')];
    items[(items.indexOf(document.activeElement) + step + items.length) % items.length]?.focus();
  });
  document.addEventListener('click', (e) => {
    if (!menu.hidden && !menu.contains(e.target) && !chip.contains(e.target)) openLangMenu(false);
  });
}

function applyCallLang() {
  const l = S.lang;
  const h = HTML_LANG[l];
  const chip = $('#lang-chip');
  if (chip) {
    chip.textContent = S.uiLang === 'hi' ? (LANG_NAMES[l]?.hi || langLabel(l)) : (langInfo(l)?.en || LANG_NAMES[l]?.en || l);
    chip.setAttribute('aria-label', `Call language: ${langInfo(l)?.en || l}. Change`);
  }
  const rb = $('#rb-title');
  if (rb) rb.textContent = uiText('Captured details', 'दर्ज की गई जानकारी');
  const inp = $('#say-input');
  if (inp) {
    inp.setAttribute('lang', h);
    inp.placeholder = uiText('Type what the caller says…', 'जो बोला गया, यहाँ लिखें…');
  }
  const del = $('#say-delete');
  if (del) del.textContent = uiText('Delete my data', 'मेरा डेटा हटाओ');
  renderSubChip();
  if ($('#lang-menu') && !$('#lang-menu').hidden) renderLangMenu();
}

// ------------------------------------------------------------ the call
function resetToPrecall() {
  openLangMenu(false);
  $('#aftercall').hidden = true;
  $('#incall').hidden = true;
  $('#precall').hidden = false;
  S.callId = null;
  S.ended = true;
}

async function startCall({ kind = 'request', requestId = null, which = null, jump = false } = {}) {
  show('call');
  await voice.unlock();
  voice.resetForCall();
  setHold(false);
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
        ? { kind, request_id: requestId, which, jump }
        : { kind, lang: S.pickLang, caller_id: $('#caller-id').value.trim() || null },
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
  S.drafted = { allowance: null, letters: {} };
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
    $('#receipt-slot').innerHTML = `<p class="eyebrow">Simulated check-in call · ${esc(CHECKIN_LABEL[which] || which)} · ${esc(resp.request.id)}</p>
      <p class="checkin-who"><b>${esc(resp.request.id)}</b> · <span lang="${HTML_LANG[uiLang(resp.request.lang)]}">${namesText(resp.request.names, false)}</span> · job card <span class="mono">${esc(resp.request.job_card || '—')}</span></p>
      ${resp.demo_date ? `<p class="demo-note"><span class="tag tag-warn">demo</span> This call acts as if today were <b>${esc(fmtDateEn(resp.demo_date))}</b>, the deadline for this step. Answers are saved marked as a demo.</p>` : ''}`;
  }
  await handle(resp);
}

// v1.5.0: Hold, for a presenter who wants to talk to the room mid-call. Listening stops (so nothing said to the room
// is taken as an answer, and no silence is counted against the caller) until H is pressed again or the mic is tapped.
function setHold(on, resume = true) {
  S.hold = !!on;
  const chip = $('#hold-chip');
  if (chip) {
    chip.setAttribute('aria-pressed', String(S.hold));
    chip.textContent = S.hold ? uiText('Resume (H)', 'जारी रखें (H)') : uiText('Hold (H)', 'रोकें (H)');
  }
  if (S.hold) {
    if (S.listening) voice.abort();  // listenTurn sees "aborted" and goes idle (shown as on hold)
    if (!voice.speaking && !S.busy && !S.ended) setMic('idle');
    return;
  }
  if (S.ended || !S.callId) return;
  if (!S.busy && !S.listening && !voice.speaking) {
    setMic('idle');
    if (resume) listenTurn();
  }
}

function onHoldKey(e) {
  if (e.key !== 'h' && e.key !== 'H') return;
  if (e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
  const tag = (e.target && e.target.tagName) || '';
  if (/^(INPUT|TEXTAREA|SELECT)$/.test(tag) || (e.target && e.target.isContentEditable)) return;
  if (S.ended || !S.callId || $('#incall').hidden) return;
  e.preventDefault();
  setHold(!S.hold);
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
  S.lang = uiLang(resp.lang);  // the call's language, as the server keeps it (locked unless asked)
  applyCallLang();
  S.keypad = resp.keypad || null;
  S.keys = '';
  renderKeypad();
  S.state = resp.state;
  $('#call-state').textContent = S.uiLang === 'hi'
    ? (STATE_LABEL_HI[resp.state] || STATE_LABEL[resp.state] || resp.state)
    : (STATE_LABEL[resp.state] || resp.state);
  if (S.kind === 'request') renderFields(resp.fields, resp.focus);
  renderSuggestions(resp.suggestions || []);
  if (resp.request) S.request = resp.request;
  renderSteps(S.kind === 'request' ? resp.state : null);
  renderCase(S.kind === 'checkin' ? S.request : null);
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
  if (resp.allowance?.url) S.drafted.allowance = resp.allowance.url;
  if (resp.po_application?.url) S.drafted.po = resp.po_application.url;
  if (resp.letter) Object.assign(S.drafted.letters, resp.letter);
  // v1.5.0: honest: the prototype sends no SMS (that needs DLT registration); it notes one in the helper's outbox
  if (resp.sms) toast(`SMS noted in the outbox for ${resp.sms.phone} (not sent: the prototype sends no SMS): ${resp.sms.text}`, false, 7000);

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
  if (resp.ended) { openLangMenu(false); await finishCall(resp); return; }
  setMic('idle');
  const wantListen = resp.listen && !resp.await_photo && (prefs.autoListen || S.forceListen) && !S.hold;
  S.skipSpeech = false;
  S.forceListen = false;
  if (wantListen) listenTurn();
}

function renderAgent(m) {
  const fresh = S.lastMsg !== m;
  S.lastMsg = m;
  const el = $('#agent-text');
  el.textContent = m.text;
  if (fresh) { el.classList.remove('is-in'); void el.offsetWidth; el.classList.add('is-in'); }  // replay the line's entrance
  el.setAttribute('lang', HTML_LANG[uiLang(m.lang)]);
  const sub = prefs.subs === 'off' ? '' : (prefs.subs === 'en' ? m.en : (m.roman || m.en));
  $('#agent-sub').textContent = sub || '';
}

function renderCaller(fin, inter) {
  $('#caller-text').innerHTML = `${esc(fin)} <span class="interim">${esc(inter)}</span>`.trim() || '<span class="muted">…</span>';
}

const STATE_LABEL_HI = {
  CONSENT: 'सहमति', REQUEST: 'माँग विवरण', ASK: 'जानकारी पूछना', READBACK: 'पढ़कर सुनाना',
  WHICH_WRONG: 'क्या ग़लत है?', FIELD_CONFIRM: 'सुधार पुष्टि', ANYTHING_ELSE: 'कुछ और?',
  PAUSE_OFFER: 'कृषि मौसम जाँच', SHARE: 'प्रमाण सहेजा गया', CALLBACK: 'अधूरी कॉल — कॉलबैक?',
  JOBCARD_PHOTO: 'जॉब कार्ड फ़ोटो', CHECKIN_ASK: 'जाँच कॉल', CHECKIN_DAYS: 'जाँच: कार्य दिवस',
  DELETE_CONFIRM: 'डेटा हटाएँ?', ENDED: 'कॉल समाप्त', GRIEVANCE_OFFER: 'शिकायत पत्र?',
  REFUSAL_OFFER: 'प्रखंड आवेदन?', RETURNING: 'लौटने वाले कॉलर', RETURNING_NEW: 'नई माँग?',
};

const MIC_EN = {
  idle: 'Tap to talk', listening: 'Listening — stops after quiet pause', speaking: 'Speaking — tap to interrupt',
  thinking: 'Processing', off: 'Call ended',
};
const MIC_HI = {
  idle: 'बोलने के लिए टैप करें', listening: 'बोलिए — सुन रहे हैं', speaking: 'बोल रहे हैं — रोकने के लिए टैप करें',
  thinking: 'समझ रहे हैं…', off: 'कॉल समाप्त',
};
function setMic(state) {
  const m = $('#mic-btn');
  if (state === 'idle' && S.hold && !S.ended) state = 'hold';
  m.dataset.state = state;
  const cap = state === 'hold'
    ? uiText('On hold — press H or tap mic to resume', 'होल्ड पर — जारी रखने के लिए H दबाएँ या माइक टैप करें')
    : (S.uiLang === 'hi' ? (MIC_HI[state] || '') : (MIC_EN[state] || ''));
  $('#mic-caption').textContent = cap;
  $('#mic-caption').setAttribute('lang', S.uiLang === 'hi' ? 'hi' : 'en');
}

function onMic() {
  if (S.ended || !S.callId) return;
  if (S.hold) setHold(false, false);  // tapping the mic always means "go on"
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
  if (r.event === 'error' && r.error === 'lang_unsupported') {  // v4-lang: never fall back to another language
    setMic('idle');
    toast(`This browser cannot recognise ${langInfo(S.lang)?.en || S.lang} speech. Try Chrome or Edge, set SARVAM_API_KEY, or type in the helper box.`, true, 8000);
    $('#helper').open = true;
    return;
  }
  if (r.event === 'error' && r.error === 'stt_retry') {  // v1.5.0: our failure, not the caller's: ask again
    await sendTurn({ event: 'retry' });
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

// The phone keypad: the same answers the real phone line takes (phone.keypad_text on the server), for a
// noisy line or a caller who can't be understood. Names and the village still need speech.
const KEY_HINT = {  // v4-lang: the first line comes in the call's language (i18n.js kp_*)
  yes_no: '1 = yes, 2 = no',
  days: 'number of days, then #',
  start_date: 'day and month, then #: 1 4 1 2 # is 14 Dec',
  job_card: 'job card digits, * between groups, # at the end',
};

const KEY_HINT_HI = {
  yes_no: '1 = हाँ, 2 = नहीं',
  days: 'दिनों की संख्या दबाएँ, फिर #',
  start_date: 'तारीख़ और महीना, फिर #: जैसे 1 4 1 2 # = 14 दिसंबर',
  job_card: 'जॉब कार्ड के अंक, बीच में *, अंत में #',
};

function renderKeypad() {
  const hint = S.keypad
    ? (S.uiLang === 'hi' ? KEY_HINT_HI[S.keypad] : KEY_HINT[S.keypad])
    : uiText('Speech answer recommended for names and village', 'नाम और गाँव के लिए बोलकर जवाब दें');
  $('#keypad-hint').textContent = hint || '';
  $('#keypad-buf').textContent = S.keys || '';
  $('#keypad').dataset.kp = S.keypad || '';
}

function pressKey(k) {
  if (S.ended || !S.callId || S.busy) return;
  if (k === '#') { if (S.keys) sendKeys(S.keys); return; }
  S.keys = (S.keys + k).slice(0, 30);
  renderKeypad();
  if (S.keypad === 'yes_no') sendKeys(S.keys);  // one key is the whole answer, as on the phone line
}

function sendKeys(keys) {
  S.keys = '';
  renderKeypad();
  interruptAnd(() => { renderCaller(`⌨ ${keys}`, ''); sendTurn({ keys }); });
}

async function sendText(text) {
  if (S.ended || !S.callId) { toast('Start a call first.'); return; }
  interruptAnd(() => { renderCaller(text, ''); sendTurn({ transcript: text }); });
}

async function sendTurn(body) {
  if (S.busy || S.ended) return;
  S.busy = true;
  setMic('thinking');
  if (body.keys) logLine('caller', `⌨ ${body.keys}`);
  else if (body.transcript) logLine('caller', body.transcript);
  else if (body.event) logLine('caller', body.event === 'no_speech' ? '(silence)' : '(unclear audio)');
  let resp;
  try {
    resp = await api(`/api/calls/${S.callId}/turn`, { method: 'POST', body });
  } catch (e) {
    S.busy = false;
    if (e.status === 404) { callLost(); return; }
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

// The server no longer knows this call (it restarted mid-call): end it cleanly on screen
// instead of leaving the mic stuck, and say what was kept.
function callLost() {
  if (S.ended) return;
  S.ended = true;
  S.busy = false;
  clearInterval(S.timer);
  if (S.listening) voice.abort();
  voice.cancelSpeech();
  voice.stopRecordingDiscard();
  setMic('off');
  $('#incall').hidden = true;
  $('#aftercall').hidden = false;
  $('#after-eyebrow').textContent = 'Call cut off';
  $('#after-receipt').innerHTML = `<div class="empty-state">${inLang(t(S.lang, 'cut_off'), S.lang)} · The call was cut off because the server restarted.
    ${S.rid ? `Receipt <b>${esc(S.rid)}</b> is saved: open Receipts to see it.` : 'Nothing from this call was saved.'}
    Press <b>New call</b> to start again.</div>`;
}

// v4-lang: the helper picks the language from the menu under the language chip (the caller can also ask out loud).
// It is never switched by guessing from what was heard.
async function switchLanguage(next) {
  if (S.ended || !S.callId || S.busy || !next || next === S.lang) return;
  interruptAnd(async () => {
    S.busy = true;
    try {
      const resp = await api(`/api/calls/${S.callId}/language`, { method: 'POST', body: { lang: next } });
      S.busy = false;
      await handle(resp);
    } catch (e) { S.busy = false; if (e.status === 404) callLost(); else toast(e.message, true); }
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
    } catch (err) { S.busy = false; if (err.status === 404) callLost(); else toast(`Photo upload failed: ${err.message}`, true); }
  });
}

async function checkpointAudio(rid) {
  const blob = await voice.stopRecording();
  const agent = voice.lastAgentVoice;  // v1.7.0: is the agent's voice in this part? (read before the next part starts)
  if (!S.ended) voice.startRecording();
  if (!blob) return;
  try {
    const ext = blob.type.includes('mp4') ? 'm4a' : (blob.type.includes('ogg') ? 'ogg' : 'webm');
    const rec = await uploadFile(`/api/requests/${rid}/audio`, new File([blob], `call.${ext}`, { type: blob.type }),
      agent ? { agent_voice: agent } : {});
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
  } catch (e) { if (e.status === 404) callLost(); else toast(e.message, true); }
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
    const agent = voice.lastAgentVoice;
    if (blob) {
      try {
        const ext = blob.type.includes('mp4') ? 'm4a' : (blob.type.includes('ogg') ? 'ogg' : 'webm');
        await uploadFile(`/api/requests/${S.rid}/audio`, new File([blob], `call-end.${ext}`, { type: blob.type }),
          agent ? { agent_voice: agent } : {});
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
      ? `${inLang(t(S.lang, 'data_deleted'), S.lang)} All data for this caller was deleted.`
      : `${inLang(t(S.lang, 'nothing_saved'), S.lang)} Nothing was saved for this call.`}${resp.sms ? `<p class="small">SMS in the outbox (not sent): ${esc(resp.sms.text)}</p>` : ''}</div>`;
  } else if (rec) {
    $('#after-eyebrow').textContent = S.kind === 'checkin' ? 'Check-in call ended' : 'Call ended';
    after.innerHTML = draftedHTML(resp) + receiptHTML(rec, { live: false });
    bindReceipt(after, rec);
  } else {
    $('#after-eyebrow').textContent = 'Call ended';
    after.innerHTML = `<div class="empty-state">No request was recorded.${resp.sms ? `<p class="small">SMS in the outbox (not sent): ${esc(resp.sms.text)}</p>` : ''}</div>`;
  }
}

function draftedHTML(resp) {
  const docs = [];
  if (S.drafted.allowance) docs.push([S.drafted.allowance, t(S.lang, 'allowance_app'), 'Allowance request']);
  if (S.drafted.po) docs.push([S.drafted.po, t(S.lang, 'po_app'), 'Application to the block office']);
  for (const [k, url] of Object.entries(S.drafted.letters)) docs.push([url, ...letterName(k, S.lang)]);
  let html = '';
  if (docs.length) {
    const who = S.request ? ` · for ${esc(S.request.id)}, ${namesText(S.request.names, false)}` : '';
    html += `<div class="empty-state drafted"><b>${inLang(t(S.lang, 'drafted'), S.lang)} · Drafted in this call${who}</b><ul>${docs.map(([u, local, en]) => `<li><a href="${esc(u)}" target="_blank" rel="noopener">${ic('doc')} ${inLang(local, S.lang)} · ${esc(en)}</a></li>`).join('')}</ul>
      <p class="small">Drafts for the union to check before anything is sent. The union and block office contacts were given; no money was promised.</p></div>`;
  }
  if (resp.calls_stopped) html += `<div class="empty-state">${ic('bell-off')} The worker asked for no more calls. Nothing else changed: the receipt stays as it is.</div>`;
  return html;
}

// ------------------------------------------------------------ the Act's clocks
// v1.7.0: a drafted letter is not a sent one, and an appeal's filing deadline is not its decision deadline
function stepEn(st) {
  if (st.key === 'escalated') return st.sent ? 'Sent to the district' : 'Draft prepared for the district · not sent yet';
  if (st.key === 'appeal') return st.filed_on ? `Appeal filed ${fmtDateShort(st.filed_on)} · filing deadline (45 days)`
    : `${st.drafted ? 'Appeal drafted · ' : ''}Appeal filing deadline · 45 days from the order`;
  return (STEP_LABEL[st.key] || [st.key, st.key])[1];
}

function timelineHTML(r, min = 3) {
  const steps = r.steps || [];
  if (steps.length < min) return '';
  return `<ol class="steps" aria-label="Deadlines">${steps.map((st) => {
    const en = stepEn(st);
    const hi = STEP_LABEL[st.key] ? t(r.lang, `s_${st.key}`) : st.key;
    const extra = st.key === 'grievance' && st.reg_no ? ` · ${esc(st.reg_no)}` : (st.estimated ? ` · ${uiText('est.', 'अनुमानित')}` : '');
    const lbl = S.uiLang === 'hi' ? hi : en;
    return `<li class="st st-${esc(st.state)}" title="${esc(st.law || '')}"><span class="st-dot" aria-hidden="true">${STEP_MARK[st.state] || ''}</span>
      <b>${esc(lbl)}</b><span class="st-date">${esc(fmtDateShort(st.date))}${extra}</span>
      <span class="sr-only">${{ done: 'done', late: 'deadline missed', next: 'next', later: 'later' }[st.state] || ''}</span></li>`;
  }).join('')}</ol>`;
}

function checkinButtons(r) {
  if (r.calls_stopped) return '';
  const today = S.today || S.config?.today || '';
  const phoneOk = !!(S.config?.phone?.dial && r.channel === 'phone');  // the caller's own number, from the phone network
  return Object.entries(r.checkins_open || {}).map(([which, iso]) => {
    const jump = !!(S.config?.demo_tools && iso > today);
    const tel = phoneOk ? `<button class="btn btn-ink" type="button" data-phonecall="${esc(which)}" data-rid="${esc(r.id)}"${jump ? ' data-jump="1"' : ''}
      title="A real call to ${esc(r.phone)}${jump ? `, acting as if today were ${esc(fmtDateEn(iso))}` : ''}">${ic('phone')} Call their phone <small>${esc(CHECKIN_LABEL[which] || which)}</small></button>` : '';
    return `<button class="btn btn-line" type="button" data-checkin="${esc(which)}" data-rid="${esc(r.id)}"${jump ? ' data-jump="1"' : ''}
      title="${jump ? `Demo: the call acts as if today were ${esc(fmtDateEn(iso))}` : 'Simulate this check-in call now'}">${ic('phone')} ${esc(CHECKIN_LABEL[which] || which)} <small>${jump ? 'demo · ' : ''}${esc(fmtDateShort(iso))}</small></button>${tel}`;
  }).join('');
}

// v1.6.0: what happened to the paper at the panchayat: stamped (the official receipt date replaces the provisional call date), refused, or
// neither yet (the due date counted from the call is provisional). Each change is a line in the record book.
function applicationHTML(r) {
  const workGiven = r.status === 'work_given';
  const c = r.case || {};
  const st = c.application?.stamped_on;
  const ref = c.refused?.on;
  const field = (label, name, value) => `<label>${label}<input class="input mono" type="date" name="${name}" value="${esc(value || '')}" data-was="${esc(value || '')}"></label>`;
  const state = st ? `official receipt date ${fmtDateShort(st)}`
    : ref ? `refused ${fmtDateShort(ref)}${c.refused.via === 'voice' ? ' (said on a check-in call)' : ''}`
      : 'not stamped yet · due date provisional';
  // v1.7.0: the requested start, the official receipt date and the allocation deadline, labelled apart
  const dates = `<p class="case-dates small">Requested start: <b>${r.start_date ? esc(fmtDateEn(r.start_date)) : '—'}</b>
    · Official receipt (stamp) date: <b>${st ? esc(fmtDateEn(st)) : 'not entered yet'}</b>
    · Allocation deadline: <b>${r.due_date ? esc(fmtDateEn(r.due_date)) : '—'}</b>${r.due_provisional ? ' (provisional)' : ''}
    <br><small>The deadline is 15 days after the later of the official receipt date and the requested start (Sec. 11(1)).</small></p>`;
  // v1.6.1: before the due date the letter to the Ombudsperson is about a refusal (nothing is late yet)
  const late = !workGiven && (r.display_status === 'overdue' || ref ||
    (c.grievance?.filed_on && r.days_left != null && r.days_left < 0));
  return `<details class="case-form"${ref && !st ? ' open' : ''}><summary>Application at the panchayat <small>${esc(state)}</small></summary>
    ${dates}
    <form data-case="${esc(r.id)}">
      ${field('Official receipt (stamp) date', 'stamped_on', st)}${field('Refused on', 'refused_on', ref)}
      <button class="btn btn-ink btn-sm" type="submit">Save</button>
      ${ref && !workGiven ? `<button class="btn btn-line btn-sm" type="button" data-letter="refusal" data-rid="${esc(r.id)}">Draft block-office application + refusal complaint</button>` : ''}
      ${late ? `<button class="btn btn-line btn-sm" type="button" data-letter="ombudsperson" data-rid="${esc(r.id)}">Draft letter to the Ombudsperson</button>` : ''}
    </form></details>`;
}

function caseHTML(r) {
  if (!(r.steps || []).length) return '';
  const c = r.case || {};
  const g = c.grievance || {};
  const letters = r.urls?.letters || {};
  const links = Object.keys(letters).map((k) => `<a class="btn btn-stamp" href="${esc(letters[k])}" target="_blank" rel="noopener">${ic('doc')} ${inLang(letterName(k, r.lang)[0], r.lang)} <small>${esc(letterName(k, r.lang)[1])}</small></a>`).join('');
  const work = r.status === 'work_given';
  const showForm = work || r.status === 'overdue' || g.filed_on;
  const field = (label, name, value, type = 'date') => `<label>${label}<input class="input${type === 'date' ? ' mono' : ''}" type="${type}" name="${name}" value="${esc(value || '')}" data-was="${esc(value || '')}"${type === 'text' ? ' maxlength="40"' : ''}></label>`;
  const form = showForm ? `<details class="case-form"><summary>${work ? 'Wage dates' : 'Complaint dates'} <small>for the helper · each change is a line in the record book</small></summary>
    <form data-case="${esc(r.id)}">
      ${work ? field('Muster roll closed on', 'muster_closed_on', c.wages?.muster_closed_on)
    + field('Confirmed unpaid wages (₹)', 'unpaid_wages', c.wages?.unpaid_amount, 'text')
    : field('Complaint submitted on', 'grievance_filed_on', g.filed_on) + (g.filed_on ? field('Registration no.', 'grievance_reg_no', g.reg_no, 'text') + field('Order on it', 'order_on', c.order?.on) : '')}
      <button class="btn btn-ink btn-sm" type="submit">Save</button>
      ${g.filed_on ? `<button class="btn btn-line btn-sm" type="button" data-letter="grievance" data-rid="${esc(r.id)}">Redraft complaint</button>` : ''}
      ${c.order?.on ? `<button class="btn btn-line btn-sm" type="button" data-letter="appeal" data-rid="${esc(r.id)}">Draft appeal</button>` : ''}
      ${work && c.wages?.reported_unpaid_on && !c.wages_paid_on ? `<button class="btn btn-line btn-sm" type="button" data-letter="wages" data-rid="${esc(r.id)}">Update unpaid-wages draft</button>` : ''}
    </form>
    ${!work && (c.escalation?.drafted_on || c.order?.on) ? `<form data-case="${esc(r.id)}">
      ${c.escalation?.drafted_on ? field('District letter sent on', 'escalation_sent_on', c.escalation.sent_on) : ''}
      ${c.order?.on ? field('Appeal filed on', 'appeal_filed_on', c.appeal?.filed_on) : ''}
      <button class="btn btn-ink btn-sm" type="submit">Save</button>
      <small class="muted">The district letter shows as "Draft prepared" until you enter the day it was sent. An appeal is due 45 days after the order; the appeal must be decided 30 days after it is filed.</small>
    </form>` : ''}
    ${g.filed_on && !g.reg_no ? '<p class="small muted">The registration number is given by the office when the complaint is submitted. Enter it above: letters already drafted are drafted again with it.</p>' : ''}
    </details>` : '';
  const stopped = r.calls_stopped ? `<p class="calls-stopped">${ic('bell-off')} The worker asked for no more calls on this receipt.
    <button class="btn btn-line btn-sm" type="button" data-allow="${esc(r.id)}">Worker asked to resume calls</button></p>` : '';
  return `${stopped}${links ? `<div class="letters">${links}</div>` : ''}${applicationHTML(r)}${form}`;
}

async function saveCase(form) {
  const body = {};
  form.querySelectorAll('input[name]').forEach((i) => {
    const v = i.value.trim();
    if (v === i.dataset.was) return;
    if (!v && i.name === 'grievance_filed_on') return;  // a complaint date can be corrected, not removed
    body[i.name] = v || null;
  });
  if (!Object.keys(body).length) { toast('Nothing changed.'); return; }
  form.querySelector('.case-error')?.remove();
  try {
    await api(`/api/requests/${form.dataset.case}/case`, { method: 'PUT', body });
    toast('Saved. The deadlines now run from these dates.');
  } catch (err) {
    // v1.7.0: keep what was typed (the page is not reloaded) and say why, next to the form, until the next try
    toast(err.message, true);
    const msg = document.createElement('p');
    msg.className = 'case-error';
    msg.setAttribute('role', 'alert');
    msg.textContent = `Not saved: ${err.message}`;
    form.append(msg);
    return;
  }
  loadDash();
}

// ------------------------------------------------------------ read-back panel
const FIELD_META = [  // v4-lang: [key, icon, English, the call-language label's key in i18n.js]
  ['names', 'user', 'Names', 'f_names'],
  ['job_card', 'card', 'Job card', 'f_job_card'],
  ['village', 'home', 'Village', 'f_village'],
  ['start_date', 'calendar', 'From', 'f_start'],
  ['days', 'hourglass', 'Days', 'f_days'],
  ['phone', 'phone', 'Phone · caller ID', null],
];

function jobCardBoxes(groups) {
  return `<div class="boxes">${groups.map((g) => {
    if (g.startsWith('/')) return `<span class="slash">/</span><span>${[...g.slice(1)].map((c) => `<b>${esc(c)}</b>`).join('')}</span>`;
    return `<span>${[...g].map((c) => `<b>${esc(c)}</b>`).join('')}</span>`;
  }).join('')}</div>`;
}

function fieldValue(key, f) {
  const hi = S.uiLang === 'hi';
  switch (key) {
    case 'names': return f.names?.length ? (hi ? namesText(f.names, false) : esc(f.names.map((n) => n.roman || n.name).join(', '))) : null;
    case 'job_card':
      if (f.job_card) return jobCardBoxes(f.job_card_groups || []);
      if (f.card_held) return `${ic('alert')} ${uiText('With panchayat — number pending', t(S.lang, 'card_held'))}`;
      return f.job_card_photo ? `${ic('camera')} ${uiText('Photo attached — pending review', t(S.lang, 'photo_check'))}` : null;
    case 'village': return f.village ? esc(hi ? f.village : (f.village_roman || f.village)) : null;
    case 'start_date': return f.start_date ? esc(hi ? (f.start_date_local || f.start_date_hi || f.start_date_en) : f.start_date_en) : null;
    case 'days': return f.days ? `${f.days} ${uiText('days', t(S.lang, 'days_unit'))}` : null;
    case 'phone': return f.phone ? `<span class="mono">${esc(f.phone)}</span>` : null;
    default: return null;
  }
}

function renderFields(f, focus) {
  if (!f) return;
  const labelsHi = { names: 'नाम', job_card: 'जॉब कार्ड', village: 'गाँव', start_date: 'शुरुआत की तारीख़', days: 'दिन', phone: 'फ़ोन नंबर' };
  const labelsEn = { names: 'Names', job_card: 'Job card', village: 'Village', start_date: 'Start date', days: 'Days', phone: 'Phone' };
  $('#rb-list').innerHTML = FIELD_META.map(([key, icon]) => {
    const label = S.uiLang === 'hi' ? labelsHi[key] : labelsEn[key];
    const val = fieldValue(key, f);
    const raw = JSON.stringify(f[key] ?? null) + (key === 'job_card' ? String(f.job_card_photo) : '');
    const isNew = val && S.lastFields[key] !== undefined && S.lastFields[key] !== raw;
    S.lastFields[key] = raw;
    const isFocus = focus === key || (focus === 'all' && key !== 'phone');
    return `<div class="rb-row${isFocus ? ' is-focus' : ''}${isNew ? ' is-new' : ''}" data-f="${key}">
      <dt><span class="rb-icon" aria-hidden="true">${ic(icon)}</span>${esc(label)}</dt>${val ? `<dd>${val}</dd>` : `<dd class="empty">${uiText('Pending', 'अभी बाकी')}</dd>`}</div>`;
  }).join('');
}

// The steps of a request call, shown in the stage's call bar.
const CALL_STEPS = [
  ['Consent', 'सहमति', ['CONSENT']],
  ['Details', 'विवरण', ['REQUEST', 'ASK', 'JOBCARD_PHOTO']],
  ['Read-back', 'पुष्टि', ['READBACK', 'WHICH_WRONG', 'FIELD_CONFIRM', 'ANYTHING_ELSE', 'PAUSE_OFFER']],
  ['Receipt', 'रसीद', ['SHARE', 'CALLBACK']],
  ['Union copy', 'यूनियन कॉपी', ['ENDED']],
];

function renderSteps(state) {
  const ol = $('#callsteps');
  if (!state) { ol.innerHTML = ''; S.step = 0; return; }
  const i = CALL_STEPS.findIndex((st) => st[2].includes(state));
  if (i >= 0 && !(state === 'ENDED' && !S.rid)) S.step = i;
  const now = state === 'ENDED' && S.rid ? CALL_STEPS.length : (S.step || 0);
  ol.innerHTML = CALL_STEPS.map(([en, hi], k) => {
    const cls = k < now ? 'is-done' : (k === now ? (state === 'CALLBACK' ? 'is-warn' : 'is-now') : '');
    const lbl = S.uiLang === 'hi' ? hi : en;
    return `<li class="cs ${cls}"${k === now ? ' aria-current="step"' : ''}><span class="cs-dot">${k < now ? ic('check') : k + 1}</span>
      <span class="cs-label">${esc(lbl)}</span></li>`;
  }).join('');
}

// A check-in call: the receipt it is about, with the Act's clocks as they move during the call.
function renderCase(r) {
  const box = $('#case-slot');
  if (!r) { box.innerHTML = ''; return; }
  const docs = Object.entries(r.urls?.letters || {}).map(([k, u]) => `<a class="btn btn-stamp btn-sm" href="${esc(u)}" target="_blank" rel="noopener">${ic('doc')} ${inLang(letterName(k, r.lang)[0], r.lang)} <small>${esc(letterName(k, r.lang)[1])}</small></a>`);
  if (r.urls?.allowance_pdf) docs.unshift(`<a class="btn btn-stamp btn-sm" href="${esc(r.urls.allowance_pdf)}" target="_blank" rel="noopener">${ic('doc')} ${inLang(t(r.lang, 'allowance'), r.lang)} <small>Allowance request</small></a>`);
  const color = STATUS[r.color] ? r.color : 'amber';
  box.innerHTML = `<article class="case-card">
    <div class="req-top"><span class="req-id">${esc(r.id)}</span><span class="pill pill-${color}">${inLang(t(r.lang, `st_${color}`), r.lang)} · ${STATUS[color].en}</span></div>
    <p class="req-names">${namesText(r.names, false)} <small>${esc((r.names || []).map((n) => n.roman).join(', '))}</small></p>
    <p class="case-due">${r.village ? `${esc(r.village)} · ` : ''}Work due <b>${esc(fmtDateEn(r.due_date))}</b></p>
    ${timelineHTML(r, 2)}
    ${docs.length ? `<div class="letters">${docs.join('')}</div>` : ''}
  </article>`;
}

function renderSuggestions(list) {
  $('#suggestions').innerHTML = list.map((s, i) => {
    const main = S.uiLang === 'hi' ? esc(s.text) : esc(s.en || s.text);
    const sub = S.uiLang === 'hi' && s.en ? `<small lang="en">${esc(s.en)}</small>` : '';
    return `<button type="button" data-i="${i}" title="${esc(s.text)}">${main}${sub}</button>`;
  }).join('') || `<span class="muted small">${uiText('Speak now, or type below.', 'बोलें, या नीचे लिखें।')}</span>`;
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
  const l = uiLang(r.lang);  // v4-lang: the receipt's own language, English next to it
  const L = (key, vars) => inLang(t(l, key, vars), l);
  const color = r.color || 'amber';
  const now = new Date();
  const cp = partsOf(r.created_at) || { y: now.getFullYear(), mo: now.getMonth(), d: now.getDate(), h: '00', mi: '00' };
  const stampDate = `${String(cp.d).padStart(2, '0')} ${MONTHS_EN[cp.mo].toUpperCase()} ${cp.y}`;
  // v1.6.0: a receipt saved while the job card is held is still a dated receipt ("recorded"), not a call cut short
  const incomplete = r.display_status === 'incomplete' && !r.card_held;
  const pillLabel = (c) => (S.uiLang === 'hi' ? STATUS[c].hi : STATUS[c].en);
  const dueTitle = uiText(incomplete ? 'Incomplete request' : 'Work request recorded', incomplete ? 'अधूरी माँग' : 'काम की माँग दर्ज');
  let due = '';
  if (r.display_status === 'work_given') {
    due = `<div class="due is-green"><div class="due-count">✓</div><div class="due-text"><b>${pillLabel('green')}</b>${r.days_worked ? ` — ${r.days_worked} ${uiText('days logged', 'दिन दर्ज')}` : ''}</div></div>`;
  } else if (r.display_status === 'overdue' && r.days_left >= 0) {
    due = `<div class="due is-red"><div class="due-count">!</div><div class="due-text"><b>${uiText('No work given at check-in', 'जाँच में काम नहीं मिला')}</b>
      ${r.urls?.allowance_pdf ? ` · <a href="${esc(r.urls.allowance_pdf)}" target="_blank" rel="noopener">${uiText('Allowance request PDF', 'भत्ता आवेदन PDF')}</a>` : ''}</div></div>`;
  } else if (r.card_held) {
    due = `<div class="due"><div class="due-count">…</div><div class="due-text"><b>${uiText('Due date pending card number', 'कार्ड नंबर जुड़ने पर तारीख़ तय होगी')}</b> · ${uiText('counted from', 'गणना शुरू')} ${fmtDateEn(r.created_at.slice(0, 10))}</div></div>`;
  } else if (!incomplete && r.due_date) {
    const total = Math.max(1, Math.round((parseISO(r.due_date) - new Date(cp.y, cp.mo, cp.d)) / 86400000));
    const left = r.days_left;
    const pct = Math.max(0, Math.min(100, ((total - Math.max(0, left)) / total) * 100));
    due = `<div class="due"><div class="due-count" style="color:var(--${left < 0 ? 'red' : 'ink'})">${Math.abs(left)}</div>
      <div class="due-text">${left < 0 ? uiText('Days overdue', 'दिन देर') : uiText('Days remaining', 'दिन शेष')}<br><b>${uiText('Work due by', 'काम की अंतिम तारीख़')} ${S.uiLang === 'hi' ? fmtDateLocal(r.due_date, l) : fmtDateEn(r.due_date)}</b>${r.due_provisional ? ` <small>(${uiText('provisional', 'अस्थायी')})</small>` : ''}
      <div class="due-bar"><i style="width:${pct}%"></i></div></div></div>`;
  }
  const pdf = r.urls?.application_pdf;
  const png = r.urls?.application_png;
  const doc = pdf ? `<a class="doc" href="${esc(pdf)}" target="_blank" rel="noopener">
      ${png ? `<img class="doc-thumb" src="${esc(png)}" alt="Application PDF preview">` : ''}
      <span class="doc-file">${ic('doc')}<span><b>${esc(r.id)}-aavedan.pdf</b><small>${uiText('Application PDF', 'आवेदन PDF')} · ${cp.h}:${cp.mi}</small></span></span></a>` : '';
  const seal = sealHTML(r);
  return `<article class="receipt${live ? ' is-live' : ''}" data-rid="${esc(r.id)}">
    <div class="receipt-head"><div><div class="receipt-kicker">${uiText('Receipt', 'रसीद')} ${r.sample ? `<span class="tag">${uiText('sample', 'नमूना')}</span>` : ''}</div>
      <h3 class="receipt-title">${dueTitle}</h3></div>
      <span class="pill pill-${color}">${pillLabel(color)}</span></div>
    <div class="receipt-body">
      <div class="receipt-main">
        <div class="receipt-id">${esc(r.id)} · ${stampDate}</div>
        <p class="receipt-meta">${uiText('Recorded', 'दर्ज')} ${fmtDT(r.created_at)} IST · <span class="mono">${esc(r.phone || '')}</span></p>
        <dl class="receipt-rows">
          <dt>${uiText('Names', 'नाम')}</dt><dd>${namesText(r.names, S.uiLang !== 'hi')}</dd>
          <dt>${uiText('Village', 'गाँव')}</dt><dd>${esc(S.uiLang === 'en' && r.village_roman ? r.village_roman : (r.village || '—'))}</dd>
          <dt>${uiText('Start date', 'शुरुआत')}</dt><dd>${r.start_date ? (S.uiLang === 'hi' ? fmtDateLocal(r.start_date, l) : fmtDateEn(r.start_date)) : '—'}</dd>
          <dt>${uiText('Days requested', 'दिन')}</dt><dd>${r.days ?? '—'}</dd>
          <dt>${uiText('Job card', 'जॉब कार्ड')}</dt><dd class="mono">${r.job_card ? esc(r.job_card) : r.card_held ? uiText('With panchayat — number pending', 'पंचायत के पास — नंबर बाकी') : esc(r.job_card_photo ? uiText('Photo pending review', 'फ़ोटो जाँच बाकी') : '—')}</dd>
        </dl>
        ${due}
      </div>
      ${seal || doc ? `<div class="receipt-side">${seal}${doc}</div>` : ''}
      <div class="receipt-foot">
        ${live ? '' : timelineHTML(r, 2)}
        ${incomplete && !r.card_held ? `<p class="union-line">${r.callback_requested ? `${ic('phone')} ${uiText('Union volunteer callback requested.', 'यूनियन कॉलबैक का अनुरोध दर्ज।')}` : uiText('No callback requested.', 'कॉलबैक का अनुरोध नहीं।')}</p>` : ''}
        ${r.card_held ? `<p class="union-line">${ic('card')} ${uiText('Job card held by panchayat: add card number in Receipts.', 'जॉब कार्ड पंचायत के पास: बाद में नंबर जोड़ें।')}</p>` : ''}
        ${pdf ? `<div class="receipt-actions">
          <button class="btn-primary btn-sm" type="button" data-act="share">${ic('share')} ${uiText('Share PDF', 'PDF साझा करें')}</button>
          <a class="btn-ghost btn-sm" href="${esc(pdf)}" download>${ic('download')} ${uiText('Download', 'डाउनलोड')}</a>
          <label class="btn-stamp btn-sm">${ic('camera')} ${uiText('Stamped copy', 'मोहर वाली कॉपी')}<input type="file" accept="image/*" capture="environment" hidden data-act="stamped"></label>
        </div>` : ''}
        ${r.urls?.stamped_photo ? `<div class="stamped-ok"><img src="${esc(r.urls.stamped_photo)}" alt="">✓ ${uiText('Stamped copy saved', 'मोहर वाली कॉपी सेव हो गई')}</div>` : ''}
        ${incomplete && !r.card_held ? '' : `<p class="union-line">${r.shared_with_union ? `${ic('send')} ${uiText('Shared with the workers’ union.', 'यूनियन के साथ साझा किया गया।')}` : (live ? uiText('Union copy: waiting for answer…', 'यूनियन कॉपी: जवाब की प्रतीक्षा…') : uiText('Union copy: not shared.', 'यूनियन कॉपी: साझा नहीं।'))}</p>`}
        ${recsHTML(r.urls?.audio, r.audio_agent)}
      </div>
    </div>
  </article>`;
}

// Call recordings, folded away (the browser's audio player is big and grey).
// v1.7.0: each part says whether the agent's voice is in it (the browser's own voice cannot be recorded by a web page).
const AGENT_IN_REC = {
  recorded: 'Both voices: the worker and the agent.',
  partly: 'The worker, and the agent’s Sarvam lines. Lines read in the browser’s own voice are not in the audio (a web page cannot record that voice); their words are saved as text with the call.',
  not_recorded: 'The worker’s voice only: the agent spoke in the browser’s own voice, which a web page cannot record. The agent’s words are saved as text with the call. Set SARVAM_API_KEY to record both voices.',
};
function recsHTML(urls, agents = []) {
  if (!urls || !urls.length) return '';
  return `<details class="recs"><summary>${ic('play')} Call recording · ${urls.length} part${urls.length === 1 ? '' : 's'}</summary>
    ${urls.map((u, i) => `<audio controls preload="none" src="${esc(u)}"></audio>${AGENT_IN_REC[agents?.[i]] ? `<p class="rec-note">${esc(AGENT_IN_REC[agents[i]])}</p>` : ''}`).join('')}</details>`;
}

// A receipt from a call has a line in the record book: show its QR code and fingerprint.
function sealHTML(r) {
  const s = r.seal;
  if (!s) return '';
  const local = ['localhost', '127.0.0.1', '[::1]'].includes(location.hostname);
  const hint = (!S.config?.public_url && local)
    ? '<p class="seal-hint">Phones cannot open “localhost”. Add a public address in Settings so the QR code opens on any phone.</p>' : '';
  const bad = s.details_ok === false;
  return `<div class="seal${bad ? ' is-bad' : ''}">
    <a class="seal-qr" href="${esc(s.path)}" target="_blank" rel="noopener" aria-label="Check ${esc(r.id)}"><img src="${esc(s.qr)}" alt="QR code to check ${esc(r.id)}" width="112" height="112"></a>
    <div class="seal-text">
      <div class="seal-title">${bad ? `${ic('alert')} ${uiText('Modified after creation', 'बनने के बाद बदलाव पाया गया')}` : `${ic('lock')} ${uiText('Verified record', 'सत्यापित रसीद')}`}</div>
      <div class="seal-code mono">${esc(s.code)}</div>
      <div class="seal-sub">${uiText(`SHA-256 · Line ${s.line}`, `SHA-256 · पंक्ति ${s.line}`)}</div>
      <a class="seal-link" href="${esc(s.path)}" target="_blank" rel="noopener">${uiText('Verify record', 'रसीद जाँचें')} ${ic('link')}</a>
      ${hint}
    </div></div>`;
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
      await navigator.share({ files: [file], title: `${t(r.lang, 'brand')} ${r.id}`, text: t(r.lang, 'share_text', { id: r.id }) });
      return;
    }
  } catch (e) {
    if (e && e.name === 'AbortError') return;
  }
  window.open(url, '_blank', 'noopener');
}

// ------------------------------------------------------------ dashboard
async function loadDash() {
  phoneBox();
  let data;
  try { data = await api('/api/requests'); } catch (e) { toast(e.message, true); return; }
  const reqs = data.requests;
  S.today = data.today;
  const counts = { green: 0, amber: 0, red: 0, grey: 0 };
  reqs.forEach((r) => { counts[r.color] = (counts[r.color] || 0) + 1; });
  $('#totals').innerHTML = ['amber', 'red', 'green', 'grey'].map((c) => `<span class="kpi kpi-${c}"><b>${counts[c]}</b><span>${S.uiLang === 'hi' ? STATUS[c].hi : STATUS[c].en}</span></span>`).join('');
  const b = data.book || {};
  $('#book-line').innerHTML = !b.lines ? `${ic('book')} ${uiText('Record book is empty. Receipts added from calls appear here.', 'रिकॉर्ड बुक खाली है। कॉल से बनी रसीदें यहाँ जुड़ेंगी।')}`
    : (b.ok ? `<span>${ic('book')} ${uiText('Record book', 'रिकॉर्ड बुक')}</span>
        <span>${ic('check')} <b>${b.lines}</b> ${uiText(`linked record${b.lines === 1 ? '' : 's'}`, 'जुड़े रिकॉर्ड')}</span>
        <span class="mono">${esc(b.head)}</span>
        <a href="/api/book" download="kaam-ki-rasid-record-book.json">${ic('download')} ${uiText('Download ledger', 'लेजर डाउनलोड करें')}</a>`
      : `<span class="flag-bad">${ic('alert')} ${uiText(`Record book integrity broken at line ${b.broken_at}.`, `रिकॉर्ड बुक में पंक्ति ${b.broken_at} पर बदलाव मिला।`)}</span>`);
  $('#village-table').innerHTML = data.villages.length ? `<table class="vtable"><thead><tr><th>${uiText('Village', 'गाँव')}</th><th>${uiText('Total', 'कुल')}</th><th>${uiText('Waiting', 'प्रतीक्षा')}</th><th>${uiText('Overdue', 'विलंब')}</th><th>${uiText('Given', 'मिला')}</th></tr></thead><tbody>
    ${data.villages.map((v) => `<tr><td>${esc(S.uiLang === 'en' && v.village_roman ? v.village_roman : v.village)}</td>
      <td class="n">${v.total}</td><td class="n">${v.waiting || 0}</td><td class="n ${v.overdue ? 'red' : ''}">${v.overdue || 0}</td><td class="n green">${v.work_given || 0}</td></tr>`).join('')}
    </tbody></table>` : `<div class="empty-state">${uiText('No requests recorded yet.', 'अभी कोई अनुरोध दर्ज नहीं है।')}</div>`;
  $('#req-list').innerHTML = reqs.length ? reqs.map(reqCard).join('') : `<div class="empty-state">${uiText('No receipts yet — start a call to generate one.', 'अभी कोई रसीद नहीं है — कॉल शुरू करें।')}</div>`;
  $('#req-list').querySelectorAll('[data-checkin]').forEach((b) => b.addEventListener('click', () => startCall({ kind: 'checkin', requestId: b.dataset.rid, which: b.dataset.checkin, jump: !!b.dataset.jump })));
  $('#req-list').querySelectorAll('[data-phonecall]').forEach((b) => b.addEventListener('click', async () => {
    b.disabled = true;
    try {
      const out = await api(`/api/requests/${b.dataset.rid}/phone-call`, { method: 'POST', body: { which: b.dataset.phonecall, jump: !!b.dataset.jump } });
      toast(`Calling ${out.to}${out.demo_date ? ` · demo date ${fmtDateEn(out.demo_date)}` : ''}. The call shows up above.`);
      pollPhone();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (err) { toast(err.message, true); b.disabled = false; }
  }));
  $('#req-list').querySelectorAll('form[data-case]').forEach((f) => f.addEventListener('submit', (e) => { e.preventDefault(); saveCase(f); }));
  $('#req-list').querySelectorAll('form[data-card]').forEach((f) => f.addEventListener('submit', async (e) => {
    e.preventDefault();
    const jc = f.querySelector('input[name="job_card"]').value.trim();
    if (!jc) { toast('Type the job card number first.', true); return; }
    try {
      await api(`/api/requests/${f.dataset.card}/card`, { method: 'PUT', body: { job_card: jc } });
      toast('Card number added. The allocation deadline is now shown.');
    } catch (err) { toast(err.message, true); }
    loadDash();
  }));
  $('#req-list').querySelectorAll('[data-letter]').forEach((b) => b.addEventListener('click', async () => {
    try {
      const rec = await api(`/api/requests/${b.dataset.rid}/letters/${b.dataset.letter}`, { method: 'POST' });
      const url = rec.urls?.letters?.[b.dataset.letter];
      toast('Drafted. Open it from the letters row.');
      if (url) window.open(url, '_blank', 'noopener');
    } catch (err) { toast(err.message, true); }
    loadDash();
  }));
  $('#req-list').querySelectorAll('[data-allow]').forEach((b) => b.addEventListener('click', async () => {
    try {
      await api(`/api/requests/${b.dataset.allow}/case`, { method: 'PUT', body: { calls_stopped: false } });
      toast('Check-in calls are on again for this receipt.');
    } catch (err) { toast(err.message, true); }
    loadDash();
  }));
  $('#req-list').querySelectorAll('[data-tamper]').forEach((b) => b.addEventListener('click', async () => {
    try {
      const rec = await api(`/api/requests/${b.dataset.tamper}/tamper`, { method: 'POST' });
      toast(rec.seal?.demo_changed ? 'Dates moved two days later in the database. The check page now shows red.' : 'Put back. The check page is green again.');
    } catch (err) { toast(err.message, true); }
    loadDash();
  }));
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
  const dueTxt = r.due_date ? `${fmtDateEn(r.due_date)}${tail}${r.due_provisional ? ' · provisional until the stamp date' : ''}`
    : r.card_held ? 'fixed when the card number is added' : '—';
  const tampered = !!(r.seal && r.seal.details_ok === false);
  const checkins = incomplete ? '' : checkinButtons(r);
  const proof = [
    r.urls.application_pdf ? `<a class="btn btn-line" href="${esc(r.urls.application_pdf)}" target="_blank" rel="noopener">${ic('doc')} Original work-demand PDF</a>` : '',
    r.urls.allowance_pdf ? `<a class="btn btn-stamp" href="${esc(r.urls.allowance_pdf)}" target="_blank" rel="noopener">${ic('doc')} ${inLang(t(r.lang, 'allowance'), r.lang)} PDF</a>` : '',
    r.urls.po_application_pdf ? `<a class="btn btn-stamp" href="${esc(r.urls.po_application_pdf)}" target="_blank" rel="noopener">${ic('doc')} ${inLang(t(r.lang, 'po_app'), r.lang)} <small>Block office</small></a>` : '',
    r.seal ? `<a class="btn btn-line" href="${esc(r.seal.path)}" target="_blank" rel="noopener">${ic('shield')} Check</a>` : '',
    r.seal && S.config?.demo_tools ? `<button class="btn btn-line" type="button" data-tamper="${esc(r.id)}">${r.seal.demo_changed ? `${ic('undo')} Undo the change` : `${ic('flask')} Simulate tampering`}</button>` : '',
  ].join('');
  return `<article class="req ${r.color}">
    <div class="req-top"><span class="req-id">${esc(r.id)}</span><span class="pill pill-${r.color}">${S.uiLang === 'hi' ? STATUS[r.color].hi : STATUS[r.color].en}</span>
      ${r.sample ? `<span class="tag">${uiText('Sample', 'नमूना')}</span>` : ''}${r.channel === 'phone' ? `<span class="tag">${uiText('Phone', 'फ़ोन')}</span>` : ''}
      <button class="req-del" type="button" data-del="${esc(r.id)}" aria-label="Delete ${esc(r.id)}" title="Delete receipt">${ic('trash')}</button></div>
    ${tampered ? `<p class="req-tampered">${ic('alert')} ${uiText('Changed after creation: verification shows an alert.', 'बनने के बाद बदला गया: जाँच लाल दिखती है।')}</p>` : ''}
    <p class="req-names">${S.uiLang === 'en' ? esc(r.names.map((n) => n.roman).join(', ')) : namesText(r.names, false)}</p>
    <dl class="req-meta">
      <div><dt>${uiText('Village', 'गाँव')}</dt><dd>${esc(S.uiLang === 'en' && r.village_roman ? r.village_roman : (r.village || '—'))}</dd></div>
      <div><dt>${uiText('Requested start & days', 'शुरुआत और दिन')}</dt><dd>${r.start_date ? (S.uiLang === 'hi' ? fmtDateLocal(r.start_date, r.lang) : fmtDateEn(r.start_date)) : '—'} · ${r.days ?? '—'} ${uiText('days', 'दिन')}</dd></div>
      <div><dt>${uiText('Official receipt date', 'आधिकारिक रसीद तारीख़')}</dt><dd>${r.application_received_on ? esc(fmtDateEn(r.application_received_on)) : uiText('Awaiting date', 'प्रतीक्षित')}</dd></div>
      <div><dt>${uiText(r.due_provisional ? 'Provisional deadline' : 'Statutory deadline', r.due_provisional ? 'अस्थायी अंतिम तिथि' : 'क़ानूनी अंतिम तिथि')}</dt><dd>${esc(dueTxt)}</dd></div>
    </dl>
    ${r.demo_tampered ? `<p class="req-tampered">${ic('alert')} Tamper demo on: the database now says recorded ${esc(fmtDT(r.created_at))}, deadline ${esc(fmtDateEn(r.due_date_from_call))}. The sealed original says recorded ${esc(fmtDT(r.created_at_sealed))}, deadline ${esc(fmtDateEn(r.due_date_sealed))}. Press “Undo the change” before entering dates or drafting letters.</p>`
    : r.due_date_sealed && r.due_date && r.due_date_sealed !== r.due_date ? `<p class="muted">Deadline printed on the original sealed receipt: ${esc(fmtDateEn(r.due_date_sealed))} (counted from the call date; the stamp date replaces it).</p>` : ''}
    <div class="req-flags">
      <span>${ic('phone')} <span class="mono">${esc(r.phone || '')}</span></span>
      ${r.shared_with_union ? `<span>${ic('send')} union copy</span>` : ''}${r.urls.stamped_photo ? `<span>${ic('check')} stamped copy</span>` : ''}
      ${r.days_worked ? `<span>${ic('check')} ${r.days_worked} days worked</span>` : ''}${r.callback_requested ? `<span>${ic('phone')} callback requested</span>` : ''}
      ${r.incomplete_reason === 'card_held' ? `<span>${ic('card')} ${r.card_held ? 'job card with the panchayat · number to add' : `job card added ${fmtDateShort(r.card_added?.on)}`}</span>`
    : r.incomplete_reason ? `<span>${ic('alert')} stopped at: ${esc(r.incomplete_reason)}</span>` : ''}
      ${r.seal && !tampered ? `<span>${ic('lock')} sealed · line ${esc(String(r.seal.line))}</span>` : ''}
      ${r.calls_stopped ? `<span>${ic('bell-off')} no more calls</span>` : ''}
    </div>
    ${timelineHTML(r)}
    ${checkins ? `<div class="req-group"><span class="req-group-label">Check-in calls</span><div class="req-actions">${checkins}</div></div>` : ''}
    ${proof ? `<div class="req-group"><span class="req-group-label">Proof</span><div class="req-actions">${proof}</div></div>` : ''}
    ${r.incomplete_reason === 'card_held' ? cardHTML(r) : ''}
    ${incomplete ? '' : caseHTML(r)}
    ${recsHTML(r.urls.audio, r.audio_agent)}
  </article>`;
}

// v1.6.0 item 7: a receipt saved while the job card was with the mukhiya (or someone else). The helper adds the
// number when they have it (a line of its own in the record book; the receipt's check page stays green), and can draft
// a letter asking the block office to return the card or issue a new one.
function cardHTML(r) {
  const link = r.urls?.letters?.card_return;
  const letter = `<button class="btn btn-line btn-sm" type="button" data-letter="card_return" data-rid="${esc(r.id)}">${link ? 'Redraft' : 'Draft'} letter: return the job card</button>`;
  const open = link && r.card_held ? `<a class="btn btn-stamp btn-sm" href="${esc(link)}" target="_blank" rel="noopener">${ic('doc')} ${inLang(t(r.lang, 'l_card_return'), r.lang)}</a>` : '';
  if (!r.card_held) {
    return `<p class="calls-stopped">${ic('card')} Job card <span class="mono">${esc(r.job_card || '')}</span> added ${fmtDateShort(r.card_added?.on)}; the due date counts from the day the worker asked. ${letter}</p>`;
  }
  return `<details class="case-form" open><summary>Job card with the panchayat <small>add its number when you have it · a line in the record book</small></summary>
    <form data-card="${esc(r.id)}">
      <label>Job card number<input class="input mono" name="job_card" maxlength="40" placeholder="BH-05-002-014-001/245" autocomplete="off"></label>
      <button class="btn btn-ink btn-sm" type="submit">Add card number</button>
      ${letter}${open}
    </form></details>`;
}

// ------------------------------------------------------------ the phone line (real calls through Twilio, see phone.py)
const OUTCOME = { busy: 'busy', 'no-answer': 'not picked up', failed: 'could not connect', canceled: 'cancelled', 'hung up': 'caller hung up' };
let phoneTimer = null;
let phoneSeen = null;
const phoneDone = new Set();

function phoneBox() {
  const p = S.config?.phone || {};
  $('#phone-box').hidden = !p.on;
  if (!p.on) return;
  // v4-lang: the languages the phone line can run here (Odia needs Sarvam), from /api/config
  const langs = (S.config.languages || []).filter((l) => l.phone);
  const bits = [p.number ? `Callers dial <b class="mono">${esc(p.number)}</b>` : 'Calls come in',
    `${langs.length > 1 ? 'Callers pick ' : ''}${langs.map((l) => esc(l.en)).join(', ') || 'Hindi'} by voice or keypad`];
  if (p.odia) bits.push('Odia through Sarvam');
  bits.push(p.record ? 'calls recorded after consent' : 'no call recording');
  $('#phone-line').innerHTML = bits.join(' · ');
  $('#dial-form').hidden = !p.dial;
  const sel = $('#dial-lang');
  const was = sel.value;
  sel.innerHTML = (S.config.languages || []).map((l) => `<option value="${esc(l.code)}"${l.phone ? '' : ' disabled'}>${esc(l.label)} · ${esc(l.en)}</option>`).join('');
  sel.value = langs.some((l) => l.code === was) ? was : (langs[0]?.code || 'hi');
}

function phoneWatch(on) {
  clearInterval(phoneTimer);
  phoneTimer = null;
  if (!on || !S.config?.phone?.on) return;
  pollPhone();
  phoneTimer = setInterval(() => { if (!document.hidden) pollPhone(); }, 2000);
}

async function pollPhone() {
  let data;
  try { data = await api('/api/phone/live'); } catch (e) { return; }
  const calls = data.calls || [];
  const key = JSON.stringify(calls);
  if (key === phoneSeen) return;
  const first = phoneSeen === null;
  phoneSeen = key;
  $('#phone-live').innerHTML = calls.map(liveCallHTML).join('');
  $('#phone-live').querySelectorAll('.live-words').forEach((ol) => { ol.scrollTop = ol.scrollHeight; });
  // a call just made its receipt, or ended: refresh the receipts below (not on the first look)
  const marks = calls.filter((c) => c.saved || c.ended).map((c) => `${c.id}:${c.saved}:${c.ended}`);
  const fresh = marks.filter((m) => !phoneDone.has(m));
  fresh.forEach((m) => phoneDone.add(m));
  if (fresh.length && !first) loadDash();
}

function liveCallHTML(c) {
  const dir = c.direction === 'out' ? `${ic('out')} The app called` : `${ic('in')} Incoming call`;
  const what = c.kind === 'checkin' ? `check-in · ${CHECKIN_LABEL[c.which] || c.which}` : 'work request';
  const status = c.ended ? (OUTCOME[c.outcome] || 'ended') : (c.answered ? (STATE_LABEL[c.state] || c.state) : 'ringing…');
  const time = (partsOf(c.started) || {});
  const words = (c.transcript || []).map((x) => `<li class="lw-${x.who === 'agent' ? 'agent' : 'caller'}">${esc(x.text)}${x.en && x.en !== x.text ? `<small>${esc(x.en)}</small>` : ''}</li>`).join('');
  const f = c.fields;
  const facts = f ? [
    f.names?.length ? `${ic('user')} ${esc(f.names.map((n) => n.name).join(', '))}` : '',
    f.job_card ? `${ic('card')} <span class="mono">${esc(f.job_card)}</span>` : '',
    f.village ? `${ic('home')} ${esc(f.village)}` : '',
    f.start_date_en ? `${ic('calendar')} ${esc(f.start_date_en)}` : '',
    f.days ? `${ic('hourglass')} ${esc(String(f.days))} days` : '',
  ].filter(Boolean).map((x) => `<span>${x}</span>`) : [];
  const receipt = c.request_id ? `<p class="live-receipt">${ic('receipt')} ${c.kind === 'checkin' ? 'About receipt' : 'Receipt made'}: <b class="mono">${esc(c.request_id)}</b> · see it below</p>` : '';
  return `<article class="live-call${c.ended ? ' is-ended' : ''}">
    <div class="live-top"><b>${dir}</b><span class="mono">${esc(c.phone)}</span>
      <small>${esc(what)} · ${inLang(langLabel(c.lang), c.lang)}${time.h ? ` · ${time.h}:${time.mi}` : ''}</small>
      <span class="live-state${c.ended ? '' : ' is-live'}">${esc(status)}</span></div>
    ${facts.length ? `<p class="live-facts">${facts.join('')}</p>` : ''}
    ${words ? `<ol class="live-words">${words}</ol>` : (c.ended && !c.saved ? '<p class="muted">Nothing was saved from this call.</p>' : '')}
    ${receipt}
  </article>`;
}

async function dialWorker(e) {
  e.preventDefault();
  const btn = $('#dial-form button[type="submit"]');
  btn.disabled = true;
  try {
    const out = await api('/api/phone/call', { method: 'POST', body: { phone: $('#dial-number').value.trim(), lang: $('#dial-lang').value } });
    toast(`Calling ${out.to}. The call shows up here.`);
    pollPhone();
  } catch (err) { toast(err.message, true); }
  btn.disabled = false;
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
    <div class="status"><small>Voice in &amp; out</small><b>${cfg.voice === 'sarvam' ? 'Sarvam AI' : 'Browser'}</b><small>${cfg.voice === 'sarvam' ? 'saaras STT · bulbul TTS' : 'Chrome hi-IN · or-IN · te-IN · kn-IN · no key needed'}</small></div>
    <div class="status"><small>Field extraction</small><b>${cfg.extractor === 'rules' ? 'Rules' : 'LLM'}</b><small>${cfg.extractor === 'rules' ? 'set SARVAM_API_KEY or LLM_API_KEY for an LLM' : esc(cfg.extractor) + ' + rule validation'}</small></div>
    <div class="status"><small>Today</small><b class="mono">${esc(cfg.today)}</b><small>${cfg.demo_today ? 'DEMO_TODAY is set' : 'Asia/Kolkata'}</small></div>
    <div class="status"><small>Data</small><b>On this server</b><small>SQLite + files in the Docker volume</small></div>
    <div class="status"><small>Phone line</small><b>${cfg.phone?.on ? 'Twilio' : 'Off'}</b><small>${cfg.phone?.on ? `${cfg.phone.number ? esc(cfg.phone.number) + ' · ' : ''}${cfg.phone.dial ? 'calls in and out' : 'calls in only'}${cfg.phone.odia ? ' · Odia via Sarvam' : ''}` : 'set the TWILIO_ values in .env (README)'}</small></div>
    <div class="status"><small>QR codes open</small><b class="mono">${esc((cfg.public_url || location.origin).replace(/^https?:\/\//, ''))}</b><small>${cfg.public_url ? 'public address' : 'this browser\'s address'}${cfg.demo_tools ? ' · tamper demo on' : ''}</small></div>`;
  fillSettings(s);
  applyPrefsToForm();
}

function fillAuthBox() {
  const on = S.config.auth;
  $('#auth-note').textContent = on
    ? 'Signed in. Helpers sign in with the PIN set in HELPER_PIN.'
    : 'No helper PIN is set, so anyone who opens this page can see the receipts. Set HELPER_PIN in .env before real use.';
  $('#logout').hidden = !on;
  $('#logout').onclick = async () => { await api('/api/logout', { method: 'POST' }); location.reload(); };
}

function fillSettings(s) {
  fillAuthBox();
  $('#s-caller').value = s.caller_id || '';
  const states = S.config?.states || ['Bihar', 'Jharkhand', 'Odisha'];  // v4-lang: six states in 1.4.0
  $('#s-state').innerHTML = states.map((x) => `<option>${esc(x)}</option>`).join('');
  $('#s-state').value = s.default_state || 'Bihar';
  $('#s-helpline').value = s.helpline || '';
  $('#s-greet').value = s.greet_returning || 'phone';
  $('#s-union-name').value = s.union?.name || '';
  $('#s-union-phone').value = s.union?.phone || '';
  $('#s-block-name').value = s.block_office?.name || '';
  $('#s-block-phone').value = s.block_office?.phone || '';
  $('#s-helper-name').value = s.helper?.name || '';
  $('#s-helper-place').value = s.helper?.place || '';
  $('#s-helper-hours').value = s.helper?.hours || '';
  $('#s-grievance-day').value = s.grievance_day == null ? '' : String(s.grievance_day);
  $('#s-public').value = s.public_url || '';
  const rates = s.wage_rates || {};
  const hols = s.holidays || {};
  $('#clock-editor').innerHTML = Object.keys(s.pause_windows || rates).map((state) => `<div class="clock-row">
    <b>${esc(state)}</b>
    <label>₹ a day <input class="input mono" type="number" min="1" max="5000" step="0.5" data-rate="${esc(state)}" value="${esc(rates[state] ?? '')}"></label>
    <label>Holidays <input class="input mono" data-hol="${esc(state)}" value="${esc((hols[state] || []).join(', '))}" placeholder="01-26, 08-15, 2027-03-14"></label></div>`).join('');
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
    greet_returning: $('#s-greet').value,
    union: { name: $('#s-union-name').value.trim(), phone: $('#s-union-phone').value.trim() },
    block_office: { name: $('#s-block-name').value.trim(), phone: $('#s-block-phone').value.trim() },
    helper: { name: $('#s-helper-name').value.trim(), place: $('#s-helper-place').value.trim(), hours: $('#s-helper-hours').value.trim() },
    grievance_day: $('#s-grievance-day').value === '' ? null : Number($('#s-grievance-day').value),
    public_url: $('#s-public').value.trim(),
    pause_windows: pause,
    wage_rates: Object.fromEntries([...document.querySelectorAll('[data-rate]')].filter((i) => i.value.trim())
      .map((i) => [i.dataset.rate, Number(i.value)])),
    holidays: Object.fromEntries([...document.querySelectorAll('[data-hol]')]
      .map((i) => [i.dataset.hol, i.value.split(/[\s,;]+/).map((x) => x.trim()).filter(Boolean)])),
  };
  try {
    const s = await api('/api/settings', { method: 'PUT', body });
    S.config = await api('/api/config');  // e.g. the address QR codes now open
    $('#save-note').textContent = 'Saved.';
  } catch (err) {
    $('#save-note').textContent = '';
    toast(err.message, true);
  }
}

// ------------------------------------------------------------ the stage's keypad phone
// Its screen repeats the call bar, the mic caption and the keypad (the call screen stays the one source of truth).
function mirror(from, to, html = false) {
  const a = $(from);
  const b = $(to);
  if (!a || !b) return;
  const copy = () => { if (html) b.innerHTML = a.innerHTML; else b.textContent = a.textContent; };
  new MutationObserver(copy).observe(a, { childList: true, characterData: true, subtree: true });
  copy();
}

function bindHandset() {
  mirror('#call-timer', '#hs-timer');
  mirror('#call-timer', '#hs-timer-end');
  mirror('#mic-caption', '#hs-status');
  mirror('#keypad-buf', '#hs-keys');
  mirror('#keypad-hint', '#hs-soft', true);  // escaped when it was built (renderKeypad)
  const hsGreen = $('#hs-green');
  if (hsGreen) {
    hsGreen.addEventListener('click', () => {
      if (!$('#precall').hidden) $('#dial-btn').click();
      else if (!$('#aftercall').hidden) $('#again-btn').click();
    });
  }
  const hsClock = $('#hs-clock');
  if (hsClock) {
    const tick = () => {
      const d = new Date();
      hsClock.textContent = `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
    };
    tick();
    setInterval(tick, 15000);
  }
}

bindHandset();
boot();
