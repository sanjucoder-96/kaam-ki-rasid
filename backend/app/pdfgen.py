"""One-page PDFs in the caller's script: the work application (with a blank box for the
panchayat's dated stamp) and, if work is late, the unemployment-allowance request.

fpdf2 + HarfBuzz shaping + bundled Noto fonts, so Devanagari and Odia conjuncts render
correctly with no system packages. A PNG thumbnail feeds the WhatsApp-style preview.
"""
from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

from fpdf import FPDF

from . import prompts as P

FONT_DIR = Path(__file__).parent / "fonts"

STATE_HI = {"Bihar": "बिहार", "Jharkhand": "झारखंड", "Odisha": "ओडिशा"}
STATE_OD = {"Bihar": "ବିହାର", "Jharkhand": "ଝାଡ଼ଖଣ୍ଡ", "Odisha": "ଓଡ଼ିଶା"}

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
        "phone": "मोबाइल नंबर", "start": "काम चाहिए — तारीख़ से", "days": "कितने दिन", "rec_time": "माँग दर्ज होने का समय",
        "due": "काम मिलने की आख़िरी तारीख़",
        "due_note": "(माँग की तारीख़ + 15 दिन, या काम शुरू होने की तारीख़ — जो बाद में हो)",
        "photo": "फ़ोटो संलग्न — जाँच बाकी",
        "proof": "आवाज़ का सबूत: इस माँग की कॉल रिकॉर्डिंग और लिखित ब्योरा रसीद नंबर {rid} के साथ सुरक्षित है।",
        "sign": "आवेदक के हस्ताक्षर / अँगूठे का निशान",
        "stamp": "पंचायत की मोहर और तारीख़",
        "receiver": "पावती देने वाले का नाम व पद: ____________________",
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
        "phone": "ମୋବାଇଲ୍ ନମ୍ବର", "start": "କାମ ଆରମ୍ଭ ତାରିଖ", "days": "କେତେ ଦିନ", "rec_time": "ମାଗଣି ରେକର୍ଡ ସମୟ",
        "due": "କାମ ମିଳିବାର ଶେଷ ତାରିଖ",
        "due_note": "(ମାଗଣି ତାରିଖ + 15 ଦିନ, କିମ୍ବା କାମ ଆରମ୍ଭ ତାରିଖ — ଯାହା ପରେ)",
        "photo": "ଫଟୋ ସଂଲଗ୍ନ — ଯାଞ୍ଚ ବାକି",
        "proof": "ସ୍ୱର ପ୍ରମାଣ: ଏହି ମାଗଣିର କଲ୍ ରେକର୍ଡିଂ ଓ ଲିଖିତ ବିବରଣୀ ରସିଦ ନମ୍ବର {rid} ସହ ସୁରକ୍ଷିତ ଅଛି।",
        "sign": "ଆବେଦକଙ୍କ ଦସ୍ତଖତ / ଆଙ୍ଗୁଠି ଚିହ୍ନ",
        "stamp": "ପଞ୍ଚାୟତ ମୋହର ଓ ତାରିଖ",
        "receiver": "ପ୍ରାପ୍ତି ସ୍ୱୀକାରକାରୀଙ୍କ ନାମ ଓ ପଦବୀ: ____________________",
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
    },
}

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
        self.add_font("Deva", "", str(FONT_DIR / "NotoSansDevanagari-Regular.ttf"))
        self.add_font("Deva", "B", str(FONT_DIR / "NotoSansDevanagari-Bold.ttf"))
        self.add_font("Orya", "", str(FONT_DIR / "NotoSansOriya-Regular.ttf"))
        self.add_font("Orya", "B", str(FONT_DIR / "NotoSansOriya-Bold.ttf"))
        self.add_font("Latn", "", str(FONT_DIR / "NotoSans-Regular.ttf"))
        self.add_font("Latn", "B", str(FONT_DIR / "NotoSans-Bold.ttf"))
        self.main = "Orya" if lang == "od" else "Deva"
        self.set_fallback_fonts(["Latn", "Deva", "Orya"] if lang == "od" else ["Latn", "Orya"])
        self.set_text_shaping(True)
        self.set_text_color(*INK)

    def font(self, size: float, bold: bool = False, color=INK):
        self.set_font(self.main, "B" if bold else "", size)
        self.set_text_color(*color)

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
        self.multi_cell(label_w, 6.4, label, new_x="RIGHT", new_y="TOP")
        y_label_end = self.get_y()
        self.set_xy(x0 + label_w, y0)
        self.font(11.5, bold=True)
        self.multi_cell(self.w - self.r_margin - x0 - label_w, 6.4, value, new_x="LMARGIN", new_y="NEXT")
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
    months = P.OD_MONTHS if lang == "od" else P.HI_MONTHS
    wds = P.OD_WEEKDAYS if lang == "od" else P.HI_WEEKDAYS
    return f"{d.day} {months[d.month - 1]} {d.year} ({wds[d.weekday()]})"


