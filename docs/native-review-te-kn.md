# Native-speaker review: Telugu and Kannada (and the new Odia and Hindi lines)

Kaam Ki Rasid 1.4.0 speaks, prints and shows Telugu and Kannada. **These lines were drafted for the prototype, not
by native speakers.** Before any field use (and ideally before the demo), a Telugu speaker and a Kannada speaker
should read them. This file lists every one, next to its English (for printed text, next to the Hindi it was
translated from).

**How to review.** For each line, either leave it or write a better version beside it. Read the spoken lines out
loud: they should sound like a polite person from rural Andhra Pradesh, Telangana or Karnataka, in words a
job-card holder uses. Everyday loanwords (జాబ్ కార్డు, ಜಾಬ್ ಕಾರ್ಡ್, కాల్, ಕಾಲ್) are fine. Keep every `{placeholder}`
exactly as it is: the app fills it in (a name, a date, a number).

**Where the lines live** (send corrections as a list, or edit these files directly):

- `backend/app/lang/te.py` and `backend/app/lang/kn.py`: what the agent says, the PDFs, the letters, the check page,
  the phone line's extra lines, months, digits, relation words.
- `frontend/js/i18n.js`: the words on the screen.
- `backend/app/dialogue.py` (`SAMPLES`): the tap-to-send sample replies.
- `backend/app/nlu/lexicon.py`: the words the app understands (yes, no, "leave it", delete, stop calls ...).

**What matters most:** 1) what the agent says (heard on every call), 2) the screen, 3) the PDF and the check page,
4) the letters (drafts the union checks anyway).

## 1. What the agent says

