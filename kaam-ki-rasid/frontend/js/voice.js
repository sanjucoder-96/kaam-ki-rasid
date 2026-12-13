// Voice in and out.
//  - Browser mode (no keys): Web Speech API recognition (hi-IN / or-IN / te-IN / kn-IN) + speechSynthesis.
//    The recogniser and the voice always use the call's language: there is no guessing and no quiet switch to
//    another language (a missing Telugu voice means a notice and the line on screen, never a Hindi voice).
//  - Sarvam mode (SARVAM_API_KEY set on the server): we record 16 kHz WAV with simple
//    voice-activity detection and send it to /api/stt; speech comes from /api/tts.
// Both modes: mic stops after 1.5 s of silence; 8 s with no speech returns "no_speech".
// The whole call (from consent) is also recorded with MediaRecorder as proof. v1.7.0: with Sarvam's voice the
// recording holds both sides (the mic and the agent's audio are mixed in the AudioContext). The browser's own voice
// (speechSynthesis) cannot be recorded by any web page: such a part is labelled "agent not in the recording".

const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
const SILENCE_MS = 1500;
const NO_SPEECH_MS = 8000;
const MAX_UTTERANCE_MS = 25000;
// v1.5.0: Sarvam never holds the call up. The server gives up on Sarvam after SARVAM_TIMEOUT_SECONDS (6 s); the
// browser's own limit is 2 s more (upload and network included), from /api/config. Past it: the browser's voice /
// recogniser.
const SARVAM_FETCH_MS = 8000;

async function fetchWithin(url, opts, ms) {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), ms);
  try {
    return await fetch(url, { ...opts, signal: ctl.signal });
  } finally {
    clearTimeout(timer);
  }
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
// v4-lang: the call's language -> the browser's speech code, the voice's language prefix, and its English name
const SPEECH = { hi: 'hi-IN', od: 'or-IN', te: 'te-IN', kn: 'kn-IN' };
const VOICE_LANG = { hi: ['hi'], od: ['or', 'od'], te: ['te'], kn: ['kn'] };
const NAME_EN = { hi: 'Hindi', od: 'Odia', te: 'Telugu', kn: 'Kannada' };

export const support = {
  recognition: !!SR,
  synthesis: 'speechSynthesis' in window,
  mic: !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia),
  recorder: 'MediaRecorder' in window,
  secure: window.isSecureContext,
};

const WORKLET = `
class KkrPcm extends AudioWorkletProcessor {
  constructor() { super(); this.buf = new Float32Array(2048); this.n = 0; }
  process(inputs) {
    const ch = inputs[0] && inputs[0][0];
    if (ch) {
      for (let i = 0; i < ch.length; i++) {
        this.buf[this.n++] = ch[i];
        if (this.n === this.buf.length) { this.port.postMessage(this.buf.slice(0)); this.n = 0; }
      }
    }
    return true;
  }
}
registerProcessor('kkr-pcm', KkrPcm);`;

function downsample(f32, inRate, outRate = 16000) {
  if (inRate === outRate) return f32;
  const ratio = inRate / outRate;
  const len = Math.floor(f32.length / ratio);
  const out = new Float32Array(len);
  for (let i = 0; i < len; i++) {
    const s = Math.floor(i * ratio);
    const e = Math.min(f32.length, Math.floor((i + 1) * ratio));
    let sum = 0;
    for (let j = s; j < e; j++) sum += f32[j];
    out[i] = sum / Math.max(1, e - s);
  }
  return out;
}

function encodeWav(samples, rate) {
  const buf = new ArrayBuffer(44 + samples.length * 2);
  const v = new DataView(buf);
  const str = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); };
  str(0, 'RIFF'); v.setUint32(4, 36 + samples.length * 2, true); str(8, 'WAVE'); str(12, 'fmt ');
  v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, rate, true);
  v.setUint32(28, rate * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); str(36, 'data');
  v.setUint32(40, samples.length * 2, true);
  let o = 44;
  for (let i = 0; i < samples.length; i++, o += 2) {
    const x = Math.max(-1, Math.min(1, samples[i]));
    v.setInt16(o, x < 0 ? x * 0x8000 : x * 0x7fff, true);
  }
  return new Blob([v], { type: 'audio/wav' });
}

