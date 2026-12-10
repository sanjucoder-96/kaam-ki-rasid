"""1.4.0: a call keeps the language it started in; Telugu and Kannada work end to end; the due-date check-in
drafts nothing unless the worker says yes."""
import re
from datetime import date, timedelta

import pypdfium2 as pdfium
import pytest

from app import config, main, pdfgen, rules
from app import prompts as P
from app.dialogue import SAMPLES, Call
from app.nlu.extract import extract
from app.nlu.translit import to_roman
from test_dialogue import FakeStore, new_call
from test_seal import client  # noqa: F401 - a fixture

S = rules.DEFAULT_SETTINGS
BLOCKS = {"hi": ("ऀ", "ॿ"), "od": ("଀", "୿"), "te": ("ఀ", "౿"), "kn": ("ಀ", "೿")}


def scripts(text: str) -> set[str]:
    """Which of the four scripts appear in the text (danda '।' counts as none: Odia and Telugu speech use it too)."""
    return {code for code, (lo, hi) in BLOCKS.items() for ch in text if lo <= ch <= hi and ch not in "।॥"}


def agent_scripts(r: dict, worker_words: tuple[str, ...] = ()) -> set[str]:
    """Scripts in what the agent said, leaving out the worker's own words (names, village) read back as said."""
    out = set()
    for m in r["agent"]:
        for field in ("text", "speak"):
            said = m.get(field) or ""
            for w in worker_words:
                said = said.replace(w, "")
            out |= scripts(said)
    return out


@pytest.fixture
def store():
    return FakeStore()


def sample_request(lang: str, d: date) -> str:
    words = {"d": d.day, "month": P.MONTHS[lang][d.month - 1], "month_en": P.EN_MONTHS[d.month - 1]}
    return SAMPLES[lang]["request"][0]["text"].format(**words)


# ---------------------------------------------------------------- the lock
@pytest.mark.parametrize("lang,yes", [("hi", "అవును"), ("hi", "ಹೌದು"), ("hi", "ହଁ"), ("te", "हाँ"), ("te", "ಹೌದು"),
                                      ("kn", "ହଁ"), ("kn", "అవును"), ("od", "ಹೌದು")])
def test_an_answer_in_another_script_is_understood_and_the_call_keeps_its_language(store, lang, yes):
    c, r = new_call(store, lang=lang)
    assert agent_scripts(r) == {lang}
    r = c.turn(yes)
    assert c.consent and c.lang == lang and r["lang"] == lang
    assert agent_scripts(r) == {lang}


@pytest.mark.parametrize("stt", ["od-IN", "te-IN", "kn-IN"])
def test_the_recognisers_language_guess_never_switches_the_call(store, stt):
    """This is what made Hindi calls jump to Odia: the speech recogniser's guess decided the reply language."""
    c, _ = new_call(store)
    r = c.turn("हाँ", stt_lang=stt, stt_prob=0.99)
    assert c.lang == "hi" and r["lang"] == "hi" and agent_scripts(r) == {"hi"}
    r = c.turn("मैं रमेश हूँ", stt_lang=stt, stt_prob=0.99)
    assert c.lang == "hi" and r["lang"] == "hi"


def test_a_language_word_inside_an_answer_is_not_a_request():
    for text in ("मेरा गाँव कन्नड़ है", "मेरा नाम कन्नड़ प्रसाद है", "मैं तेलुगु बोलता हूँ, मेरा नाम रमेश है"):
        assert extract(text, date(2026, 12, 7)).lang_request is None, text


@pytest.mark.parametrize("ask,code", [
    ("Telugu lo matladandi", "te"), ("తెలుగులో మాట్లాడండి", "te"), ("తెలుగు", "te"),
    ("ಕನ್ನಡದಲ್ಲಿ ಮಾತಾಡಿ", "kn"), ("Kannada please", "kn"), ("ಕನ್ನಡ", "kn"),
    ("ଓଡ଼ିଆରେ କୁହନ୍ତୁ", "od"), ("ओड़िया में बात करो", "od"),
])
def test_asking_for_a_language_switches_it_and_asking_again_switches_back(store, ask, code):
    c, _ = new_call(store)
    c.turn("हाँ")
    r = c.turn(ask)
    assert c.lang == code and r["lang"] == code and not r["ended"]
    assert agent_scripts(r) == {code}
    back = {"te": "హిందీలో మాట్లాడండి", "kn": "ಹಿಂದಿಯಲ್ಲಿ ಮಾತಾಡಿ", "od": "हिंदी में बोलिए"}[code]
    r = c.turn(back)
    assert c.lang == "hi" and r["lang"] == "hi" and agent_scripts(r) == {"hi"}


