"""The public receipt check page (/v/<receipt>?h=<fingerprint>): plain HTML, no JavaScript, no names,
phone numbers or village. The receipt's own language first (Hindi, Odia, Telugu or Kannada), English under it."""
from __future__ import annotations

from datetime import date, datetime
from html import escape

from . import prompts as P
from . import seal
from .lang import BY_CODE as _MORE
from .pdfgen import L as _PDF_TEXT
from .pdfgen import STATES as STATE  # {lang: {"Bihar": "बिहार", ...}}

# (Hindi, Odia, English). Telugu and Kannada lines are in lang/te.py and lang/kn.py (VERIFY), same keys.
T = {
    "title": ("रसीद की जाँच", "ରସିଦ ଯାଞ୍ଚ", "Receipt check"),
    "ok": ("रसीद असली है। बनने के बाद इसमें कोई बदलाव नहीं हुआ।",
           "ରସିଦ ଅସଲି। ତିଆରି ପରେ ଏଥିରେ କିଛି ବଦଳି ନାହିଁ।",
           "Genuine receipt. Nothing has changed since it was made."),
    "changed": ("रसीद बनने के बाद इसमें बदलाव किया गया है।",
                "ରସିଦ ତିଆରି ପରେ ଏଥିରେ ବଦଳ କରାଯାଇଛି।",
                "Something was changed after this receipt was made."),
    "changed_sub": ("अपनी काग़ज़ वाली रसीद पर भरोसा करें। यह पेज यूनियन या प्रखंड कार्यालय को दिखाएँ।",
                    "ଆପଣଙ୍କ କାଗଜ ରସିଦ ଉପରେ ଭରସା କରନ୍ତୁ। ଏହି ପେଜ୍ ୟୁନିଅନ୍ ବା ବ୍ଲକ କାର୍ଯ୍ୟାଳୟକୁ ଦେଖାନ୍ତୁ।",
                    "Trust the paper copy. Show this page to the union or the block office."),
    "now_details": ("नीचे का ब्योरा बदलाव के बाद का है। काग़ज़ वाली रसीद से मिलाएँ।",
                    "ତଳ ବିବରଣୀ ବଦଳ ପରର। କାଗଜ ରସିଦ ସହ ମିଳାନ୍ତୁ।",
                    "The details below are as they are now, after the change. Compare them with the paper copy."),
    "deleted": ("यह रसीद हटा दी गई है।", "ଏହି ରସିଦ ହଟାଯାଇଛି।", "This receipt was deleted."),
    "deleted_worker": ("{d} को मज़दूर के कहने पर (फ़ोन पर) हटाई गई।", "{d} ରେ ଶ୍ରମିକଙ୍କ କହିବାରୁ (ଫୋନରେ) ହଟାଯାଇଛି।",
                       "Deleted on {d} at the worker's request, by voice."),
    "deleted_helper": ("{d} को मदद करने वाले के डैशबोर्ड से हटाई गई।", "{d} ରେ ସାହାଯ୍ୟକାରୀଙ୍କ ଡ୍ୟାସବୋର୍ଡରୁ ହଟାଯାଇଛି।",
                       "Deleted from the helper dashboard on {d}."),
    "deleted_sub": ("रिकॉर्ड बुक में इसकी लाइन बची है, बिना नाम या नंबर के। यानी रसीद असली थी।",
                    "ରେକର୍ଡ ବୁକ୍‌ରେ ଏହାର ଲାଇନ୍ ଅଛି, ନାମ ବା ନମ୍ବର ବିନା। ଅର୍ଥାତ୍ ରସିଦ ଅସଲି ଥିଲା।",
                    "Its line stays in the record book, with no names or numbers, so the receipt was real."),
    "missing": ("रसीद रिकॉर्ड से ग़ायब है, और इसे हटाने की कोई लाइन नहीं है।",
                "ରସିଦ ରେକର୍ଡରୁ ଗାଏବ, ଏବଂ ହଟାଇବାର କୌଣସି ଲାଇନ୍ ନାହିଁ।",
                "This receipt is missing from the records, and nobody recorded deleting it."),
    "no_match": ("यह कोड हमारे रिकॉर्ड से मेल नहीं खाता।", "ଏହି କୋଡ୍ ଆମ ରେକର୍ଡ ସହ ମେଳ ଖାଉ ନାହିଁ।",
                 "This code does not match our records."),
    "no_match_sub": ("ठीक से टाइप किया है, देख लें। QR से आया है तो रसीद नक़ली हो सकती है, या रिकॉर्ड बदला गया है।",
                     "ଠିକ୍ ଟାଇପ୍ କରିଛନ୍ତି କି ଦେଖନ୍ତୁ। QR ରୁ ଆସିଥିଲେ ରସିଦ ନକଲି ହୋଇପାରେ, ବା ରେକର୍ଡ ବଦଳାଯାଇଛି।",
                     "Check that it was typed correctly. If it came from the QR code, the receipt may be fake or "
                     "the records may have been rewritten."),
    "lines_removed": ("रिकॉर्ड बुक से लाइनें हटाई गई हैं।", "ରେକର୍ଡ ବୁକ୍‌ରୁ ଲାଇନ୍ ହଟାଯାଇଛି।",
                      "Lines were removed from the record book."),
    "lines_removed_sub": ("यह रसीद लाइन {n} पर थी, पर बुक में अब {m} लाइनें ही हैं।",
                          "ଏହି ରସିଦ ଲାଇନ୍ {n} ରେ ଥିଲା, କିନ୍ତୁ ବୁକ୍‌ରେ ଏବେ {m} ଲାଇନ୍ ମାତ୍ର ଅଛି।",
                          "This receipt was line {n}, but the book now has only {m} lines."),
    "ask": ("रसीद पर छपा QR कोड फ़ोन के कैमरे से स्कैन करें, या उसके नीचे छपा फ़िंगरप्रिंट यहाँ डालें।",
            "ରସିଦରେ ଛପା QR କୋଡ୍ ଫୋନ୍ କ୍ୟାମେରାରେ ସ୍କାନ୍ କରନ୍ତୁ, ବା ତା' ତଳେ ଛପା ଫିଙ୍ଗରପ୍ରିଣ୍ଟ ଏଠାରେ ଦିଅନ୍ତୁ।",
            "Scan the QR code on the receipt with a phone camera, or type the fingerprint printed under it."),
    "f_receipt": ("रसीद नंबर", "ରସିଦ ନମ୍ବର", "Receipt"),
    "f_code": ("फ़िंगरप्रिंट (16 या ज़्यादा अक्षर)", "ଫିଙ୍ଗରପ୍ରିଣ୍ଟ (16 ବା ଅଧିକ ଅକ୍ଷର)", "Fingerprint (16 or more characters)"),
    "f_check": ("जाँचें", "ଯାଞ୍ଚ କରନ୍ତୁ", "Check"),
    "recorded": ("दर्ज", "ରେକର୍ଡ", "Recorded"),
    "start": ("काम कब से", "କାମ କେବେଠାରୁ", "Work from"),
    "days": ("कितने दिन", "କେତେ ଦିନ", "Days"),
    "due": ("काम मिलने की आख़िरी तारीख़", "କାମ ମିଳିବାର ଶେଷ ତାରିଖ", "Work due by"),
    "state": ("राज्य", "ରାଜ୍ୟ", "State"),
    "job_end": ("जॉब कार्ड का आख़िरी हिस्सा", "ଜବ୍ କାର୍ଡର ଶେଷ ଅଂଶ", "Job card ends with"),
    "people": ("कितने लोग", "କେତେ ଜଣ", "People"),
    "line": ("रिकॉर्ड बुक की लाइन", "ରେକର୍ଡ ବୁକ୍‌ର ଲାଇନ୍", "Line in the record book"),
    "incomplete": ("अधूरी माँग (कॉल बीच में कटी)", "ଅଧୁରା ମାଗଣି (କଲ୍ ମଝିରେ କଟିଗଲା)", "Incomplete request (call cut short)"),
    "checks": ("क्या-क्या जाँचा गया", "କ'ଣ ଯାଞ୍ଚ ହେଲା", "What was checked"),
    "c_details": ("रसीद का ब्योरा और फ़ोन पर कही बातें", "ରସିଦ ବିବରଣୀ ଓ ଫୋନରେ କହିଥିବା କଥା",
                  "Receipt details and the caller's words"),
    "c_jobcard": ("जॉब कार्ड की फ़ोटो", "ଜବ୍ କାର୍ଡ ଫଟୋ", "Job card photo"),
    "c_audio": ("कॉल रिकॉर्डिंग {n}", "କଲ୍ ରେକର୍ଡିଂ {n}", "Call recording {n}"),
    "c_stamped": ("मोहर लगी कॉपी की फ़ोटो", "ମୋହର ଥିବା କପିର ଫଟୋ", "Photo of the stamped copy"),
    "c_checkin_yes": ("जाँच कॉल {d}: काम मिला", "ଯାଞ୍ଚ କଲ୍ {d}: କାମ ମିଳିଲା", "Check-in call {d}: work given"),
    "c_checkin_no": ("जाँच कॉल {d}: काम नहीं मिला", "ଯାଞ୍ଚ କଲ୍ {d}: କାମ ମିଳିଲା ନାହିଁ", "Check-in call {d}: no work yet"),
    "c_complaint_yes": ("शिकायत की जाँच कॉल {d}: काम या भत्ता मिला", "ଅଭିଯୋଗ ଯାଞ୍ଚ କଲ୍ {d}: କାମ ବା ଭତ୍ତା ମିଳିଲା",
                        "Complaint check-in {d}: work or allowance given"),
    "c_complaint_no": ("शिकायत की जाँच कॉल {d}: अभी कुछ नहीं मिला", "ଅଭିଯୋଗ ଯାଞ୍ଚ କଲ୍ {d}: ଏପର୍ଯ୍ୟନ୍ତ କିଛି ମିଳିନାହିଁ",
                       "Complaint check-in {d}: nothing yet"),
    "c_wages_yes": ("मज़दूरी की जाँच कॉल {d}: मज़दूरी मिली", "ମଜୁରି ଯାଞ୍ଚ କଲ୍ {d}: ମଜୁରି ମିଳିଲା", "Wages check-in {d}: paid"),
    "c_wages_no": ("मज़दूरी की जाँच कॉल {d}: मज़दूरी नहीं मिली", "ମଜୁରି ଯାଞ୍ଚ କଲ୍ {d}: ମଜୁରି ମିଳିନାହିଁ",
                   "Wages check-in {d}: not paid yet"),
    "c_demo": (" (डेमो तारीख़)", " (ଡେମୋ ତାରିଖ)", " (demo date)"),
    "c_case": ("शिकायत की तारीख़ें और कदम", "ଅଭିଯୋଗର ତାରିଖ ଓ ପଦକ୍ଷେପ", "Complaint dates and steps"),
    "c_checkin_extra": ("ऐप के बाहर जोड़ा गया जाँच का जवाब", "ଆପ୍ ବାହାରେ ଯୋଡ଼ାଯାଇଥିବା ଯାଞ୍ଚ ଉତ୍ତର",
                        "A check-in answer added outside the app"),
    "c_book_ok": ("रिकॉर्ड बुक: {m} लाइनें, सब जुड़ी हुई", "ରେକର୍ଡ ବୁକ୍: {m} ଲାଇନ୍, ସବୁ ଯୋଡ଼ା",
                  "Record book: {m} lines, all linked"),
    "c_book_one": ("रिकॉर्ड बुक: 1 लाइन", "ରେକର୍ଡ ବୁକ୍: 1 ଲାଇନ୍", "Record book: 1 line"),
    "fingerprint": ("फ़िंगरप्रिंट", "ଫିଙ୍ଗରପ୍ରିଣ୍ଟ", "Fingerprint"),
    "c_book_bad": ("रिकॉर्ड बुक: लाइन {b} पर बदलाव", "ରେକର୍ଡ ବୁକ୍: ଲାଇନ୍ {b} ରେ ବଦଳ", "Record book: changed at line {b}"),
    "unchanged": ("बदलाव नहीं", "ବଦଳ ନାହିଁ", "unchanged"),
    "changed_mark": ("बदला गया", "ବଦଳାଯାଇଛି", "changed"),
    "how_title": ("यह जाँच कैसे काम करती है", "ଏହି ଯାଞ୍ଚ କିପରି କାମ କରେ", "How this check works"),
    "how": ("रसीद बनते ही ऐप ने उसके ब्योरे का एक फ़िंगरप्रिंट (SHA-256) लिया और उसे एक रिकॉर्ड बुक में नई लाइन की "
            "तरह लिखा। हर लाइन में पिछली लाइन भी गिनी जाती है, जैसे सिले हुए रजिस्टर के पन्ने। कोई ब्योरा, रिकॉर्डिंग या "
            "पुरानी लाइन बदले, तो फ़िंगरप्रिंट मेल नहीं खाते। आपकी रसीद का QR कोड आपकी लाइन का फ़िंगरप्रिंट रखता है।",
            "ରସିଦ ତିଆରି ହେବା ମାତ୍ରେ ଆପ୍ ତା'ର ବିବରଣୀର ଏକ ଫିଙ୍ଗରପ୍ରିଣ୍ଟ (SHA-256) ନେଇ ରେକର୍ଡ ବୁକ୍‌ରେ ନୂଆ ଲାଇନ୍ ଭାବେ "
            "ଲେଖିଲା। ପ୍ରତି ଲାଇନ୍ ପୂର୍ବ ଲାଇନ୍‌କୁ ମଧ୍ୟ ଗଣେ। କୌଣସି ବିବରଣୀ, ରେକର୍ଡିଂ ବା ପୁରୁଣା ଲାଇନ୍ ବଦଳିଲେ ଫିଙ୍ଗରପ୍ରିଣ୍ଟ "
            "ମେଳ ଖାଏ ନାହିଁ। ଆପଣଙ୍କ ରସିଦର QR କୋଡ୍ ଆପଣଙ୍କ ଲାଇନ୍‌ର ଫିଙ୍ଗରପ୍ରିଣ୍ଟ ରଖେ।",
            "When the receipt was made, the app took a fingerprint (SHA-256) of its details and wrote it as a new "
            "line in a record book. Each line also covers the line before it, like the pages of a bound register. "
            "If any detail, recording or older line is changed, the fingerprints stop matching. The QR code on the "
            "receipt carries the fingerprint of its own line."),
    "limits": ("यह जाँच बताती है कि कुछ बदला या नहीं; किसने बदला, यह नहीं।", "ଏହି ଯାଞ୍ଚ କହେ କିଛି ବଦଳିଲା କି ନାହିଁ; କିଏ ବଦଳାଇଲା ନୁହେଁ।",
               "This shows whether something changed, not who changed it. This page shows no names, phone numbers "
               "or village."),
    "too_many": ("बहुत सारी जाँचें। एक मिनट बाद फिर कोशिश करें।", "ବହୁତ ଯାଞ୍ଚ। ଗୋଟିଏ ମିନିଟ୍ ପରେ ପୁଣି ଚେଷ୍ଟା କରନ୍ତୁ।",
                 "Too many checks. Try again in a minute."),
}