| Line | English | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|
| `consent` | Namaste, I am Kaam Ki Rasid. This call will be recorded as proof of your request for work. Shall we start? | నమస్కారం, నేను కామ్ కీ రసీద్. మీరు పని అడిగారని రుజువు కోసం ఈ కాల్ రికార్డ్ అవుతుంది. మొదలు పెడదామా? | ನಮಸ್ಕಾರ, ನಾನು ಕಾಮ್ ಕೀ ರಸೀದ್. ನೀವು ಕೆಲಸ ಕೇಳಿದ್ದಕ್ಕೆ ಪುರಾವೆಯಾಗಿ ಈ ಕರೆ ರೆಕಾರ್ಡ್ ಆಗುತ್ತದೆ. ಶುರು ಮಾಡೋಣವೇ? |
| `consent_declined` | Okay. Nothing has been saved. Goodbye. | సరే. ఏదీ సేవ్ చేయలేదు. నమస్కారం. | ಸರಿ. ಏನನ್ನೂ ಸೇವ್ ಮಾಡಿಲ್ಲ. ನಮಸ್ಕಾರ. |
| `say_yes_no` | Please say yes or no. | దయచేసి అవును లేదా కాదు అని చెప్పండి. | ದಯವಿಟ್ಟು ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. |
| `request` | Tell me your name, your job card number, who needs work, from which date, and for how many days. | మీ పేరు, జాబ్ కార్డు నంబర్, ఎవరెవరికి, ఏ తేదీ నుండి, ఎన్ని రోజులు పని కావాలో చెప్పండి. | ನಿಮ್ಮ ಹೆಸರು, ಜಾಬ್ ಕಾರ್ಡ್ ಸಂಖ್ಯೆ, ಯಾರಿಗೆಲ್ಲ, ಯಾವ ದಿನಾಂಕದಿಂದ, ಎಷ್ಟು ದಿನ ಕೆಲಸ ಬೇಕು ಎಂದು ಹೇಳಿ. |
| `ask_names` | What is your name? | మీ పేరు ఏమిటి? | ನಿಮ್ಮ ಹೆಸರೇನು? |
| `ask_names_again` | Please say again the names of everyone who needs work. | పని కావలసిన అందరి పేర్లు దయచేసి మళ్ళీ చెప్పండి. | ಕೆಲಸ ಬೇಕಾದ ಎಲ್ಲರ ಹೆಸರುಗಳನ್ನು ದಯವಿಟ್ಟು ಮತ್ತೆ ಹೇಳಿ. |
| `ask_job_card` | Say your job card number, one part at a time. | మీ జాబ్ కార్డు నంబర్ చెప్పండి, ఒక్కో భాగం ఆగి ఆగి. | ನಿಮ್ಮ ಜಾಬ್ ಕಾರ್ಡ್ ಸಂಖ್ಯೆ ಹೇಳಿ, ಒಂದೊಂದು ಭಾಗ ನಿಲ್ಲಿಸಿ ನಿಲ್ಲಿಸಿ. |
| `ask_village` | Which is your village? | మీ ఊరు ఏది? | ನಿಮ್ಮ ಊರು ಯಾವುದು? |
| `ask_start_date` | From which date do you need work? | ఏ తేదీ నుండి పని కావాలి? | ಯಾವ ದಿನಾಂಕದಿಂದ ಕೆಲಸ ಬೇಕು? |
| `ask_days` | For how many days do you need work? | ఎన్ని రోజులు పని కావాలి? | ಎಷ್ಟು ದಿನ ಕೆಲಸ ಬೇಕು? |
| `unclear` | I couldn't hear that clearly. Please come a little closer and say it again. | మాట స్పష్టంగా వినపడలేదు, కొంచెం దగ్గరగా వచ్చి మళ్ళీ చెప్పండి. | ಧ್ವನಿ ಸ್ಪಷ್ಟವಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ, ಸ್ವಲ್ಪ ಹತ್ತಿರ ಬಂದು ಮತ್ತೆ ಹೇಳಿ. |
| `not_understood` | Sorry, I didn't understand. | క్షమించండి, అర్థం కాలేదు. | ಕ್ಷಮಿಸಿ, ಅರ್ಥವಾಗಲಿಲ್ಲ. |
| `days_range` | The number of days must be between 1 and 125. | రోజులు 1 నుండి 125 మధ్యలో ఉండాలి. | ದಿನಗಳು 1 ರಿಂದ 125 ರ ಒಳಗೆ ಇರಬೇಕು. |
| `date_past` | That date has already passed. | ఆ తేదీ ఇప్పటికే గడిచిపోయింది. | ಆ ದಿನಾಂಕ ಈಗಾಗಲೇ ಕಳೆದುಹೋಗಿದೆ. |
| `date_far` | The date must be within the next 60 days. | తేదీ వచ్చే 60 రోజుల లోపు ఉండాలి. | ದಿನಾಂಕ ಮುಂದಿನ 60 ದಿನಗಳ ಒಳಗೆ ಇರಬೇಕು. |
| `jobcard_invalid` | A job card number has two letters first, then groups of digits. | జాబ్ కార్డు నంబర్‌లో ముందు రెండు అక్షరాలు, తర్వాత అంకెల భాగాలు ఉంటాయి. | ಜಾಬ್ ಕಾರ್ಡ್ ಸಂಖ್ಯೆಯಲ್ಲಿ ಮೊದಲು ಎರಡು ಅಕ್ಷರಗಳು, ನಂತರ ಅಂಕಿಗಳ ಭಾಗಗಳು ಇರುತ್ತವೆ. |
| `readback` | I heard: {names}, village {village}, from {weekday}, {date}, for {days} days. Job card: {jobcard}. Is that right? | నేను విన్నది: {names}, ఊరు {village}, {date}, {weekday} నుండి {days} రోజులు. జాబ్ కార్డు: {jobcard}. సరైనదేనా? | ನಾನು ಕೇಳಿದ್ದು: {names}, ಊರು {village}, {date}, {weekday}ದಿಂದ {days} ದಿನ. ಜಾಬ್ ಕಾರ್ಡ್: {jobcard}. ಸರಿಯೇ? |
| `what_wrong` | What is wrong? | ఏది తప్పుగా ఉంది? | ಯಾವುದು ತಪ್ಪಾಗಿದೆ? |
| `which_field` | Name, job card, village, date or days — which one is wrong? | పేరు, జాబ్ కార్డు, ఊరు, తేదీ లేదా రోజులు — ఏది తప్పు? | ಹೆಸರು, ಜಾಬ್ ಕಾರ್ಡ್, ಊರು, ದಿನಾಂಕ ಅಥವಾ ದಿನಗಳು — ಯಾವುದು ತಪ್ಪು? |
| `field_confirm` | Okay, {value}. Is that right? | సరే, {value}. సరైనదేనా? | ಸರಿ, {value}. ಸರಿಯೇ? |
| `anything_else` | Is anything else wrong? | ఇంకేమైనా తప్పు ఉందా? | ಇನ್ನೇನಾದರೂ ತಪ್ಪಿದೆಯೇ? |
| `farm_pause` | {date} falls in the farm-season pause. The pause ends on {end}. Shall I record your request from {weekday}, {resume}? | {date} న వ్యవసాయ సీజన్ విరామం ఉంది. ఈ విరామం {end} న ముగుస్తుంది. {resume}, {weekday} నుండి మీ అభ్యర్థన నమోదు చేయమంటారా? | {date} ರಂದು ಕೃಷಿ ಹಂಗಾಮಿನ ವಿರಾಮ ಇದೆ. ಈ ವಿರಾಮ {end} ರಂದು ಮುಗಿಯುತ್ತದೆ. {resume}, {weekday}ದಿಂದ ನಿಮ್ಮ ಬೇಡಿಕೆಯನ್ನು ದಾಖಲಿಸಲೇ? |
| `farm_pause_yes` | Okay, from {weekday}, {resume}, for {days} days. | సరే, {resume}, {weekday} నుండి {days} రోజులు. | ಸರಿ, {resume}, {weekday}ದಿಂದ {days} ದಿನ. |
| `farm_pause_no` | Okay, then please tell me another date. | సరే, అయితే వేరే తేదీ చెప్పండి. | ಸರಿ, ಹಾಗಾದರೆ ಬೇರೆ ದಿನಾಂಕ ಹೇಳಿ. |
| `proof` | Your request is recorded. Receipt number {rid}. Hand this application to the panchayat and get it stamped with the date. | మీ అభ్యర్థన నమోదైంది, రసీదు నంబర్ {rid}. ఈ దరఖాస్తును పంచాయతీలో ఇచ్చి, తేదీతో ముద్ర వేయించుకోండి. | ನಿಮ್ಮ ಬೇಡಿಕೆ ದಾಖಲಾಗಿದೆ, ರಸೀದಿ ಸಂಖ್ಯೆ {rid}. ಈ ಅರ್ಜಿಯನ್ನು ಪಂಚಾಯಿತಿಗೆ ಕೊಟ್ಟು, ದಿನಾಂಕದ ಮುದ್ರೆ ಹಾಕಿಸಿಕೊಳ್ಳಿ. |
| `proof_phone` | Your request is recorded. Receipt number {rid}. Please note this number down. With it, the application can be printed and stamped at the panchayat. | మీ అభ్యర్థన నమోదైంది, రసీదు నంబర్ {rid}. ఈ నంబర్ రాసి పెట్టుకోండి. ఈ నంబర్‌తో దరఖాస్తు ప్రింట్ తీసి పంచాయతీలో ముద్ర వేయించుకోవచ్చు. | ನಿಮ್ಮ ಬೇಡಿಕೆ ದಾಖಲಾಗಿದೆ, ರಸೀದಿ ಸಂಖ್ಯೆ {rid}. ಈ ಸಂಖ್ಯೆಯನ್ನು ಬರೆದಿಟ್ಟುಕೊಳ್ಳಿ. ಈ ಸಂಖ್ಯೆಯಿಂದ ಅರ್ಜಿ ಪ್ರಿಂಟ್ ತೆಗೆದು ಪಂಚಾಯಿತಿಯಲ್ಲಿ ಮುದ್ರೆ ಹಾಕಿಸಬಹುದು. |
| `share_ask` | Shall we send a copy to the workers' union? | కాపీని కూలీల సంఘానికి పంపమంటారా? | ಕಾಪಿಯನ್ನು ಕಾರ್ಮಿಕರ ಸಂಘಕ್ಕೆ ಕಳುಹಿಸಲೇ? |
| `share_yes` | A copy has been sent to the union. | కాపీ సంఘానికి పంపించాం. | ಕಾಪಿಯನ್ನು ಸಂಘಕ್ಕೆ ಕಳುಹಿಸಲಾಗಿದೆ. |
| `share_no` | Okay, the copy has not been shared with anyone. | సరే, కాపీ ఎవరికీ పంపలేదు. | ಸರಿ, ಕಾಪಿಯನ್ನು ಯಾರಿಗೂ ಕಳುಹಿಸಿಲ್ಲ. |
| `deadline` | You should get work by {due}. We will remind you. | {due} లోపు మీకు పని దొరకాలి. మేము గుర్తు చేస్తాం. | {due} ಒಳಗೆ ನಿಮಗೆ ಕೆಲಸ ಸಿಗಬೇಕು. ನಾವು ನೆನಪಿಸುತ್ತೇವೆ. |
| `goodbye` | Thank you. Goodbye. | ధన్యవాదాలు. నమస్కారం. | ಧನ್ಯವಾದಗಳು. ನಮಸ್ಕಾರ. |
| `incomplete` | No problem. What we have so far is saved as an incomplete request, receipt number {rid}. Would you like a union volunteer to call you back? | పరవాలేదు. ఇప్పటివరకు ఇచ్చిన వివరాలు అసంపూర్ణ అభ్యర్థనగా సేవ్ అయ్యాయి, రసీదు నంబర్ {rid}. సంఘం నుండి ఎవరైనా మీకు తిరిగి కాల్ చేయాలా? | ಪರವಾಗಿಲ್ಲ. ಇಲ್ಲಿಯವರೆಗಿನ ಮಾಹಿತಿ ಅಪೂರ್ಣ ಬೇಡಿಕೆಯಾಗಿ ಸೇವ್ ಆಗಿದೆ, ರಸೀದಿ ಸಂಖ್ಯೆ {rid}. ಸಂಘದಿಂದ ಯಾರಾದರೂ ನಿಮಗೆ ಮರಳಿ ಕರೆ ಮಾಡಲೇ? |
| `callback_yes` | Okay, the union will call you back on this number. | సరే, సంఘం నుండి ఇదే నంబర్‌కు కాల్ వస్తుంది. | ಸರಿ, ಸಂಘದಿಂದ ಇದೇ ಸಂಖ್ಯೆಗೆ ಕರೆ ಬರುತ್ತದೆ. |
| `callback_no` | Okay. You can call again any time. | సరే. మీకు ఎప్పుడు కావాలంటే అప్పుడు మళ్ళీ కాల్ చేయవచ్చు. | ಸರಿ. ನಿಮಗೆ ಬೇಕಾದಾಗ ಮತ್ತೆ ಕರೆ ಮಾಡಬಹುದು. |
| `jobcard_photo_offer` | I couldn't get the job card number clearly. Can you send a photo of the job card? | జాబ్ కార్డు నంబర్ స్పష్టంగా దొరకలేదు. జాబ్ కార్డు ఫోటో పంపగలరా? | ಜಾಬ್ ಕಾರ್ಡ್ ಸಂಖ್ಯೆ ಸ್ಪಷ್ಟವಾಗಿ ಸಿಗಲಿಲ್ಲ. ಜಾಬ್ ಕಾರ್ಡ್‌ನ ಫೋಟೋ ಕಳುಹಿಸಬಹುದೇ? |
| `photo_button` | Press the photo button and send a photo of the job card. | ఫోటో బటన్ నొక్కి జాబ్ కార్డు ఫోటో పంపండి. | ಫೋಟೋ ಬಟನ್ ಒತ್ತಿ ಜಾಬ್ ಕಾರ್ಡ್‌ನ ಫೋಟೋ ಕಳುಹಿಸಿ. |
| `photo_not_now` | No photo is needed right now. | ఇప్పుడు ఫోటో అవసరం లేదు. | ಈಗ ಫೋಟೋ ಬೇಕಾಗಿಲ್ಲ. |
| `photo_received` | Photo received. The job card number will be checked from the photo. | ఫోటో అందింది. జాబ్ కార్డు నంబర్‌ను ఫోటో నుండి తనిఖీ చేస్తాం. | ಫೋಟೋ ಸಿಕ್ಕಿತು. ಜಾಬ್ ಕಾರ್ಡ್ ಸಂಖ್ಯೆಯನ್ನು ಫೋಟೋದಿಂದ ಪರಿಶೀಲಿಸಲಾಗುವುದು. |
| `silence_end` | I can't hear you, so I'm ending the call. We're sending you an SMS — please call again when it suits you. | మీ మాట వినపడటం లేదు, అందుకే కాల్ ముగిస్తున్నాం. మీకు SMS పంపుతున్నాం, వీలైనప్పుడు మళ్ళీ కాల్ చేయండి. | ನಿಮ್ಮ ಧ್ವನಿ ಕೇಳಿಸುತ್ತಿಲ್ಲ, ಹಾಗಾಗಿ ಕರೆ ಮುಗಿಸುತ್ತಿದ್ದೇವೆ. ನಿಮಗೆ SMS ಕಳುಹಿಸುತ್ತಿದ್ದೇವೆ, ಅನುಕೂಲವಾದಾಗ ಮತ್ತೆ ಕರೆ ಮಾಡಿ. |
| `consent_unclear_end` | I couldn't hear clearly. Nothing has been saved. We're sending you an SMS — please call again. | మాట స్పష్టంగా వినపడలేదు. ఏదీ సేవ్ చేయలేదు. మీకు SMS పంపుతున్నాం, మళ్ళీ కాల్ చేయండి. | ಧ್ವನಿ ಸ್ಪಷ್ಟವಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ. ಏನನ್ನೂ ಸೇವ್ ಮಾಡಿಲ್ಲ. ನಿಮಗೆ SMS ಕಳುಹಿಸುತ್ತಿದ್ದೇವೆ, ಮತ್ತೆ ಕರೆ ಮಾಡಿ. |
| `silence_end_phone` | I can't hear you, so I'm ending the call. Please call again when it suits you. | మీ మాట వినపడటం లేదు, అందుకే కాల్ ముగిస్తున్నాం. వీలైనప్పుడు మళ్ళీ కాల్ చేయండి. | ನಿಮ್ಮ ಧ್ವನಿ ಕೇಳಿಸುತ್ತಿಲ್ಲ, ಹಾಗಾಗಿ ಕರೆ ಮುಗಿಸುತ್ತಿದ್ದೇವೆ. ಅನುಕೂಲವಾದಾಗ ಮತ್ತೆ ಕರೆ ಮಾಡಿ. |
| `consent_unclear_end_phone` | I couldn't hear clearly. Nothing has been saved. Please call again. | మాట స్పష్టంగా వినపడలేదు. ఏదీ సేవ్ చేయలేదు. మళ్ళీ కాల్ చేయండి. | ಧ್ವನಿ ಸ್ಪಷ್ಟವಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ. ಏನನ್ನೂ ಸೇವ್ ಮಾಡಿಲ್ಲ. ಮತ್ತೆ ಕರೆ ಮಾಡಿ. |
| `off_topic` | This service only records requests for job-guarantee work. For other help, talk to the union: {union_phone}. | ఈ సేవ ఉపాధి హామీ పని కోసం అభ్యర్థన నమోదు చేయడానికి మాత్రమే. వేరే సహాయం కోసం సంఘంతో మాట్లాడండి: {union_phone}. | ಈ ಸೇವೆ ಉದ್ಯೋಗ ಖಾತರಿ ಕೆಲಸದ ಬೇಡಿಕೆ ದಾಖಲಿಸಲು ಮಾತ್ರ. ಬೇರೆ ಸಹಾಯಕ್ಕೆ ಸಂಘದೊಂದಿಗೆ ಮಾತನಾಡಿ: {union_phone}. |
| `unsupported_language` | Right now this service works in Hindi, Odia, Telugu and Kannada. For help, contact the union: {union_phone}. | ప్రస్తుతం ఈ సేవ హిందీ, ఒడియా, తెలుగు, కన్నడ భాషల్లో ఉంది. సహాయం కోసం సంఘాన్ని సంప్రదించండి: {union_phone}. | ಈಗ ಈ ಸೇವೆ ಹಿಂದಿ, ಒಡಿಯಾ, ತೆಲುಗು ಮತ್ತು ಕನ್ನಡದಲ್ಲಿ ಇದೆ. ಸಹಾಯಕ್ಕೆ ಸಂಘವನ್ನು ಸಂಪರ್ಕಿಸಿ: {union_phone}. |
| `sensitive` | Please don't share any OTP, PIN or bank details. We never ask for these. | దయచేసి ఓటీపీ, పిన్ లేదా బ్యాంకు వివరాలు చెప్పకండి. మేము వాటిని ఎప్పుడూ అడగము. | ದಯವಿಟ್ಟು ಓಟಿಪಿ, ಪಿನ್ ಅಥವಾ ಬ್ಯಾಂಕ್ ಮಾಹಿತಿ ಹೇಳಬೇಡಿ. ನಾವು ಅವನ್ನು ಎಂದಿಗೂ ಕೇಳುವುದಿಲ್ಲ. |
| `delete_confirm` | Do you really want to delete all data for this number? Receipts and recordings cannot be brought back. Yes or no? | ఈ నంబర్‌కు సంబంధించిన మొత్తం డేటాను నిజంగా తొలగించాలా? రసీదులు, రికార్డింగ్‌లు మళ్ళీ తిరిగి రావు. అవును లేదా కాదు? | ಈ ಸಂಖ್ಯೆಯ ಎಲ್ಲಾ ಡೇಟಾವನ್ನು ನಿಜವಾಗಿಯೂ ಅಳಿಸಬೇಕೇ? ರಸೀದಿಗಳು ಮತ್ತು ರೆಕಾರ್ಡಿಂಗ್‌ಗಳು ಮತ್ತೆ ಸಿಗುವುದಿಲ್ಲ. ಹೌದು ಅಥವಾ ಇಲ್ಲ? |
| `delete_cancelled` | Okay, nothing has been deleted. | సరే, ఏదీ తొలగించలేదు. | ಸರಿ, ಏನನ್ನೂ ಅಳಿಸಿಲ್ಲ. |
| `data_deleted` | All your data has been deleted. Goodbye. | మీ డేటా మొత్తం తొలగించాం. నమస్కారం. | ನಿಮ್ಮ ಎಲ್ಲಾ ಡೇಟಾವನ್ನು ಅಳಿಸಲಾಗಿದೆ. ನಮಸ್ಕಾರ. |
| `lang_switched` | Okay, let's continue in this language. | సరే, తెలుగులో మాట్లాడుకుందాం. | ಸರಿ, ಕನ್ನಡದಲ್ಲಿ ಮಾತನಾಡೋಣ. |
| `checkin_intro` | Namaste, this is Kaam Ki Rasid calling about your request, receipt number {rid}. Did you get work? | నమస్కారం, కామ్ కీ రసీద్ నుండి మాట్లాడుతున్నాం. మీ అభ్యర్థన, రసీదు నంబర్ {rid}, గురించి — మీకు పని దొరికిందా? | ನಮಸ್ಕಾರ, ಕಾಮ್ ಕೀ ರಸೀದ್‌ನಿಂದ ಮಾತನಾಡುತ್ತಿದ್ದೇವೆ. ನಿಮ್ಮ ಬೇಡಿಕೆ, ರಸೀದಿ ಸಂಖ್ಯೆ {rid}, ಬಗ್ಗೆ — ನಿಮಗೆ ಕೆಲಸ ಸಿಕ್ಕಿತೇ? |
| `checkin_ask_days` | How many days of work did you get? | ఎన్ని రోజులు పని దొరికింది? | ಎಷ್ಟು ದಿನ ಕೆಲಸ ಸಿಕ್ಕಿತು? |
| `checkin_logged` | Okay, {n} days of work have been logged. | సరే, {n} రోజుల పని నమోదు చేశాం. | ಸರಿ, {n} ದಿನ ಕೆಲಸ ದಾಖಲಿಸಲಾಗಿದೆ. |
| `checkin_logged_unknown` | Okay, we've logged that you got work. | సరే, మీకు పని దొరికిందని నమోదు చేశాం. | ಸರಿ, ನಿಮಗೆ ಕೆಲಸ ಸಿಕ್ಕಿದೆ ಎಂದು ದಾಖಲಿಸಲಾಗಿದೆ. |
| `checkin_no_early` | Okay. You should get work by {due}. We'll call again that day. | సరే. {due} లోపు పని దొరకాలి. ఆ రోజు మేము మళ్ళీ కాల్ చేస్తాం. | ಸರಿ. {due} ಒಳಗೆ ಕೆಲಸ ಸಿಗಬೇಕು. ಆ ದಿನ ನಾವು ಮತ್ತೆ ಕರೆ ಮಾಡುತ್ತೇವೆ. |
| `checkin_no_due` | You may be eligible for an unemployment allowance. | మీకు నిరుద్యోగ భృతి రావచ్చు. | ನಿಮಗೆ ನಿರುದ್ಯೋಗ ಭತ್ಯೆ ಸಿಗಬಹುದು. |
| `drafts_offer` | Shall we prepare an allowance application and a complaint letter for you? The union will submit them with you. | మీ కోసం భృతి దరఖాస్తు, ఫిర్యాదు లేఖ తయారు చేయమంటారా? సంఘం వాటిని మీతో కలిసి సమర్పిస్తుంది. | ನಿಮಗಾಗಿ ಭತ್ಯೆ ಅರ್ಜಿ ಮತ್ತು ದೂರು ಪತ್ರ ತಯಾರಿಸಲೇ? ಸಂಘ ಅವನ್ನು ನಿಮ್ಮೊಂದಿಗೆ ಸಲ್ಲಿಸುತ್ತದೆ. |
| `allowance_offer` | Shall we prepare the allowance application for you? | మీ కోసం భృతి దరఖాస్తు తయారు చేయమంటారా? | ನಿಮಗಾಗಿ ಭತ್ಯೆ ಅರ್ಜಿ ತಯಾರಿಸಲೇ? |
| `allowance_drafted` | The allowance application is ready. | భృతి దరఖాస్తు సిద్ధంగా ఉంది. | ಭತ್ಯೆ ಅರ್ಜಿ ಸಿದ್ಧವಾಗಿದೆ. |
| `help_line` | For help, contact the union at {union_phone} or the block office at {block_phone}. | సహాయం కోసం సంఘం {union_phone} లేదా మండల కార్యాలయం {block_phone} తో మాట్లాడండి. | ಸಹಾಯಕ್ಕೆ ಸಂಘ {union_phone} ಅಥವಾ ತಾಲೂಕು ಕಚೇರಿ {block_phone} ಅನ್ನು ಸಂಪರ್ಕಿಸಿ. |
| `checkin_intro_grievance` | Namaste, this is Kaam Ki Rasid calling about the complaint for receipt number {rid}. Did you get work or the unemployment allowance? | నమస్కారం, కామ్ కీ రసీద్ నుండి మాట్లాడుతున్నాం. రసీదు నంబర్ {rid} ఫిర్యాదు గురించి — మీకు పని గానీ నిరుద్యోగ భృతి గానీ దొరికిందా? | ನಮಸ್ಕಾರ, ಕಾಮ್ ಕೀ ರಸೀದ್‌ನಿಂದ ಮಾತನಾಡುತ್ತಿದ್ದೇವೆ. ರಸೀದಿ ಸಂಖ್ಯೆ {rid} ರ ದೂರಿನ ಬಗ್ಗೆ — ನಿಮಗೆ ಕೆಲಸ ಅಥವಾ ನಿರುದ್ಯೋಗ ಭತ್ಯೆ ಸಿಕ್ಕಿತೇ? |
| `checkin_intro_wages` | Namaste, this is Kaam Ki Rasid calling about the wages for the work on receipt number {rid}. Have you received your wages? | నమస్కారం, కామ్ కీ రసీద్ నుండి మాట్లాడుతున్నాం. రసీదు నంబర్ {rid} పని కూలి గురించి — మీకు కూలి డబ్బులు అందాయా? | ನಮಸ್ಕಾರ, ಕಾಮ್ ಕೀ ರಸೀದ್‌ನಿಂದ ಮಾತನಾಡುತ್ತಿದ್ದೇವೆ. ರಸೀದಿ ಸಂಖ್ಯೆ {rid} ರ ಕೆಲಸದ ಕೂಲಿ ಬಗ್ಗೆ — ನಿಮಗೆ ಕೂಲಿ ಹಣ ಸಿಕ್ಕಿತೇ? |
| `grievance_drafted` | The complaint letter is ready and has been sent to the union. Once it is submitted, the law says it should be looked into within seven working days and resolved within fifteen days. We'll call again on {date}. | ఫిర్యాదు లేఖ సిద్ధంగా ఉంది, సంఘానికి పంపించాం. సమర్పించిన తర్వాత, చట్టం ప్రకారం ఏడు పని దినాల్లో విచారణ, పదిహేను రోజుల్లో పరిష్కారం జరగాలి. {date} న మేము మళ్ళీ కాల్ చేస్తాం. | ದೂರು ಪತ್ರ ಸಿದ್ಧವಾಗಿದೆ, ಸಂಘಕ್ಕೆ ಕಳುಹಿಸಲಾಗಿದೆ. ಸಲ್ಲಿಸಿದ ನಂತರ, ಕಾನೂನಿನ ಪ್ರಕಾರ ಏಳು ಕೆಲಸದ ದಿನಗಳಲ್ಲಿ ವಿಚಾರಣೆ ಮತ್ತು ಹದಿನೈದು ದಿನಗಳಲ್ಲಿ ಪರಿಹಾರ ಆಗಬೇಕು. {date} ರಂದು ನಾವು ಮತ್ತೆ ಕರೆ ಮಾಡುತ್ತೇವೆ. |
| `grievance_declined` | Okay, nothing has been prepared or sent. For help, contact the union at {union_phone} or the block office at {block_phone}. | సరే, ఏదీ తయారు చేయలేదు, ఎవరికీ పంపలేదు. సహాయం కోసం సంఘం {union_phone} లేదా మండల కార్యాలయం {block_phone} తో మాట్లాడండి. | ಸರಿ, ಏನನ್ನೂ ತಯಾರಿಸಿಲ್ಲ, ಯಾರಿಗೂ ಕಳುಹಿಸಿಲ್ಲ. ಸಹಾಯಕ್ಕೆ ಸಂಘ {union_phone} ಅಥವಾ ತಾಲೂಕು ಕಚೇರಿ {block_phone} ಅನ್ನು ಸಂಪರ್ಕಿಸಿ. |
| `case_resolved` | That's good to hear. We've noted it. | మంచి విషయం. ఇది నమోదు చేశాం. | ಒಳ್ಳೆಯ ವಿಷಯ. ಇದನ್ನು ದಾಖಲಿಸಲಾಗಿದೆ. |
| `enquiry_no` | The law says a complaint should be looked into within seven working days. We've noted that this didn't happen. If it isn't resolved by {date}, the complaint goes to the next higher officer by itself. We'll call again that day. | చట్టం ప్రకారం ఫిర్యాదుపై విచారణ ఏడు పని దినాల్లో జరగాలి. అలా జరగలేదని నమోదు చేశాం. {date} లోపు పరిష్కారం కాకపోతే, ఫిర్యాదు దానంతట అదే పై అధికారి దగ్గరికి వెళ్తుంది. ఆ రోజు మేము మళ్ళీ కాల్ చేస్తాం. | ಕಾನೂನಿನ ಪ್ರಕಾರ ದೂರಿನ ವಿಚಾರಣೆ ಏಳು ಕೆಲಸದ ದಿನಗಳಲ್ಲಿ ಆಗಬೇಕು. ಹಾಗೆ ಆಗಿಲ್ಲ ಎಂದು ದಾಖಲಿಸಲಾಗಿದೆ. {date} ಒಳಗೆ ಪರಿಹಾರ ಆಗದಿದ್ದರೆ, ದೂರು ತಾನಾಗಿಯೇ ಮೇಲಿನ ಅಧಿಕಾರಿಗೆ ಹೋಗುತ್ತದೆ. ಆ ದಿನ ನಾವು ಮತ್ತೆ ಕರೆ ಮಾಡುತ್ತೇವೆ. |
| `resolve_no` | It wasn't resolved in fifteen days, so under the law the complaint should go up to the district level. We've drafted a letter to the District Programme Coordinator; the union will help you send it. You can also complain to the district Ombudsperson. | పదిహేను రోజుల్లో పరిష్కారం కాలేదు, కాబట్టి చట్టం ప్రకారం ఫిర్యాదు జిల్లా స్థాయికి వెళ్ళాలి. జిల్లా కార్యక్రమ సమన్వయకర్తకు లేఖ ముసాయిదా తయారు చేశాం; సంఘం దాన్ని పంపడంలో సహాయం చేస్తుంది. మీరు జిల్లా అంబుడ్స్‌పర్సన్‌కు కూడా ఫిర్యాదు చేయవచ్చు. | ಹದಿನೈದು ದಿನಗಳಲ್ಲಿ ಪರಿಹಾರ ಆಗಲಿಲ್ಲ, ಆದ್ದರಿಂದ ಕಾನೂನಿನ ಪ್ರಕಾರ ದೂರು ಜಿಲ್ಲಾ ಮಟ್ಟಕ್ಕೆ ಹೋಗಬೇಕು. ಜಿಲ್ಲಾ ಕಾರ್ಯಕ್ರಮ ಸಂಯೋಜಕರಿಗೆ ಪತ್ರದ ಕರಡು ತಯಾರಿಸಿದ್ದೇವೆ; ಸಂಘ ಅದನ್ನು ಕಳುಹಿಸಲು ಸಹಾಯ ಮಾಡುತ್ತದೆ. ನೀವು ಜಿಲ್ಲಾ ಒಂಬುಡ್ಸ್‌ಪರ್ಸನ್‌ಗೂ ದೂರು ನೀಡಬಹುದು. |
| `still_time` | Okay. The law allows until {date}. We'll call again that day. | సరే. చట్టంలో {date} వరకు సమయం ఉంది. ఆ రోజు మేము మళ్ళీ కాల్ చేస్తాం. | ಸರಿ. ಕಾನೂನಿನಲ್ಲಿ {date} ವರೆಗೆ ಸಮಯ ಇದೆ. ಆ ದಿನ ನಾವು ಮತ್ತೆ ಕರೆ ಮಾಡುತ್ತೇವೆ. |
| `wages_no` | The law says wages are due within fifteen days of the muster roll closing. For each day of delay beyond the sixteenth day, compensation of 0.05 percent of the unpaid wages applies. We've drafted a claim letter; send it with the union. | చట్టం ప్రకారం మస్టర్ రోల్ ముగిసిన పదిహేను రోజుల్లో కూలి అందాలి. పదహారో రోజు తర్వాత ప్రతి రోజు ఆలస్యానికి బాకీ కూలిలో 0.05 శాతం పరిహారం వస్తుంది. క్లెయిమ్ లేఖ ముసాయిదా తయారు చేశాం; సంఘంతో కలిసి పంపండి. | ಕಾನೂನಿನ ಪ್ರಕಾರ ಮಸ್ಟರ್ ರೋಲ್ ಮುಗಿದ ಹದಿನೈದು ದಿನಗಳಲ್ಲಿ ಕೂಲಿ ಸಿಗಬೇಕು. ಹದಿನಾರನೇ ದಿನದ ನಂತರ ಪ್ರತಿ ದಿನದ ತಡಕ್ಕೆ ಬಾಕಿ ಕೂಲಿಯ 0.05 ಶೇಕಡಾ ಪರಿಹಾರ ಇದೆ. ಕ್ಲೈಮ್ ಪತ್ರದ ಕರಡು ತಯಾರಿಸಿದ್ದೇವೆ; ಸಂಘದೊಂದಿಗೆ ಕಳುಹಿಸಿ. |
| `calls_stopped` | Okay, we won't call you again. Your receipt is safe. If you ever need help, talk to the union at {union_phone}. | సరే, ఇక మేము మీకు కాల్ చేయము. మీ రసీదు భద్రంగా ఉంది. ఎప్పుడైనా సహాయం కావాలంటే, సంఘంతో {union_phone} లో మాట్లాడండి. | ಸರಿ, ಇನ್ನು ನಾವು ನಿಮಗೆ ಕರೆ ಮಾಡುವುದಿಲ್ಲ. ನಿಮ್ಮ ರಸೀದಿ ಸುರಕ್ಷಿತವಾಗಿದೆ. ಯಾವಾಗಲಾದರೂ ಸಹಾಯ ಬೇಕಾದರೆ, ಸಂಘವನ್ನು {union_phone} ನಲ್ಲಿ ಸಂಪರ್ಕಿಸಿ. |
| `checkin_unclear_end` | I couldn't hear clearly. We'll call again later. | మాట స్పష్టంగా వినపడలేదు. మేము తర్వాత మళ్ళీ కాల్ చేస్తాం. | ಧ್ವನಿ ಸ್ಪಷ್ಟವಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ. ನಾವು ನಂತರ ಮತ್ತೆ ಕರೆ ಮಾಡುತ್ತೇವೆ. |