export class Voice {
  constructor({ mode = 'browser', onLevel, onInterim, getRate, onNotice, sarvamMs = SARVAM_FETCH_MS } = {}) {
    this.mode = mode;
    this.sarvamMs = sarvamMs > 0 ? sarvamMs : SARVAM_FETCH_MS;
    this.onLevel = onLevel;
    this.onInterim = onInterim;
    this.getRate = getRate;
    this.onNotice = onNotice;
    this.ctx = null;
    this.stream = null;
    this.listening = false;
    this.speaking = false;
    this.peak = 0;
    this._token = 0;
    this.ttsMisses = 0;
    this._mix = null;            // v1.7.0: the recording's mix (mic + the agent's Sarvam audio), while one runs
    this._agentLines = 0;        // agent lines spoken while the current part was recording...
    this._agentInFile = 0;       // ...and how many of them went into it
    this.lastAgentVoice = null;  // the part stopped last: "recorded" | "partly" | "not_recorded"
  }

  // v1.5.0: a new call tries Sarvam again (one bad moment no longer costs every later call its Sarvam voice).
  resetForCall() {
    this.ttsFailed = false;
    this.sttFailed = false;
    this.ttsMisses = 0;
  }

  // Must be called from a click so audio playback is allowed.
  async unlock() {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (AC && !this.ctx) this.ctx = new AC();
    if (this.ctx && this.ctx.state === 'suspended') await this.ctx.resume().catch(() => {});
    if (support.synthesis) {
      try {
        const u = new SpeechSynthesisUtterance(' ');
        u.volume = 0;
        speechSynthesis.speak(u);
      } catch { /* ignore */ }
    }
  }