ICON = {"ok": "✓", "changed": "✗", "deleted": "–", "missing": "✗", "no_match": "✗", "lines_removed": "✗", "ask": "⌕",
        "too_many": "…"}
TONE = {"ok": "good", "changed": "bad", "deleted": "grey", "missing": "bad", "no_match": "bad", "lines_removed": "bad",
        "ask": "plain", "too_many": "plain"}

# The phone's own font first (local), else the app's copy in frontend/fonts: a phone without a Telugu or Kannada
# font still shows the page properly. unicode-range: a Hindi page never downloads the Telugu font.
_FACES = (("Devanagari", "U+0900-097F,U+1CD0-1CFF,U+A8E0-A8FF,U+200C-200D,U+25CC"),
          ("Oriya", "U+0B00-0B7F,U+0964-0965,U+200C-200D,U+25CC"),
          ("Telugu", "U+0C00-0C7F,U+200C-200D,U+25CC"),
          ("Kannada", "U+0C80-0CFF,U+200C-200D,U+25CC"))
FONT_FACES = "".join(
    f'@font-face{{font-family:"KKR Indic";font-weight:{w};src:local("Noto Sans {s}{" Bold" if w == 700 else ""}"),'
    f'local("NotoSans{s}-{"Bold" if w == 700 else "Regular"}"),url(/fonts/NotoSans{s}-{"Bold" if w == 700 else "Regular"}.ttf)'
    f' format("truetype");unicode-range:{r};font-display:swap}}'
    for s, r in _FACES for w in (400, 700))