## 2. Extra lines on the phone line

| Line | English | हिंदी (source) | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|---|
| `yes_no` | Press 1 for yes, 2 for no. | हाँ के लिए एक, ना के लिए दो दबाएँ। | అవును అంటే ఒకటి, కాదు అంటే రెండు నొక్కండి. | ಹೌದು ಎಂದರೆ ಒಂದು, ಇಲ್ಲ ಎಂದರೆ ಎರಡು ಒತ್ತಿ. |
| `days` | Or press the number of days, then hash. | या दिनों की गिनती दबाकर हैश दबाएँ। | లేదా రోజుల సంఖ్య నొక్కి హాష్ నొక్కండి. | ಅಥವಾ ದಿನಗಳ ಸಂಖ್ಯೆ ಒತ್ತಿ ಹ್ಯಾಶ್ ಒತ್ತಿ. |
| `start_date` | Or press the day and month, e.g. 1 4 1 2 for 14 December, then hash. | या तारीख़ और महीना दबाएँ, जैसे चौदह दिसंबर के लिए एक चार एक दो, फिर हैश। | లేదా తేదీ, నెల నొక్కండి, ఉదాహరణకు పద్నాలుగు డిసెంబర్ కోసం ఒకటి నాలుగు ఒకటి రెండు, తర్వాత హాష్. | ಅಥವಾ ದಿನಾಂಕ ಮತ್ತು ತಿಂಗಳು ಒತ್ತಿ, ಉದಾಹರಣೆಗೆ ಹದಿನಾಲ್ಕು ಡಿಸೆಂಬರ್‌ಗೆ ಒಂದು ನಾಲ್ಕು ಒಂದು ಎರಡು, ನಂತರ ಹ್ಯಾಶ್. |
| `job_card` | Or press the job card digits, star after each group, hash at the end. | या जॉब कार्ड के अंक दबाएँ, हर हिस्से के बाद स्टार, आख़िर में हैश। | లేదా జాబ్ కార్డు అంకెలు నొక్కండి, ప్రతి భాగం తర్వాత స్టార్, చివరలో హాష్. | ಅಥವಾ ಜಾಬ್ ಕಾರ್ಡ್ ಅಂಕಿಗಳನ್ನು ಒತ್ತಿ, ಪ್ರತಿ ಭಾಗದ ನಂತರ ಸ್ಟಾರ್, ಕೊನೆಯಲ್ಲಿ ಹ್ಯಾಶ್. |
| `menu` | For Telugu (Kannada) press {n}. | नमस्ते। हिंदी के लिए {n} दबाएँ। | తెలుగు కోసం {n} నొక్కండి. | ಕನ್ನಡಕ್ಕಾಗಿ {n} ಒತ್ತಿ. |
| `gone` | This call has already ended. Goodbye. | यह कॉल ख़त्म हो चुकी है। नमस्ते। | ఈ కాల్ ఇప్పటికే ముగిసింది. నమస్కారం. | ಈ ಕರೆ ಈಗಾಗಲೇ ಮುಗಿದಿದೆ. ನಮಸ್ಕಾರ. |
| `busy` | Sorry, something is wrong right now. Please call again in a little while. | माफ़ कीजिए, अभी कुछ गड़बड़ है। थोड़ी देर बाद फिर कॉल करें। | క్షమించండి, ఇప్పుడు ఏదో సమస్య ఉంది. కొంచెం సేపటి తర్వాత మళ్ళీ కాల్ చేయండి. | ಕ್ಷಮಿಸಿ, ಈಗ ಏನೋ ತೊಂದರೆ ಇದೆ. ಸ್ವಲ್ಪ ಸಮಯದ ನಂತರ ಮತ್ತೆ ಕರೆ ಮಾಡಿ. |

In the menu, `{n}` is the key as a word: "ఒకటి", "ಎರಡು" ... The menu plays each language's line in its own voice, one after the other.

## 3. Dates, numbers and words read back

