"""v1.7.0: the agent's voice in the call recording (S, 11 Dec 2026: "the recorded audio is not recording the agent's
voice").

Web call: the browser now mixes the mic and Sarvam's voice into the recording, and says per part whether the agent is
in it (the browser's own voice cannot be recorded by a web page). The browser side is checked in a real Chrome
(e2e-v7-audio.mjs, shipped in the v7 tools); here: the server keeps that label and shows it on the receipt.
Phone call: Twilio records both tracks (the caller, and the <Say>/<Play> the call plays), and the app now asks for
"both" by name.
"""
import httpx

from app import config, main, phone
from test_phone import REC_URL, SID, line, phone_receipt, signed, sid  # noqa: F401 - line is a fixture
from test_seal import client  # noqa: F401 - client is a fixture
from test_v170_fixes import GEETA, demo_day, request_call  # noqa: F401 - demo_day is a fixture

AUDIO = b"\x1aE\xdf\xa3" + b"\x00" * 4000  # a webm header and some bytes: the server only stores and fingerprints it


def upload(c, rid, **form):
    files = {"file": ("call.webm", AUDIO, "audio/webm")}
    r = c.post(f"/api/requests/{rid}/audio", files=files, data=form)
    assert r.status_code == 200, r.text
    return r.json()


def test_each_web_recording_part_says_whether_the_agent_is_in_it(client, demo_day):
    rec, _ = request_call(client, GEETA, "रामपुर", "+919800000501")
    rid = rec["id"]
    assert rec["audio_agent"] == [] and rec["urls"]["audio"] == []
    upload(client, rid, agent_voice="recorded")      # Sarvam's voice, mixed in
    upload(client, rid, agent_voice="not_recorded")  # the browser's own voice
    upload(client, rid, agent_voice="partly")        # Sarvam, then the browser's voice after two slow lines
    upload(client, rid, agent_voice="<b>x</b>")      # anything else is not kept
    out = upload(client, rid)                        # an older page sends nothing
    assert out["audio_agent"] == ["recorded", "not_recorded", "partly", None, None]
    assert len(out["urls"]["audio"]) == 5
    stored = main.store.get_request(rid)["audio"]
    assert all(a["sha256"] for a in stored)  # the label sits beside the file's fingerprint, never inside it
    assert "agent_voice" not in stored[3] and "agent_voice" not in stored[4]


def test_a_phone_recording_holds_both_sides(line, monkeypatch):
    monkeypatch.setattr(phone, "fetch_recording", lambda url, ext="wav", *a: b"ID3-fake-mp3" * 50)
    rec = phone_receipt(line, 71)
    call_id = main._phone_sids[sid(71)]
    params = {"AccountSid": SID, "CallSid": sid(71), "RecordingSid": "RE" + "b" * 32, "RecordingUrl": REC_URL,
              "RecordingStatus": "completed", "RecordingDuration": "60", "RecordingChannels": "1"}
    assert signed(line, f"/phone/recording?c={call_id}", params).status_code == 204
    assert line.get(f"/api/requests/{rec['id']}").json()["audio_agent"] == ["recorded"]


def test_the_app_asks_twilio_for_both_tracks(monkeypatch):
    monkeypatch.setattr(config, "TWILIO_ACCOUNT_SID", SID)
    monkeypatch.setattr(config, "TWILIO_AUTH_TOKEN", "t" * 32)
    sent = []

    def post(url, **kw):
        sent.append((url, kw.get("data")))
        return httpx.Response(201, json={"sid": "RE" + "c" * 32}, request=httpx.Request("POST", url))

    monkeypatch.setattr(phone.httpx, "post", post)
    phone.start_recording(sid(72), "https://kkr.example.org/phone/recording?c=x")
    (url, data), = sent
    assert url.endswith(f"/Calls/{sid(72)}/Recordings.json")
    # Twilio: track "both" = the caller (inbound) and what the call plays, <Say>/<Play> (outbound); mono mixes them
    assert data["RecordingTrack"] == "both" and data["RecordingChannels"] == "mono"