def test_the_helpers_language_menu(client):  # noqa: F811
    r = client.post("/api/calls", json={"lang": "kn"}).json()
    assert r["lang"] == "kn" and agent_scripts(r) == {"kn"}
    cid = r["call_id"]
    assert client.post(f"/api/calls/{cid}/language", json={"lang": "ta"}).status_code == 400
    assert client.post(f"/api/calls/{cid}/language", json={"lang": "en"}).status_code == 400
    r = client.post(f"/api/calls/{cid}/language", json={"lang": "te"}).json()
    assert r["lang"] == "te" and agent_scripts(r) == {"te"}
    r = client.post(f"/api/calls/{cid}/turn", json={"transcript": "हाँ"}).json()  # a Hindi yes: still Telugu
    assert r["lang"] == "te" and agent_scripts(r) == {"te"}
    r = client.post("/api/calls", json={"lang": "ta"}).json()  # a language it doesn't speak: Hindi, as before
    assert r["lang"] == "hi"


# ---------------------------------------------------------------- Telugu and Kannada calls
FULL = {
    "te": {"jc": "AP-03-021-007-015/428", "village": "రామాపురం", "state": "Andhra Pradesh", "yes": "అవును",
           "no": "లేదు", "names": ["రమేష్", "సునీత"], "wife": "భార్య"},
    "kn": {"jc": "KN-05-012-004-008/317", "village": "ರಾಮಪುರ", "state": "Karnataka", "yes": "ಹೌದು", "no": "ಇಲ್ಲ",
           "names": ["ರಮೇಶ್", "ಸುನೀತಾ"], "wife": "ಹೆಂಡತಿ"},
}


@pytest.mark.parametrize("lang", ["te", "kn"])
def test_a_whole_call_in_telugu_or_kannada(store, lang):
    x = FULL[lang]
    c, r = new_call(store, lang=lang)
    assert r["state"] == "CONSENT" and agent_scripts(r) == {lang}
    c.turn(x["yes"])
    r = c.turn(sample_request(lang, date(2026, 12, 1)))
    assert r["state"] == "READBACK", r["agent"]
    f = c.f
    assert [n["name"] for n in f["names"]] == x["names"]
    assert f["job_card"] == x["jc"] and f["village"] == x["village"] and c._state_name() == x["state"]
    assert f["start_date"] == date(2026, 12, 1) and f["days"] == 14
    assert agent_scripts(r, tuple(x["names"]) + (x["village"],)) == {lang}
    rb = r["agent"][-1]["speak"]
    assert not re.search(r"[A-Z]{2}-\d", rb)  # the job card is spelled out for the voice, not read as "AP-03"
    fields = r["fields"]
    assert any(n.get("rel_local") == x["wife"] for n in fields["names"]), fields["names"]
    assert r["agent"][-1]["en"].startswith("I heard: Ramesh and Sunita, village Ramapura")  # English subtitles
    r = c.turn(x["yes"])
    if r["state"] == "PAUSE_OFFER":
        r = c.turn(x["yes"])
    assert r["state"] == "SHARE" and agent_scripts(r) == {lang}
    rec = store.reqs[c.request_id]
    assert rec["lang"] == lang and rec["state"] == x["state"]
    r = c.turn(x["no"])
    assert r["ended"] and agent_scripts(r) == {lang}


def test_the_state_follows_the_call_language_when_there_is_no_job_card():
    assert rules.default_state_for("te", S) == "Andhra Pradesh"
    assert rules.default_state_for("kn", S) == "Karnataka"
    assert rules.default_state_for("od", S) == "Odisha"
    assert rules.default_state_for("hi", S) == S["default_state"]
    assert rules.default_state_for("te", dict(S, default_state="Telangana")) == "Telangana"