CSS = FONT_FACES + """
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans","KKR Indic",
sans-serif;background:#f3f4f6;color:#1f2937;line-height:1.45}
main{max-width:34rem;margin:0 auto;padding:1rem}
.brand{font-weight:700;color:#0b6e4f;font-size:.95rem;margin:.2rem 0 .8rem}
.card{background:#fff;border-radius:14px;padding:1rem 1.1rem;margin-bottom:.9rem;box-shadow:0 1px 2px #0001}
.verdict{display:flex;gap:.8rem;align-items:flex-start}
.mark{flex:none;width:2.6rem;height:2.6rem;border-radius:50%;display:grid;place-items:center;font-size:1.5rem;
font-weight:700;color:#fff;background:#6b7280}
.good .mark{background:#0b6e4f}.bad .mark{background:#b91c1c}.plain .mark{background:#2563eb}
.good{border-left:6px solid #0b6e4f}.bad{border-left:6px solid #b91c1c}.grey{border-left:6px solid #6b7280}
.plain{border-left:6px solid #2563eb}
h1{font-size:1.15rem;margin:0 0 .2rem}p{margin:.25rem 0}.en{color:#4b5563;font-size:.92rem}
.sub{margin-top:.45rem}
table{width:100%;border-collapse:collapse;font-size:.95rem}td{padding:.45rem 0;border-bottom:1px solid #e5e7eb;
vertical-align:top}td.k{color:#4b5563;width:46%;padding-right:.6rem}td.v{font-weight:600}
td .en{font-weight:400;display:block}
ul{list-style:none;padding:0;margin:0}li{display:flex;gap:.6rem;padding:.45rem 0;border-bottom:1px solid #e5e7eb}
li:last-child,tr:last-child td{border-bottom:0}.y{color:#0b6e4f;font-weight:700}.n{color:#b91c1c;font-weight:700}
h2{font-size:1rem;margin:0 0 .4rem}
form{display:grid;gap:.6rem}label{font-size:.92rem;color:#374151}
input{width:100%;font:inherit;padding:.6rem .7rem;border:1px solid #d1d5db;border-radius:10px;
letter-spacing:.04em}button{font:inherit;font-weight:700;padding:.7rem;border:0;border-radius:10px;
background:#0b6e4f;color:#fff}.small{font-size:.85rem;color:#4b5563}code{font-size:.95rem}
"""


