# How answers are matched

The extractor (`backend/app/nlu/`) is rule-based and works with no key. Two kinds of matching are used, and the choice
is deliberate.

## 1. Words inside an answer (token level)

`lexicon.py` holds word lists such as `YES_STRONG` ("haan", "हाँ", "ok", "అవును", "ಹೌದು", "ହଁ"), `NO_WORDS`, relation
words, month and number words in five scripts. Every word is normalised the same way (`normalize.key`: Unicode NFC,
nukta removed, chandrabindu to anusvara, zero-width characters removed, lower case), so "ज़रूर" and "जरूर" match.
Multi-word signals such as confusion ("समझ नहीं आया", "याद नहीं", "not sure", "అర్థం కాలేదు") are matched as exact
word sequences (`CONFUSED_PHRASES`), never as single words.

## 2. Whole replies (12 Dec 2026 and v1.8.0)

Some phrases are only safe as the **entire** answer, at **one kind of question**. They live in sets of normalised
whole replies, and `dialogue.Call.turn` checks them before the extractor:

| List | Matched only when | Effect | Never |
|---|---|---|---|
| `EXACT_AFFIRMATIONS` ("sure", "go ahead", "of course", "that's correct", "let's start", "ऑफ़ कोर्स", "श्योर" ...) | the agent asked a yes/no question, the answer is not a question ("?"), and it is not the delete confirmation | yes | at a name, village, date or number question (asked again, nothing filled); "sure?" is not a yes; "not correct" is not a yes |
| `CONSENT_IDENTITY_QUESTIONS` ("who are you", "is this government", "why record", "आप कौन हो", "कौन बोल रहा है", "रिकॉर्ड क्यों करोगे", "మీరు ఎవరు", "ನೀವು ಯಾರು", "ଆପଣ କିଏ") | at the consent question; since 1.8.1 also at the details questions | explains who we are, then the same question again (consent asked again; nothing recorded before a yes); no strike, free twice per question | at the read-back or any yes/no question after consent (never a yes); inside a longer answer |
| `HEARING_CHECKS` (1.8.1: "hello", "can you hear me", "हेलो, आवाज़ आ रही है", "హలో", "ಹಲೋ", "ହେଲୋ") | at any question | the question again ("Sure, here it is again"), free twice per question | inside a real answer ("hello, my name is Ramesh" still gives the name; "hello, yes" is a yes) |
| `WORK_REQUEST_ONLY` ("I need work", "मुझे काम चाहिए", "kaam chahiye", "నాకు పని కావాలి", "ನನಗೆ ಕೆಲಸ ಬೇಕು", "ମୋତେ କାମ ଦରକାର") | at the details questions | goes on to "What is your name?" (or repeats the single question asked), no strike | at consent (not a yes); at a follow-up call (never seals the receipt); "मुझे 14 दिन काम चाहिए" still gives 14 days |
| "not yet" | at the follow-up question "did work come?" | no | anywhere else |

Why whole replies: a bare "go", "not" or "right" added to the yes-list would turn "go to the panchayat", "not ready"
or "right now" into a yes, and a yes at consent starts a recording. As whole replies at one question they cannot.

"I don't know", "not sure", "याद नहीं" are confusion, never a "no": at a follow-up call they leave the receipt as it
was instead of sealing "no work" (`tests/test_confusion.py`).

## The tests

`backend/tests/test_phrases_v180.py` tests each v1.8.0 phrase both ways: where it must work, and where it must not
(as a question, at another question, inside a longer answer, as bare words). A test also checks that every phrase the
tests use is still in its list, so a list edit cannot drop one silently.

## Adding a phrase

1. Add it to the right list in `lexicon.py`, written as people say it (the `_replies` helper normalises it).
2. Add it to the matching list in `test_phrases_v180.py`; run `python -m pytest -q tests/test_phrases_v180.py`.
3. If it could be an answer to another question (a village name, a number), it does not belong in a whole-reply list.