def test_wage_rates_for_the_six_states():
    """Notified 30 Jun 2026, from 1 Jul 2026 (Rs a day). The allowance is worked out from these."""
    assert S["wage_rates"] == {"Bihar": 300, "Jharkhand": 300, "Odisha": 300, "Andhra Pradesh": 312,
                               "Telangana": 308, "Karnataka": 382}
    assert set(S["pause_windows"]) == set(S["wage_rates"]) == set(rules.STATES)
    merged = rules.merge_settings({"wage_rates": {"Karnataka": 400}})
    assert merged["wage_rates"]["Karnataka"] == 400 and merged["wage_rates"]["Telangana"] == 308


@pytest.mark.parametrize("word,roman", [("రమేష్", "Ramesh"), ("సునీత", "Sunita"), ("రామాపురం", "Ramapuram"),
                                        ("ರಮೇಶ್", "Ramesh"), ("ಸುನೀತಾ", "Sunita"), ("ರಾಮಪುರ", "Ramapura"),
                                        ("ಬೆಂಗಳೂರು", "Bengaluru"), ("వెంకటేశ్వర్లు", "Venkateshvarlu"),
                                        ("ಗೌರಮ್ಮ", "Gauramma"), ("रामपुर", "Rampur"), ("रमेश", "Ramesh")])
def test_telugu_and_kannada_names_get_a_latin_spelling_for_the_subtitles(word, roman):
    assert to_roman(word) == roman


# ---------------------------------------------------------------- names said with pauses
@pytest.mark.parametrize("text,names", [
    ("रमेश, सुनीता", ["रमेश", "सुनीता"]),
    ("मेरा नाम रमेश कुमार, सुनीता देवी, राजू", ["रमेश कुमार", "सुनीता देवी", "राजू"]),
    ("రమేష్, సునీత", ["రమేష్", "సునీత"]),
    ("ರಮೇಶ್, ಸುನೀತಾ", ["ರಮೇಶ್", "ಸುನೀತಾ"]),
    ("ରମେଶ, ସୁନୀତା", ["ରମେଶ", "ସୁନୀତା"]),
])
def test_names_said_with_pauses_are_separate_people(text, names):
    ex = extract(text, date(2026, 12, 7), target="names")
    assert [n["name"] for n in ex.names] == names


def test_a_name_never_runs_on_past_a_pause():
    ex = extract("मैं सीता देवी, जॉब कार्ड मुखिया जी के पास है, अगले हफ्ते से काम चाहिए", date(2026, 12, 7))
    assert [n["name"] for n in ex.names] == ["सीता देवी"]
    ex = extract("मैं रामपुर, बिहार से", date(2026, 12, 7))
    assert not ex.names
    ex = extract("मैं रमेश हूँ, रामपुर से", date(2026, 12, 7))
    assert [n["name"] for n in ex.names] == ["रमेश"] and ex.village == "रामपुर"


# ---------------------------------------------------------------- a polite no
@pytest.mark.parametrize("text", ["रहने दो", "रहने दीजिए", "छोड़ो", "cancel", "कैंसल", "ବାଦ୍ ଦିଅ", "ଛାଡ଼ିଦିଅ",
                                  "వదిలేయండి", "వద్దులే", "ಬಿಟ್ಟುಬಿಡಿ", "వద్దు", "ಬೇಡ", "ନାହିଁ"])
def test_leave_it_and_cancel_are_a_no(text):
    assert extract(text, date(2026, 12, 7)).yes_no == "no"


@pytest.mark.parametrize("text", ["ಮಾಡಿ ಬಿಡಿ", "हाँ, छोड़ो मत", "అవును", "ಹೌದು"])
def test_a_yes_stays_a_yes(text):
    assert extract(text, date(2026, 12, 7)).yes_no == "yes"


def test_living_somewhere_is_not_a_no():
    assert extract("मैं रामपुर का रहने वाला हूँ", date(2026, 12, 7)).yes_no is None


# ---------------------------------------------------------------- the due-date check-in, in Telugu and Kannada
def _receipt_in(store, lang):
    x = FULL[lang]
    c, _ = new_call(store, lang=lang)
    c.turn(x["yes"])
    c.turn(sample_request(lang, date(2026, 12, 1)))
    r = c.turn(x["yes"])
    if r["state"] == "PAUSE_OFFER":
        c.turn(x["yes"])
    c.turn(x["no"])
    rid = c.request_id
    due = date.fromisoformat(store.reqs[rid]["due_date"])  # 15 days after the application (29 Nov): 14 Dec
    assert due == date(2026, 12, 14)
    store.now = store.now.replace(year=due.year, month=due.month, day=due.day)
    return rid


