"""One-page PDFs in the caller's script: the work application (with a blank box for the
panchayat's dated stamp) and, if work is late, the unemployment-allowance request.

fpdf2 + HarfBuzz shaping + bundled Noto fonts, so Devanagari, Odia, Telugu and Kannada conjuncts
render correctly with no system packages. A PNG thumbnail feeds the page preview.
"""
from __future__ import annotations

import functools
import secrets
import threading
from datetime import date, datetime
from pathlib import Path

from fpdf import FPDF

from . import prompts as P
from . import rules
from .lang import BY_CODE as _MORE

FONT_DIR = Path(__file__).parent / "fonts"

# PDFium (used for the PNG thumbnail) is not thread-safe, and calls now run in parallel,
# so PDFs are made one at a time. Each takes well under a second.
_PDF_LOCK = threading.Lock()


def _new_pdf_path(path: Path) -> Path:
    """Keep prior drafts available as historical files when a corrected copy is issued."""
    if not path.exists():
        return path
    return path.with_stem(f"{path.stem}-{secrets.token_hex(8)}")


def _one_at_a_time(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        with _PDF_LOCK:
            return fn(*args, **kwargs)
    return wrapper

STATE_HI = {"Bihar": "बिहार", "Jharkhand": "झारखंड", "Odisha": "ओडिशा", "Andhra Pradesh": "आंध्र प्रदेश",
            "Telangana": "तेलंगाना", "Karnataka": "कर्नाटक"}
STATE_OD = {"Bihar": "ବିହାର", "Jharkhand": "ଝାଡ଼ଖଣ୍ଡ", "Odisha": "ଓଡ଼ିଶା", "Andhra Pradesh": "ଆନ୍ଧ୍ର ପ୍ରଦେଶ",
            "Telangana": "ତେଲେଙ୍ଗାନା", "Karnataka": "କର୍ଣ୍ଣାଟକ"}
STATES = {"hi": STATE_HI, "od": STATE_OD, **{c: m.STATES for c, m in _MORE.items()}}
# each language's font, and the fonts for anything else on the page (a name said in another script, Latin)
FONTS = {"hi": "Deva", "od": "Orya", "te": "Telu", "kn": "Knda"}
_FONT_FILES = {"Deva": "NotoSansDevanagari", "Orya": "NotoSansOriya", "Telu": "NotoSansTelugu",
               "Knda": "NotoSansKannada", "Latn": "NotoSans"}

L = {
    "hi": {
        "brand": "काम की रसीद",
        "title": "रोज़गार गारंटी के तहत काम की माँग का आवेदन",
        "receipt": "रसीद नंबर",
        "recorded": "दर्ज",
        "to": "सेवा में,",
        "panchayat": "ग्राम पंचायत: ______________________   (गाँव: {village})",
        "block": "प्रखंड: ______________________   ज़िला: ______________________",
        "body": "हम नीचे लिखे लोग रोज़गार गारंटी क़ानून के तहत काम की माँग करते हैं। कृपया इस आवेदन की तारीख़ वाली "
                "पावती दें।",
        "applicants": "आवेदक", "job_card": "जॉब कार्ड नंबर", "village": "गाँव", "state": "राज्य",
        "phone": "मोबाइल नंबर", "start": "काम चाहिए — तारीख़ से", "days": "माँगे गए काम के दिन",
        "rec_time": "माँग दर्ज होने का समय",
        "due": "काम देने की आख़िरी तारीख़ (क़ानूनी समय-सीमा)",
        "due_note": "(पावती की तारीख़ और माँगी गई शुरुआत की तारीख़ में जो बाद की हो, उससे 15 दिन। पंचायत की मोहर "
                    "वाली तारीख़ आने तक यह आज की माँग से गिनी गई है।)",
        "photo": "फ़ोटो संलग्न — जाँच बाकी",
        "proof": "आवाज़ का सबूत: इस माँग की कॉल रिकॉर्डिंग और लिखित ब्योरा रसीद नंबर {rid} के साथ सुरक्षित है।",
        "sign": "आवेदक के हस्ताक्षर / अँगूठे का निशान",
        "stamp": "पंचायत की मोहर और तारीख़",
        "receiver": "पावती देने वाले का नाम व पद: ____________________",
        "demo_tag": " (डेमो तारीख़)",
        "footer": "यह आवेदन 'काम की रसीद' प्रोटोटाइप से बना है।",
        "days_unit": "दिन",
        "a_title": "बेरोज़गारी भत्ते के लिए आवेदन",
        "a_to": "सेवा में, प्रखंड कार्यक्रम अधिकारी",
        "a_body": "हमने {recorded} को रोज़गार गारंटी के तहत काम की माँग दर्ज की थी (रसीद नंबर {rid})। {due} तक हमें काम "
                  "नहीं मिला। क़ानून में 15 दिन के अंदर काम न मिलने पर बेरोज़गारी भत्ते का प्रावधान है। कृपया हमारे मामले पर "
                  "विचार करें।",
        "a_check": "जाँच कॉल",
        "a_check_val": "{t}: काम नहीं मिला",
        "a_note": "भत्ता नियमों और अधिकारियों के फ़ैसले पर निर्भर है। यह आवेदन भत्ते की गारंटी नहीं है।",
        "a_help": "मदद",
        "a_stamp": "कार्यालय की मोहर और तारीख़",
        "po_title": "काम की माँग का आवेदन (सीधे कार्यक्रम अधिकारी को)",
        "po_to": "सेवा में,\nप्रखंड कार्यक्रम पदाधिकारी (कार्यक्रम अधिकारी)",
        "po_body": "हम नीचे लिखे लोग रोज़गार गारंटी क़ानून के तहत काम की माँग करते हैं। ग्राम पंचायत ने यह आवेदन नहीं लिया या तारीख़ वाली पावती नहीं दी, इसलिए अनुसूची II, पैरा 2(3) के तहत हम इसे सीधे आपको दे रहे हैं। कृपया इसकी तारीख़ वाली पावती दें।",
        "po_due": "पावती और माँगी गई शुरुआत की तारीख़ में जो बाद की हो, उसके 15 दिन बाद",
        "card_held": "{holder} के पास (मज़दूर के अनुसार) — नंबर बाद में जुड़ेगा",  # v1.6.0 item 7
        "card_held_due": "कार्ड नंबर जुड़ने पर तय होगी, माँग की तारीख़ से गिनकर",  # v1.6.0 item 7
        "holders": {"head": "मुखिया / सरपंच", "panchayat": "ग्राम पंचायत", "staff": "पंचायत सचिव / रोज़गार सेवक", "other": "मेट / ठेकेदार / कोई और"},  # v1.6.0 item 7
        "a_amount": "भत्ता, अगर माँगे गए दिनों का काम न मिले (कम से कम, अनुमान)",
        "a_amount_q": "पहले {q} दिन × {rate} रुपये ÷ 4 = {qa} रुपये",
        "a_amount_h": "अगले {h} दिन × {rate} रुपये ÷ 2 = {ha} रुपये",
        "a_amount_total": "कुल: कम से कम {amount} रुपये",
        "a_amount_note": "धारा 11(2): पहले 30 दिन मज़दूरी दर का कम से कम एक-चौथाई, उसके बाद कम से कम आधा। इस साल पहले मिला भत्ता इसमें नहीं जोड़ा गया है; यूनियन जाँच ले।",
        "v_title": "इस रसीद की जाँच करें",
        "v_how": "फ़ोन के कैमरे से QR कोड स्कैन करें। रसीद बनने के बाद इसमें कुछ भी बदला गया हो, तो जाँच में दिख जाएगा।",
        "v_code": "फ़िंगरप्रिंट",
        "v_type": "QR न चले तो {url} खोलकर रसीद नंबर और फ़िंगरप्रिंट डालें।",
        "v_line": "रिकॉर्ड बुक की लाइन {n}",
        "v_of": "मूल रसीद {rid} की जाँच करें",
    },
    "od": {
        "brand": "କାମ କି ରସିଦ",
        "title": "ରୋଜଗାର ଗ୍ୟାରେଣ୍ଟି ଅଧୀନରେ କାମ ମାଗଣି ଆବେଦନ",
        "receipt": "ରସିଦ ନମ୍ବର",
        "recorded": "ରେକର୍ଡ",
        "to": "ପ୍ରତି,",
        "panchayat": "ଗ୍ରାମ ପଞ୍ଚାୟତ: ______________________   (ଗାଁ: {village})",
        "block": "ବ୍ଲକ: ______________________   ଜିଲ୍ଲା: ______________________",
        "body": "ଆମେ ତଳେ ଲେଖାଥିବା ବ୍ୟକ୍ତିମାନେ ରୋଜଗାର ଗ୍ୟାରେଣ୍ଟି ଆଇନ ଅଧୀନରେ କାମ ମାଗୁଛୁ। ଦୟାକରି ଏହି ଆବେଦନର ତାରିଖ ଥିବା "
                "ପ୍ରାପ୍ତି ସ୍ୱୀକାର ଦିଅନ୍ତୁ।",
        "applicants": "ଆବେଦକ", "job_card": "ଜବ୍ କାର୍ଡ ନମ୍ବର", "village": "ଗାଁ", "state": "ରାଜ୍ୟ",
        "phone": "ମୋବାଇଲ୍ ନମ୍ବର", "start": "କାମ ଆରମ୍ଭ ତାରିଖ", "days": "ମାଗିଥିବା କାମ ଦିନ", "rec_time": "ମାଗଣି ରେକର୍ଡ ସମୟ",
        "due": "କାମ ଦେବାର ଶେଷ ତାରିଖ (ଆଇନଗତ ସମୟସୀମା)",
        "due_note": "(ପ୍ରାପ୍ତି ତାରିଖ ଓ ମାଗିଥିବା ଆରମ୍ଭ ତାରିଖ ମଧ୍ୟରୁ ଯାହା ପରେ, ତାହାଠାରୁ 15 ଦିନ। ପଞ୍ଚାୟତର ମୋହର ତାରିଖ "
                    "ନ ମିଳିବା ପର୍ଯ୍ୟନ୍ତ ଏହା ଆଜିର ମାଗଣିରୁ ଗଣାଯାଇଛି।)",
        "photo": "ଫଟୋ ସଂଲଗ୍ନ — ଯାଞ୍ଚ ବାକି",
        "proof": "ସ୍ୱର ପ୍ରମାଣ: ଏହି ମାଗଣିର କଲ୍ ରେକର୍ଡିଂ ଓ ଲିଖିତ ବିବରଣୀ ରସିଦ ନମ୍ବର {rid} ସହ ସୁରକ୍ଷିତ ଅଛି।",
        "sign": "ଆବେଦକଙ୍କ ଦସ୍ତଖତ / ଆଙ୍ଗୁଠି ଚିହ୍ନ",
        "stamp": "ପଞ୍ଚାୟତ ମୋହର ଓ ତାରିଖ",
        "receiver": "ପ୍ରାପ୍ତି ସ୍ୱୀକାରକାରୀଙ୍କ ନାମ ଓ ପଦବୀ: ____________________",
        "demo_tag": " (ଡେମୋ ତାରିଖ)",
        "footer": "ଏହି ଆବେଦନ 'କାମ କି ରସିଦ' ପ୍ରୋଟୋଟାଇପରୁ ତିଆରି।",
        "days_unit": "ଦିନ",
        "a_title": "ବେକାରୀ ଭତ୍ତା ପାଇଁ ଆବେଦନ",
        "a_to": "ପ୍ରତି, ବ୍ଲକ କାର୍ଯ୍ୟକ୍ରମ ଅଧିକାରୀ",
        "a_body": "ଆମେ {recorded} ରେ ରୋଜଗାର ଗ୍ୟାରେଣ୍ଟି ଅଧୀନରେ କାମ ମାଗଣି ରେକର୍ଡ କରିଥିଲୁ (ରସିଦ ନମ୍ବର {rid})। {due} ସୁଦ୍ଧା "
                  "ଆମକୁ କାମ ମିଳିଲା ନାହିଁ। ଆଇନରେ 15 ଦିନ ଭିତରେ କାମ ନ ମିଳିଲେ ବେକାରୀ ଭତ୍ତାର ବ୍ୟବସ୍ଥା ଅଛି। ଦୟାକରି ଆମ ମାମଲା "
                  "ବିଚାର କରନ୍ତୁ।",
        "a_check": "ଯାଞ୍ଚ କଲ୍",
        "a_check_val": "{t}: କାମ ମିଳିଲା ନାହିଁ",
        "a_note": "ଭତ୍ତା ନିୟମ ଓ ଅଧିକାରୀଙ୍କ ନିଷ୍ପତ୍ତି ଉପରେ ନିର୍ଭର କରେ। ଏହି ଆବେଦନ ଭତ୍ତାର ଗ୍ୟାରେଣ୍ଟି ନୁହେଁ।",
        "a_help": "ସାହାଯ୍ୟ",
        "a_stamp": "କାର୍ଯ୍ୟାଳୟ ମୋହର ଓ ତାରିଖ",
        "po_title": "କାମ ମାଗଣି ଆବେଦନ (ସିଧାସଳଖ କାର୍ଯ୍ୟକ୍ରମ ଅଧିକାରୀଙ୍କୁ)",
        "po_to": "ପ୍ରତି,\nବ୍ଲକ କାର୍ଯ୍ୟକ୍ରମ ଅଧିକାରୀ",
        "po_body": "ଆମେ ତଳେ ଲେଖାଥିବା ବ୍ୟକ୍ତିମାନେ ରୋଜଗାର ଗ୍ୟାରେଣ୍ଟି ଆଇନ ଅଧୀନରେ କାମ ମାଗୁଛୁ। ଗ୍ରାମ ପଞ୍ଚାୟତ ଏହି ଆବେଦନ ନେଲେ ନାହିଁ କିମ୍ବା ତାରିଖ ଥିବା ପ୍ରାପ୍ତି ସ୍ୱୀକାର ଦେଲେ ନାହିଁ, ତେଣୁ ଅନୁସୂଚୀ II, ଅନୁଚ୍ଛେଦ 2(3) ଅଧୀନରେ ଆମେ ଏହାକୁ ସିଧାସଳଖ ଆପଣଙ୍କୁ ଦେଉଛୁ। ଦୟାକରି ଏହାର ତାରିଖ ଥିବା ପ୍ରାପ୍ତି ସ୍ୱୀକାର ଦିଅନ୍ତୁ।",
        "po_due": "ପ୍ରାପ୍ତି କିମ୍ବା ମାଗିଥିବା ଆରମ୍ଭ ତାରିଖ ମଧ୍ୟରୁ ପରବର୍ତ୍ତୀ ତାରିଖର 15 ଦିନ ପରେ",
        "card_held": "{holder} ପାଖରେ (ଶ୍ରମିକଙ୍କ କହିବା ଅନୁସାରେ) — ନମ୍ବର ପରେ ଯୋଡ଼ାଯିବ",  # v1.6.0 item 7
        "card_held_due": "କାର୍ଡ ନମ୍ବର ଯୋଡ଼ାହେଲେ ସ୍ଥିର ହେବ, ମାଗଣି ତାରିଖରୁ ଗଣି",  # v1.6.0 item 7
        "holders": {"head": "ସରପଞ୍ଚ", "panchayat": "ଗ୍ରାମ ପଞ୍ଚାୟତ", "staff": "ପଞ୍ଚାୟତ ସଚିବ / ରୋଜଗାର ସେବକ", "other": "ମେଟ / ଠିକାଦାର / ଅନ୍ୟ କେହି"},  # v1.6.0 item 7
        "a_amount": "ଭତ୍ତା, ମାଗିଥିବା ଦିନର କାମ ନ ମିଳିଲେ (ଅତି କମରେ, ଆନୁମାନିକ)",
        "a_amount_q": "ପ୍ରଥମ {q} ଦିନ × {rate} ଟଙ୍କା ÷ 4 = {qa} ଟଙ୍କା",
        "a_amount_h": "ପରବର୍ତ୍ତୀ {h} ଦିନ × {rate} ଟଙ୍କା ÷ 2 = {ha} ଟଙ୍କା",
        "a_amount_total": "ମୋଟ: ଅତି କମରେ {amount} ଟଙ୍କା",
        "a_amount_note": "ଧାରା 11(2): ପ୍ରଥମ 30 ଦିନ ମଜୁରି ହାରର ଅତି କମରେ ଏକ-ଚତୁର୍ଥାଂଶ, ତା'ପରେ ଅତି କମରେ ଅଧା। ଏହି ବର୍ଷ ପୂର୍ବରୁ ମିଳିଥିବା ଭତ୍ତା ଏଥିରେ ଯୋଡ଼ାଯାଇନାହିଁ; ସଂଘ ଯାଞ୍ଚ କରନ୍ତୁ।",
        "v_title": "ଏହି ରସିଦ ଯାଞ୍ଚ କରନ୍ତୁ",
        "v_how": "ଫୋନ୍ କ୍ୟାମେରାରେ QR କୋଡ୍ ସ୍କାନ୍ କରନ୍ତୁ। ରସିଦ ତିଆରି ପରେ କିଛି ବଦଳିଥିଲେ, ଯାଞ୍ଚରେ ଜଣାପଡ଼ିବ।",
        "v_code": "ଫିଙ୍ଗରପ୍ରିଣ୍ଟ",
        "v_type": "QR କାମ ନ କଲେ {url} ଖୋଲି ରସିଦ ନମ୍ବର ଓ ଫିଙ୍ଗରପ୍ରିଣ୍ଟ ଦିଅନ୍ତୁ।",
        "v_line": "ରେକର୍ଡ ବୁକ୍‌ର ଲାଇନ୍ {n}",
        "v_of": "ମୂଳ ରସିଦ {rid} ଯାଞ୍ଚ କରନ୍ତୁ",
    },
}

L.update({c: m.PDF for c, m in _MORE.items()})  # Telugu and Kannada (lang/te.py, lang/kn.py)

INK = (31, 41, 55)
MUTED = (107, 114, 128)
ACCENT = (11, 110, 79)
LINE = (209, 213, 219)


class _Doc(FPDF):
    def __init__(self, lang: str):
        super().__init__(format="A4", unit="mm")
        self.lang = lang
        self.set_auto_page_break(False)
        self.set_margins(16, 14, 16)
        for family, stem in _FONT_FILES.items():
            self.add_font(family, "", str(FONT_DIR / f"{stem}-Regular.ttf"))
            self.add_font(family, "B", str(FONT_DIR / f"{stem}-Bold.ttf"))
        self.main = FONTS.get(lang, "Deva")
        self.set_fallback_fonts(["Latn"] + [f for f in ("Deva", "Orya", "Telu", "Knda") if f != self.main])
        self.set_text_shaping(True)
        self.set_text_color(*INK)

    def font(self, size: float, bold: bool = False, color=INK):
        self.set_font(self.main, "B" if bold else "", size)
        self.set_text_color(*color)
        if self.page and hasattr(self, "_set_font_for_page"):
            # fpdf2 2.9 sets a paragraph's font inside its first line's q...Q when that line starts with a
            # fallback-font glyph (Latin text or a bullet in a Hindi letter), so the wrapped lines lost their
            # font and came out blank or garbled. Setting the font on the page first avoids that.
            self._out(self._set_font_for_page(self.current_font, self.font_size_pt))

    def para(self, text: str, size: float = 11, bold: bool = False, color=INK, h: float = 6.2):
        self.font(size, bold, color)
        self.multi_cell(0, h, text, new_x="LMARGIN", new_y="NEXT")

    def rule(self, gap: float = 3):
        self.ln(gap)
        self.set_draw_color(*LINE)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(gap)

    def row(self, label: str, value: str, note: str | None = None):
        x0, y0 = self.l_margin, self.get_y()
        label_w = 62
        self.set_xy(x0, y0)
        self.font(10.5, color=MUTED)
        self.multi_cell(label_w, 6.4, label, align="L", new_x="LMARGIN", new_y="NEXT")
        y_label_end = self.get_y()  # v1.6.1: a label on two lines (Telugu, Kannada) no longer runs into the next row
        self.set_xy(x0 + label_w, y0)
        self.font(11.5, bold=True)
        self.multi_cell(self.w - self.r_margin - x0 - label_w, 6.4, value, align="L", new_x="LMARGIN", new_y="NEXT")
        if note:
            self.set_x(x0 + label_w)
            self.font(8.5, color=MUTED)
            self.multi_cell(self.w - self.r_margin - x0 - label_w, 4.6, note, new_x="LMARGIN", new_y="NEXT")
        self.set_y(max(self.get_y(), y_label_end) + 1.2)
        self.set_draw_color(*LINE)
        self.line(x0, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(1.2)

    def header_band(self, title: str, rid: str, recorded: str, lang: str):
        t = L[lang]
        self.set_fill_color(*ACCENT)
        self.rect(0, 0, self.w, 4, style="F")
        self.set_y(10)
        self.font(10, bold=True, color=ACCENT)
        self.cell(0, 6, f"{t['brand']} · Kaam Ki Rasid", new_x="LMARGIN", new_y="NEXT")
        self.font(17, bold=True)
        self.multi_cell(0, 9, title, new_x="LMARGIN", new_y="NEXT")
        self.font(10.5, color=MUTED)
        self.cell(0, 6.5, f"{t['receipt']}: {rid}    |    {t['recorded']}: {recorded}", new_x="LMARGIN",
                  new_y="NEXT")


def _date_text(d: date | None, lang: str) -> str:
    if not d:
        return "—"
    return f"{P.date_text(d, lang, with_year=True)} ({P.weekday_text(d, lang)})"


def _dt_text(iso: str, lang: str) -> str:
    try:
        dt = datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return iso or "—"
    return f"{P.date_text(dt.date(), lang, with_year=True)}, {dt:%H:%M} (IST)"


def _names_text(names: list[dict], lang: str) -> str:
    parts = []
    for n in names or []:
        rel = n.get("rel")
        if rel:
            rel = P.REL.get(lang, {}).get(rel, rel)  # the relation in the call's language (kept as a Hindi word)
            parts.append(f"{n['name']} ({rel})")
        else:
            parts.append(n["name"])
    return "; ".join(parts) or "—"


def _state_text(state: str | None, lang: str) -> str:
    if not state:
        return "—"
    return STATES.get(lang, STATE_HI).get(state, state)


def _boxes(doc: _Doc, left_label: str, right_label: str, under_right: str | None = None, h: float = 46):
    y = doc.get_y() + 4
    x0 = doc.l_margin
    full = doc.w - doc.l_margin - doc.r_margin
    left_w, gap = full * 0.42, 6
    right_w = full - left_w - gap
    doc.set_draw_color(*INK)
    doc.set_line_width(0.3)
    doc.rect(x0, y, left_w, h * 0.62)
    doc.set_dash_pattern(dash=2, gap=1.5)
    doc.rect(x0 + left_w + gap, y, right_w, h)
    doc.set_dash_pattern()
    doc.set_xy(x0 + 2, y + h * 0.62 - 7)
    doc.font(9, color=MUTED)
    doc.cell(left_w - 4, 6, left_label)
    doc.set_xy(x0 + left_w + gap + 2, y + 2)
    doc.font(9, color=MUTED)
    doc.cell(right_w - 4, 6, right_label)
    doc.set_y(y + h + 2)
    if under_right:
        doc.set_x(x0 + left_w + gap)
        doc.font(9, color=MUTED)
        doc.cell(right_w, 6, under_right, new_x="LMARGIN", new_y="NEXT")


def _qr(doc: _Doc, url: str, x: float, y: float, size: float):
    """The QR code as vector squares, so it stays sharp when printed or zoomed."""
    import segno

    rows = [list(r) for r in segno.make(url, error="m", micro=False).matrix_iter(scale=1, border=0)]
    m = size / len(rows)
    doc.set_fill_color(*INK)
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            if not row[c]:
                c += 1
                continue
            start = c
            while c < len(row) and row[c]:
                c += 1
            # one bar per run of dark squares; a hair taller so no white seams show between rows
            doc.rect(x + start * m, y + r * m, (c - start) * m, m + 0.03, style="F")


SEAL_H = 34  # height of the "check this receipt" strip, in mm


def _seal_strip(doc: _Doc, verify: dict, rid: str, title: str | None = None, title_en: str = "Check this receipt",
                bottom: bool = True):
    """QR code + fingerprint at the foot of the page, just above the footer (or right here if not `bottom`)."""
    t = L[doc.lang]
    x0, w = doc.l_margin, doc.w - doc.l_margin - doc.r_margin
    y = max(doc.get_y() + 3, doc.h - 16 - 2 - SEAL_H) if bottom else doc.get_y() + 3
    doc.set_draw_color(*LINE)
    doc.set_line_width(0.3)
    doc.rect(x0, y, w, SEAL_H, style="D", round_corners=True, corner_radius=2.5)
    q = SEAL_H - 7
    _qr(doc, verify["url"], x0 + 3.5, y + 3.5, q)  # white all round: the quiet zone scanners need
    tx = x0 + q + 9
    tw = x0 + w - tx - 3
    doc.set_xy(tx, y + 2.2)
    doc.font(11, bold=True)
    doc.cell(tw, 6, f"{title or t['v_title']} · {title_en}", new_x="LMARGIN", new_y="NEXT")
    doc.set_x(tx)
    doc.font(8.6, color=MUTED)
    doc.multi_cell(tw, 4.3, t["v_how"], new_x="LMARGIN", new_y="NEXT")
    doc.set_xy(tx, doc.get_y() + 0.8)
    doc.font(9, color=MUTED)
    label = f"{t['v_code']} (SHA-256):  "
    doc.cell(doc.get_string_width(label) + 1, 7, label)
    doc.set_font("Latn", "B", 13)
    doc.set_text_color(*INK)
    doc.cell(0, 7, verify["code"], new_x="LMARGIN", new_y="NEXT")
    doc.set_x(tx)
    doc.font(7.6, color=MUTED)
    doc.multi_cell(tw, 3.8, t["v_type"].format(url=f"{verify['base']}/v") + "  ·  " +
                   t["v_line"].format(n=verify["line"]) + f"  ·  {rid}", new_x="LMARGIN", new_y="NEXT")


def _footer(doc: _Doc, text: str, rid: str):
    doc.set_y(-16)
    doc.font(8, color=MUTED)
    doc.cell(0, 5, f"{text}  ·  Kaam Ki Rasid prototype  ·  {rid}", align="C")


def _thumbnail(pdf_path: Path, png_path: Path, width_px: int = 720):
    import pypdfium2 as pdfium

    pdf = pdfium.PdfDocument(str(pdf_path))
    try:
        page = pdf[0]
        scale = width_px / page.get_width()
        page.render(scale=scale).to_pil().save(png_path, optimize=True)
    finally:
        pdf.close()


@_one_at_a_time
def make_application(rec: dict, out_dir: Path, verify: dict | None = None, to_po: bool = False) -> dict:
    """`verify`: the receipt's check address and fingerprint (see main._verify_info), printed as a QR code.
    `to_po` (v1.6.0): the panchayat refused it, so the same application goes straight to the block's Programme
    Officer (Sch. II para 2(3)); the 15 days then run from that office's dated receipt."""
    lang = P.norm_lang(rec.get("lang"))
    t = L[lang]
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = _Doc(lang)
    doc.add_page()
    recorded = _dt_text(rec["created_at"], lang)
    doc.header_band(t["po_title"] if to_po else t["title"], rec["id"], recorded, lang)
    doc.rule(2.5)
    if to_po:
        doc.para(t["po_to"], 11)
        doc.para(t["block"], 10.5, color=MUTED)
    else:
        doc.para(t["to"], 11)
        doc.para(t["panchayat"].format(village=rec.get("village") or "—"), 11)
        doc.para(t["block"], 10.5, color=MUTED)
    doc.ln(2)
    doc.para(t["po_body"] if to_po else t["body"], 11.5)
    doc.ln(2)
    doc.rule(1)
    start = date.fromisoformat(rec["start_date"]) if rec.get("start_date") else None
    saved_due = rules._d(rec.get("due_date")) or rules._d(rules.card_added(rec).get("due_date"))
    due = saved_due  # original work demand retains the deadline recorded when it was made
    held = rec.get("incomplete_reason") == "card_held" and not rules.job_card_of(rec)
    holder = t["holders"].get(rec.get("card_holder") or "panchayat", t["holders"]["panchayat"])
    job = rules.job_card_of(rec) or (t["card_held"].format(holder=holder) if held else
                                     (t["photo"] if rec.get("job_card_photo") else "—"))
    doc.row(t["applicants"], _names_text(rec.get("names"), lang))
    doc.row(t["job_card"], job)
    doc.row(t["village"], rec.get("village") or "—")
    doc.row(t["state"], _state_text(rec.get("state"), lang))
    doc.row(t["phone"], rec.get("phone") or "—")
    doc.row(t["start"], _date_text(start, lang))
    doc.row(t["days"], f"{rec.get('days') or '—'} {t['days_unit']}")
    doc.row(t["rec_time"], recorded)
    if to_po:
        doc.row(t["due"], t["po_due"])
    elif held:
        doc.row(t["due"], t["card_held_due"])
    else:
        doc.row(t["due"], _date_text(due, lang), note=t["due_note"])
    doc.ln(1)
    doc.para(t["proof"].format(rid=rec["id"]), 9.5, color=MUTED, h=5)
    photo = rec.get("job_card_photo")
    if photo and Path(photo).exists() and Path(photo).suffix.lower() in (".jpg", ".jpeg", ".png"):
        try:
            doc.image(photo, x=doc.l_margin, y=doc.get_y() + 1, h=18)
            doc.ln(20)
        except Exception:  # noqa: BLE001 - a bad photo must not stop the receipt
            pass
    _boxes(doc, t["sign"], t["a_stamp"] if to_po else t["stamp"], t["receiver"])
    if verify:
        _seal_strip(doc, verify, rec["id"])
    _footer(doc, t["footer"], rec["id"])
    if to_po:
        pdf_path = _new_pdf_path(out_dir / f"{rec['id']}-aavedan-po.pdf")
        doc.output(str(pdf_path))
        return {"po_application_pdf": str(pdf_path)}
    pdf_path = _new_pdf_path(out_dir / f"{rec['id']}-aavedan.pdf")
    png_path = pdf_path.with_suffix(".png")
    doc.output(str(pdf_path))
    _thumbnail(pdf_path, png_path)
    return {"application_pdf": str(pdf_path), "application_png": str(png_path)}


@_one_at_a_time
def make_allowance(rec: dict, out_dir: Path, settings: dict, verify: dict | None = None) -> dict:
    lang = P.norm_lang(rec.get("lang"))
    t = L[lang]
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = _Doc(lang)
    doc.add_page()
    recorded_dt = _dt_text(rec["created_at"], lang)
    doc.header_band(t["a_title"], rec["id"], recorded_dt, lang)
    doc.rule(2.5)
    doc.para(t["a_to"], 11)
    doc.para(t["block"], 10.5, color=MUTED)
    doc.ln(2)
    created = datetime.fromisoformat(rec["created_at"]).date()
    due = rules.effective_due(rec) or date.fromisoformat(rec["due_date"])  # v1.6.0: from the stamp date if entered
    start = date.fromisoformat(rec["start_date"])
    doc.para(t["a_body"].format(recorded=_date_text(created, lang), due=_date_text(due, lang), rid=rec["id"]), 11.5)
    doc.ln(2)
    doc.rule(1)
    doc.row(t["applicants"], _names_text(rec.get("names"), lang))
    doc.row(t["job_card"], rules.job_card_of(rec) or (t["photo"] if rec.get("job_card_photo") else "—"))
    doc.row(t["village"], rec.get("village") or "—")
    doc.row(t["phone"], rec.get("phone") or "—")
    doc.row(t["start"], _date_text(start, lang))
    doc.row(t["days"], f"{rec.get('days') or '—'} {t['days_unit']}")
    doc.row(t["due"], _date_text(due, lang))
    no_calls = [c for c in rec.get("checkins") or [] if c.get("answer") == "no" and c.get("which") == "due"
                and not c.get("early") and (rules._d(c.get("t")) or date.min) >= due]
    if no_calls:
        doc.row(t["a_check"], "\n".join(t["a_check_val"].format(t=_dt_text(c["t"], lang)) +
                                        (t["demo_tag"] if c.get("demo_date") else "") for c in no_calls))
    est = rules.allowance_estimate(rec, settings)
    if est:  # v1.6.0: the working, so the union can check the floor the call said out loud
        money = lambda x: f"{x:,.2f}".rstrip("0").rstrip(".") if x % 1 else f"{int(x):,}"  # noqa: E731
        lines = [t["a_amount_q"].format(q=est["quarter_days"], rate=money(est["rate"]), qa=money(est["quarter"]))]
        if est["half_days"]:
            lines.append(t["a_amount_h"].format(h=est["half_days"], rate=money(est["rate"]), ha=money(est["half"])))
        lines.append(t["a_amount_total"].format(amount=money(est["amount"])))
        doc.row(t["a_amount"], "\n".join(lines), note=t["a_amount_note"])
    union = settings.get("union", {})
    block = settings.get("block_office", {})
    doc.row(t["a_help"], f"{union.get('name', '')}: {union.get('phone', '')}\n{block.get('name', '')}: "
                          f"{block.get('phone', '')}")
    doc.ln(1)
    doc.set_fill_color(254, 243, 199)
    doc.font(9.5, color=(120, 53, 15))
    doc.multi_cell(0, 5.4, t["a_note"], fill=True, new_x="LMARGIN", new_y="NEXT", padding=2)
    _boxes(doc, t["sign"], t["a_stamp"], h=34 if est else 46)  # v1.6.0: room for the QR code under the working
    if verify and doc.get_y() + 3 + SEAL_H <= doc.h - 18:
        _seal_strip(doc, verify, rec["id"], title=t["v_of"].format(rid=rec["id"]), title_en="Check the original receipt")
    _footer(doc, t["footer"], rec["id"])
    pdf_path = _new_pdf_path(out_dir / f"{rec['id']}-bhatta.pdf")
    doc.output(str(pdf_path))
    return {"allowance_pdf": str(pdf_path)}