|  | English | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|
| Months | January, February, March, April, May, June, July, August, September, October, November, December | జనవరి, ఫిబ్రవరి, మార్చి, ఏప్రిల్, మే, జూన్, జూలై, ఆగస్టు, సెప్టెంబర్, అక్టోబర్, నవంబర్, డిసెంబర్ | ಜನವರಿ, ಫೆಬ್ರವರಿ, ಮಾರ್ಚ್, ಏಪ್ರಿಲ್, ಮೇ, ಜೂನ್, ಜುಲೈ, ಆಗಸ್ಟ್, ಸೆಪ್ಟೆಂಬರ್, ಅಕ್ಟೋಬರ್, ನವೆಂಬರ್, ಡಿಸೆಂಬರ್ |
| Weekdays | Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday | సోమవారం, మంగళవారం, బుధవారం, గురువారం, శుక్రవారం, శనివారం, ఆదివారం | ಸೋಮವಾರ, ಮಂಗಳವಾರ, ಬುಧವಾರ, ಗುರುವಾರ, ಶುಕ್ರವಾರ, ಶನಿವಾರ, ಭಾನುವಾರ |
| Digits 0-9 (the job card is read digit by digit) | zero ... nine | సున్నా, ఒకటి, రెండు, మూడు, నాలుగు, ఐదు, ఆరు, ఏడు, ఎనిమిది, తొమ్మిది | ಸೊನ್ನೆ, ಒಂದು, ಎರಡು, ಮೂರು, ನಾಲ್ಕು, ಐದು, ಆರು, ಏಳು, ಎಂಟು, ಒಂಬತ್ತು |
| Letters A-Z (the job card's state letters) | A ... Z | ఏ, బీ, సీ, డీ, ఈ, ఎఫ్, జీ, హెచ్, ఐ, జే, కే, ఎల్, ఎం, ఎన్, ఓ, పీ, క్యూ, ఆర్, ఎస్, టీ, యూ, వీ, డబ్ల్యూ, ఎక్స్, వై, జెడ్ | ಎ, ಬಿ, ಸಿ, ಡಿ, ಇ, ಎಫ್, ಜಿ, ಎಚ್, ಐ, ಜೆ, ಕೆ, ಎಲ್, ಎಂ, ಎನ್, ಓ, ಪಿ, ಕ್ಯೂ, ಆರ್, ಎಸ್, ಟಿ, ಯು, ವಿ, ಡಬ್ಲ್ಯು, ಎಕ್ಸ್, ವೈ, ಜೆಡ್ |
| "/" in a job card | slash | స్లాష్ | ಸ್ಲ್ಯಾಶ್ |
| "and" between names | and | మరియు | ಮತ್ತು |

**Relation words** (kept in Hindi inside the app, shown and read in the call's language):

| Hindi | English | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|
| पत्नी | wife | భార్య | ಹೆಂಡತಿ |
| पति | husband | భర్త | ಗಂಡ |
| बेटा | son | కొడుకు | ಮಗ |
| बेटी | daughter | కూతురు | ಮಗಳು |
| भाई | brother | సోదరుడు | ಸಹೋದರ |
| बहन | sister | సోదరి | ಸಹೋದರಿ |
| बहू | daughter-in-law | కోడలు | ಸೊಸೆ |
| माँ | mother | అమ్మ | ಅಮ್ಮ |
| पिता | father | నాన్న | ಅಪ್ಪ |
| सास | mother-in-law | అత్తగారు | ಅತ್ತೆ |
| ससुर | father-in-law | మామగారు | ಮಾವ |
| देवर | brother-in-law | మరిది | ಮೈದುನ |
| भाभी | sister-in-law | వదిన | ಅತ್ತಿಗೆ |

**Pieces of the read-back and confirmations:**

| Piece | English | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|
| `village` | village {v} | ఊరు {v} | ಊರು {v} |
| `from` | from {weekday}, {date} | {date}, {weekday} నుండి | {date}, {weekday}ದಿಂದ |
| `days` | {n} days | {n} రోజులు | {n} ದಿನ |
| `job_card` | job card {j} | జాబ్ కార్డు {j} | ಜಾಬ್ ಕಾರ್ಡ್ {j} |
| `photo` | to be checked from the photo | ఫోటో నుండి తనిఖీ చేస్తాం | ಫೋಟೋದಿಂದ ಪರಿಶೀಲಿಸಲಾಗುವುದು |

**State names:**

| English | తెలుగు | ಕನ್ನಡ |
|---|---|---|
| Bihar | బీహార్ | ಬಿಹಾರ |
| Jharkhand | జార్ఖండ్ | ಜಾರ್ಖಂಡ್ |
| Odisha | ఒడిశా | ಒಡಿಶಾ |
| Andhra Pradesh | ఆంధ్రప్రదేశ్ | ಆಂಧ್ರಪ್ರದೇಶ |
| Telangana | తెలంగాణ | ತೆಲಂಗಾಣ |
| Karnataka | కర్ణాటక | ಕರ್ನಾಟಕ |

## 4. Words the app understands

Add any common word that is missing (a dialect form, a short form). These are matched after spelling clean-up, so small spelling differences don't matter.

| Meaning | తెలుగు | ಕನ್ನಡ |
|---|---|---|
| Yes | అందింది, అలాగే, అవునండి, అవును, ఓకే, ఔను, కరెక్ట్, చెయ్యండి, చేయండి, తప్పకుండా, దొరికింది, పంపండి, మొదలుపెట్టండి, వచ్చింది, సరిగ్గా, సరే, సరేనండి, సరైనదే, హా | ಆಗಲಿ, ಆಯ್ತು, ಓಕೆ, ಕಳುಹಿಸಿ, ಖಂಡಿತ, ಪ್ರಾರಂಭಿಸಿ, ಬಂತು, ಬಂದಿದೆ, ಮಾಡಿ, ಶುರು, ಸರಿ, ಸರೀ, ಸಿಕ್ಕಿತು, ಸಿಕ್ಕಿದೆ, ಹಾ, ಹೂ, ಹೂಂ, ಹೌದು, ಹೌದ್ರಿ, ಹೌದ್ರೀ |
| No | కాదండి, కాదు, తప్పు, నో, లేదండి, లేదు, లేవు, వద్దండి, వద్దు, వొద్దు | ಅಲ್ಲ, ಇಲ್ರೀ, ಇಲ್ಲ, ಇಲ್ಲರೀ, ಇಲ್ಲಾ, ತಪ್ಪು, ನೋ, ಬೇಡ, ಬೇಡರೀ, ಬೇಡಾ, ಬೇಡಿ |
| Delete my data: the data | డాటా, డేటా, రికార్డింగ్, వివరాలు, సమాచారం | ಡಾಟಾ, ಡೇಟಾ, ಮಾಹಿತಿ, ರೆಕಾರ್ಡಿಂಗ್ |
| Delete my data: the verb | చెరిపేయండి, డిలీట్, తీసేయండి, తీసేయి, తొలగించండి, తొలగించు | ಅಳಿಸಿ, ಅಳಿಸು, ಡಿಲೀಟ್, ತೆಗೆದುಹಾಕಿ, ತೆಗೆಯಿರಿ |
| Stop calling: call/phone | కాల్, కాల్స్, ఫోను, ఫోన్ | ಕರೆ, ಕಾಲ್, ಕಾಲ್ಸ್, ಫೋನ್ |
| Stop calling: don't/stop | ఆపండి, ఆపేయండి, చెయ్యకండి, చేయకండి, చేయవద్దు, చేయొద్దు, వద్దు | ನಿಲ್ಲಿಸಿ, ಬೇಡ, ಮಾಡಬೇಡ, ಮಾಡಬೇಡಿ |
| Village | ఊరి, ఊరు, గ్రామం, గ్రామము, పల్లె | ಊರ, ಊರಿನ, ಊರು, ಗ್ರಾಮ, ನಮ್ಮೂರ, ನಮ್ಮೂರು, ಹಳ್ಳಿ |
| Name | పేరు, పేర్లు | ಹೆಸರು, ಹೆಸರುಗಳು |
| Card | కార్డు, కార్డ్ | ಕಾರ್ಡು, ಕಾರ್ಡ್ |
| Slash in a job card | స్లాష, స్లాష్ | ಸ್ಲಾಶ್, ಸ್ಲಾಷ್, ಸ್ಲ್ಯಾಶ್, ಸ್ಲ್ಯಾಷ್ |
| "Leave it" / cancel (counts as no) | క్యాన్సల్, క్యాన్సిల్, వదిలెయ్, వదిలేయండి, వదిలేయి, వద్దులే | ಕ್ಯಾನ್ಸಲ್, ಬಿಟ್ಟು ಬಿಡಿ, ಬಿಟ್ಟುಬಿಡಿ, ಬಿಟ್ಬಿಡಿ |
| Language names ("తెలుగులో మాట్లాడండి") | ఒడియా, ఒరియా, కన్నడ, తెలుగు, హిందీ, హిందీలో | ಒಡಿಯಾ, ಒರಿಯಾ, ಕನ್ನಡ, ತೆಲುಗು, ಹಿಂದಿ, ಹಿಂದಿಯಲ್ಲಿ |

## 5. Sample replies (tap to send, on the call screen)

| Language | Kind | English | Text |
|---|---|---|---|
| te | `yes` | yes | అవును |
| te | `no` | no | లేదు |
| te | `request` | full request (Telugu) | నా పేరు రమేష్, నా భార్య సునీత కూడా. జాబ్ కార్డు నంబర్ AP 03 021 007 015 స్లాష్ 428. మా ఊరు రామాపురం. {d} {month} నుండి 14 రోజులు పని కావాలి. |
| te | `request` | Telugu, partial | నేను రమేష్, నాకు పని కావాలి |
| te | `names` | I am Ramesh | నేను రమేష్ |
| te | `names` | two names | రమేష్, సునీత |
| te | `job_card` | job card | AP 03 021 007 015 స్లాష్ 428 |
| te | `job_card` | don't know | తెలియదు |
| te | `village` | Ramapuram | రామాపురం |
| te | `date` | a date | {d} {month} నుండి |
| te | `next_monday` | next Monday | వచ్చే సోమవారం నుండి |
| te | `days` | 14 days | 14 రోజులు |
| te | `days` | fifteen | పదిహేను |
| te | `no_days` | no, 15 days | కాదు, 15 రోజులు |
| te | `which` | days are wrong | రోజులు తప్పు |
| te | `which` | village is wrong | ఊరు తప్పు |
| te | `which` | nothing | ఏమీ లేదు |
| te | `worked` | 10 days | 10 రోజులు |
| kn | `yes` | yes | ಹೌದು |
| kn | `no` | no | ಇಲ್ಲ |
| kn | `request` | full request (Kannada) | ನನ್ನ ಹೆಸರು ರಮೇಶ್, ನನ್ನ ಹೆಂಡತಿ ಸುನೀತಾ ಕೂಡ. ಜಾಬ್ ಕಾರ್ಡ್ ಸಂಖ್ಯೆ KN 05 012 004 008 ಸ್ಲ್ಯಾಶ್ 317. ನಮ್ಮ ಊರು ರಾಮಪುರ. {month} {d}ರಿಂದ 14 ದಿನ ಕೆಲಸ ಬೇಕು. |
| kn | `request` | Kannada, partial | ನಾನು ರಮೇಶ್, ನನಗೆ ಕೆಲಸ ಬೇಕು |
| kn | `names` | I am Ramesh | ನಾನು ರಮೇಶ್ |
| kn | `names` | two names | ರಮೇಶ್ ಮತ್ತು ಸುನೀತಾ |
| kn | `job_card` | job card | KN 05 012 004 008 ಸ್ಲ್ಯಾಶ್ 317 |
| kn | `job_card` | don't know | ಗೊತ್ತಿಲ್ಲ |
| kn | `village` | Ramapura | ರಾಮಪುರ |
| kn | `date` | a date | {month} {d}ರಿಂದ |
| kn | `next_monday` | next Monday | ಮುಂದಿನ ಸೋಮವಾರದಿಂದ |
| kn | `days` | 14 days | 14 ದಿನ |
| kn | `days` | fifteen | ಹದಿನೈದು |
| kn | `no_days` | no, 15 days | ಇಲ್ಲ, 15 ದಿನ |
| kn | `which` | days are wrong | ದಿನ ತಪ್ಪು |
| kn | `which` | village is wrong | ಊರು ತಪ್ಪು |
| kn | `which` | nothing | ಏನೂ ಇಲ್ಲ |
| kn | `worked` | 10 days | 10 ದಿನ |

`{d}` and `{month}` are filled with a date that is outside the farm-season pause.

## 6. The screen (new in 1.4.0, Odia included)

| Word | English | हिंदी | ଓଡ଼ିଆ | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|---|---|
| `call` | Call | कॉल करें | କଲ୍ କରନ୍ତୁ | కాల్ చేయండి | ಕರೆ ಮಾಡಿ |
| `new_call` | New call | नई कॉल | ନୂଆ କଲ୍ | కొత్త కాల్ | ಹೊಸ ಕರೆ |
| `brand` | Kaam Ki Rasid | काम की रसीद | କାମ କି ରସିଦ | కామ్ కీ రసీద్ | ಕಾಮ್ ಕೀ ರಸೀದ್ |
| `you` | You | आप | ଆପଣ | మీరు | ನೀವು |
| `heard` | What I heard | मैंने क्या सुना | ମୁଁ ଯାହା ଶୁଣିଲି | నేను విన్నది | ನಾನು ಕೇಳಿದ್ದು |
| `f_names` | Names | नाम | ନାମ | పేర్లు | ಹೆಸರುಗಳು |
| `f_job_card` | Job card | जॉब कार्ड | ଜବ୍ କାର୍ଡ | జాబ్ కార్డు | ಜಾಬ್ ಕಾರ್ಡ್ |
| `f_village` | Village | गाँव | ଗାଁ | ఊరు | ಊರು |
| `f_start` | From which date | किस तारीख़ से | କେଉଁ ତାରିଖରୁ | ఎప్పటి నుండి | ಯಾವಾಗಿನಿಂದ |
| `f_days` | How many days | कितने दिन | କେତେ ଦିନ | ఎన్ని రోజులు | ಎಷ್ಟು ದಿನ |
| `days_unit` | days | दिन | ଦିନ | రోజులు | ದಿನ |
| `photo_check` | Will be checked from the photo | फ़ोटो से जाँचा जाएगा | ଫଟୋରୁ ଯାଞ୍ଚ ହେବ | ఫోటో చూసి సరిచూస్తారు | ಫೋಟೋ ನೋಡಿ ಪರಿಶೀಲಿಸುತ್ತಾರೆ |
| `mic_idle` | Tap and speak | टैप करके बोलें | ଟାପ୍ କରି କୁହନ୍ତୁ | నొక్కి మాట్లాడండి | ಒತ್ತಿ ಮಾತನಾಡಿ |
| `mic_listening` | Speak now… | बोलिए… | କୁହନ୍ତୁ… | చెప్పండి… | ಹೇಳಿ… |
| `mic_speaking` | Speaking | बोल रहे हैं | କହୁଛି | మాట్లాడుతోంది | ಮಾತನಾಡುತ್ತಿದೆ |
| `mic_thinking` | Thinking… | समझ रहे हैं… | ବୁଝୁଛି… | అర్థం చేసుకుంటోంది… | ಅರ್ಥ ಮಾಡಿಕೊಳ್ಳುತ್ತಿದೆ… |
| `mic_off` | Call ended | कॉल ख़त्म | କଲ୍ ଶେଷ | కాల్ ముగిసింది | ಕರೆ ಮುಗಿಯಿತು |
| `steps` | Consent · Details · Read back · Receipt · Union copy | सहमति · जानकारी · पढ़कर सुनाया · रसीद · यूनियन कॉपी | ସମ୍ମତି · ବିବରଣୀ · ପଢ଼ି ଶୁଣାଇଲୁ · ରସିଦ · ୟୁନିଅନ୍ କପି | సమ్మతి · వివరాలు · చదివి వినిపించాం · రసీదు · సంఘానికి కాపీ | ಸಮ್ಮತಿ · ವಿವರಗಳು · ಓದಿ ಹೇಳಿದೆವು · ರಸೀದಿ · ಸಂಘಕ್ಕೆ ಪ್ರತಿ |
| `kp_yes_no` | 1 = yes · 2 = no | 1 = हाँ · 2 = ना | 1 = ହଁ · 2 = ନା | 1 = అవును · 2 = కాదు | 1 = ಹೌದು · 2 = ಇಲ್ಲ |
| `kp_days` | Press the days, then # | दिन दबाएँ, फिर # | ଦିନ ଦବାନ୍ତୁ, ତା'ପରେ # | రోజులు నొక్కి, తర్వాత # | ದಿನಗಳನ್ನು ಒತ್ತಿ, ನಂತರ # |
| `kp_start_date` | Day and month, then # | तारीख़ और महीना, फिर # | ତାରିଖ ଓ ମାସ, ତା'ପରେ # | తేదీ, నెల, తర్వాత # | ದಿನಾಂಕ, ತಿಂಗಳು, ನಂತರ # |
| `kp_job_card` | Digits, * after each group, # at the end | अंक, हर हिस्से के बाद *, आख़िर में # | ଅଙ୍କ, ପ୍ରତି ଭାଗ ପରେ *, ଶେଷରେ # | అంకెలు, ప్రతి భాగం తర్వాత *, చివర # | ಅಂಕೆಗಳು, ಪ್ರತಿ ಭಾಗದ ನಂತರ *, ಕೊನೆಗೆ # |
| `kp_speech` | Say this answer out loud | यह जवाब बोलकर दें | ଏହି ଉତ୍ତର କହି ଦିଅନ୍ତୁ | ఈ సమాధానం మాట్లాడి చెప్పండి | ಈ ಉತ್ತರವನ್ನು ಮಾತನಾಡಿ ಹೇಳಿ |
| `delete_phrase` | Delete my data | मेरा डेटा हटाओ | ମୋ ଡାଟା ହଟାନ୍ତୁ | నా డేటా తీసేయండి | ನನ್ನ ಡೇಟಾ ಅಳಿಸಿ |
| `type_here` | Type what was said | जो बोला गया, लिखें | ଯାହା କହିଲେ, ଲେଖନ୍ତୁ | చెప్పినది ఇక్కడ రాయండి | ಹೇಳಿದ್ದನ್ನು ಇಲ್ಲಿ ಬರೆಯಿರಿ |
| `receipt` | Receipt | रसीद | ରସିଦ | రసీదు | ರಸೀದಿ |
| `stamp_done` | Recorded | दर्ज | ରେକର୍ଡ | నమోదు | ದಾಖಲು |
| `stamp_incomplete` | Incomplete | अधूरी | ଅଧୁରା | అసంపూర్ణం | ಅಪೂರ್ಣ |
| `title_done` | Work request recorded | काम की माँग दर्ज | କାମ ମାଗଣି ରେକର୍ଡ ହେଲା | పని అభ్యర్థన నమోదైంది | ಕೆಲಸದ ಬೇಡಿಕೆ ದಾಖಲಾಗಿದೆ |
| `title_incomplete` | Incomplete request | अधूरी माँग | ଅଧୁରା ମାଗଣି | అసంపూర్ణ అభ్యర్థన | ಅಪೂರ್ಣ ಬೇಡಿಕೆ |
| `recorded` | Recorded | दर्ज | ରେକର୍ଡ | నమోదు | ದಾಖಲು |
| `r_from` | from | से | କାମ କେବେଠାରୁ | పని ఎప్పటి నుండి | ಕೆಲಸ ಯಾವಾಗಿನಿಂದ |
| `r_days` | days | दिन | ଦିନ | రోజులు | ದಿನ |
| `st_green` | Work given | काम मिला | କାମ ମିଳିଲା | పని దొరికింది | ಕೆಲಸ ಸಿಕ್ಕಿದೆ |
| `st_amber` | Waiting | इंतज़ार | ଅପେକ୍ଷା | ఎదురుచూపు | ಕಾಯುತ್ತಿದೆ |
| `st_red` | Late | देर | ବିଳମ୍ବ | ఆలస్యం | ತಡ |
| `st_grey` | Incomplete | अधूरी | ଅଧୁରା | అసంపూర్ణం | ಅಪೂರ್ಣ |
| `no_work` | No work given | काम नहीं मिला | କାମ ମିଳିଲା ନାହିଁ | పని దొరకలేదు | ಕೆಲಸ ಸಿಕ್ಕಿಲ್ಲ |
| `days_late` | days late | दिन देर | ଦିନ ବିଳମ୍ବ | రోజులు ఆలస్యం | ದಿನ ತಡ |
| `days_left` | days left | दिन बाकी | ଦିନ ବାକି | రోజులు మిగిలాయి | ದಿನ ಬಾಕಿ |
| `work_by` | Work by {d} | {d} तक काम | {d} ସୁଦ୍ଧା କାମ | {d} లోపు పని | {d} ಒಳಗೆ ಕೆಲಸ |
| `application` | Application | आवेदन | ଆବେଦନ | దరఖాస్తు | ಅರ್ಜಿ |
| `stamped_saved` | Panchayat-stamped copy saved | पंचायत की मोहर वाली कॉपी सेव | ପଞ୍ଚାୟତ ମୋହର ଥିବା କପି ସେଭ୍ ହେଲା | పంచాయతీ ముద్ర ఉన్న కాపీ సేవ్ అయింది | ಪಂಚಾಯಿತಿ ಮುದ್ರೆಯ ಪ್ರತಿ ಉಳಿಸಲಾಗಿದೆ |
| `seal_ok` | Anyone can check it | कोई भी जाँच सकता है | ଯେ କେହି ଯାଞ୍ଚ କରିପାରିବେ | ఎవరైనా తనిఖీ చేయవచ్చు | ಯಾರಾದರೂ ಪರಿಶೀಲಿಸಬಹುದು |
| `seal_bad` | Changed after it was made | बनने के बाद बदला गया | ତିଆରି ପରେ ବଦଳାଯାଇଛି | తయారైన తర్వాత మార్చబడింది | ತಯಾರಾದ ನಂತರ ಬದಲಾಗಿದೆ |
| `fingerprint` | Fingerprint | फ़िंगरप्रिंट | ଫିଙ୍ଗରପ୍ରିଣ୍ଟ | ఫింగర్‌ప్రింట్ | ಫಿಂಗರ್‌ಪ್ರಿಂಟ್ |
| `check_now` | Check | जाँचें | ଯାଞ୍ଚ କରନ୍ତୁ | తనిఖీ చేయండి | ಪರಿಶೀಲಿಸಿ |
| `share_text` | Work request — receipt number {id} | काम की माँग — रसीद नंबर {id} | କାମ ମାଗଣି — ରସିଦ ନମ୍ବର {id} | పని అభ్యర్థన — రసీదు నంబర్ {id} | ಕೆಲಸದ ಬೇಡಿಕೆ — ರಸೀದಿ ಸಂಖ್ಯೆ {id} |
| `data_deleted` | All data deleted. | सारा डेटा हटा दिया गया। | ସବୁ ଡାଟା ହଟାଇ ଦିଆଗଲା। | మొత్తం డేటా తొలగించబడింది. | ಎಲ್ಲಾ ಡೇಟಾ ಅಳಿಸಲಾಗಿದೆ. |
| `nothing_saved` | Nothing was saved. | कुछ भी सेव नहीं हुआ। | କିଛି ସେଭ୍ ହୋଇନାହିଁ। | ఏదీ సేవ్ కాలేదు. | ಏನೂ ಉಳಿಸಲಾಗಿಲ್ಲ. |
| `drafted` | Prepared in this call | इस कॉल में तैयार | ଏହି କଲ୍‌ରେ ପ୍ରସ୍ତୁତ | ఈ కాల్‌లో తయారైనవి | ಈ ಕರೆಯಲ್ಲಿ ತಯಾರಾದವು |
| `allowance_app` | Unemployment allowance application | बेरोज़गारी भत्ते का आवेदन | ବେରୋଜଗାରି ଭତ୍ତା ଆବେଦନ | నిరుద్యోగ భృతి దరఖాస్తు | ನಿರುದ್ಯೋಗ ಭತ್ಯೆ ಅರ್ಜಿ |
| `allowance` | Allowance | भत्ता | ଭତ୍ତା | భృతి | ಭತ್ಯೆ |
| `cut_off` | Call cut off | कॉल कट गई | କଲ୍ କଟିଗଲା | కాల్ కట్ అయింది | ಕರೆ ಕಡಿತಗೊಂಡಿತು |
| `l_grievance` | Complaint | शिकायत | ଅଭିଯୋଗ | ఫిర్యాదు | ದೂರು |
| `l_escalation` | District level | ज़िला स्तर | ଜିଲ୍ଲା ସ୍ତର | జిల్లా స్థాయి | ಜಿಲ್ಲಾ ಮಟ್ಟ |
| `l_appeal` | Appeal | अपील | ଆପିଲ | అప్పీల్ | ಮೇಲ್ಮನವಿ |
| `l_wages` | Wages | मज़दूरी | ମଜୁରି | కూలి | ಕೂಲಿ |
| `s_asked` | Request recorded | माँग दर्ज | ମାଗଣି ରେକର୍ଡ | అభ్యర్థన నమోదు | ಬೇಡಿಕೆ ದಾಖಲು |
| `s_due` | Work due | काम की तारीख़ | କାମ ତାରିଖ | పని తేదీ | ಕೆಲಸದ ದಿನಾಂಕ |
| `s_allowance` | Allowance | भत्ता | ଭତ୍ତା | భృతి | ಭತ್ಯೆ |
| `s_grievance` | Complaint | शिकायत | ଅଭିଯୋଗ | ఫిర్యాదు | ದೂರು |
| `s_enquiry` | Enquiry | जाँच | ଯାଞ୍ଚ | విచారణ | ವಿಚಾರಣೆ |
| `s_resolve` | Resolved | हल | ସମାଧାନ | పరిష్కారం | ಪರಿಹಾರ |
| `s_escalated` | District level | ज़िला स्तर | ଜିଲ୍ଲା ସ୍ତର | జిల్లా స్థాయి | ಜಿಲ್ಲಾ ಮಟ್ಟ |
| `s_order` | Order | आदेश | ଆଦେଶ | ఉత్తర్వు | ಆದೇಶ |
| `s_appeal` | Appeal | अपील | ଆପିଲ | అప్పీల్ | ಮೇಲ್ಮನವಿ |
| `s_wages` | Wages | मज़दूरी | ମଜୁରି | కూలి | ಕೂಲಿ |

## 7. The application and allowance PDFs

Printed text, so the Hindi it was translated from is given instead of English.

| Text | हिंदी (source) | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|
| `brand` | काम की रसीद | కామ్ కీ రసీద్ | ಕಾಮ್ ಕೀ ರಸೀದ್ |
| `title` | रोज़गार गारंटी के तहत काम की माँग का आवेदन | ఉపాధి హామీ కింద పని కోసం దరఖాస్తు | ಉದ್ಯೋಗ ಖಾತರಿ ಅಡಿಯಲ್ಲಿ ಕೆಲಸಕ್ಕಾಗಿ ಅರ್ಜಿ |
| `receipt` | रसीद नंबर | రసీదు నంబర్ | ರಸೀದಿ ಸಂಖ್ಯೆ |
| `recorded` | दर्ज | నమోదు | ದಾಖಲು |
| `to` | सेवा में, | గౌరవనీయులైన, | ಇವರಿಗೆ, |
| `panchayat` | ग्राम पंचायत: ______________________   (गाँव: {village}) | గ్రామ పంచాయతీ: ______________________   (ఊరు: {village}) | ಗ್ರಾಮ ಪಂಚಾಯಿತಿ: ______________________   (ಊರು: {village}) |
| `block` | प्रखंड: ______________________   ज़िला: ______________________ | మండలం/బ్లాక్: ______________________   జిల్లా: ______________________ | ತಾಲೂಕು/ಬ್ಲಾಕ್: ______________________   ಜಿಲ್ಲೆ: ______________________ |
| `body` | हम नीचे लिखे लोग रोज़गार गारंटी क़ानून के तहत काम की माँग करते हैं। कृपया इस आवेदन की तारीख़ वाली पावती दें। | కింద పేర్కొన్న మేము ఉపాధి హామీ చట్టం కింద పని కోరుతున్నాం. దయచేసి ఈ దరఖాస్తుకు తేదీతో కూడిన రసీదు ఇవ్వండి. | ಕೆಳಗೆ ಹೆಸರಿಸಿದ ನಾವು ಉದ್ಯೋಗ ಖಾತರಿ ಕಾಯ್ದೆಯಡಿ ಕೆಲಸ ಕೇಳುತ್ತಿದ್ದೇವೆ. ದಯವಿಟ್ಟು ಈ ಅರ್ಜಿಗೆ ದಿನಾಂಕದೊಂದಿಗೆ ಸ್ವೀಕೃತಿ ನೀಡಿ. |
| `applicants` | आवेदक | దరఖాస్తుదారులు | ಅರ್ಜಿದಾರರು |
| `job_card` | जॉब कार्ड नंबर | జాబ్ కార్డు నంబర్ | ಜಾಬ್ ಕಾರ್ಡ್ ಸಂಖ್ಯೆ |
| `village` | गाँव | ఊరు | ಊರು |
| `state` | राज्य | రాష్ట్రం | ರಾಜ್ಯ |
| `phone` | मोबाइल नंबर | మొబైల్ నంబర్ | ಮೊಬೈಲ್ ಸಂಖ್ಯೆ |
| `start` | काम चाहिए — तारीख़ से | పని కావలసిన తేదీ నుండి | ಕೆಲಸ ಬೇಕಾದ ದಿನಾಂಕದಿಂದ |
| `days` | कितने दिन | ఎన్ని రోజులు | ಎಷ್ಟು ದಿನ |
| `rec_time` | माँग दर्ज होने का समय | అభ్యర్థన నమోదైన సమయం | ಬೇಡಿಕೆ ದಾಖಲಾದ ಸಮಯ |
| `due` | काम मिलने की आख़िरी तारीख़ | పని ఇవ్వాల్సిన చివరి తేదీ | ಕೆಲಸ ಕೊಡಬೇಕಾದ ಕೊನೆಯ ದಿನಾಂಕ |
| `due_note` | (माँग की तारीख़ + 15 दिन, या काम शुरू होने की तारीख़ — जो बाद में हो) | (అభ్యర్థన తేదీ + 15 రోజులు, లేదా పని మొదలయ్యే తేదీ — ఏది తర్వాతైతే అది) | (ಬೇಡಿಕೆ ದಿನಾಂಕ + 15 ದಿನ, ಅಥವಾ ಕೆಲಸ ಆರಂಭದ ದಿನಾಂಕ — ಯಾವುದು ನಂತರವೋ ಅದು) |
| `photo` | फ़ोटो संलग्न — जाँच बाकी | ఫోటో జతచేయబడింది — తనిఖీ మిగిలి ఉంది | ಫೋಟೋ ಲಗತ್ತಿಸಲಾಗಿದೆ — ಪರಿಶೀಲನೆ ಬಾಕಿ |
| `proof` | आवाज़ का सबूत: इस माँग की कॉल रिकॉर्डिंग और लिखित ब्योरा रसीद नंबर {rid} के साथ सुरक्षित है। | స్వర రుజువు: ఈ అభ్యర్థన కాల్ రికార్డింగ్, రాతపూర్వక వివరాలు రసీదు నంబర్ {rid} తో భద్రంగా ఉన్నాయి. | ಧ್ವನಿ ಪುರಾವೆ: ಈ ಬೇಡಿಕೆಯ ಕರೆ ರೆಕಾರ್ಡಿಂಗ್ ಮತ್ತು ಲಿಖಿತ ವಿವರಗಳು ರಸೀದಿ ಸಂಖ್ಯೆ {rid} ಜೊತೆ ಸುರಕ್ಷಿತವಾಗಿವೆ. |
| `sign` | आवेदक के हस्ताक्षर / अँगूठे का निशान | దరఖాస్తుదారు సంతకం / వేలిముద్ర | ಅರ್ಜಿದಾರರ ಸಹಿ / ಹೆಬ್ಬೆರಳಿನ ಗುರುತು |
| `stamp` | पंचायत की मोहर और तारीख़ | పంచాయతీ ముద్ర మరియు తేదీ | ಪಂಚಾಯಿತಿ ಮುದ್ರೆ ಮತ್ತು ದಿನಾಂಕ |
| `receiver` | पावती देने वाले का नाम व पद: ____________________ | రసీదు ఇచ్చిన వారి పేరు, హోదా: ____________________ | ಸ್ವೀಕರಿಸಿದವರ ಹೆಸರು ಮತ್ತು ಹುದ್ದೆ: ____________________ |
| `demo_tag` |  (डेमो तारीख़) |  (డెమో తేదీ) |  (ಡೆಮೋ ದಿನಾಂಕ) |
| `footer` | यह आवेदन 'काम की रसीद' प्रोटोटाइप से बना है। | ఈ దరఖాస్తు 'కామ్ కీ రసీద్' ప్రోటోటైప్ ద్వారా తయారైంది. | ಈ ಅರ್ಜಿಯನ್ನು 'ಕಾಮ್ ಕೀ ರಸೀದ್' ಪ್ರೋಟೋಟೈಪ್‌ನಿಂದ ತಯಾರಿಸಲಾಗಿದೆ. |
| `days_unit` | दिन | రోజులు | ದಿನ |
| `a_title` | बेरोज़गारी भत्ते के लिए आवेदन | నిరుద్యోగ భృతి కోసం దరఖాస్తు | ನಿರುದ್ಯೋಗ ಭತ್ಯೆಗಾಗಿ ಅರ್ಜಿ |
| `a_to` | सेवा में, प्रखंड कार्यक्रम अधिकारी | గౌరవనీయులైన, కార్యక్రమ అధికారి (బ్లాక్/మండలం) | ಇವರಿಗೆ, ಕಾರ್ಯಕ್ರಮ ಅಧಿಕಾರಿ (ತಾಲೂಕು/ಬ್ಲಾಕ್) |
| `a_body` | हमने {recorded} को रोज़गार गारंटी के तहत काम की माँग दर्ज की थी (रसीद नंबर {rid})। {due} तक हमें काम नहीं मिला। क़ानून में 15 दिन के अंदर काम न मिलने पर बेरोज़गारी भत्ते का प्रावधान है। कृपया हमारे मामले पर विचार करें। | మేము {recorded} న ఉపాధి హామీ కింద పని కోసం అభ్యర్థన నమోదు చేశాం (రసీదు నంబర్ {rid}). {due} వరకు మాకు పని దొరకలేదు. చట్టం ప్రకారం 15 రోజుల్లో పని దొరకకపోతే నిరుద్యోగ భృతి నిబంధన ఉంది. దయచేసి మా విషయాన్ని పరిశీలించండి. | ನಾವು {recorded} ರಂದು ಉದ್ಯೋಗ ಖಾತರಿ ಅಡಿಯಲ್ಲಿ ಕೆಲಸದ ಬೇಡಿಕೆ ದಾಖಲಿಸಿದ್ದೆವು (ರಸೀದಿ ಸಂಖ್ಯೆ {rid}). {due} ವರೆಗೆ ನಮಗೆ ಕೆಲಸ ಸಿಗಲಿಲ್ಲ. ಕಾನೂನಿನಲ್ಲಿ 15 ದಿನಗಳಲ್ಲಿ ಕೆಲಸ ಸಿಗದಿದ್ದರೆ ನಿರುದ್ಯೋಗ ಭತ್ಯೆಯ ಅವಕಾಶ ಇದೆ. ದಯವಿಟ್ಟು ನಮ್ಮ ವಿಷಯವನ್ನು ಪರಿಗಣಿಸಿ. |
| `a_check` | जाँच कॉल | తనిఖీ కాల్ | ಪರಿಶೀಲನಾ ಕರೆ |
| `a_check_val` | {t}: काम नहीं मिला | {t}: పని దొరకలేదు | {t}: ಕೆಲಸ ಸಿಗಲಿಲ್ಲ |
| `a_note` | भत्ता नियमों और अधिकारियों के फ़ैसले पर निर्भर है। यह आवेदन भत्ते की गारंटी नहीं है। | భృతి నియమాలు, అధికారుల నిర్ణయంపై ఆధారపడి ఉంటుంది. ఈ దరఖాస్తు భృతికి హామీ కాదు. | ಭತ್ಯೆ ನಿಯಮಗಳು ಮತ್ತು ಅಧಿಕಾರಿಗಳ ತೀರ್ಮಾನವನ್ನು ಅವಲಂಬಿಸಿದೆ. ಈ ಅರ್ಜಿ ಭತ್ಯೆಯ ಖಾತರಿ ಅಲ್ಲ. |
| `a_help` | मदद | సహాయం | ಸಹಾಯ |
| `a_stamp` | कार्यालय की मोहर और तारीख़ | కార్యాలయ ముద్ర మరియు తేదీ | ಕಚೇರಿ ಮುದ್ರೆ ಮತ್ತು ದಿನಾಂಕ |
| `v_title` | इस रसीद की जाँच करें | ఈ రసీదును తనిఖీ చేయండి | ಈ ರಸೀದಿಯನ್ನು ಪರಿಶೀಲಿಸಿ |
| `v_how` | फ़ोन के कैमरे से QR कोड स्कैन करें। रसीद बनने के बाद इसमें कुछ भी बदला गया हो, तो जाँच में दिख जाएगा। | ఫోన్ కెమెరాతో QR కోడ్ స్కాన్ చేయండి. రసీదు తయారైన తర్వాత ఏదైనా మారితే, తనిఖీలో తెలిసిపోతుంది. | ಫೋನ್ ಕ್ಯಾಮೆರಾದಿಂದ QR ಕೋಡ್ ಸ್ಕ್ಯಾನ್ ಮಾಡಿ. ರಸೀದಿ ತಯಾರಾದ ನಂತರ ಏನಾದರೂ ಬದಲಾದರೆ, ಪರಿಶೀಲನೆಯಲ್ಲಿ ತಿಳಿಯುತ್ತದೆ. |
| `v_code` | फ़िंगरप्रिंट | ఫింగర్‌ప్రింట్ | ಫಿಂಗರ್‌ಪ್ರಿಂಟ್ |
| `v_type` | QR न चले तो {url} खोलकर रसीद नंबर और फ़िंगरप्रिंट डालें। | QR పని చేయకపోతే {url} తెరిచి రసీదు నంబర్, ఫింగర్‌ప్రింట్ నమోదు చేయండి. | QR ಕೆಲಸ ಮಾಡದಿದ್ದರೆ {url} ತೆರೆದು ರಸೀದಿ ಸಂಖ್ಯೆ ಮತ್ತು ಫಿಂಗರ್‌ಪ್ರಿಂಟ್ ನಮೂದಿಸಿ. |
| `v_line` | रिकॉर्ड बुक की लाइन {n} | రికార్డ్ బుక్‌లో లైన్ {n} | ರೆಕಾರ್ಡ್ ಬುಕ್‌ನ ಸಾಲು {n} |
| `v_of` | मूल रसीद {rid} की जाँच करें | అసలు రసీదు {rid} ను తనిఖీ చేయండి | ಮೂಲ ರಸೀದಿ {rid} ಪರಿಶೀಲಿಸಿ |

## 8. The check page a receipt's QR code opens

| Text | English | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|
| `title` | Receipt check | రసీదు తనిఖీ | ರಸೀದಿ ಪರಿಶೀಲನೆ |
| `ok` | Genuine receipt. Nothing has changed since it was made. | రసీదు అసలైనది. తయారైన తర్వాత ఇందులో ఏ మార్పూ జరగలేదు. | ರಸೀದಿ ಅಸಲಿ. ತಯಾರಾದ ನಂತರ ಇದರಲ್ಲಿ ಯಾವುದೇ ಬದಲಾವಣೆ ಆಗಿಲ್ಲ. |
| `changed` | Something was changed after this receipt was made. | రసీదు తయారైన తర్వాత ఇందులో మార్పు జరిగింది. | ರಸೀದಿ ತಯಾರಾದ ನಂತರ ಇದರಲ್ಲಿ ಬದಲಾವಣೆ ಮಾಡಲಾಗಿದೆ. |
| `changed_sub` | Trust the paper copy. Show this page to the union or the block office. | మీ కాగితపు రసీదును నమ్మండి. ఈ పేజీని సంఘానికి లేదా మండల కార్యాలయానికి చూపించండి. | ನಿಮ್ಮ ಕಾಗದದ ರಸೀದಿಯನ್ನು ನಂಬಿ. ಈ ಪುಟವನ್ನು ಸಂಘಕ್ಕೆ ಅಥವಾ ತಾಲೂಕು ಕಚೇರಿಗೆ ತೋರಿಸಿ. |
| `now_details` | The details below are as they are now, after the change. Compare them with the paper copy. | కింది వివరాలు మార్పు తర్వాతివి. కాగితపు రసీదుతో సరిచూడండి. | ಕೆಳಗಿನ ವಿವರಗಳು ಬದಲಾವಣೆಯ ನಂತರದವು. ಕಾಗದದ ರಸೀದಿಯೊಂದಿಗೆ ಹೋಲಿಸಿ. |
| `deleted` | This receipt was deleted. | ఈ రసీదు తొలగించబడింది. | ಈ ರಸೀದಿಯನ್ನು ಅಳಿಸಲಾಗಿದೆ. |
| `deleted_worker` | Deleted on {d} at the worker's request, by voice. | {d} న కూలీ కోరిక మేరకు (ఫోన్‌లో) తొలగించబడింది. | {d} ರಂದು ಕಾರ್ಮಿಕರ ಕೋರಿಕೆಯಂತೆ (ಫೋನ್‌ನಲ್ಲಿ) ಅಳಿಸಲಾಗಿದೆ. |
| `deleted_helper` | Deleted from the helper dashboard on {d}. | {d} న సహాయకుల డ్యాష్‌బోర్డ్ నుండి తొలగించబడింది. | {d} ರಂದು ಸಹಾಯಕರ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್‌ನಿಂದ ಅಳಿಸಲಾಗಿದೆ. |
| `deleted_sub` | Its line stays in the record book, with no names or numbers, so the receipt was real. | రికార్డ్ బుక్‌లో దీని లైన్ ఉంది, పేరు లేదా నంబర్ లేకుండా. అంటే రసీదు అసలైనదే. | ರೆಕಾರ್ಡ್ ಬುಕ್‌ನಲ್ಲಿ ಇದರ ಸಾಲು ಉಳಿದಿದೆ, ಹೆಸರು ಅಥವಾ ಸಂಖ್ಯೆ ಇಲ್ಲದೆ. ಅಂದರೆ ರಸೀದಿ ಅಸಲಿಯಾಗಿತ್ತು. |
| `missing` | This receipt is missing from the records, and nobody recorded deleting it. | ఈ రసీదు రికార్డుల్లో లేదు, తొలగించినట్లు ఏ లైనూ లేదు. | ಈ ರಸೀದಿ ದಾಖಲೆಗಳಲ್ಲಿ ಇಲ್ಲ, ಮತ್ತು ಅಳಿಸಿದ ಬಗ್ಗೆ ಯಾವುದೇ ಸಾಲು ಇಲ್ಲ. |
| `no_match` | This code does not match our records. | ఈ కోడ్ మా రికార్డులతో సరిపోలడం లేదు. | ಈ ಕೋಡ್ ನಮ್ಮ ದಾಖಲೆಗಳೊಂದಿಗೆ ಹೊಂದಿಕೆಯಾಗುತ್ತಿಲ್ಲ. |
| `no_match_sub` | Check that it was typed correctly. If it came from the QR code, the receipt may be fake or the records may have been rewritten. | సరిగ్గా టైప్ చేశారో చూడండి. QR నుండి వచ్చి ఉంటే, రసీదు నకిలీది కావచ్చు, లేదా రికార్డులు మార్చబడి ఉండవచ్చు. | ಸರಿಯಾಗಿ ಟೈಪ್ ಮಾಡಿದ್ದೀರಾ ನೋಡಿ. QR ನಿಂದ ಬಂದಿದ್ದರೆ, ರಸೀದಿ ನಕಲಿ ಇರಬಹುದು, ಅಥವಾ ದಾಖಲೆಗಳನ್ನು ಬದಲಾಯಿಸಿರಬಹುದು. |
| `lines_removed` | Lines were removed from the record book. | రికార్డ్ బుక్ నుండి లైన్లు తొలగించబడ్డాయి. | ರೆಕಾರ್ಡ್ ಬುಕ್‌ನಿಂದ ಸಾಲುಗಳನ್ನು ತೆಗೆಯಲಾಗಿದೆ. |
| `lines_removed_sub` | This receipt was line {n}, but the book now has only {m} lines. | ఈ రసీదు లైన్ {n} లో ఉంది, కానీ బుక్‌లో ఇప్పుడు {m} లైన్లే ఉన్నాయి. | ಈ ರಸೀದಿ ಸಾಲು {n} ರಲ್ಲಿತ್ತು, ಆದರೆ ಬುಕ್‌ನಲ್ಲಿ ಈಗ {m} ಸಾಲುಗಳು ಮಾತ್ರ ಇವೆ. |
| `ask` | Scan the QR code on the receipt with a phone camera, or type the fingerprint printed under it. | రసీదుపై ముద్రించిన QR కోడ్‌ను ఫోన్ కెమెరాతో స్కాన్ చేయండి, లేదా దాని కింద ముద్రించిన ఫింగర్‌ప్రింట్‌ను ఇక్కడ నమోదు చేయండి. | ರಸೀದಿಯ ಮೇಲೆ ಮುದ್ರಿಸಿದ QR ಕೋಡ್ ಅನ್ನು ಫೋನ್ ಕ್ಯಾಮೆರಾದಿಂದ ಸ್ಕ್ಯಾನ್ ಮಾಡಿ, ಅಥವಾ ಅದರ ಕೆಳಗೆ ಮುದ್ರಿಸಿದ ಫಿಂಗರ್‌ಪ್ರಿಂಟ್ ಅನ್ನು ಇಲ್ಲಿ ನಮೂದಿಸಿ. |
| `f_receipt` | Receipt | రసీదు నంబర్ | ರಸೀದಿ ಸಂಖ್ಯೆ |
| `f_code` | Fingerprint (16 or more characters) | ఫింగర్‌ప్రింట్ (16 లేదా అంతకంటే ఎక్కువ అక్షరాలు) | ಫಿಂಗರ್‌ಪ್ರಿಂಟ್ (16 ಅಥವಾ ಹೆಚ್ಚು ಅಕ್ಷರಗಳು) |
| `f_check` | Check | తనిఖీ చేయండి | ಪರಿಶೀಲಿಸಿ |
| `recorded` | Recorded | నమోదు | ದಾಖಲು |
| `start` | Work from | పని ఎప్పటి నుండి | ಕೆಲಸ ಯಾವಾಗಿನಿಂದ |
| `days` | Days | ఎన్ని రోజులు | ಎಷ್ಟು ದಿನ |
| `due` | Work due by | పని ఇవ్వాల్సిన చివరి తేదీ | ಕೆಲಸ ಕೊಡಬೇಕಾದ ಕೊನೆಯ ದಿನಾಂಕ |
| `state` | State | రాష్ట్రం | ರಾಜ್ಯ |
| `job_end` | Job card ends with | జాబ్ కార్డు చివరి భాగం | ಜಾಬ್ ಕಾರ್ಡ್‌ನ ಕೊನೆಯ ಭಾಗ |
| `people` | People | ఎంత మంది | ಎಷ್ಟು ಜನ |
| `line` | Line in the record book | రికార్డ్ బుక్‌లో లైన్ | ರೆಕಾರ್ಡ್ ಬುಕ್‌ನ ಸಾಲು |
| `incomplete` | Incomplete request (call cut short) | అసంపూర్ణ అభ్యర్థన (కాల్ మధ్యలో కట్ అయింది) | ಅಪೂರ್ಣ ಬೇಡಿಕೆ (ಕರೆ ಮಧ್ಯದಲ್ಲಿ ಕಡಿತಗೊಂಡಿತು) |
| `checks` | What was checked | ఏమేమి తనిఖీ చేశాం | ಏನೇನು ಪರಿಶೀಲಿಸಲಾಯಿತು |
| `c_details` | Receipt details and the caller's words | రసీదు వివరాలు, ఫోన్‌లో చెప్పిన మాటలు | ರಸೀದಿಯ ವಿವರಗಳು ಮತ್ತು ಫೋನ್‌ನಲ್ಲಿ ಹೇಳಿದ ಮಾತುಗಳು |
| `c_jobcard` | Job card photo | జాబ్ కార్డు ఫోటో | ಜಾಬ್ ಕಾರ್ಡ್ ಫೋಟೋ |
| `c_audio` | Call recording {n} | కాల్ రికార్డింగ్ {n} | ಕರೆ ರೆಕಾರ್ಡಿಂಗ್ {n} |
| `c_stamped` | Photo of the stamped copy | ముద్ర వేసిన కాపీ ఫోటో | ಮುದ್ರೆ ಹಾಕಿದ ಪ್ರತಿಯ ಫೋಟೋ |
| `c_checkin_yes` | Check-in call {d}: work given | తనిఖీ కాల్ {d}: పని దొరికింది | ಪರಿಶೀಲನಾ ಕರೆ {d}: ಕೆಲಸ ಸಿಕ್ಕಿತು |
| `c_checkin_no` | Check-in call {d}: no work yet | తనిఖీ కాల్ {d}: పని దొరకలేదు | ಪರಿಶೀಲನಾ ಕರೆ {d}: ಕೆಲಸ ಸಿಗಲಿಲ್ಲ |
| `c_complaint_yes` | Complaint check-in {d}: work or allowance given | ఫిర్యాదు తనిఖీ కాల్ {d}: పని లేదా భృతి దొరికింది | ದೂರಿನ ಪರಿಶೀಲನಾ ಕರೆ {d}: ಕೆಲಸ ಅಥವಾ ಭತ್ಯೆ ಸಿಕ್ಕಿತು |
| `c_complaint_no` | Complaint check-in {d}: nothing yet | ఫిర్యాదు తనిఖీ కాల్ {d}: ఇంకా ఏమీ రాలేదు | ದೂರಿನ ಪರಿಶೀಲನಾ ಕರೆ {d}: ಇನ್ನೂ ಏನೂ ಸಿಕ್ಕಿಲ್ಲ |
| `c_wages_yes` | Wages check-in {d}: paid | కూలి తనిఖీ కాల్ {d}: కూలి అందింది | ಕೂಲಿ ಪರಿಶೀಲನಾ ಕರೆ {d}: ಕೂಲಿ ಸಿಕ್ಕಿತು |
| `c_wages_no` | Wages check-in {d}: not paid yet | కూలి తనిఖీ కాల్ {d}: కూలి అందలేదు | ಕೂಲಿ ಪರಿಶೀಲನಾ ಕರೆ {d}: ಕೂಲಿ ಸಿಕ್ಕಿಲ್ಲ |
| `c_demo` |  (demo date) |  (డెమో తేదీ) |  (ಡೆಮೋ ದಿನಾಂಕ) |
| `c_case` | Complaint dates and steps | ఫిర్యాదు తేదీలు, దశలు | ದೂರಿನ ದಿನಾಂಕಗಳು ಮತ್ತು ಹಂತಗಳು |
| `c_checkin_extra` | A check-in answer added outside the app | యాప్ బయట చేర్చిన తనిఖీ సమాధానం | ಆ್ಯಪ್ ಹೊರಗೆ ಸೇರಿಸಿದ ಪರಿಶೀಲನಾ ಉತ್ತರ |
| `c_book_ok` | Record book: {m} lines, all linked | రికార్డ్ బుక్: {m} లైన్లు, అన్నీ అనుసంధానమై ఉన్నాయి | ರೆಕಾರ್ಡ್ ಬುಕ್: {m} ಸಾಲುಗಳು, ಎಲ್ಲವೂ ಜೋಡಣೆಯಾಗಿವೆ |
| `c_book_one` | Record book: 1 line | రికార్డ్ బుక్: 1 లైన్ | ರೆಕಾರ್ಡ್ ಬುಕ್: 1 ಸಾಲು |
| `fingerprint` | Fingerprint | ఫింగర్‌ప్రింట్ | ಫಿಂಗರ್‌ಪ್ರಿಂಟ್ |
| `c_book_bad` | Record book: changed at line {b} | రికార్డ్ బుక్: లైన్ {b} వద్ద మార్పు | ರೆಕಾರ್ಡ್ ಬುಕ್: ಸಾಲು {b} ರಲ್ಲಿ ಬದಲಾವಣೆ |
| `unchanged` | unchanged | మార్పు లేదు | ಬದಲಾವಣೆ ಇಲ್ಲ |
| `changed_mark` | changed | మార్చబడింది | ಬದಲಾಗಿದೆ |
| `how_title` | How this check works | ఈ తనిఖీ ఎలా పనిచేస్తుంది | ಈ ಪರಿಶೀಲನೆ ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ |
| `how` | When the receipt was made, the app took a fingerprint (SHA-256) of its details and wrote it as a new line in a record book. Each line also covers the line before it, like the pages of a bound register. If any detail, recording or older line is changed, the fingerprints stop matching. The QR code on the receipt carries the fingerprint of its own line. | రసీదు తయారైన వెంటనే యాప్ దాని వివరాల ఫింగర్‌ప్రింట్ (SHA-256) తీసుకుని, దాన్ని రికార్డ్ బుక్‌లో కొత్త లైన్‌గా రాసింది. ప్రతి లైన్ ముందటి లైన్‌ను కూడా లెక్కలోకి తీసుకుంటుంది, కుట్టిన రిజిస్టర్ పేజీల లాగా. ఏదైనా వివరం, రికార్డింగ్ లేదా పాత లైన్ మారితే, ఫింగర్‌ప్రింట్లు సరిపోలవు. మీ రసీదుపై ఉన్న QR కోడ్ మీ లైన్ ఫింగర్‌ప్రింట్‌ను కలిగి ఉంటుంది. | ರಸೀದಿ ತಯಾರಾದ ಕೂಡಲೇ ಆ್ಯಪ್ ಅದರ ವಿವರಗಳ ಫಿಂಗರ್‌ಪ್ರಿಂಟ್ (SHA-256) ತೆಗೆದುಕೊಂಡು, ಅದನ್ನು ರೆಕಾರ್ಡ್ ಬುಕ್‌ನಲ್ಲಿ ಹೊಸ ಸಾಲಾಗಿ ಬರೆಯಿತು. ಪ್ರತಿ ಸಾಲು ಹಿಂದಿನ ಸಾಲನ್ನೂ ಲೆಕ್ಕಕ್ಕೆ ತೆಗೆದುಕೊಳ್ಳುತ್ತದೆ, ಹೊಲಿದ ರಿಜಿಸ್ಟರ್‌ನ ಪುಟಗಳಂತೆ. ಯಾವುದೇ ವಿವರ, ರೆಕಾರ್ಡಿಂಗ್ ಅಥವಾ ಹಳೆಯ ಸಾಲು ಬದಲಾದರೆ, ಫಿಂಗರ್‌ಪ್ರಿಂಟ್‌ಗಳು ಹೊಂದಿಕೆಯಾಗುವುದಿಲ್ಲ. ನಿಮ್ಮ ರಸೀದಿಯ QR ಕೋಡ್ ನಿಮ್ಮ ಸಾಲಿನ ಫಿಂಗರ್‌ಪ್ರಿಂಟ್ ಹೊಂದಿದೆ. |
| `limits` | This shows whether something changed, not who changed it. This page shows no names, phone numbers or village. | ఈ తనిఖీ ఏదైనా మారిందా లేదా అని మాత్రమే చెబుతుంది; ఎవరు మార్చారో కాదు. | ಈ ಪರಿಶೀಲನೆ ಏನಾದರೂ ಬದಲಾಗಿದೆಯೇ ಎಂದು ಮಾತ್ರ ಹೇಳುತ್ತದೆ; ಯಾರು ಬದಲಾಯಿಸಿದರು ಎಂದು ಅಲ್ಲ. |
| `too_many` | Too many checks. Try again in a minute. | చాలా ఎక్కువ తనిఖీలు. ఒక నిమిషం తర్వాత మళ్ళీ ప్రయత్నించండి. | ತುಂಬಾ ಪರಿಶೀಲನೆಗಳು. ಒಂದು ನಿಮಿಷದ ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ. |

## 9. The drafted letters (complaint, district level, appeal, wage claim)

Every letter is printed as a DRAFT for the union to check. Printed text, so the Hindi source is given.

| Text | हिंदी (source) | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|
| `draft` | मसौदा — भेजने से पहले यूनियन या किसी जानकार से जाँच करवाएँ · DRAFT, check before sending | ముసాయిదా — పంపే ముందు సంఘం లేదా తెలిసిన వారితో తనిఖీ చేయించండి · DRAFT, check before sending | ಕರಡು — ಕಳುಹಿಸುವ ಮೊದಲು ಸಂಘ ಅಥವಾ ತಿಳಿದವರಿಂದ ಪರಿಶೀಲಿಸಿ · DRAFT, check before sending |
| `demo` | डेमो: यह चिट्ठी {date} की तारीख़ मानकर बनाई गई है (असल तारीख़ नहीं)। | డెమో: ఈ లేఖ {date} తేదీగా భావించి తయారైంది (అసలు తేదీ కాదు). | ಡೆಮೋ: ಈ ಪತ್ರವನ್ನು {date} ದಿನಾಂಕ ಎಂದು ಭಾವಿಸಿ ತಯಾರಿಸಲಾಗಿದೆ (ನಿಜವಾದ ದಿನಾಂಕ ಅಲ್ಲ). |
| `via` | द्वारा: {union} | ద్వారా: {union} | ಮೂಲಕ: {union} |
| `date` | तारीख़: {date} | తేదీ: {date} | ದಿನಾಂಕ: {date} |
| `requests` | अनुरोध | అభ్యర్థనలు | ಮನವಿಗಳು |
| `law` | क़ानून क्या कहता है (VB-G RAM G अधिनियम, 2025; शिकायत निवारण नियम, 2026) | చట్టం ఏమి చెబుతోంది (VB-G RAM G చట్టం, 2025; ఫిర్యాదుల పరిష్కార నియమాలు, 2026) | ಕಾನೂನು ಏನು ಹೇಳುತ್ತದೆ (VB-G RAM G ಕಾಯ್ದೆ, 2025; ಕುಂದುಕೊರತೆ ಪರಿಹಾರ ನಿಯಮಗಳು, 2026) |
| `sign` | शिकायतकर्ता के हस्ताक्षर / अँगूठे का निशान | ఫిర్యాదుదారు సంతకం / వేలిముద్ర | ದೂರುದಾರರ ಸಹಿ / ಹೆಬ್ಬೆರಳಿನ ಗುರುತು |
| `ack` | पावती: पंजीकरण नंबर, तारीख़ और मोहर | రసీదు: నమోదు నంబర్, తేదీ, ముద్ర | ಸ್ವೀಕೃತಿ: ನೋಂದಣಿ ಸಂಖ್ಯೆ, ದಿನಾಂಕ ಮತ್ತು ಮುದ್ರೆ |
| `receipt_row` | {rid}, दर्ज {recorded} | {rid}, నమోదు {recorded} | {rid}, ದಾಖಲು {recorded} |
| `rows.receipt` | माँग की रसीद | అభ్యర్థన రసీదు | ಬೇಡಿಕೆಯ ರಸೀದಿ |
| `rows.filed` | शिकायत दी गई | ఫిర్యాదు ఇచ్చిన తేదీ | ದೂರು ನೀಡಿದ ದಿನಾಂಕ |
| `rows.reg_no` | पंजीकरण नंबर | నమోదు నంబర్ | ನೋಂದಣಿ ಸಂಖ್ಯೆ |
| `rows.enquiry_by` | जाँच की आख़िरी तारीख़ (7 कामकाजी दिन) | విచారణకు చివరి తేదీ (7 పని దినాలు) | ವಿಚಾರಣೆಯ ಕೊನೆಯ ದಿನಾಂಕ (7 ಕೆಲಸದ ದಿನಗಳು) |
| `rows.resolve_by` | हल की आख़िरी तारीख़ (15 दिन) | పరిష్కారానికి చివరి తేదీ (15 రోజులు) | ಪರಿಹಾರದ ಕೊನೆಯ ದಿನಾಂಕ (15 ದಿನಗಳು) |
| `rows.checks` | जाँच कॉल | తనిఖీ కాల్స్ | ಪರಿಶೀಲನಾ ಕರೆಗಳು |
| `rows.order_on` | आदेश की तारीख़ | ఉత్తర్వు తేదీ | ಆದೇಶದ ದಿನಾಂಕ |
| `rows.appeal_by` | अपील की आख़िरी तारीख़ (45 दिन) | అప్పీల్‌కు చివరి తేదీ (45 రోజులు) | ಮೇಲ್ಮನವಿಯ ಕೊನೆಯ ದಿನಾಂಕ (45 ದಿನಗಳು) |
| `rows.worked` | काम के दिन | పని రోజులు | ಕೆಲಸದ ದಿನಗಳು |
| `rows.rate` | मज़दूरी दर | కూలి రేటు | ಕೂಲಿ ದರ |
| `rows.unpaid` | बकाया मज़दूरी (अनुमान) | బాకీ కూలి (అంచనా) | ಬಾಕಿ ಕೂಲಿ (ಅಂದಾಜು) |
| `rows.closed` | मस्टर रोल बंद | మస్టర్ రోల్ ముగిసిన తేదీ | ಮಸ್ಟರ್ ರೋಲ್ ಮುಗಿದ ದಿನಾಂಕ |
| `rows.wages_due` | मज़दूरी की आख़िरी तारीख़ | కూలి చెల్లించాల్సిన చివరి తేదీ | ಕೂಲಿ ಪಾವತಿಯ ಕೊನೆಯ ದಿನಾಂಕ |
| `rows.late` | 16वें दिन के बाद देरी | 16వ రోజు తర్వాత ఆలస్యం | 16ನೇ ದಿನದ ನಂತರದ ತಡ |
| `rows.comp` | मुआवज़ा अब तक (अनुमान) | ఇప్పటివరకు పరిహారం (అంచనా) | ಇಲ್ಲಿಯವರೆಗಿನ ಪರಿಹಾರ (ಅಂದಾಜು) |
| `no_work_on` | {t}: काम नहीं मिला | {t}: పని దొరకలేదు | {t}: ಕೆಲಸ ಸಿಗಲಿಲ್ಲ |
| `not_given` | ____ (यूनियन भरे) | ____ (సంఘం నింపాలి) | ____ (ಸಂಘ ತುಂಬಬೇಕು) |
| `reg_part` |  (पंजीकरण नंबर {reg_no}) |  (నమోదు నంబర్ {reg_no}) |  (ನೋಂದಣಿ ಸಂಖ್ಯೆ {reg_no}) |
| `rate_val` | {rate} रुपये/दिन (अधिसूचना 30 जून 2026 से; जाँच लें) | {rate} రూపాయలు/రోజు (30 జూన్ 2026 నోటిఫికేషన్; తనిఖీ చేయండి) | {rate} ರೂಪಾಯಿ/ದಿನ (30 ಜೂನ್ 2026 ಅಧಿಸೂಚನೆ; ಪರಿಶೀಲಿಸಿ) |
| `money` | {amount} रुपये | {amount} రూపాయలు | {amount} ರೂಪಾಯಿ |
| `comp_val` | {amount} रुपये ({days} दिन × {per_day} रुपये/दिन) | {amount} రూపాయలు ({days} రోజులు × {per_day} రూపాయలు/రోజు) | {amount} ರೂಪಾಯಿ ({days} ದಿನ × {per_day} ರೂಪಾಯಿ/ದಿನ) |
| `days_val` | {n} दिन | {n} రోజులు | {n} ದಿನ |
| `estimated` |  (अनुमानित तारीख़) |  (అంచనా తేదీ) |  (ಅಂದಾಜು ದಿನಾಂಕ) |
| `footer` | यह मसौदा 'काम की रसीद' प्रोटोटाइप से बना है। | ఈ ముసాయిదా 'కామ్ కీ రసీద్' ప్రోటోటైప్ ద్వారా తయారైంది. | ಈ ಕರಡನ್ನು 'ಕಾಮ್ ಕೀ ರಸೀದ್' ಪ್ರೋಟೋಟೈಪ್‌ನಿಂದ ತಯಾರಿಸಲಾಗಿದೆ. |
| `annex` | संलग्न (रसीद {rid}): क़ानून क्या कहता है, और मूल रसीद की जाँच | జతపరచినవి (రసీదు {rid}): చట్టం ఏమి చెబుతోంది, అసలు రసీదు తనిఖీ | ಲಗತ್ತು (ರಸೀದಿ {rid}): ಕಾನೂನು ಏನು ಹೇಳುತ್ತದೆ, ಮತ್ತು ಮೂಲ ರಸೀದಿಯ ಪರಿಶೀಲನೆ |
| `grievance.to` | सेवा में,<br>प्रखंड कार्यक्रम पदाधिकारी (कार्यक्रम अधिकारी) | గౌరవనీయులైన,<br>కార్యక్రమ అధికారి (బ్లాక్/మండలం) | ಇವರಿಗೆ,<br>ಕಾರ್ಯಕ್ರಮ ಅಧಿಕಾರಿ (ತಾಲೂಕು/ಬ್ಲಾಕ್) |
| `grievance.title` | शिकायत: माँग के 15 दिन में काम नहीं मिला | ఫిర్యాదు: అభ్యర్థన చేసిన 15 రోజుల్లో పని దొరకలేదు | ದೂರು: ಬೇಡಿಕೆಯ 15 ದಿನಗಳಲ್ಲಿ ಕೆಲಸ ಸಿಗಲಿಲ್ಲ |
| `grievance.subject` | विषय: रसीद {rid} की काम की माँग पर तय समय में काम न मिलना और बेरोज़गारी भत्ता | విషయం: రసీదు {rid} పని అభ్యర్థనపై గడువులో పని దొరకకపోవడం మరియు నిరుద్యోగ భృతి | ವಿಷಯ: ರಸೀದಿ {rid} ರ ಕೆಲಸದ ಬೇಡಿಕೆಗೆ ನಿಗದಿತ ಸಮಯದಲ್ಲಿ ಕೆಲಸ ಸಿಗದಿರುವುದು ಮತ್ತು ನಿರುದ್ಯೋಗ ಭತ್ಯೆ |
| `grievance.body` | हमने {recorded} को रोज़गार गारंटी के तहत काम की माँग दर्ज की थी (रसीद नंबर {rid})। {due} तक हमें काम नहीं मिला।{checkin} | మేము {recorded} న ఉపాధి హామీ కింద పని కోసం అభ్యర్థన నమోదు చేశాం (రసీదు నంబర్ {rid}). {due} వరకు మాకు పని దొరకలేదు.{checkin} | ನಾವು {recorded} ರಂದು ಉದ್ಯೋಗ ಖಾತರಿ ಅಡಿಯಲ್ಲಿ ಕೆಲಸದ ಬೇಡಿಕೆ ದಾಖಲಿಸಿದ್ದೆವು (ರಸೀದಿ ಸಂಖ್ಯೆ {rid}). {due} ವರೆಗೆ ನಮಗೆ ಕೆಲಸ ಸಿಗಲಿಲ್ಲ.{checkin} |
| `grievance.checkin` |  {t} की जाँच कॉल में भी हमने बताया कि काम नहीं मिला। |  {t} నాటి తనిఖీ కాల్‌లో కూడా పని దొరకలేదని చెప్పాం. |  {t} ರ ಪರಿಶೀಲನಾ ಕರೆಯಲ್ಲೂ ಕೆಲಸ ಸಿಗಲಿಲ್ಲ ಎಂದು ತಿಳಿಸಿದ್ದೇವೆ. |
| `grievance.requests` | ['हमें जल्द से जल्द काम दिया जाए।', 'धारा 11 के तहत बेरोज़गारी भत्ता दिया जाए। यह देय होने के 15 दिन के अंदर, यानी {allowance_by} तक, दिया जाना चाहिए।', 'इस शिकायत की पावती पंजीकरण नंबर और तारीख़ के साथ दी जाए।', 'जाँच और निपटारा सात कामकाजी दिनों में ({enquiry_by} तक) और हल पंद्रह दिनों में ({resolve_by} तक) हो।'] | ['మాకు వీలైనంత త్వరగా పని ఇవ్వాలి.', 'సెక్షన్ 11 ప్రకారం నిరుద్యోగ భృతి ఇవ్వాలి. ఇది చెల్లించాల్సిన తేదీ నుండి 15 రోజుల్లో, అంటే {allowance_by} లోపు, ఇవ్వాలి.', 'ఈ ఫిర్యాదుకు నమోదు నంబర్, తేదీతో రసీదు ఇవ్వాలి.', 'విచారణ, నిర్ణయం ఏడు పని దినాల్లో ({enquiry_by} లోపు), పరిష్కారం పదిహేను రోజుల్లో ({resolve_by} లోపు) జరగాలి.'] | ['ನಮಗೆ ಆದಷ್ಟು ಬೇಗ ಕೆಲಸ ನೀಡಬೇಕು.', 'ಸೆಕ್ಷನ್ 11 ರ ಪ್ರಕಾರ ನಿರುದ್ಯೋಗ ಭತ್ಯೆ ನೀಡಬೇಕು. ಇದನ್ನು ಪಾವತಿಸಬೇಕಾದ 15 ದಿನಗಳಲ್ಲಿ, ಅಂದರೆ {allowance_by} ಒಳಗೆ, ನೀಡಬೇಕು.', 'ಈ ದೂರಿಗೆ ನೋಂದಣಿ ಸಂಖ್ಯೆ ಮತ್ತು ದಿನಾಂಕದೊಂದಿಗೆ ಸ್ವೀಕೃತಿ ನೀಡಬೇಕು.', 'ವಿಚಾರಣೆ ಮತ್ತು ತೀರ್ಮಾನ ಏಳು ಕೆಲಸದ ದಿನಗಳಲ್ಲಿ ({enquiry_by} ಒಳಗೆ), ಪರಿಹಾರ ಹದಿನೈದು ದಿನಗಳಲ್ಲಿ ({resolve_by} ಒಳಗೆ) ಆಗಬೇಕು.'] |
| `grievance.law` | ['अनुसूची II, पैरा 2: हर माँग दर्ज हो और तारीख़ वाली रसीद मिले; माँग मौखिक भी हो सकती है।', 'धारा 11(1), 11(2): 15 दिन में (या माँगी गई तारीख़ से) काम न मिले तो बेरोज़गारी भत्ता; पहले 30 दिन मज़दूरी दर का कम से कम एक-चौथाई, उसके बाद कम से कम आधा। धारा 11(5): भत्ता देय होने के 15 दिन में।', 'अनुसूची II, पैरा 11; अनुसूची I, पैरा 28(c), (d), (l): शिकायत मौखिक या लिखित; जाँच 7 कामकाजी दिन में, हल 15 दिन में, नहीं तो अपने-आप ऊपर के स्तर पर।'] | ['షెడ్యూల్ II, పేరా 2: ప్రతి అభ్యర్థన నమోదు కావాలి, తేదీతో రసీదు ఇవ్వాలి; అభ్యర్థన మౌఖికంగా కూడా చేయవచ్చు.', 'సెక్షన్ 11(1), 11(2): 15 రోజుల్లో (లేదా అడిగిన తేదీ నుండి) పని దొరకకపోతే నిరుద్యోగ భృతి; మొదటి 30 రోజులు కూలి రేటులో కనీసం నాలుగో వంతు, ఆ తర్వాత కనీసం సగం. సెక్షన్ 11(5): భృతి చెల్లించాల్సిన తేదీ నుండి 15 రోజుల్లో.', 'షెడ్యూల్ II, పేరా 11; షెడ్యూల్ I, పేరా 28(c), (d), (l): ఫిర్యాదు మౌఖికంగా లేదా రాతపూర్వకంగా; విచారణ 7 పని దినాల్లో, పరిష్కారం 15 రోజుల్లో, లేకపోతే దానంతట అదే పై స్థాయికి.'] | ['ಅನುಸೂಚಿ II, ಪ್ಯಾರಾ 2: ಪ್ರತಿ ಬೇಡಿಕೆ ದಾಖಲಾಗಬೇಕು ಮತ್ತು ದಿನಾಂಕವಿರುವ ರಸೀದಿ ಸಿಗಬೇಕು; ಬೇಡಿಕೆಯನ್ನು ಬಾಯಿಮಾತಿನಲ್ಲೂ ಮಾಡಬಹುದು.', 'ಸೆಕ್ಷನ್ 11(1), 11(2): 15 ದಿನಗಳಲ್ಲಿ (ಅಥವಾ ಕೇಳಿದ ದಿನಾಂಕದಿಂದ) ಕೆಲಸ ಸಿಗದಿದ್ದರೆ ನಿರುದ್ಯೋಗ ಭತ್ಯೆ; ಮೊದಲ 30 ದಿನ ಕೂಲಿ ದರದ ಕನಿಷ್ಠ ಕಾಲು ಭಾಗ, ನಂತರ ಕನಿಷ್ಠ ಅರ್ಧ. ಸೆಕ್ಷನ್ 11(5): ಭತ್ಯೆ ಪಾವತಿಸಬೇಕಾದ 15 ದಿನಗಳಲ್ಲಿ.', 'ಅನುಸೂಚಿ II, ಪ್ಯಾರಾ 11; ಅನುಸೂಚಿ I, ಪ್ಯಾರಾ 28(c), (d), (l): ದೂರು ಬಾಯಿಮಾತಿನಲ್ಲಿ ಅಥವಾ ಲಿಖಿತವಾಗಿ; ವಿಚಾರಣೆ 7 ಕೆಲಸದ ದಿನಗಳಲ್ಲಿ, ಪರಿಹಾರ 15 ದಿನಗಳಲ್ಲಿ, ಇಲ್ಲದಿದ್ದರೆ ತಾನಾಗಿಯೇ ಮೇಲಿನ ಮಟ್ಟಕ್ಕೆ.'] |
| `escalation.to` | सेवा में,<br>ज़िला कार्यक्रम समन्वयक | గౌరవనీయులైన,<br>జిల్లా కార్యక్రమ సమన్వయకర్త | ಇವರಿಗೆ,<br>ಜಿಲ್ಲಾ ಕಾರ್ಯಕ್ರಮ ಸಂಯೋಜಕರು |
| `escalation.cc` | प्रतिलिपि: ज़िला लोकपाल | ప్రతి: జిల్లా అంబుడ్స్‌పర్సన్ | ಪ್ರತಿ: ಜಿಲ್ಲಾ ಒಂಬುಡ್ಸ್‌ಪರ್ಸನ್ |
| `escalation.title` | 15 दिन में हल नहीं हुई शिकायत: ज़िला स्तर पर | 15 రోజుల్లో పరిష్కారం కాని ఫిర్యాదు: జిల్లా స్థాయికి | 15 ದಿನಗಳಲ್ಲಿ ಪರಿಹಾರವಾಗದ ದೂರು: ಜಿಲ್ಲಾ ಮಟ್ಟಕ್ಕೆ |
| `escalation.subject` | विषय: {filed} को दी गई शिकायत{reg_part} का 15 दिन में हल न होना | విషయం: {filed} న ఇచ్చిన ఫిర్యాదు{reg_part} 15 రోజుల్లో పరిష్కారం కాకపోవడం | ವಿಷಯ: {filed} ರಂದು ನೀಡಿದ ದೂರು{reg_part} 15 ದಿನಗಳಲ್ಲಿ ಪರಿಹಾರವಾಗದಿರುವುದು |
| `escalation.body` | हमने {recorded} को काम की माँग दर्ज की थी (रसीद नंबर {rid})। {due} तक काम नहीं मिला। {filed} को प्रखंड कार्यक्रम पदाधिकारी के पास शिकायत दी गई। {resolve_by} तक, यानी 15 दिन में, न काम मिला न बेरोज़गारी भत्ता। | మేము {recorded} న పని కోసం అభ్యర్థన నమోదు చేశాం (రసీదు నంబర్ {rid}). {due} వరకు పని దొరకలేదు. {filed} న కార్యక్రమ అధికారికి ఫిర్యాదు ఇచ్చాం. {resolve_by} వరకు, అంటే 15 రోజుల్లో, పని గానీ నిరుద్యోగ భృతి గానీ రాలేదు. | ನಾವು {recorded} ರಂದು ಕೆಲಸದ ಬೇಡಿಕೆ ದಾಖಲಿಸಿದ್ದೆವು (ರಸೀದಿ ಸಂಖ್ಯೆ {rid}). {due} ವರೆಗೆ ಕೆಲಸ ಸಿಗಲಿಲ್ಲ. {filed} ರಂದು ಕಾರ್ಯಕ್ರಮ ಅಧಿಕಾರಿಗೆ ದೂರು ನೀಡಲಾಯಿತು. {resolve_by} ವರೆಗೆ, ಅಂದರೆ 15 ದಿನಗಳಲ್ಲಿ, ಕೆಲಸವೂ ಸಿಗಲಿಲ್ಲ, ನಿರುದ್ಯೋಗ ಭತ್ಯೆಯೂ ಸಿಗಲಿಲ್ಲ. |
| `escalation.requests` | ['अनुसूची I, पैरा 28(l) के अनुसार 15 दिन में हल न हुई शिकायत अपने-आप ऊपर के स्तर पर आती है। कृपया इस पर कार्रवाई करें।', 'हमें काम और धारा 11 के तहत बेरोज़गारी भत्ता दिलाया जाए।', 'इस चिट्ठी की पावती तारीख़ के साथ दी जाए।'] | ['షెడ్యూల్ I, పేరా 28(l) ప్రకారం 15 రోజుల్లో పరిష్కారం కాని ఫిర్యాదు దానంతట అదే పై స్థాయికి వస్తుంది. దయచేసి దీనిపై చర్య తీసుకోండి.', 'మాకు పని, సెక్షన్ 11 ప్రకారం నిరుద్యోగ భృతి ఇప్పించాలి.', 'ఈ లేఖకు తేదీతో రసీదు ఇవ్వాలి.'] | ['ಅನುಸೂಚಿ I, ಪ್ಯಾರಾ 28(l) ಪ್ರಕಾರ 15 ದಿನಗಳಲ್ಲಿ ಪರಿಹಾರವಾಗದ ದೂರು ತಾನಾಗಿಯೇ ಮೇಲಿನ ಮಟ್ಟಕ್ಕೆ ಬರುತ್ತದೆ. ದಯವಿಟ್ಟು ಈ ಬಗ್ಗೆ ಕ್ರಮ ಕೈಗೊಳ್ಳಿ.', 'ನಮಗೆ ಕೆಲಸ ಮತ್ತು ಸೆಕ್ಷನ್ 11 ರ ಪ್ರಕಾರ ನಿರುದ್ಯೋಗ ಭತ್ಯೆ ಕೊಡಿಸಬೇಕು.', 'ಈ ಪತ್ರಕ್ಕೆ ದಿನಾಂಕದೊಂದಿಗೆ ಸ್ವೀಕೃತಿ ನೀಡಬೇಕು.'] |
| `escalation.law` | ['अनुसूची I, पैरा 28(c), (d): जाँच और निपटारा 7 कामकाजी दिन में, हल 15 दिन में।', 'अनुसूची I, पैरा 28(l): 15 दिन में हल न हो तो शिकायत अपने-आप अगले ऊँचे स्तर पर।', 'अनुसूची I, पैरा 29: हर ज़िले के लोकपाल शिकायतें सुनते हैं।'] | ['షెడ్యూల్ I, పేరా 28(c), (d): విచారణ, నిర్ణయం 7 పని దినాల్లో, పరిష్కారం 15 రోజుల్లో.', 'షెడ్యూల్ I, పేరా 28(l): 15 రోజుల్లో పరిష్కారం కాకపోతే ఫిర్యాదు దానంతట అదే తదుపరి పై స్థాయికి.', 'షెడ్యూల్ I, పేరా 29: ప్రతి జిల్లా అంబుడ్స్\u200cపర్సన్ ఫిర్యాదులను వింటారు.'] | ['ಅನುಸೂಚಿ I, ಪ್ಯಾರಾ 28(c), (d): ವಿಚಾರಣೆ ಮತ್ತು ತೀರ್ಮಾನ 7 ಕೆಲಸದ ದಿನಗಳಲ್ಲಿ, ಪರಿಹಾರ 15 ದಿನಗಳಲ್ಲಿ.', 'ಅನುಸೂಚಿ I, ಪ್ಯಾರಾ 28(l): 15 ದಿನಗಳಲ್ಲಿ ಪರಿಹಾರವಾಗದಿದ್ದರೆ ದೂರು ತಾನಾಗಿಯೇ ಮುಂದಿನ ಮೇಲಿನ ಮಟ್ಟಕ್ಕೆ.', 'ಅನುಸೂಚಿ I, ಪ್ಯಾರಾ 29: ಪ್ರತಿ ಜಿಲ್ಲೆಯ ಒಂಬುಡ್ಸ್\u200cಪರ್ಸನ್ ದೂರುಗಳನ್ನು ಆಲಿಸುತ್ತಾರೆ.'] |
| `appeal.to` | सेवा में,<br>ज़िला कार्यक्रम समन्वयक (अपील) | గౌరవనీయులైన,<br>జిల్లా కార్యక్రమ సమన్వయకర్త (అప్పీల్) | ಇವರಿಗೆ,<br>ಜಿಲ್ಲಾ ಕಾರ್ಯಕ್ರಮ ಸಂಯೋಜಕರು (ಮೇಲ್ಮನವಿ) |
| `appeal.title` | अपील: {order_on} के आदेश के ख़िलाफ़ | అప్పీల్: {order_on} నాటి ఉత్తర్వుకు వ్యతిరేకంగా | ಮೇಲ್ಮನವಿ: {order_on} ರ ಆದೇಶದ ವಿರುದ್ಧ |
| `appeal.subject` | विषय: रसीद {rid} से जुड़ी शिकायत पर {order_on} के आदेश के ख़िलाफ़ अपील | విషయం: రసీదు {rid} కి సంబంధించిన ఫిర్యాదుపై {order_on} నాటి ఉత్తర్వుకు వ్యతిరేకంగా అప్పీల్ | ವಿಷಯ: ರಸೀದಿ {rid} ಗೆ ಸಂಬಂಧಿಸಿದ ದೂರಿನ ಮೇಲೆ {order_on} ರ ಆದೇಶದ ವಿರುದ್ಧ ಮೇಲ್ಮನವಿ |
| `appeal.body` | हमने {recorded} को काम की माँग दर्ज की थी (रसीद नंबर {rid}) और {filed} को शिकायत दी थी। उस पर {order_on} को आदेश हुआ। हम उस आदेश से संतुष्ट नहीं हैं। | మేము {recorded} న పని కోసం అభ్యర్థన నమోదు చేశాం (రసీదు నంబర్ {rid}), {filed} న ఫిర్యాదు ఇచ్చాం. దానిపై {order_on} న ఉత్తర్వు వచ్చింది. ఆ ఉత్తర్వుతో మేము సంతృప్తిగా లేము. | ನಾವು {recorded} ರಂದು ಕೆಲಸದ ಬೇಡಿಕೆ ದಾಖಲಿಸಿದ್ದೆವು (ರಸೀದಿ ಸಂಖ್ಯೆ {rid}) ಮತ್ತು {filed} ರಂದು ದೂರು ನೀಡಿದ್ದೆವು. ಅದರ ಮೇಲೆ {order_on} ರಂದು ಆದೇಶ ಬಂದಿತು. ಆ ಆದೇಶದಿಂದ ನಮಗೆ ತೃಪ್ತಿ ಇಲ್ಲ. |
| `appeal.requests` | ['आदेश पर दोबारा विचार कर हमें काम और बेरोज़गारी भत्ता दिलाया जाए।', 'अपील पर 30 दिन के अंदर फ़ैसला किया जाए।', 'अपील के कारण: ______________________________________________'] | ['ఉత్తర్వును పునఃపరిశీలించి మాకు పని, నిరుద్యోగ భృతి ఇప్పించాలి.', 'అప్పీల్\u200cపై 30 రోజుల్లో నిర్ణయం తీసుకోవాలి.', 'అప్పీల్\u200cకు కారణాలు: ______________________________________________'] | ['ಆದೇಶವನ್ನು ಮರುಪರಿಶೀಲಿಸಿ ನಮಗೆ ಕೆಲಸ ಮತ್ತು ನಿರುದ್ಯೋಗ ಭತ್ಯೆ ಕೊಡಿಸಬೇಕು.', 'ಮೇಲ್ಮನವಿಯ ಮೇಲೆ 30 ದಿನಗಳಲ್ಲಿ ತೀರ್ಮಾನ ಆಗಬೇಕು.', 'ಮೇಲ್ಮನವಿಯ ಕಾರಣಗಳು: ______________________________________________'] |
| `appeal.law` | ['अनुसूची I, पैरा 28(i): प्रखंड कार्यक्रम पदाधिकारी के आदेश पर अपील ज़िला कार्यक्रम समन्वयक के पास।', 'अनुसूची I, पैरा 28(j), (k): अपील आदेश के 45 दिन के अंदर ({appeal_by} तक); निपटारा 30 दिन में।', 'अनुसूची I, पैरा 29: ज़िला लोकपाल के पास भी शिकायत की जा सकती है।'] | ['షెడ్యూల్ I, పేరా 28(i): కార్యక్రమ అధికారి ఉత్తర్వుపై అప్పీల్ జిల్లా కార్యక్రమ సమన్వయకర్తకు.', 'షెడ్యూల్ I, పేరా 28(j), (k): అప్పీల్ ఉత్తర్వు నుండి 45 రోజుల్లో ({appeal_by} లోపు); నిర్ణయం 30 రోజుల్లో.', 'షెడ్యూల్ I, పేరా 29: జిల్లా అంబుడ్స్\u200cపర్సన్\u200cకు కూడా ఫిర్యాదు చేయవచ్చు.'] | ['ಅನುಸೂಚಿ I, ಪ್ಯಾರಾ 28(i): ಕಾರ್ಯಕ್ರಮ ಅಧಿಕಾರಿಯ ಆದೇಶದ ವಿರುದ್ಧ ಮೇಲ್ಮನವಿ ಜಿಲ್ಲಾ ಕಾರ್ಯಕ್ರಮ ಸಂಯೋಜಕರಿಗೆ.', 'ಅನುಸೂಚಿ I, ಪ್ಯಾರಾ 28(j), (k): ಮೇಲ್ಮನವಿ ಆದೇಶದ 45 ದಿನಗಳಲ್ಲಿ ({appeal_by} ಒಳಗೆ); ತೀರ್ಮಾನ 30 ದಿನಗಳಲ್ಲಿ.', 'ಅನುಸೂಚಿ I, ಪ್ಯಾರಾ 29: ಜಿಲ್ಲಾ ಒಂಬುಡ್ಸ್\u200cಪರ್ಸನ್\u200cಗೂ ದೂರು ನೀಡಬಹುದು.'] |
| `appeal.note` | आदेश की कॉपी साथ लगाएँ। | ఉత్తర్వు కాపీని జతచేయండి. | ಆದೇಶದ ಪ್ರತಿಯನ್ನು ಲಗತ್ತಿಸಿ. |
| `wages.to` | सेवा में,<br>प्रखंड कार्यक्रम पदाधिकारी (कार्यक्रम अधिकारी) | గౌరవనీయులైన,<br>కార్యక్రమ అధికారి (బ్లాక్/మండలం) | ಇವರಿಗೆ,<br>ಕಾರ್ಯಕ್ರಮ ಅಧಿಕಾರಿ (ತಾಲೂಕು/ಬ್ಲಾಕ್) |
| `wages.title` | मज़दूरी में देरी: मुआवज़े का दावा | కూలి ఆలస్యం: పరిహారం కోసం క్లెయిమ్ | ಕೂಲಿ ತಡ: ಪರಿಹಾರಕ್ಕಾಗಿ ಕ್ಲೈಮ್ |
| `wages.subject` | विषय: रसीद {rid} के काम की मज़दूरी में देरी और अनुसूची II, पैरा 6(1) के तहत मुआवज़ा | విషయం: రసీదు {rid} పని కూలి ఆలస్యం మరియు షెడ్యూల్ II, పేరా 6(1) ప్రకారం పరిహారం | ವಿಷಯ: ರಸೀದಿ {rid} ರ ಕೆಲಸದ ಕೂಲಿ ತಡ ಮತ್ತು ಅನುಸೂಚಿ II, ಪ್ಯಾರಾ 6(1) ರ ಪ್ರಕಾರ ಪರಿಹಾರ |
| `wages.body` | हमें रसीद नंबर {rid} की माँग पर {worked} दिन काम मिला। मस्टर रोल {closed} को बंद हुआ{est}। मज़दूरी {wages_due} तक मिलनी चाहिए थी, पर {today} तक नहीं मिली। | రసీదు నంబర్ {rid} అభ్యర్థనపై మాకు {worked} రోజులు పని దొరికింది. మస్టర్ రోల్ {closed} న ముగిసింది{est}. కూలి {wages_due} లోపు అందాలి, కానీ {today} వరకు అందలేదు. | ರಸೀದಿ ಸಂಖ್ಯೆ {rid} ರ ಬೇಡಿಕೆಯ ಮೇಲೆ ನಮಗೆ {worked} ದಿನ ಕೆಲಸ ಸಿಕ್ಕಿತು. ಮಸ್ಟರ್ ರೋಲ್ {closed} ರಂದು ಮುಗಿಯಿತು{est}. ಕೂಲಿ {wages_due} ಒಳಗೆ ಸಿಗಬೇಕಿತ್ತು, ಆದರೆ {today} ವರೆಗೆ ಸಿಕ್ಕಿಲ್ಲ. |
| `wages.requests` | ['बकाया मज़दूरी का भुगतान तुरंत किया जाए।', 'सोलहवें दिन के बाद ({comp_from} से) हर दिन की देरी के लिए बकाया मज़दूरी का 0.05% मुआवज़ा दिया जाए।', 'इस चिट्ठी की पावती तारीख़ के साथ दी जाए।'] | ['బాకీ కూలి వెంటనే చెల్లించాలి.', 'పదహారో రోజు తర్వాత ({comp_from} నుండి) ప్రతి రోజు ఆలస్యానికి బాకీ కూలిలో 0.05% పరిహారం ఇవ్వాలి.', 'ఈ లేఖకు తేదీతో రసీదు ఇవ్వాలి.'] | ['ಬಾಕಿ ಕೂಲಿಯನ್ನು ತಕ್ಷಣ ಪಾವತಿಸಬೇಕು.', 'ಹದಿನಾರನೇ ದಿನದ ನಂತರ ({comp_from} ರಿಂದ) ಪ್ರತಿ ದಿನದ ತಡಕ್ಕೆ ಬಾಕಿ ಕೂಲಿಯ 0.05% ಪರಿಹಾರ ನೀಡಬೇಕು.', 'ಈ ಪತ್ರಕ್ಕೆ ದಿನಾಂಕದೊಂದಿಗೆ ಸ್ವೀಕೃತಿ ನೀಡಬೇಕು.'] |
| `wages.law` | ['अनुसूची II, पैरा 6(1): मज़दूरी मस्टर रोल बंद होने के 15 दिन में; 16वें दिन के बाद हर दिन की देरी पर बकाया मज़दूरी का 0.05% मुआवज़ा।'] | ['షెడ్యూల్ II, పేరా 6(1): మస్టర్ రోల్ ముగిసిన 15 రోజుల్లో కూలి; 16వ రోజు తర్వాత ప్రతి రోజు ఆలస్యానికి బాకీ కూలిలో 0.05% పరిహారం.'] | ['ಅನುಸೂಚಿ II, ಪ್ಯಾರಾ 6(1): ಮಸ್ಟರ್ ರೋಲ್ ಮುಗಿದ 15 ದಿನಗಳಲ್ಲಿ ಕೂಲಿ; 16ನೇ ದಿನದ ನಂತರ ಪ್ರತಿ ದಿನದ ತಡಕ್ಕೆ ಬಾಕಿ ಕೂಲಿಯ 0.05% ಪರಿಹಾರ.'] |
| `wages.note` | राशि अनुमान है। मस्टर रोल और अधिसूचित मज़दूरी दर से मिलाएँ। | మొత్తం అంచనా మాత్రమే. మస్టర్ రోల్, నోటిఫై చేసిన కూలి రేటుతో సరిచూడండి. | ಮೊತ್ತ ಅಂದಾಜು ಮಾತ್ರ. ಮಸ್ಟರ್ ರೋಲ್ ಮತ್ತು ಅಧಿಸೂಚಿತ ಕೂಲಿ ದರದೊಂದಿಗೆ ಹೋಲಿಸಿ. |

## 10. The SMS (simulated)

| SMS | English | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|
| `callback` | Kaam Ki Rasid: your call could not be completed. Call again to record your request for work: {helpline} | కామ్ కీ రసీద్: మీ కాల్ పూర్తి కాలేదు. పని అభ్యర్థన నమోదు చేయడానికి మళ్ళీ కాల్ చేయండి: {helpline} | ಕಾಮ್ ಕೀ ರಸೀದ್: ನಿಮ್ಮ ಕರೆ ಪೂರ್ಣವಾಗಲಿಲ್ಲ. ಕೆಲಸದ ಬೇಡಿಕೆ ದಾಖಲಿಸಲು ಮತ್ತೆ ಕರೆ ಮಾಡಿ: {helpline} |

## 11. Hindi and Odia lines that are new or changed in 1.4.0

The check-in now asks before drafting anything, and the call can switch language when asked, so these lines are new. A Hindi speaker and an Odia speaker should read them too.

| Line |  | English | हिंदी | ଓଡ଼ିଆ |
|---|---|---|---|---|
| `unsupported_language` | changed | Right now this service works in Hindi, Odia, Telugu and Kannada. For help, contact the union: {union_phone}. | अभी यह सेवा हिंदी, ओड़िया, तेलुगु और कन्नड़ में है। मदद के लिए यूनियन से संपर्क करें: {union_phone}। | ଏବେ ଏହି ସେବା ହିନ୍ଦୀ, ଓଡ଼ିଆ, ତେଲୁଗୁ ଓ କନ୍ନଡରେ ଅଛି। ସାହାଯ୍ୟ ପାଇଁ ସଂଘ ସହ ଯୋଗାଯୋଗ କରନ୍ତୁ: {union_phone}। |
| `checkin_no_due` | changed | You may be eligible for an unemployment allowance. | आपको बेरोज़गारी भत्ता मिल सकता है। | ଆପଣ ବେକାରୀ ଭତ୍ତା ପାଇପାରନ୍ତି। |
| `drafts_offer` | new | Shall we prepare an allowance application and a complaint letter for you? The union will submit them with you. | क्या हम आपके लिए भत्ते का आवेदन और शिकायत की चिट्ठी बना दें? यूनियन उन्हें आपके साथ जमा करेगी। | ଆମେ ଆପଣଙ୍କ ପାଇଁ ଭତ୍ତା ଆବେଦନ ଓ ଅଭିଯୋଗ ଚିଠି ପ୍ରସ୍ତୁତ କରିଦେବୁ କି? ସଂଘ ଆପଣଙ୍କ ସହ ସେଗୁଡ଼ିକ ଦାଖଲ କରିବ। |
| `allowance_offer` | new | Shall we prepare the allowance application for you? | क्या हम आपके लिए भत्ते का आवेदन बना दें? | ଆମେ ଆପଣଙ୍କ ପାଇଁ ଭତ୍ତା ଆବେଦନ ପ୍ରସ୍ତୁତ କରିଦେବୁ କି? |
| `allowance_drafted` | new | The allowance application is ready. | भत्ते का आवेदन तैयार है। | ଭତ୍ତା ଆବେଦନ ପ୍ରସ୍ତୁତ। |
| `help_line` | new | For help, contact the union at {union_phone} or the block office at {block_phone}. | मदद के लिए यूनियन {union_phone} या ब्लॉक ऑफ़िस {block_phone} पर बात करें। | ସାହାଯ୍ୟ ପାଇଁ ସଂଘ {union_phone} କିମ୍ବା ବ୍ଲକ୍ ଅଫିସ୍ {block_phone} ସହ କଥା ହୁଅନ୍ତୁ। |
| `grievance_drafted` | changed | The complaint letter is ready and has been sent to the union. Once it is submitted, the law says it should be looked into within seven working days and resolved within fifteen days. We'll call again on {date}. | शिकायत की चिट्ठी तैयार है और यूनियन को भेज दी गई। जमा होने के बाद, क़ानून के हिसाब से सात कामकाजी दिनों में जाँच और पंद्रह दिन में हल होना चाहिए। हम {date} को फिर कॉल करेंगे। | ଅଭିଯୋଗ ଚିଠି ପ୍ରସ୍ତୁତ ଓ ସଂଘକୁ ପଠାଗଲା। ଦାଖଲ ପରେ, ଆଇନ ଅନୁସାରେ ସାତ କାର୍ଯ୍ୟ ଦିବସରେ ଯାଞ୍ଚ ଓ ପନ୍ଦର ଦିନରେ ସମାଧାନ ହେବା କଥା। ଆମେ {date} ରେ ପୁଣି କଲ୍ କରିବୁ। |
| `grievance_declined` | changed | Okay, nothing has been prepared or sent. For help, contact the union at {union_phone} or the block office at {block_phone}. | ठीक है, कुछ भी तैयार नहीं किया गया और कुछ नहीं भेजा गया। मदद के लिए यूनियन {union_phone} या ब्लॉक ऑफ़िस {block_phone} पर बात करें। | ଠିକ୍ ଅଛି, କିଛି ପ୍ରସ୍ତୁତ କରାଯାଇନାହିଁ କି ପଠାଯାଇନାହିଁ। ସାହାଯ୍ୟ ପାଇଁ ସଂଘ {union_phone} କିମ୍ବା ବ୍ଲକ୍ ଅଫିସ୍ {block_phone} ସହ କଥା ହୁଅନ୍ତୁ। |