@pytest.mark.parametrize("lang", ["te", "kn"])
def test_a_no_at_the_offer_drafts_nothing_in_telugu_and_kannada(store, lang):
    rid = _receipt_in(store, lang)
    k = Call(store.services(), kind="checkin", request_id=rid, which="due")
    r = k.start()
    assert k.lang == lang and agent_scripts(r) == {lang}
    r = k.turn(FULL[lang]["no"])  # no work was given
    assert r["state"] == "GRIEVANCE_OFFER" and not r.get("allowance") and agent_scripts(r) == {lang}
    assert store.reqs[rid]["status"] == "overdue"
    r = k.turn({"te": "వద్దు", "kn": "ಬೇಡ"}[lang])  # don't prepare anything
    rec = store.reqs[rid]
    assert r["ended"] and not r.get("allowance") and not r.get("letter") and agent_scripts(r) == {lang}
    assert not rec.get("allowance_pdf") and not rec.get("case") and not store.letters


@pytest.mark.parametrize("lang", ["te", "kn"])
def test_a_yes_at_the_offer_drafts_both_in_telugu_and_kannada(store, lang):
    rid = _receipt_in(store, lang)
    k = Call(store.services(), kind="checkin", request_id=rid, which="due")
    k.start()
    k.turn(FULL[lang]["no"])
    r = k.turn(FULL[lang]["yes"])
    assert r["ended"] and r["allowance"] and r["letter"] == {"grievance": f"{rid}-grievance.pdf"}
    assert agent_scripts(r) == {lang} and store.letters == ["grievance"]


# ---------------------------------------------------------------- papers and the check page
def _rec(lang: str) -> dict:
    x = FULL.get(lang, {"jc": "BH-05-002-014-001/245", "village": "रामपुर", "state": "Bihar",
                        "names": ["रमेश", "सुनीता"]})
    return {"id": "KKR-0099", "created_at": "2026-12-13T11:05:00+05:30", "phone": "+91 98765 43210", "lang": lang,
            "status": "overdue", "names": [{"name": x["names"][0], "rel": None},
                                           {"name": x["names"][1], "rel": "पत्नी"}],
            "job_card": x["jc"], "village": x["village"], "state": x["state"], "start_date": "2026-12-14",
            "days": 14, "due_date": "2026-12-28", "channel": "web"}


def _pdf_text(path) -> str:
    pdf = pdfium.PdfDocument(str(path))
    try:
        return "".join(pdf[i].get_textpage().get_text_range() for i in range(len(pdf)))
    finally:
        pdf.close()


@pytest.mark.parametrize("lang", ["te", "kn"])
def test_the_application_and_allowance_papers_are_in_the_call_language(tmp_path, lang):
    verify = {"url": "https://example.org/v/KKR-0099?h=00&n=1", "base": "https://example.org",
              "code": "0123 4567 89AB CDEF", "line": 1}
    rec = _rec(lang)
    out = pdfgen.make_application(rec, tmp_path, verify=verify)
    text = _pdf_text(out["application_pdf"])
    assert lang in scripts(text) and "KKR-0099" in text and "0123 4567 89AB CDEF" in text
    assert not scripts(text) & {"hi", "od"}  # no Hindi or Odia left on a Telugu/Kannada paper
    out = pdfgen.make_allowance(rec, tmp_path, S, verify=verify)
    text = _pdf_text(out["allowance_pdf"])
    assert lang in scripts(text) and "KKR-0099" in text and not scripts(text) & {"hi", "od"}