def _t(key: str, lang: str, **kw) -> tuple[str, str]:
    hi, od, en = T[key]
    if lang in _MORE:
        local = _MORE[lang].VERIFY[key]
    else:
        local = od if lang == "od" else hi
    return local.format(**kw), en.format(**kw)


def _date(iso: str | None, lang: str) -> tuple[str, str]:
    if not iso:
        return "—", "—"
    try:
        d = date.fromisoformat(iso[:10])
    except ValueError:
        return escape(iso), escape(iso)
    return P.date_text(d, lang, with_year=True), f"{d.day} {P.EN_MONTHS[d.month - 1][:3]} {d.year}"


def _datetime(iso: str | None, lang: str) -> tuple[str, str]:
    if not iso:
        return "—", "—"
    try:
        dt = datetime.fromisoformat(iso)
    except ValueError:
        return escape(iso), escape(iso)
    local, en = _date(iso, lang)
    return f"{local}, {dt:%H:%M}", f"{en}, {dt:%H:%M} IST"


def _two(local: str, en: str, tag: str = "p", cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return f"<{tag}{c}>{escape(local)}</{tag}><p class=\"en\">{escape(en)}</p>"


def _check_line(c: dict, lang: str) -> str:
    what = c["what"]
    if what == "details":
        label = _t("c_details", lang)
    elif what == "jobcard":
        label = _t("c_jobcard", lang)
    elif what == "audio":
        label = _t("c_audio", lang, n=c.get("n", 1))
    elif what == "stamped":
        label = _t("c_stamped", lang)
    elif what == "checkin":
        d_local, d_en = _date(c.get("at"), lang)
        kind = {"enquiry": "complaint", "resolve": "complaint", "wages": "wages"}.get(c.get("which"), "checkin")
        hi_od, en = _t(f"c_{kind}_{'yes' if c.get('answer') == 'yes' else 'no'}", lang, d="{d}")
        if c.get("demo"):
            demo = _t("c_demo", lang)
            hi_od, en = hi_od + demo[0], en + demo[1]
        label = (hi_od.replace("{d}", d_local), en.replace("{d}", d_en))
    elif what == "case":
        label = _t("c_case", lang)
    elif what == "checkin_extra":
        label = _t("c_checkin_extra", lang)
    elif what == "book":
        if not c["ok"]:
            label = _t("c_book_bad", lang, b=c.get("broken_at") or "?")
        else:
            label = _t("c_book_one", lang) if c.get("entries") == 1 else _t("c_book_ok", lang, m=c.get("entries", 0))
    else:
        label = (what, what)
    state = _t("unchanged" if c["ok"] else "changed_mark", lang)
    mark = '<span class="y">✓</span>' if c["ok"] else '<span class="n">✗</span>'
    return (f"<li>{mark}<div><p>{escape(label[0])} · <b>{escape(state[0])}</b></p>"
            f"<p class=\"en\">{escape(label[1])}: {escape(state[1])}</p></div></li>")


def _facts(f: dict, line: int | None, lang: str) -> str:
    rows = []

    def row(key, local, en=None):
        k_local, k_en = _t(key, lang)
        en_html = f'<span class="en">{escape(en)}</span>' if en and en != local else ""
        rows.append(f'<tr><td class="k">{escape(k_local)}<span class="en">{escape(k_en)}</span></td>'
                    f'<td class="v">{escape(str(local))}{en_html}</td></tr>')

    row("f_receipt", f["id"])
    row("recorded", *_datetime(f.get("created_at"), lang))
    if f.get("incomplete"):
        row("state", *_t("incomplete", lang))
    else:
        row("start", *_date(f.get("start_date"), lang))
        row("days", f.get("days") or "—")
        row("due", *_date(f.get("due_date"), lang))
    if f.get("state"):
        row("state", STATE.get(lang, STATE["hi"]).get(f["state"], f["state"]), f["state"])
    if f.get("job_card_end"):
        row("job_end", "…" + f["job_card_end"])
    if f.get("people"):
        row("people", f["people"])
    if line:
        row("line", line)
    return f"<table>{''.join(rows)}</table>"


def _form(rid: str, lang: str) -> str:
    r_local, r_en = _t("f_receipt", lang)
    c_local, c_en = _t("f_code", lang)
    b_local, b_en = _t("f_check", lang)
    return (f'<form method="get" action="/v"><label>{escape(r_local)} · {escape(r_en)}'
            f'<input name="r" value="{escape(rid)}" placeholder="KKR-0007" autocomplete="off" maxlength="40"></label>'
            f'<label>{escape(c_local)} · {escape(c_en)}<input name="h" placeholder="AB12 CD34 EF56 7890" '
            f'autocomplete="off" maxlength="80" inputmode="latin"></label>'
            f'<button type="submit">{escape(b_local)} · {escape(b_en)}</button></form>')


def render(res: dict) -> str:
    lang = P.norm_lang((res.get("facts") or {}).get("lang") or res.get("lang") or "hi")
    result = res["result"]
    title_local, title_en = _t("title", lang)
    brand = _PDF_TEXT.get(lang, _PDF_TEXT["hi"])["brand"]
    parts = [f'<p class="brand">{escape(brand)} · Kaam Ki Rasid — {escape(title_local)} · {escape(title_en)}</p>']

    head_key = result if result in T else "no_match"
    local, en = _t(head_key, lang)
    sub = ""
    if result == "changed":
        sub = _two(*_t("changed_sub", lang), cls="sub")
    elif result == "deleted":
        d = res.get("deleted") or {}
        dl, de = _date(d.get("at"), lang)
        key = "deleted_helper" if d.get("by") == "helper" else "deleted_worker"
        hi_od, e2 = _t(key, lang, d="{d}")
        sub = _two(hi_od.replace("{d}", dl), e2.replace("{d}", de), cls="sub") + _two(*_t("deleted_sub", lang))
    elif result == "no_match":
        sub = _two(*_t("no_match_sub", lang), cls="sub")
    elif result == "lines_removed":
        sub = _two(*_t("lines_removed_sub", lang, n=res.get("line_asked") or "?",
                       m=(res.get("chain") or {}).get("entries", 0)), cls="sub")
    rid = res.get("receipt") or ""
    head_rid = f"<p class=\"small\">{escape(rid)}</p>" if rid and result != "ask" else ""
    parts.append(f'<section class="card verdict {TONE.get(result, "plain")}"><div class="mark">'
                 f'{ICON.get(result, "?")}</div><div><h1>{escape(local)}</h1><p class="en">{escape(en)}</p>'
                 f'{head_rid}{sub}</div></section>')

    if result in ("ask", "no_match"):
        parts.append(f'<section class="card">{_form(rid, lang)}</section>')
    if res.get("facts"):
        note = _two(*_t("now_details", lang), cls="small") if result == "changed" else ""
        parts.append(f'<section class="card">{note}{_facts(res["facts"], res.get("line"), lang)}</section>')
    if res.get("checks"):
        c_local, c_en = _t("checks", lang)
        items = "".join(_check_line(c, lang) for c in res["checks"])
        parts.append(f'<section class="card"><h2>{escape(c_local)} · {escape(c_en)}</h2><ul>{items}</ul></section>')
    if res.get("code"):
        f_local, f_en = _t("fingerprint", lang)
        code = seal.groups(res["code"], 32)  # the first 16 are the ones printed on the paper copy
        parts.append(f'<p class="small">{escape(f_local)} · {escape(f_en)}: <code><b>{escape(code[:19])}</b>'
                     f'{escape(code[19:])}</code></p>')
    h_local, h_en = _t("how_title", lang)
    parts.append(f'<section class="card"><h2>{escape(h_local)} · {escape(h_en)}</h2>{_two(*_t("how", lang))}'
                 f'{_two(*_t("limits", lang), cls="small")}</section>')
    body = "".join(parts)
    return (f'<!doctype html><html lang="{P.HTML_LANG[lang]}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">'
            f'<title>{escape(title_local)} · {escape(title_en)} — Kaam Ki Rasid</title><style>{CSS}</style></head>'
            f'<body><main>{body}</main></body></html>')
