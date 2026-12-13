# Real-world scenarios: the problem, and how Kaam Ki Rasid solves each one

## The problem statement

A rural worker has a legal right to work within 15 days of asking for it, and to an unemployment allowance when the
work does not come (VB-G RAM G Act, 2025, s.11 and Schedule II). The right is only as strong as the proof of the date
the worker asked. Today the request is usually spoken at a counter and nothing dated comes back: in CAG's Kerala audit,
271 of 334 workers (81%) had no receipt. Kaam Ki Rasid makes the spoken request itself the proof: one voice call in the
worker's own language ends in a dated, sealed receipt, and every legal clock that starts from it is tracked in code.

Every scenario below is a real situation a worker, a union helper or an official creates. For each one the table says
what Kaam Ki Rasid does and where the proof is: a test in `backend/tests/` (run them all with `python -m pytest -q`)
or a measured result.

## A. The worker asks for work

| Scenario | How Kaam Ki Rasid handles it | Evidence |
|---|---|---|
| A worker says everything in one breath in Hindi: name, card, village, date, days | Extracts all five, reads them back (dates with the weekday, the card digit by digit), saves only on "haan", reads out the receipt number and the date work is due | `test_dialogue.py`, `test_a_hindi_call_by_voice_makes_a_sealed_receipt` |
| The worker gives details one at a time, or forgets one | Asks only for what is missing, one short question at a time | `test_dialogue.py`, `test_phone.py` |
| One detail was misheard | "Which part is wrong?", then changes only that field | `test_correction_changes_only_that_field` |
| Bhojpuri, Magahi, Maithili or Hinglish phrasing | The same rule extractor reads all of them; English words in Devanagari ("श्योर", "ऑफ़ कोर्स") are understood as replies | `test_nlu.py`, `test_languages.py`, `test_phrases_v180.py` |
| A Telugu, Kannada or Odia caller | The whole call, the read-back, the receipt and the letters stay in that language and script; the language never switches on a guess | `test_an_odia_call_stays_odia`, `test_a_telugu_call_by_phone_makes_a_telugu_receipt`, `test_odia_words_never_switch_a_hindi_call` |
| A basic phone and no smartphone | A real phone line: speech and keypad at once; numbers can be typed on the keypad | `test_a_call_by_keypad_only_where_numbers_are_asked`, `test_keypad_meanings` |
| A worker who called before | Greeted by name after a name check, nothing said before a yes | `test_a_returning_caller_is_greeted_by_name_on_the_phone`, `test_returning.py` |

## B. Real conversations are messy

| Scenario | How Kaam Ki Rasid handles it | Evidence |
|---|---|---|
| "समझ नहीं आया" / "पता नहीं" / "याद नहीं" / "not sure" | Never taken as a "no": the question again in simpler words; a second time hands over to a helper | `test_confusion_is_never_a_no`, `test_confusion_at_the_due_date_seals_nothing` |
| "फिर से बोलिए" / "Hello, can you hear me?" | The question again, free twice per question | `test_say_again_is_a_repeat`, `test_v181_hello_can_you_hear_me_repeats_the_consent_question` |
| "Who are you?", "Is this government?", "Why record?", "आप कौन हो?" | Says who it is, then the same question again; nothing is recorded before a yes | `test_a_question_about_us_at_consent_is_answered`, `test_v181_a_question_about_us_mid_call_is_answered_then_the_same_question` |
| "Sure", "go ahead", "of course", "that's correct" | A yes at a yes/no question; a question ("sure?") or a negation ("not correct") is never a yes | `test_a_complete_affirmation_grants_consent`, `test_bare_words_and_longer_answers_never_become_a_yes` |
| "I need work" when the details were asked | Goes straight to "What is your name?", no strike | `test_i_need_work_moves_on_to_the_name_without_a_strike` |
| Silence | The question once more; a second silence ends the call the way that step would, never confirming a delete | `test_silence_repeats_once_then_ends_with_sms`, `test_delete_then_silence_after_the_receipt_keeps_it` |
| The worker shares an OTP, PIN, bank or Aadhaar number | Warned not to share it; that line is redacted in the transcript | `SENSITIVE` in `nlu/lexicon.py`, `Call.turn` |
| A call cannot be finished | What was heard is saved as an incomplete receipt and a union volunteer is offered to call back | `test_phone.py` (trial last step), `CALLBACK` in `dialogue.py` |
| "Mera data hatao" (delete my data) | Spoken confirmation first; the record book keeps a "deleted" line with no personal data, salted so it cannot be traced back | `test_delete_my_data_needs_a_yes`, `test_a_deleted_receipts_fingerprint_cannot_be_traced_back` |
| Hang-up mid-call before consent | Nothing is saved | `test_hangup_mid_call_saves_nothing_and_the_live_panel_shows_no_words` |
| A follow-up call for a receipt the worker deleted meanwhile | Ends politely, nothing is recreated | `test_a_check_in_for_a_receipt_deleted_meanwhile_just_hangs_up`, `test_checkin_on_a_deleted_receipt_ends_politely` |