def test_the_check_page_speaks_the_receipts_language_and_loads_its_fonts(client):  # noqa: F811
    r = client.post("/api/calls", json={"lang": "te", "caller_id": "+91 90000 77001"}).json()
    cid = r["call_id"]
    t = lambda **kw: client.post(f"/api/calls/{cid}/turn", json=kw).json()  # noqa: E731
    t(transcript="అవును")
    d = main.now().date() + timedelta(days=2)
    r = t(transcript=sample_request("te", d))
    assert r["state"] == "READBACK", r["agent"]
    r = t(transcript="అవును")
    if r["state"] == "PAUSE_OFFER":
        r = t(transcript="అవును")
    assert r["state"] == "SHARE"
    rid = r["receipt"]["id"]
    r = t(transcript="లేదు")
    assert r["ended"]
    rec = client.get(f"/api/requests/{rid}").json()
    assert rec["lang"] == "te" and rec["state"] == "Andhra Pradesh"
    assert [n["rel_local"] for n in rec["names"]] == [None, "భార్య"]
    page = client.get(rec["seal"]["path"])
    assert page.status_code == 200
    html = page.text
    assert '<html lang="te"' in html and "te" in scripts(html)
    for private in ("రమేష్", "సునీత", "రామాపురం", "77001", "AP-03-021-007-015"):
        assert private not in html, private
    assert "…/428" in html
    assert "url(/fonts/NotoSansTelugu-Regular.ttf)" in html and "unicode-range:U+0C00-0C7F" in html
    csp = page.headers["content-security-policy"]
    assert "default-src 'none'" in csp and "font-src 'self'" in csp and "script-src" not in csp
    font = client.get("/fonts/NotoSansTelugu-Regular.ttf")
    assert font.status_code == 200 and font.content[:4] in (b"\x00\x01\x00\x00", b"true", b"OTTO")


# ---------------------------------------------------------------- the screen's settings
def test_config_lists_four_languages_with_their_months_and_six_states(client):  # noqa: F811
    cfg = client.get("/api/config").json()
    langs = {x["code"]: x for x in cfg["languages"]}
    assert list(langs) == ["hi", "od", "te", "kn"]
    assert langs["od"]["html"] == "or" and langs["te"]["html"] == "te" and langs["kn"]["html"] == "kn"
    assert langs["te"]["months"][11] == "డిసెంబర్" and langs["kn"]["stt"] == "kn-IN"
    assert cfg["states"] == ["Bihar", "Jharkhand", "Odisha", "Andhra Pradesh", "Telangana", "Karnataka"]


def test_every_line_exists_in_every_language_with_the_same_blanks():
    blanks = lambda s: sorted(set(re.findall(r"\{(\w+)\}", s)))  # noqa: E731
    for k, v in P.T.items():
        assert set(v) >= {"hi", "roman", "en", "od", "te", "kn"}, k
        for lang in ("hi", "roman", "od", "te", "kn"):
            assert blanks(v[lang]) == blanks(v["en"]), (k, lang)
        for lang in ("te", "kn"):
            assert scripts(v[lang]) <= {lang}, (k, lang)  # no Hindi left inside a Telugu or Kannada line
    for lang in ("od", "te", "kn"):
        assert set(pdfgen.L[lang]) == set(pdfgen.L["hi"]), lang
        assert len(P.MONTHS[lang]) == 12 and len(P.WEEKDAYS[lang]) == 7 and len(P.DIGITS[lang]) == 10


def test_odia_on_the_phone_still_needs_sarvam(monkeypatch):
    from app import phone, speech
    monkeypatch.setattr(config, "TWILIO_AUTH_TOKEN", "x")
    monkeypatch.setattr(config, "TWILIO_ACCOUNT_SID", "AC" + "0" * 32)
    monkeypatch.setattr(config, "PHONE_LANGUAGES", ["hi", "od", "te", "kn"])
    monkeypatch.setattr(config, "PHONE_TRIAL", "false")
    monkeypatch.setattr(speech, "enabled", lambda: False)
    assert phone.menu_languages() == ["hi", "te", "kn"]
    monkeypatch.setattr(speech, "enabled", lambda: True)
    assert phone.menu_languages() == ["hi", "od", "te", "kn"]
    monkeypatch.setattr(config, "PHONE_TRIAL", "true")  # v1.5.0: Odia answers need <Record>, blocked on a trial
    assert phone.menu_languages() == ["hi", "te", "kn"]
    monkeypatch.setattr(config, "PHONE_TRIAL", "false")
    monkeypatch.setattr(config, "TWILIO_ACCOUNT_SID", "")
    assert phone.menu_languages() == ["hi", "te", "kn"]