  async openMic() {
    if (this.stream) return true;
    if (!support.mic) return false;
    try {
      this.stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
      });
    } catch (e) {
      this.micError = e.name || 'mic_error';
      return false;
    }
    if (this.ctx) {
      this.source = this.ctx.createMediaStreamSource(this.stream);
      this.analyser = this.ctx.createAnalyser();
      this.analyser.fftSize = 1024;
      this.source.connect(this.analyser);
      const buf = new Float32Array(this.analyser.fftSize);
      const tick = () => {
        if (!this.analyser) return;
        this.analyser.getFloatTimeDomainData(buf);
        let s = 0;
        for (let i = 0; i < buf.length; i++) s += buf[i] * buf[i];
        const rms = Math.sqrt(s / buf.length);
        if (this.listening) this.peak = Math.max(this.peak, rms);
        this.onLevel && this.onLevel(this.listening ? rms : 0);
        this._raf = requestAnimationFrame(tick);
      };
      tick();
    }
    return true;
  }

  releaseMic() {
    cancelAnimationFrame(this._raf);
    this.analyser = null;
    try { this.source && this.source.disconnect(); } catch { /* ignore */ }
    if (this.stream) this.stream.getTracks().forEach((t) => t.stop());
    this.stream = null;
  }

  // ------------------------------------------------------------ speaking
  cancelSpeech() {
    this._token++;
    try { support.synthesis && speechSynthesis.cancel(); } catch { /* ignore */ }
    if (this._audio) { this._audio.pause(); this._audio = null; }
    if (this._resolveSpeech) { const r = this._resolveSpeech; this._resolveSpeech = null; r(); }
  }

  async speak(text, lang) {
    this.cancelSpeech();
    const token = this._token;
    this.speaking = true;
    try {
      if (this.mode === 'sarvam' && !this.ttsFailed) {
        const ok = await this._speakSarvam(text, lang, token);
        if (ok) return;
      }
      await this._speakBrowser(text, lang, token);
    } catch {
      // Speech output must never break the call: the line is on screen anyway.
      await sleep(Math.min(5000, 600 + text.length * 40));
    } finally {
      if (token === this._token) this.speaking = false;
    }
  }

  // One slow or failed line is read by the browser's voice; two in a row and the rest of the call uses it.
  _ttsMiss() {
    this.ttsMisses += 1;
    if (this.ttsMisses >= 2) {
      this.ttsFailed = true;
      this.onNotice && this.onNotice('Sarvam voice failed — using the browser voice.');
    }
    return false;
  }

  async _speakSarvam(text, lang, token) {
    try {
      const res = await fetchWithin('/api/tts', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text, lang }),
      }, this.sarvamMs);
      if (!res.ok) return this._ttsMiss();
      const blob = await res.blob();
      this.ttsMisses = 0;
      if (token !== this._token) return true;
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      this._audio = audio;
      const tap = this._tapAgent(audio);
      if (this.recorder) { this._agentLines += 1; if (tap) this._agentInFile += 1; }  // v1.7.0
      await new Promise((resolve) => {
        this._resolveSpeech = resolve;
        audio.onended = resolve;
        audio.onerror = resolve;
        audio.play().catch(resolve);
      });
      if (tap) { try { tap.disconnect(); } catch { /* ignore */ } }
      URL.revokeObjectURL(url);
      return true;
    } catch {
      return this._ttsMiss();
    }
  }

  async _voices() {
    if (!support.synthesis) return [];
    let v = speechSynthesis.getVoices();
    if (v.length) return v;
    await new Promise((resolve) => {
      const t = setTimeout(resolve, 1500);
      speechSynthesis.onvoiceschanged = () => { clearTimeout(t); resolve(); };
    });
    return speechSynthesis.getVoices();
  }

  async voiceFor(lang) {
    const codes = VOICE_LANG[lang] || VOICE_LANG.hi;
    const voices = await this._voices();
    const match = voices.filter((v) => {
      const l = (v.lang || '').toLowerCase().replace('_', '-');
      return codes.some((c) => l === c || l.startsWith(`${c}-`));
    });
    // Chrome's Google voices first, then Edge's natural ones (Edge has Telugu and Kannada voices)
    return match.find((v) => /google/i.test(v.name)) || match.find((v) => /natural|online/i.test(v.name)) || match[0] || null;
  }

  async _speakBrowser(text, lang, token) {
    const voice = await this.voiceFor(lang);
    if (!voice) {
      // No voice installed for this language (common for Odia; Chrome on a laptop has no Telugu or Kannada voice):
      // leave time to read the screen. Never speak the line with another language's voice.
      const name = NAME_EN[lang] || 'Hindi';
      this.onNotice && this.onNotice({
        hi: 'No Hindi voice in this browser — read the screen, or use Chrome.',
        od: 'No Odia voice in this browser — read the screen, or set SARVAM_API_KEY for Odia speech.',
      }[lang] || `No ${name} voice in this browser — read the screen, open the app in Microsoft Edge (it has ${name} voices), or set SARVAM_API_KEY for ${name} speech.`);
      await sleep(Math.min(7000, 800 + text.length * 45));
      return;
    }
    // Speak sentence by sentence: Chrome cuts off long utterances.
    const parts = text.split(/(?<=[।?!.])\s+/).filter(Boolean);
    let counted = false;
    for (const part of parts) {
      if (token !== this._token) return;
      // v1.7.0: a line in the browser's voice is never in the call recording (no web page can record that voice)
      if (!counted && this.recorder) { this._agentLines += 1; counted = true; }
      await new Promise((resolve) => {
        const u = new SpeechSynthesisUtterance(part);
        try { u.voice = voice; } catch { /* some browsers reject voice objects; lang still applies */ }
        u.lang = voice.lang;
        u.rate = (this.getRate && this.getRate()) || 0.95;
        const guard = setTimeout(done, 3000 + part.length * 120);
        function done() { clearTimeout(guard); resolve(); }
        u.onend = done;
        u.onerror = done;
        this._resolveSpeech = done;
        this._utterance = u; // keep a reference (Chrome drops onend for collected utterances)
        speechSynthesis.speak(u);
      });
    }
  }

  // ------------------------------------------------------------ listening
  stopListening() { this._stopNow && this._stopNow(); }
  abort() { this._abort && this._abort(); }

  async listen(lang) {
    this.listening = true;
    this.peak = 0;
    try {
      if (this.mode === 'sarvam' && this.stream && this.ctx && !this.sttFailed) {
        const r = await this._listenSarvam(lang);
        if (r.event !== 'error') return r;
        // v1.5.0: what the caller just said is lost, so the call asks again (the server does not count it against
        // them) instead of waiting in silence for a repeat; where the browser has a recogniser, it listens from now on
        this.onNotice && this.onNotice(SR ? 'Sarvam speech-to-text failed — switching to the browser recogniser.'
          : 'Sarvam speech-to-text failed — asking again.');
        return { event: 'error', error: 'stt_retry' };
      }
      if (SR) {
        const r = await this._listenBrowser(lang);
        if (r.event === 'error' && r.error === 'no_mic' && this.stream) {
          // Some phones cannot share the mic between recording and recognition.
          this.stopRecordingDiscard();
          this.releaseMic();
          this.recordingDisabled = true;
          this.onNotice && this.onNotice('This phone cannot record and recognise at once — continuing without the call recording.');
          return await this._listenBrowser(lang);
        }
        return r;
      }
      return { event: 'unsupported' };
    } finally {
      this.listening = false;
      this.onLevel && this.onLevel(0);
    }
  }

  _listenBrowser(lang) {
    return new Promise((resolve) => {
      let rec = null;
      let finalText = '';
      let interimText = '';
      let confidence = null;
      let heard = false;
      let done = false;
      let silenceT = null;
      const started = Date.now();
      const text = () => `${finalText} ${interimText}`.trim();
      const finish = (r) => {
        if (done) return;
        done = true;
        clearTimeout(silenceT);
        clearTimeout(noSpeechT);
        this._stopNow = null;
        this._abort = null;
        if (rec) { rec.onend = null; rec.onresult = null; rec.onerror = null; try { rec.abort(); } catch { /* ignore */ } }
        resolve({ peak: this.stream ? this.peak : null, ...r });
      };
      const noSpeechT = setTimeout(() => finish({ event: 'no_speech' }), NO_SPEECH_MS);
      this._stopNow = () => finish(heard ? { transcript: text(), confidence } : { event: 'no_speech' });
      this._abort = () => finish({ event: 'aborted' });

      const start = (code) => {
        rec = new SR();
        rec.lang = code;
        rec.continuous = true;
        rec.interimResults = true;
        rec.maxAlternatives = 1;
        rec.onresult = (e) => {
          heard = true;
          clearTimeout(noSpeechT);
          let fin = '';
          let inter = '';
          for (let i = 0; i < e.results.length; i++) {
            const r = e.results[i];
            if (r.isFinal) {
              fin += `${r[0].transcript} `;
              if (r[0].confidence) confidence = r[0].confidence;
            } else {
              inter += r[0].transcript;
            }
          }
          finalText = fin.trim();
          interimText = inter.trim();
          this.onInterim && this.onInterim(finalText, interimText);
          clearTimeout(silenceT);
          silenceT = setTimeout(() => finish({ transcript: text(), confidence }), SILENCE_MS);
        };
        rec.onerror = (e) => {
          if (e.error === 'no-speech' || e.error === 'aborted') return;
          if (e.error === 'language-not-supported' && code === 'or-IN') {
            // Odia only, as before: the call stays Odia, the recogniser hears it with the Hindi model
            this.onNotice && this.onNotice('This browser cannot recognise Odia — listening with the Hindi model.');
            rec.onend = null;
            try { rec.abort(); } catch { /* ignore */ }
            start('hi-IN');
            return;
          }
          if (e.error === 'language-not-supported') { finish({ event: 'error', error: 'lang_unsupported' }); return; }
          if (e.error === 'not-allowed' || e.error === 'service-not-allowed') finish({ event: 'error', error: 'mic_blocked' });
          else if (e.error === 'audio-capture') finish({ event: 'error', error: 'no_mic' });
          else if (e.error === 'network') finish({ event: 'error', error: 'network' });
        };
        rec.onend = () => {
          if (done) return;
          if (heard) { finish({ transcript: text(), confidence }); return; }
          if (Date.now() - started < NO_SPEECH_MS - 300) {
            try { start(code); } catch { finish({ event: 'no_speech' }); }
          } else {
            finish({ event: 'no_speech' });
          }
        };
        try { rec.start(); } catch { finish({ event: 'error', error: 'start_failed' }); }
      };
      start(SPEECH[lang] || 'hi-IN');
    });
  }

  async _pcmNode(onFrame) {
    if (this.ctx.audioWorklet) {
      if (!this._workletReady) {
        const url = URL.createObjectURL(new Blob([WORKLET], { type: 'application/javascript' }));
        await this.ctx.audioWorklet.addModule(url);
        this._workletReady = true;
      }
      const node = new AudioWorkletNode(this.ctx, 'kkr-pcm');
      node.port.onmessage = (e) => onFrame(e.data);
      return node;
    }
    const node = this.ctx.createScriptProcessor(2048, 1, 1);
    node.onaudioprocess = (e) => onFrame(new Float32Array(e.inputBuffer.getChannelData(0)));
    return node;
  }

  async _listenSarvam(lang) {
    const rate = this.ctx.sampleRate;
    const chunks = [];
    let heard = false;
    let silentMs = 0;
    let elapsed = 0;
    let floorSum = 0;
    let floorN = 0;
    let threshold = 0.015;
    let resolveDone;
    const done = new Promise((r) => { resolveDone = r; });
    let ended = false;
    const end = (reason) => { if (!ended) { ended = true; resolveDone(reason); } };

    const node = await this._pcmNode((frame) => {
      if (ended) return;
      const ms = (frame.length / rate) * 1000;
      elapsed += ms;
      let s = 0;
      for (let i = 0; i < frame.length; i++) s += frame[i] * frame[i];
      const rms = Math.sqrt(s / frame.length);
      this.peak = Math.max(this.peak, rms);
      if (elapsed < 300) { floorSum += rms; floorN++; threshold = Math.max(0.012, (floorSum / floorN) * 3); }
      chunks.push(frame);
      if (rms > threshold) { heard = true; silentMs = 0; } else if (heard) { silentMs += ms; }
      if (heard && silentMs >= SILENCE_MS) end('silence');
      else if (!heard && elapsed >= NO_SPEECH_MS) end('no_speech');
      else if (elapsed >= MAX_UTTERANCE_MS) end('max');
    });
    const sink = this.ctx.createGain();
    sink.gain.value = 0;
    this.source.connect(node);
    node.connect(sink).connect(this.ctx.destination);
    this._stopNow = () => end(heard ? 'manual' : 'no_speech');
    this._abort = () => end('aborted');
    this.onInterim && this.onInterim('', '…');
    const reason = await done;
    this._stopNow = null;
    this._abort = null;
    try { this.source.disconnect(node); node.disconnect(); sink.disconnect(); } catch { /* ignore */ }
    if (reason === 'aborted') return { event: 'aborted' };
    if (reason === 'no_speech') return { event: 'no_speech', peak: this.peak };

    let total = 0;
    chunks.forEach((c) => { total += c.length; });
    const all = new Float32Array(total);
    let o = 0;
    chunks.forEach((c) => { all.set(c, o); o += c.length; });
    const wav = encodeWav(downsample(all, rate, 16000), 16000);
    const form = new FormData();
    form.append('file', wav, 'speech.wav');
    form.append('lang', lang);
    this.onInterim && this.onInterim('', 'सुन लिया, लिख रहे हैं… / transcribing…');
    try {
      const res = await fetchWithin('/api/stt', { method: 'POST', body: form }, this.sarvamMs);
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'stt');
      return { transcript: data.transcript || '', stt_lang: data.language_code || null,
        stt_prob: data.language_probability ?? null, peak: this.peak };
    } catch {
      this.sttFailed = !!SR;  // with no recogniser to fall back on, Sarvam is tried again on the next answer
      return { event: 'error', error: 'stt' };
    }
  }

  // ------------------------------------------------------------ call recording (proof)
  // v1.7.0: before, MediaRecorder recorded the mic stream alone, so the agent was never in the recording: Sarvam's
  // voice played from an <audio> element outside it, and the mic's echo cancellation takes the loudspeaker's sound out
  // of the mic on purpose. Now, while Sarvam's voice is in use, the mic and each Sarvam line are mixed in the page's
  // AudioContext and the mix is recorded. The browser's own voice cannot be routed anywhere by a web page, so with it
  // the recording stays the mic alone (as before) and is labelled that way.
  _canMix() {
    return !!(this.mode === 'sarvam' && !this.ttsFailed && this.ctx && this.source && this.ctx.state === 'running'
      && typeof this.ctx.createMediaStreamDestination === 'function');
  }

  // A Sarvam line plays through the AudioContext: to the loudspeaker as before, and into the recording.
  _tapAgent(audio) {
    if (!this._mix || !this.recorder || !this.ctx || this.ctx.state !== 'running') return null;
    try {
      const node = this.ctx.createMediaElementSource(audio);
      node.connect(this.ctx.destination);
      node.connect(this._mix);
      return node;
    } catch {
      return null;  // the line still plays from the element itself; it is just not in the recording
    }
  }

  _dropMix() {
    if (this._mix && this.source) { try { this.source.disconnect(this._mix); } catch { /* ignore */ } }
    this._mix = null;
  }

  // What the part that just stopped holds of the agent's voice.
  _agentNote(mixed) {
    const lines = this._agentLines;
    const inFile = this._agentInFile;
    if (mixed && inFile >= lines) return 'recorded';
    return inFile > 0 ? 'partly' : 'not_recorded';
  }

  startRecording() {
    if (!this.stream || this.recorder || !support.recorder || this.recordingDisabled) return;
    const mime = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4', 'audio/ogg']
      .find((m) => MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(m));
    this._agentLines = 0;
    this._agentInFile = 0;
    this._mix = null;
    if (this._canMix()) {
      try {
        const mix = this.ctx.createMediaStreamDestination();
        this.source.connect(mix);  // the worker; the agent joins line by line (_tapAgent)
        this._mix = mix;
      } catch {
        this._mix = null;
      }
    }
    const make = (stream) => {
      this._chunks = [];
      const r = new MediaRecorder(stream, mime ? { mimeType: mime } : undefined);
      r.ondataavailable = (e) => { if (e.data && e.data.size) this._chunks.push(e.data); };
      r.start(1000);
      return r;
    };
    try {
      this.recorder = make(this._mix ? this._mix.stream : this.stream);
    } catch {
      this._dropMix();
      try { this.recorder = make(this.stream); } catch { this.recorder = null; }  // the mic alone, as before
    }
    this._recMixed = !!(this.recorder && this._mix);
  }

  async stopRecording() {
    const r = this.recorder;
    if (!r) return null;
    this.recorder = null;
    await new Promise((resolve) => {
      r.onstop = resolve;
      try { r.stop(); } catch { resolve(); }
    });
    this.lastAgentVoice = this._agentNote(this._recMixed);
    this._dropMix();
    const blob = new Blob(this._chunks || [], { type: (r.mimeType || 'audio/webm').split(';')[0] });
    this._chunks = [];
    return blob.size > 2000 ? blob : null;
  }

  stopRecordingDiscard() {
    const r = this.recorder;
    this.recorder = null;
    this._chunks = [];
    if (r) { try { r.stop(); } catch { /* ignore */ } }
    this._dropMix();
  }
}