## C. The job card

| Scenario | How Kaam Ki Rasid handles it | Evidence |
|---|---|---|
| "कार्ड मुखिया जी के पास है" (the sarpanch keeps my card) in any language | The request is still received and dated; the receipt records who holds the card and a return-the-card letter is drafted | `test_a_held_card_still_gives_a_dated_receipt`, `test_a_telugu_caller_says_the_sarpanch_has_it`, `test_the_return_the_card_letter_in_every_language` |
| The card number is unclear twice | Offers a photo of the card on the web; the helper can add the number later | `test_the_card_question_twice_unclear_still_offers_the_photo_on_the_web`, `test_the_helper_adds_the_card_number_later` |
| Letters and digits spoken as words, or run together | Read as a card ("बी एच ज़ीरो फाइव ...", long blocks split) | `test_job_card_spoken_letters_and_digit_words`, `test_job_card_long_block_split` |
| A job-card photo is sent before consent | Consent is still asked first and the photo is not stored | `test_photo_before_consent_does_not_skip_consent`, `test_a_photo_before_consent_is_not_stored` |
| A photo arrives after the receipt is made | Added to that receipt; never a second receipt | `test_photo_after_the_receipt_makes_no_second_receipt` |

## D. The law's clocks

| Scenario | How Kaam Ki Rasid handles it | Evidence |
|---|---|---|
| The start date falls in the state's farm-season pause | Says so and offers the first day after it; a date kept inside the pause is recorded as asked | `test_farm_season_pause` |
| The panchayat stamps the application later | The due date counts from the stamp date once it is entered | `test_the_due_date_counts_from_the_stamp_once_entered`, `test_the_due_date_call_follows_the_stamp_date` |
| No work by the due date | The receipt turns red; the allowance request and complaint are drafted **only** after a yes; the least allowance follows s.11(2) | `test_work_is_late_only_after_the_due_date_or_on_it_after_a_no`, `test_the_least_allowance_follows_section_11_2` |
| Work came but the wages did not | The wage path: a wage-delay claim with 0.05% a day after day 16 | `test_work_came_but_wages_didnt_goes_to_the_wage_path` |
| "Money came, but no work" | Understood as no work: the allowance path | `test_money_without_work_then_no_work_is_the_allowance_path` |
| A complaint about late work before the due date | Explained and not drafted early; a refusal letter is about the refusal only | `test_a_complaint_alone_before_the_due_date_is_refused_with_a_reason`, `test_before_the_due_date_the_letter_is_about_the_refusal_only` |
| The allowance request needs to convince an officer | The PDF prints the working: days, rate, the s.11 share | `test_the_allowance_pdf_prints_the_working` |
| The panchayat refused to take the request | A refusal letter and the block office as the next door, drafted only after a yes | `test_a_refusal_offers_the_block_office_and_drafts_only_after_a_yes` |
| A complaint is not resolved in time | Escalation, appeal and Ombudsperson letters with dates from Schedule I para 28 and 29 | `test_ombudsperson_dates.py`, `test_refusal.py` |