def _dt_text(iso: str, lang: str) -> str:
    try:
        dt = datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return iso or "—"
    months = P.OD_MONTHS if lang == "od" else P.HI_MONTHS
    return f"{dt.day} {months[dt.month - 1]} {dt.year}, {dt:%H:%M} (IST)"


def _names_text(names: list[dict], lang: str) -> str:
    parts = []
    for n in names or []:
        rel = n.get("rel")
        if rel:
            rel = P.REL_OD.get(rel, rel) if lang == "od" else rel
            parts.append(f"{n['name']} ({rel})")
        else:
            parts.append(n["name"])
    return "; ".join(parts) or "—"


def _state_text(state: str | None, lang: str) -> str:
    if not state:
        return "—"
    return (STATE_OD if lang == "od" else STATE_HI).get(state, state)


def _boxes(doc: _Doc, left_label: str, right_label: str, under_right: str | None = None):
    y = doc.get_y() + 4
    x0 = doc.l_margin
    full = doc.w - doc.l_margin - doc.r_margin
    left_w, gap = full * 0.42, 6
    right_w = full - left_w - gap
    h = 46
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


def make_application(rec: dict, out_dir: Path) -> dict:
    lang = rec.get("lang") if rec.get("lang") in ("hi", "od") else "hi"
    t = L[lang]
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = _Doc(lang)
    doc.add_page()
    recorded = _dt_text(rec["created_at"], lang)
    doc.header_band(t["title"], rec["id"], recorded, lang)
    doc.rule(2.5)
    doc.para(t["to"], 11)
    doc.para(t["panchayat"].format(village=rec.get("village") or "—"), 11)
    doc.para(t["block"], 10.5, color=MUTED)
    doc.ln(2)
    doc.para(t["body"], 11.5)
    doc.ln(2)
    doc.rule(1)
    start = date.fromisoformat(rec["start_date"]) if rec.get("start_date") else None
    due = date.fromisoformat(rec["due_date"]) if rec.get("due_date") else None
    job = rec.get("job_card") or (t["photo"] if rec.get("job_card_photo") else "—")
    doc.row(t["applicants"], _names_text(rec.get("names"), lang))
    doc.row(t["job_card"], job)
    doc.row(t["village"], rec.get("village") or "—")
    doc.row(t["state"], _state_text(rec.get("state"), lang))
    doc.row(t["phone"], rec.get("phone") or "—")
    doc.row(t["start"], _date_text(start, lang))
    doc.row(t["days"], f"{rec.get('days') or '—'} {t['days_unit']}")
    doc.row(t["rec_time"], recorded)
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
    _boxes(doc, t["sign"], t["stamp"], t["receiver"])
    _footer(doc, t["footer"], rec["id"])
    pdf_path = out_dir / f"{rec['id']}-aavedan.pdf"
    png_path = out_dir / f"{rec['id']}-aavedan.png"
    doc.output(str(pdf_path))
    _thumbnail(pdf_path, png_path)
    return {"application_pdf": str(pdf_path), "application_png": str(png_path)}


def make_allowance(rec: dict, out_dir: Path, settings: dict) -> dict:
    lang = rec.get("lang") if rec.get("lang") in ("hi", "od") else "hi"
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
    due = date.fromisoformat(rec["due_date"])
    start = date.fromisoformat(rec["start_date"])
    doc.para(t["a_body"].format(recorded=_date_text(created, lang), due=_date_text(due, lang), rid=rec["id"]), 11.5)
    doc.ln(2)
    doc.rule(1)
    doc.row(t["applicants"], _names_text(rec.get("names"), lang))
    doc.row(t["job_card"], rec.get("job_card") or (t["photo"] if rec.get("job_card_photo") else "—"))
    doc.row(t["village"], rec.get("village") or "—")
    doc.row(t["phone"], rec.get("phone") or "—")
    doc.row(t["start"], _date_text(start, lang))
    doc.row(t["days"], f"{rec.get('days') or '—'} {t['days_unit']}")
    doc.row(t["due"], _date_text(due, lang))
    no_calls = [c for c in rec.get("checkins") or [] if c.get("answer") == "no"]
    if no_calls:
        doc.row(t["a_check"], "; ".join(t["a_check_val"].format(t=_dt_text(c["t"], lang)) for c in no_calls))
    union = settings.get("union", {})
    block = settings.get("block_office", {})
    doc.row(t["a_help"], f"{union.get('name', '')}: {union.get('phone', '')}\n{block.get('name', '')}: "
                          f"{block.get('phone', '')}")
    doc.ln(1)
    doc.set_fill_color(254, 243, 199)
    doc.font(9.5, color=(120, 53, 15))
    doc.multi_cell(0, 5.4, t["a_note"], fill=True, new_x="LMARGIN", new_y="NEXT", padding=2)
    _boxes(doc, t["sign"], t["a_stamp"])
    _footer(doc, t["footer"], rec["id"])
    pdf_path = out_dir / f"{rec['id']}-bhatta.pdf"
    doc.output(str(pdf_path))
    return {"allowance_pdf": str(pdf_path)}