## E. Trust and integrity

| Scenario | How Kaam Ki Rasid handles it | Evidence |
|---|---|---|
| Someone edits a saved receipt, a recording or a check-in answer | Its fingerprint no longer matches its line in the record book; the QR check turns red; edits to a tampered record are refused (409) | `test_any_sealed_detail_or_word_counts`, `test_recordings_photos_and_checkins_are_sealed`, `test_tamper_demo_turns_red_and_undo_turns_green` |
| Someone rewrites an old line of the record book | Every later line stops verifying | `test_editing_an_old_line_breaks_every_later_check` |
| An official scans the QR on the paper copy | A public check page confirms the receipt without showing any personal data | `test_the_check_page_shows_no_personal_data_and_is_locked_down`, `test_check_is_public_but_the_rest_needs_the_pin` |
| Many receipts are sealed at the same moment | The record book stays one unbroken chain | `test_sealing_from_many_calls_at_once_keeps_the_book_linked`; load test below |
| The worker's own words are the evidence | The web call recording holds both the worker and the agent's Sarvam voice, sealed with the receipt | `test_v170_audio.py` |

## F. Infrastructure under stress

| Scenario | How Kaam Ki Rasid handles it | Evidence |
|---|---|---|
| Sarvam speech is slow or down | Cut off at 6 s (2.5 s on the phone); the browser's voice and recogniser carry on; our failure never counts against the caller | `test_slow_sarvam_speech_to_text_is_cut_off`, `test_unreachable_sarvam_is_a_speech_error_not_a_500`, browser check: the question is asked again within 2.1 s of a hung Sarvam |
| The LLM is slow | Dropped at its limit (8 s web, 2 s phone); the rules answer | `test_a_slow_llm_is_dropped_at_its_limit`, `test_the_phone_gives_the_llm_its_own_shorter_limit`, `test_the_llm_is_asked_only_when_the_rules_missed` |
| The LLM returns something wrong | Its values are re-validated by the rules before use | `test_llm_values_win_but_rules_validate` |
| No API keys at all | The full flow runs on the browser and the rules | the whole test suite runs this way |
| Twilio trial limits (10 steps, no `<Record>`) | The call is planned to finish inside the limit and reads the receipt number before the last step; Odia is offered only where it can run | `test_a_clean_trial_call_never_meets_the_limit`, `test_a_trial_call_ends_politely_at_its_last_step_and_saves_what_it_has`, `test_odia_is_not_offered_on_a_trial` |
| A forged or replayed phone webhook | 403 unless Twilio's signature matches (constant-time compare); a junk header is a 403, not a crash; a huge body is 413 | `test_unsigned_or_forged_webhooks_are_refused`, `test_a_junk_signature_header_is_a_403_not_a_crash`, `test_a_huge_webhook_body_is_refused` |
| The phone line runs through any tunnel or reverse proxy | Signatures are checked against the address Twilio called | `test_twilio_reaches_the_app_through_any_tunnel_or_proxy`, `test_the_host_the_tunnel_passes_on_is_enough` |
| A stranger reaches the app through a tunnel | Without a helper PIN only this computer and its local network see the dashboard; with a PIN, sign-in works anywhere | `test_no_pin_a_visitor_through_a_tunnel_sees_nothing`, `test_with_a_pin_signing_in_works_through_a_tunnel` |
| Someone guesses the helper PIN | 5 wrong PINs in 5 minutes from one address get 429 | `test_wrong_pin_is_rate_limited` |
| Many workers call at the same time | Each call has its own lock; 100 whole calls from 20 parallel callers complete with zero errors and an intact record book | `test_calls_do_not_share_a_lock`; [PRODUCTION-READINESS.md](PRODUCTION-READINESS.md#measured-load-test) |
