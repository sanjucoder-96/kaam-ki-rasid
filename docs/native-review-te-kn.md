# Native-speaker review: Telugu and Kannada (and the new Odia and Hindi lines)

Kaam Ki Rasid 1.7.0 speaks, prints and shows Telugu and Kannada. **These lines were drafted for the prototype, not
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

## 0. Start here: lines new or changed in 1.7.0

Version 1.7.0 (11 Dec) names which deadline a check-in call is talking about (giving work, paying wages, looking into a complaint, resolving it), keeps the wage deadline apart from the deadline to give work, and relabels the dates in the application and the letters (the appeal's filing and decision deadlines, the estimated compensation with its dates, a blank registration number). Hindi “हल” (which also means “plough”) is now “समाधान”, and Kannada “ಪರಿಹಾರ” for a resolved complaint (the same word the letters use for compensation) is now “ಇತ್ಯರ್ಥ”. No native speaker has read these lines: please read them first.

**What the agent says** (a check-in call before a deadline; “work came, wages didn't”)

| Line |  | English | हिंदी | ଓଡ଼ିଆ | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|---|---|---|
| `still_time_work` | new | Okay. The last date to give you work is {date}. We'll call again that day. | ठीक है। काम देने की आख़िरी तारीख़ {date} है। उस दिन हम फिर कॉल करेंगे। | ଠିକ୍ ଅଛି। କାମ ଦେବାର ଶେଷ ତାରିଖ {date}। ସେଦିନ ଆମେ ପୁଣି କଲ୍ କରିବୁ। | సరే. మీకు పని ఇవ్వాల్సిన చివరి తేదీ {date}. ఆ రోజు మేము మళ్ళీ కాల్ చేస్తాం. | ಸರಿ. ನಿಮಗೆ ಕೆಲಸ ಕೊಡಬೇಕಾದ ಕೊನೆಯ ದಿನಾಂಕ {date}. ಆ ದಿನ ನಾವು ಮತ್ತೆ ಕರೆ ಮಾಡುತ್ತೇವೆ. |
| `still_time_wages` | new | Okay. The last date to pay your wages is {date}, 15 days after the muster roll closed. This is separate from the last date to give work. We'll call again that day. | ठीक है। मज़दूरी के भुगतान की आख़िरी तारीख़ {date} है, यानी मस्टर रोल बंद होने के 15 दिन बाद। यह काम देने की आख़िरी तारीख़ से अलग है। उस दिन हम फिर कॉल करेंगे। | ଠିକ୍ ଅଛି। ମଜୁରି ପୈଠର ଶେଷ ତାରିଖ {date}, ଅର୍ଥାତ୍ ମଷ୍ଟର ରୋଲ୍ ବନ୍ଦ ହେବାର 15 ଦିନ ପରେ। ଏହା କାମ ଦେବାର ଶେଷ ତାରିଖଠାରୁ ଅଲଗା। ସେଦିନ ଆମେ ପୁଣି କଲ୍ କରିବୁ। | సరే. మీ కూలి చెల్లించాల్సిన చివరి తేదీ {date}, అంటే మస్టర్ రోల్ ముగిసిన 15 రోజుల తర్వాత. ఇది పని ఇవ్వాల్సిన చివరి తేదీ కాదు, వేరు. ఆ రోజు మేము మళ్ళీ కాల్ చేస్తాం. | ಸರಿ. ನಿಮ್ಮ ಕೂಲಿ ಪಾವತಿಯ ಕೊನೆಯ ದಿನಾಂಕ {date}, ಅಂದರೆ ಮಸ್ಟರ್ ರೋಲ್ ಮುಗಿದ 15 ದಿನಗಳ ನಂತರ. ಇದು ಕೆಲಸ ಕೊಡಬೇಕಾದ ಕೊನೆಯ ದಿನಾಂಕಕ್ಕಿಂತ ಬೇರೆ. ಆ ದಿನ ನಾವು ಮತ್ತೆ ಕರೆ ಮಾಡುತ್ತೇವೆ. |
| `still_time_enquiry` | new | Okay. The last date to look into your complaint is {date}. We'll call again that day. | ठीक है। शिकायत की जाँच की आख़िरी तारीख़ {date} है। उस दिन हम फिर कॉल करेंगे। | ଠିକ୍ ଅଛି। ଅଭିଯୋଗ ଯାଞ୍ଚର ଶେଷ ତାରିଖ {date}। ସେଦିନ ଆମେ ପୁଣି କଲ୍ କରିବୁ। | సరే. మీ ఫిర్యాదుపై విచారణకు చివరి తేదీ {date}. ఆ రోజు మేము మళ్ళీ కాల్ చేస్తాం. | ಸರಿ. ನಿಮ್ಮ ದೂರಿನ ವಿಚಾರಣೆಯ ಕೊನೆಯ ದಿನಾಂಕ {date}. ಆ ದಿನ ನಾವು ಮತ್ತೆ ಕರೆ ಮಾಡುತ್ತೇವೆ. |
| `still_time_resolve` | new | Okay. The last date to resolve your complaint is {date}. We'll call again that day. | ठीक है। शिकायत के समाधान की आख़िरी तारीख़ {date} है। उस दिन हम फिर कॉल करेंगे। | ଠିକ୍ ଅଛି। ଅଭିଯୋଗ ସମାଧାନର ଶେଷ ତାରିଖ {date}। ସେଦିନ ଆମେ ପୁଣି କଲ୍ କରିବୁ। | సరే. మీ ఫిర్యాదు పరిష్కారానికి చివరి తేదీ {date}. ఆ రోజు మేము మళ్ళీ కాల్ చేస్తాం. | ಸರಿ. ನಿಮ್ಮ ದೂರಿನ ಇತ್ಯರ್ಥದ ಕೊನೆಯ ದಿನಾಂಕ {date}. ಆ ದಿನ ನಾವು ಮತ್ತೆ ಕರೆ ಮಾಡುತ್ತೇವೆ. |
| `wages_noted` | changed | The deadline to pay wages is separate from the deadline to give work: wages must be paid within 15 days of the muster roll closing, and a delay earns compensation. We've noted that the money hasn't come. A union volunteer will add the muster roll date and prepare an unpaid-wages complaint. | मज़दूरी के भुगतान की समय-सीमा काम देने की समय-सीमा से अलग है: मज़दूरी मस्टर रोल बंद होने के 15 दिन के अंदर मिलनी चाहिए, देर होने पर मुआवज़ा भी बनता है। हमने नोट कर लिया है कि पैसा नहीं आया। यूनियन के साथी मस्टर रोल की तारीख़ जोड़कर बकाया मज़दूरी की शिकायत तैयार करेंगे। | ମଜୁରି ପୈଠର ସମୟସୀମା କାମ ଦେବାର ସମୟସୀମାଠାରୁ ଅଲଗା: ମଷ୍ଟର ରୋଲ୍ ବନ୍ଦ ହେବାର 15 ଦିନ ଭିତରେ ମଜୁରି ମିଳିବା କଥା, ଡେରି ହେଲେ କ୍ଷତିପୂରଣ ମଧ୍ୟ ମିଳେ। ଟଙ୍କା ଆସିନାହିଁ ବୋଲି ଆମେ ନୋଟ୍ କରିଛୁ। ସଂଘର ସାଥୀ ମଷ୍ଟର ରୋଲ୍ ତାରିଖ ଯୋଡ଼ି ବାକି ମଜୁରି ଅଭିଯୋଗ ପ୍ରସ୍ତୁତ କରିବେ। | కూలి చెల్లింపు గడువు పని ఇవ్వాల్సిన గడువు కాదు, వేరు: మస్టర్ రోల్ మూసిన 15 రోజుల్లో కూలి డబ్బులు ఇవ్వాలి, ఆలస్యమైతే పరిహారం కూడా వస్తుంది. డబ్బులు రాలేదని మేము నమోదు చేశాం. సంఘం వారు మస్టర్ రోల్ తేదీ చేర్చి, బాకీ కూలిపై ఫిర్యాదు సిద్ధం చేస్తారు. | ಕೂಲಿ ಪಾವತಿಯ ಗಡುವು ಕೆಲಸ ಕೊಡುವ ಗಡುವಿಗಿಂತ ಬೇರೆ: ಮಸ್ಟರ್ ರೋಲ್ ಮುಚ್ಚಿದ 15 ದಿನಗಳಲ್ಲಿ ಕೂಲಿ ಹಣ ಕೊಡಬೇಕು, ತಡವಾದರೆ ಪರಿಹಾರವೂ ಸಿಗುತ್ತದೆ. ಹಣ ಬಂದಿಲ್ಲ ಎಂದು ನಾವು ಬರೆದುಕೊಂಡಿದ್ದೇವೆ. ಸಂಘದವರು ಮಸ್ಟರ್ ರೋಲ್ ದಿನಾಂಕ ಸೇರಿಸಿ, ಬಾಕಿ ಕೂಲಿಯ ಬಗ್ಗೆ ದೂರು ಸಿದ್ಧಮಾಡುತ್ತಾರೆ. |

**The application PDF** (labels)

| Line |  | English | हिंदी | ଓଡ଼ିଆ | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|---|---|---|
| `PDF days` | changed | Days of work asked for | माँगे गए काम के दिन | ମାଗିଥିବା କାମ ଦିନ | కోరిన పని రోజులు | ಕೇಳಿದ ಕೆಲಸದ ದಿನಗಳು |
| `PDF due` | changed | Last date to give work (legal deadline) | काम देने की आख़िरी तारीख़ (क़ानूनी समय-सीमा) | କାମ ଦେବାର ଶେଷ ତାରିଖ (ଆଇନଗତ ସମୟସୀମା) | పని ఇవ్వాల్సిన చివరి తేదీ (చట్టపరమైన గడువు) | ಕೆಲಸ ಕೊಡಬೇಕಾದ ಕೊನೆಯ ದಿನಾಂಕ (ಕಾನೂನು ಗಡುವು) |
| `PDF due_note` | changed | (15 days from the receipt date or the requested start date, whichever is later. Until the panchayat's stamp date is entered, it is counted from today's request.) | (पावती की तारीख़ और माँगी गई शुरुआत की तारीख़ में जो बाद की हो, उससे 15 दिन। पंचायत की मोहर वाली तारीख़ आने तक यह आज की माँग से गिनी गई है।) | (ପ୍ରାପ୍ତି ତାରିଖ ଓ ମାଗିଥିବା ଆରମ୍ଭ ତାରିଖ ମଧ୍ୟରୁ ଯାହା ପରେ, ତାହାଠାରୁ 15 ଦିନ। ପଞ୍ଚାୟତର ମୋହର ତାରିଖ ନ ମିଳିବା ପର୍ଯ୍ୟନ୍ତ ଏହା ଆଜିର ମାଗଣିରୁ ଗଣାଯାଇଛି।) | (రసీదు తేదీ, కోరిన ప్రారంభ తేదీలలో ఏది తర్వాతిదో దాని నుండి 15 రోజులు. పంచాయతీ ముద్ర తేదీ వచ్చే వరకు ఇది ఈ రోజు అభ్యర్థన నుండి లెక్కించబడింది.) | (ರಸೀದಿ ದಿನಾಂಕ ಮತ್ತು ಕೇಳಿದ ಆರಂಭ ದಿನಾಂಕಗಳಲ್ಲಿ ಯಾವುದು ನಂತರವೋ ಅದರಿಂದ 15 ದಿನ. ಪಂಚಾಯಿತಿ ಮುದ್ರೆಯ ದಿನಾಂಕ ಬರುವವರೆಗೆ ಇದನ್ನು ಇಂದಿನ ಬೇಡಿಕೆಯಿಂದ ಎಣಿಸಲಾಗಿದೆ.) |

**The letters** (complaint, district letter, appeal, unpaid-wages claim)

| Line |  | English | हिंदी | ଓଡ଼ିଆ | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|---|---|---|
| `rows.resolve_by` | changed | Last date to resolve (15 days) | समाधान की आख़िरी तारीख़ (15 दिन) | ସମାଧାନର ଶେଷ ତାରିଖ (15 ଦିନ) | పరిష్కారానికి చివరి తేదీ (15 రోజులు) | ಇತ್ಯರ್ಥದ ಕೊನೆಯ ದಿನಾಂಕ (15 ದಿನಗಳು) |
| `rows.appeal_by` | changed | Last date to file the appeal (45 days from the order) | अपील दायर करने की आख़िरी तारीख़ (आदेश से 45 दिन) | ଆପିଲ ଦାଖଲର ଶେଷ ତାରିଖ (ଆଦେଶରୁ 45 ଦିନ) | అప్పీల్ దాఖలుకు చివరి తేదీ (ఉత్తర్వు నుండి 45 రోజులు) | ಮೇಲ್ಮನವಿ ಸಲ್ಲಿಸುವ ಕೊನೆಯ ದಿನಾಂಕ (ಆದೇಶದಿಂದ 45 ದಿನಗಳು) |
| `rows.appeal_decide` | new | Last date to decide the appeal (30 days from filing) | अपील पर फ़ैसले की आख़िरी तारीख़ (दायर होने से 30 दिन) | ଆପିଲ ନିଷ୍ପତ୍ତିର ଶେଷ ତାରିଖ (ଦାଖଲରୁ 30 ଦିନ) | అప్పీల్‌పై నిర్ణయానికి చివరి తేదీ (దాఖలు నుండి 30 రోజులు) | ಮೇಲ್ಮನವಿ ತೀರ್ಮಾನದ ಕೊನೆಯ ದಿನಾಂಕ (ಸಲ್ಲಿಕೆಯಿಂದ 30 ದಿನಗಳು) |
| `rows.late` | changed | Days of delay (after the 16th day) | देरी के दिन (16वें दिन के बाद) | ବିଳମ୍ବ ଦିନ (16ତମ ଦିନ ପରେ) | ఆలస్యమైన రోజులు (16వ రోజు తర్వాత) | ತಡವಾದ ದಿನಗಳು (16ನೇ ದಿನದ ನಂತರ) |
| `rows.comp` | changed | Estimated compensation (so far) | अनुमानित मुआवज़ा (अब तक) | ଆନୁମାନିକ କ୍ଷତିପୂରଣ (ଏପର୍ଯ୍ୟନ୍ତ) | అంచనా పరిహారం (ఇప్పటివరకు) | ಅಂದಾಜು ಪರಿಹಾರ (ಇಲ್ಲಿಯವರೆಗೆ) |
| `reg_blank` | new | ____ (the office gives it when the complaint is filed; the union fills it in) | ____ (शिकायत जमा होने पर दफ़्तर देता है; यूनियन भरे) | ____ (ଅଭିଯୋଗ ଦାଖଲ ପରେ ଅଫିସ ଦିଏ; ସଂଘ ପୂରଣ କରିବ) | ____ (ఫిర్యాదు దాఖలు చేశాక కార్యాలయం ఇస్తుంది; సంఘం నింపాలి) | ____ (ದೂರು ಸಲ್ಲಿಸಿದ ನಂತರ ಕಚೇರಿ ನೀಡುತ್ತದೆ; ಸಂಘ ತುಂಬಬೇಕು) |
| `late_val` | new | {n} days ({first} to {last}) | {n} दिन ({first} से {last} तक) | {n} ଦିନ ({first} ରୁ {last} ପର୍ଯ୍ୟନ୍ତ) | {n} రోజులు ({first} నుండి {last} వరకు) | {n} ದಿನಗಳು ({first} ರಿಂದ {last} ವರೆಗೆ) |
| `after_filing` | new | 30 days from the date the appeal is filed | अपील दायर होने की तारीख़ से 30 दिन | ଆପିଲ ଦାଖଲ ତାରିଖରୁ 30 ଦିନ | అప్పీల్ దాఖలు తేదీ నుండి 30 రోజులు | ಮೇಲ್ಮನವಿ ಸಲ್ಲಿಸಿದ ದಿನಾಂಕದಿಂದ 30 ದಿನಗಳು |
| `comp_val` | changed | {amount} rupees ({days} days × {per_day} rupees/day[, i.e. 0.05% of the unpaid wages a day]) | {amount} रुपये ({days} दिन × {per_day} रुपये/दिन, यानी बकाया का 0.05% हर दिन) | {amount} ଟଙ୍କା ({days} ଦିନ × {per_day} ଟଙ୍କା/ଦିନ) | {amount} రూపాయలు ({days} రోజులు × {per_day} రూపాయలు/రోజు) | {amount} ರೂಪಾಯಿ ({days} ದಿನ × {per_day} ರೂಪಾಯಿ/ದಿನ) |

**The screen** (case timeline)

| Line |  | English | हिंदी | ଓଡ଼ିଆ | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|---|---|---|
| `s_resolve` | changed (hi, kn) | Resolved (was “हल”, which also means “plough”) | समाधान | ସମାଧାନ | పరిష్కారం | ಇತ್ಯರ್ಥ |
| `s_appeal_decision` | new | Appeal decided | अपील पर फ़ैसला | ଆପିଲ ନିଷ୍ପତ୍ତି | అప్పీల్ నిర్ణయం | ಮೇಲ್ಮನವಿ ತೀರ್ಮಾನ |

## 0b. Lines new or changed in 1.6.0 and 1.6.1

Version 1.6.0 (9 Dec, evening) added what the agent says about the allowance in rupees, a summary of the complaint before the yes, a panchayat that refused the application, a caller who already has a receipt, a date kept inside the farm pause, the helper's pickup line and the grievance day, and a job card that is with the mukhiya. These lines were checked by no native speaker: please read them first, in every language you speak.

| Line |  | English | हिंदी | ଓଡ଼ିଆ | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|---|---|---|
| `checkin_no_due_amount` | new | You may be eligible for an unemployment allowance. If you get no work for the {days} days you asked for, by law it comes to at least {amount} rupees. | आपको बेरोज़गारी भत्ता मिल सकता है। माँगे गए {days} दिन का काम न मिले, तो क़ानून के हिसाब से यह कम से कम {amount} रुपये बनता है। | ଆପଣ ବେକାରୀ ଭତ୍ତା ପାଇପାରନ୍ତି। ମାଗିଥିବା {days} ଦିନର କାମ ନ ମିଳିଲେ, ଆଇନ ଅନୁସାରେ ଏହା ଅତି କମରେ {amount} ଟଙ୍କା ହୁଏ। | మీకు నిరుద్యోగ భృతి రావచ్చు. మీరు అడిగిన {days} రోజుల పని దొరకకపోతే, చట్టం ప్రకారం ఇది కనీసం {amount} రూపాయలు అవుతుంది. | ನಿಮಗೆ ನಿರುದ್ಯೋಗ ಭತ್ಯೆ ಸಿಗಬಹುದು. ನೀವು ಕೇಳಿದ {days} ದಿನಗಳ ಕೆಲಸ ಸಿಗದಿದ್ದರೆ, ಕಾನೂನಿನ ಪ್ರಕಾರ ಇದು ಕನಿಷ್ಠ {amount} ರೂಪಾಯಿ ಆಗುತ್ತದೆ. |
| `complaint_summary` | new | If you say yes, the complaint will say that you asked for work on {asked} and got none by {due}, and it will ask the block office for work and the allowance. | हाँ कहें, तो शिकायत में लिखा होगा कि आपने {asked} को काम माँगा और {due} तक नहीं मिला, और प्रखंड से काम और भत्ता माँगा जाएगा। | ହଁ କହିଲେ, ଅଭିଯୋଗରେ ଲେଖାଯିବ ଯେ ଆପଣ {asked}ରେ କାମ ମାଗିଥିଲେ ଓ {due} ସୁଦ୍ଧା ପାଇନାହାନ୍ତି, ଏବଂ ବ୍ଲକରୁ କାମ ଓ ଭତ୍ତା ମଗାଯିବ। | మీరు అవును అంటే, మీరు {asked} న పని అడిగారని, {due} వరకు పని దొరకలేదని ఫిర్యాదులో రాస్తాం, మండల కార్యాలయాన్ని పని, భృతి ఇవ్వమని కోరతాం. | ನೀವು ಹೌದು ಎಂದರೆ, ನೀವು {asked} ರಂದು ಕೆಲಸ ಕೇಳಿದ್ದೀರಿ, {due} ರವರೆಗೆ ಕೆಲಸ ಸಿಗಲಿಲ್ಲ ಎಂದು ದೂರಿನಲ್ಲಿ ಬರೆಯುತ್ತೇವೆ, ತಾಲೂಕು ಕಚೇರಿಯಿಂದ ಕೆಲಸ ಮತ್ತು ಭತ್ಯೆ ಕೇಳುತ್ತೇವೆ. |
| `refusal_heard` | new | The panchayat must accept every application and give a dated receipt. Refusing is against the law. You can also apply directly to the block Programme Officer. | पंचायत को हर आवेदन लेना होता है और तारीख़ वाली पावती देनी होती है। मना करना क़ानून के ख़िलाफ़ है। आप सीधे प्रखंड कार्यक्रम अधिकारी को भी आवेदन दे सकते हैं। | ପଞ୍ଚାୟତକୁ ପ୍ରତ୍ୟେକ ଆବେଦନ ନେବାକୁ ଓ ତାରିଖ ଥିବା ପ୍ରାପ୍ତି ରସିଦ ଦେବାକୁ ପଡ଼େ। ମନା କରିବା ଆଇନ ବିରୁଦ୍ଧ। ଆପଣ ସିଧାସଳଖ ବ୍ଲକ କାର୍ଯ୍ୟକ୍ରମ ଅଧିକାରୀଙ୍କୁ ମଧ୍ୟ ଆବେଦନ ଦେଇପାରିବେ। | పంచాయతీ ప్రతి దరఖాస్తును తీసుకుని, తేదీతో రసీదు ఇవ్వాలి. నిరాకరించడం చట్ట విరుద్ధం. మీరు నేరుగా మండల కార్యక్రమ అధికారికి కూడా దరఖాస్తు ఇవ్వవచ్చు. | ಪಂಚಾಯಿತಿ ಪ್ರತಿಯೊಂದು ಅರ್ಜಿಯನ್ನು ತೆಗೆದುಕೊಂಡು, ದಿನಾಂಕದ ರಸೀದಿ ಕೊಡಬೇಕು. ನಿರಾಕರಿಸುವುದು ಕಾನೂನಿಗೆ ವಿರುದ್ಧ. ನೀವು ನೇರವಾಗಿ ತಾಲೂಕು ಕಾರ್ಯಕ್ರಮ ಅಧಿಕಾರಿಗೂ ಅರ್ಜಿ ಕೊಡಬಹುದು. |
| `refusal_offer` | new | Shall we prepare the application for the block office and a complaint about the refusal? The union will submit them with you. | क्या हम प्रखंड के लिए आवेदन और मना करने की शिकायत बना दें? यूनियन उन्हें आपके साथ जमा करेगी। | ଆମେ ବ୍ଲକ ପାଇଁ ଆବେଦନ ଓ ମନା କରିବା ବିଷୟରେ ଅଭିଯୋଗ ପ୍ରସ୍ତୁତ କରିଦେବୁ କି? ସଂଘ ଆପଣଙ୍କ ସହ ସେଗୁଡ଼ିକ ଦାଖଲ କରିବ। | మండల కార్యాలయానికి దరఖాస్తు, నిరాకరణపై ఫిర్యాదు తయారు చేయమంటారా? సంఘం వాటిని మీతో కలిసి సమర్పిస్తుంది. | ತಾಲೂಕು ಕಚೇರಿಗೆ ಅರ್ಜಿ ಮತ್ತು ನಿರಾಕರಣೆಯ ಬಗ್ಗೆ ದೂರು ತಯಾರಿಸಲೇ? ಸಂಘ ಅವನ್ನು ನಿಮ್ಮೊಂದಿಗೆ ಸಲ್ಲಿಸುತ್ತದೆ. |
| `refusal_offer_simple` | new | Shall we make the application for the block office and the complaint? Say yes or no. | प्रखंड के लिए आवेदन और शिकायत बना दें? हाँ या ना बोलिए। | ବ୍ଲକ ପାଇଁ ଆବେଦନ ଓ ଅଭିଯୋଗ ପ୍ରସ୍ତୁତ କରିବୁ କି? ହଁ କିମ୍ବା ନା କୁହନ୍ତୁ। | మండల కార్యాలయానికి దరఖాస్తు, ఫిర్యాదు తయారు చేయమంటారా? అవును లేదా కాదు అని చెప్పండి. | ತಾಲೂಕು ಕಚೇರಿಗೆ ಅರ್ಜಿ ಮತ್ತು ದೂರು ತಯಾರಿಸಲೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. |
| `refusal_drafted` | new | The application for the block office and the complaint are ready and have been sent to the union. You should get work within 15 days of the block office's dated receipt. | प्रखंड के लिए आवेदन और शिकायत तैयार हैं, और यूनियन को भेज दिए गए हैं। प्रखंड की पावती की तारीख़ से 15 दिन में काम मिलना चाहिए। | ବ୍ଲକ ପାଇଁ ଆବେଦନ ଓ ଅଭିଯୋଗ ପ୍ରସ୍ତୁତ, ଏବଂ ସଂଘକୁ ପଠାଯାଇଛି। ବ୍ଲକର ପ୍ରାପ୍ତି ରସିଦର ତାରିଖଠାରୁ 15 ଦିନ ଭିତରେ କାମ ମିଳିବା କଥା। | మండల కార్యాలయానికి దరఖాస్తు, ఫిర్యాదు సిద్ధంగా ఉన్నాయి, సంఘానికి పంపాం. మండల కార్యాలయం ఇచ్చే రసీదు తేదీ నుండి 15 రోజుల్లో పని దొరకాలి. | ತಾಲೂಕು ಕಚೇರಿಗೆ ಅರ್ಜಿ ಮತ್ತು ದೂರು ಸಿದ್ಧವಾಗಿವೆ, ಸಂಘಕ್ಕೆ ಕಳುಹಿಸಿದ್ದೇವೆ. ತಾಲೂಕು ಕಚೇರಿಯ ರಸೀದಿಯ ದಿನಾಂಕದಿಂದ 15 ದಿನಗಳಲ್ಲಿ ಕೆಲಸ ಸಿಗಬೇಕು. |
| `pickup` | new | You can collect the printed application from {name}: {where}. | छपा हुआ आवेदन {name} के पास मिलेगा: {where}। | ଛପା ଆବେଦନ {name}ଙ୍କ ପାଖରେ ମିଳିବ: {where}। | ముద్రించిన దరఖాస్తు {name} దగ్గర దొరుకుతుంది: {where}. | ಮುದ್ರಿಸಿದ ಅರ್ಜಿ {name} ಅವರ ಬಳಿ ಸಿಗುತ್ತದೆ: {where}. |
| `grievance_day` | new | There is a grievance day every {day}. You can also raise your complaint in person that day. | हर {day} को शिकायत दिवस होता है। उस दिन आप अपनी शिकायत ख़ुद भी रख सकते हैं। | ପ୍ରତି {day} ଅଭିଯୋଗ ଦିବସ ହୁଏ। ସେଦିନ ଆପଣ ନିଜେ ମଧ୍ୟ ଅଭିଯୋଗ କହିପାରିବେ। | ప్రతి {day} ఫిర్యాదుల దినం ఉంటుంది. ఆ రోజు మీరు స్వయంగా కూడా ఫిర్యాదు చెప్పవచ్చు. | ಪ್ರತಿ {day} ದೂರು ದಿನ ಇರುತ್ತದೆ. ಆ ದಿನ ನೀವೇ ಖುದ್ದಾಗಿ ದೂರು ಹೇಳಬಹುದು. |
| `returning_name` | new | Namaste, I am Kaam Ki Rasid. Am I speaking with {name}? | नमस्ते, मैं काम की रसीद हूँ। क्या आप {name} बोल रहे हैं? | ନମସ୍କାର, ମୁଁ କାମ କି ରସିଦ। ଆପଣ କ'ଣ {name} କହୁଛନ୍ତି? | నమస్కారం, నేను కామ్ కీ రసీద్. మీరు {name} గారేనా? | ನಮಸ್ಕಾರ, ನಾನು ಕಾಮ್ ಕೀ ರಸೀದ್. ನೀವು {name} ಅವರೇನಾ? |
| `consent_again` | new | All right. This call will be recorded as proof of a request for work. Shall we start? | ठीक है। यह बात काम की माँग के सबूत के लिए रिकॉर्ड होगी। शुरू करें? | ଠିକ୍ ଅଛି। ଏହି କଥାବାର୍ତ୍ତା କାମ ମାଗିବାର ପ୍ରମାଣ ପାଇଁ ରେକର୍ଡ ହେବ। ଆରମ୍ଭ କରିବା କି? | సరే. పని అడిగారని రుజువు కోసం ఈ కాల్ రికార్డ్ అవుతుంది. మొదలు పెడదామా? | ಸರಿ. ಕೆಲಸ ಕೇಳಿದ್ದಕ್ಕೆ ಪುರಾವೆಯಾಗಿ ಈ ಕರೆ ರೆಕಾರ್ಡ್ ಆಗುತ್ತದೆ. ಶುರು ಮಾಡೋಣವೇ? |
| `returning_waiting` | new | Your receipt {rid} is on record. Work is due by {due}. | आपकी रसीद {rid} दर्ज है। काम मिलने की आख़िरी तारीख़ {due} है। | ଆପଣଙ୍କ ରସିଦ {rid} ରେକର୍ଡ ହୋଇଛି। କାମ ମିଳିବାର ଶେଷ ତାରିଖ {due}। | మీ రసీదు {rid} నమోదై ఉంది. పని ఇవ్వాల్సిన చివరి తేదీ {due}. | ನಿಮ್ಮ ರಸೀದಿ {rid} ದಾಖಲಾಗಿದೆ. ಕೆಲಸ ಕೊಡಬೇಕಾದ ಕೊನೆಯ ದಿನಾಂಕ {due}. |
| `returning_late` | new | On your receipt {rid}, the date for work, {due}, has passed. | आपकी रसीद {rid} पर काम की आख़िरी तारीख़, {due}, निकल चुकी है। | ଆପଣଙ୍କ ରସିଦ {rid} ରେ କାମର ଶେଷ ତାରିଖ, {due}, ପାର ହୋଇଯାଇଛି। | మీ రసీదు {rid} పై పని చివరి తేదీ, {due}, దాటిపోయింది. | ನಿಮ್ಮ ರಸೀದಿ {rid} ನಲ್ಲಿ ಕೆಲಸದ ಕೊನೆಯ ದಿನಾಂಕ, {due}, ಮುಗಿದಿದೆ. |
| `returning_complaint` | new | On your receipt {rid}, a complaint was filed on {date}. | आपकी रसीद {rid} पर शिकायत {date} को दी गई है। | ଆପଣଙ୍କ ରସିଦ {rid} ରେ {date} ରେ ଅଭିଯୋଗ ଦିଆଯାଇଛି। | మీ రసీదు {rid} పై {date} న ఫిర్యాదు ఇచ్చారు. | ನಿಮ್ಮ ರಸೀದಿ {rid} ಮೇಲೆ {date} ರಂದು ದೂರು ನೀಡಲಾಗಿದೆ. |
| `returning_work` | new | Your receipt {rid} shows that work was given. | आपकी रसीद {rid} पर काम मिलना दर्ज है। | ଆପଣଙ୍କ ରସିଦ {rid} ରେ କାମ ମିଳିଛି ବୋଲି ରେକର୍ଡ ଅଛି। | మీ రసీదు {rid} పై పని దొరికిందని నమోదై ఉంది. | ನಿಮ್ಮ ರಸೀದಿ {rid} ನಲ್ಲಿ ಕೆಲಸ ಸಿಕ್ಕಿದೆ ಎಂದು ದಾಖಲಾಗಿದೆ. |
| `returning_incomplete` | new | Your receipt {rid} is incomplete. A union volunteer can help you complete it. | आपकी रसीद {rid} अधूरी है। यूनियन के साथी से इसे पूरा करवा सकते हैं। | ଆପଣଙ୍କ ରସିଦ {rid} ଅସମ୍ପୂର୍ଣ୍ଣ। ସଂଘର ଜଣେ ସାଥୀଙ୍କ ସାହାଯ୍ୟରେ ଏହାକୁ ପୂରା କରିପାରିବେ। | మీ రసీదు {rid} అసంపూర్తిగా ఉంది. సంఘం సభ్యుల సహాయంతో దాన్ని పూర్తి చేయవచ్చు. | ನಿಮ್ಮ ರಸೀದಿ {rid} ಅಪೂರ್ಣವಾಗಿದೆ. ಸಂಘದ ಸದಸ್ಯರ ಸಹಾಯದಿಂದ ಅದನ್ನು ಪೂರ್ಣಗೊಳಿಸಬಹುದು. |
| `returning_new` | new | Do you want to ask for work again? If you say yes, this call will also be recorded as proof. | क्या आप फिर से काम माँगना चाहते हैं? हाँ कहें, तो यह बात भी सबूत के लिए रिकॉर्ड होगी। | ଆପଣ ପୁଣି କାମ ମାଗିବାକୁ ଚାହାଁନ୍ତି କି? ହଁ କହିଲେ, ଏହି କଥାବାର୍ତ୍ତା ମଧ୍ୟ ପ୍ରମାଣ ପାଇଁ ରେକର୍ଡ ହେବ। | మీరు మళ్ళీ పని అడగాలనుకుంటున్నారా? అవును అంటే, ఈ కాల్ కూడా రుజువు కోసం రికార్డ్ అవుతుంది. | ನೀವು ಮತ್ತೆ ಕೆಲಸ ಕೇಳಬೇಕೆ? ಹೌದು ಎಂದರೆ, ಈ ಕರೆಯೂ ಪುರಾವೆಗಾಗಿ ರೆಕಾರ್ಡ್ ಆಗುತ್ತದೆ. |
| `returning_new_simple` | new | Do you want to ask for work again? Say yes or no. | फिर से काम माँगना है? हाँ या ना बोलिए। | ପୁଣି କାମ ମାଗିବେ କି? ହଁ କିମ୍ବା ନା କୁହନ୍ତୁ। | మళ్ళీ పని అడగాలా? అవును లేదా కాదు అని చెప్పండి. | ಮತ್ತೆ ಕೆಲಸ ಕೇಳಬೇಕೆ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. |
| `returning_bye` | new | All right. Your receipt {rid} is safe. Goodbye. | ठीक है। आपकी रसीद {rid} सुरक्षित है। नमस्ते। | ଠିକ୍ ଅଛି। ଆପଣଙ୍କ ରସିଦ {rid} ସୁରକ୍ଷିତ ଅଛି। ନମସ୍କାର। | సరే. మీ రసీదు {rid} భద్రంగా ఉంది. నమస్కారం. | ಸರಿ. ನಿಮ್ಮ ರಸೀದಿ {rid} ಸುರಕ್ಷಿತವಾಗಿದೆ. ನಮಸ್ಕಾರ. |
| `farm_pause_kept` | new | All right, I am recording the date you gave. Work does not open during the pause, so the date for work counts from when the pause ends. | ठीक है, आपकी बताई तारीख़ ही दर्ज कर रहे हैं। रोक के दौरान काम नहीं खुलता, इसलिए काम की आख़िरी तारीख़ रोक ख़त्म होने के बाद से गिनी जाएगी। | ଠିକ୍ ଅଛି, ଆପଣ କହିଥିବା ତାରିଖ ହିଁ ରେକର୍ଡ କରୁଛୁ। ରୋକ ସମୟରେ କାମ ଖୋଲେ ନାହିଁ, ତେଣୁ କାମର ଶେଷ ତାରିଖ ରୋକ ଶେଷ ହେବା ପରଠାରୁ ଗଣାଯିବ। | సరే, మీరు చెప్పిన తేదీనే నమోదు చేస్తున్నాం. విరామ సమయంలో పని మొదలవదు, కాబట్టి పని చివరి తేదీ విరామం ముగిసిన తర్వాత నుండి లెక్కిస్తారు. | ಸರಿ, ನೀವು ಹೇಳಿದ ದಿನಾಂಕವನ್ನೇ ದಾಖಲಿಸುತ್ತಿದ್ದೇವೆ. ವಿರಾಮದ ಸಮಯದಲ್ಲಿ ಕೆಲಸ ಶುರುವಾಗುವುದಿಲ್ಲ, ಆದ್ದರಿಂದ ಕೆಲಸದ ಕೊನೆಯ ದಿನಾಂಕವನ್ನು ವಿರಾಮ ಮುಗಿದ ನಂತರದಿಂದ ಎಣಿಸಲಾಗುತ್ತದೆ. |
| `card_held_noted` | new | That's all right. Your request is recorded with today's date even without the card; the card number can be added later. | कोई बात नहीं। कार्ड के बिना भी आपकी माँग आज की तारीख़ से दर्ज होगी; कार्ड नंबर बाद में जोड़ा जा सकता है। | କିଛି ଅସୁବିଧା ନାହିଁ। କାର୍ଡ ବିନା ମଧ୍ୟ ଆପଣଙ୍କ ମାଗଣି ଆଜିର ତାରିଖରେ ରେକର୍ଡ ହେବ; କାର୍ଡ ନମ୍ବର ପରେ ଯୋଡ଼ାଯାଇପାରିବ। | పర్వాలేదు. కార్డు లేకపోయినా మీ అభ్యర్థన ఈ రోజు తేదీతో నమోదవుతుంది; కార్డు నంబర్‌ను తర్వాత చేర్చవచ్చు. | ಪರವಾಗಿಲ್ಲ. ಕಾರ್ಡ್ ಇಲ್ಲದಿದ್ದರೂ ನಿಮ್ಮ ಬೇಡಿಕೆ ಇಂದಿನ ದಿನಾಂಕದೊಂದಿಗೆ ದಾಖಲಾಗುತ್ತದೆ; ಕಾರ್ಡ್ ಸಂಖ್ಯೆಯನ್ನು ನಂತರ ಸೇರಿಸಬಹುದು. |
| `card_held_next` | new | Once the card number is added, the date for work will be fixed, counted from today. A union volunteer can write to the block office to get the card back. | कार्ड नंबर जुड़ते ही काम की आख़िरी तारीख़ तय होगी, आज से गिनकर। कार्ड लौटवाने के लिए प्रखंड को चिट्ठी यूनियन का साथी बना सकता है। | କାର୍ଡ ନମ୍ବର ଯୋଡ଼ାହେବା ମାତ୍ରେ କାମର ଶେଷ ତାରିଖ ସ୍ଥିର ହେବ, ଆଜିଠାରୁ ଗଣି। କାର୍ଡ ଫେରାଇ ଆଣିବା ପାଇଁ ବ୍ଲକକୁ ଚିଠି ସଂଘର ସାଥୀ ଲେଖିପାରିବେ। | కార్డు నంబర్ చేర్చగానే, ఈ రోజు నుండి లెక్కించి పని చివరి తేదీ నిర్ణయమవుతుంది. కార్డు తిరిగి ఇప్పించడానికి మండల కార్యాలయానికి లేఖను సంఘం సభ్యులు రాయగలరు. | ಕಾರ್ಡ್ ಸಂಖ್ಯೆ ಸೇರಿಸಿದ ತಕ್ಷಣ, ಇಂದಿನಿಂದ ಎಣಿಸಿ ಕೆಲಸದ ಕೊನೆಯ ದಿನಾಂಕ ನಿಗದಿಯಾಗುತ್ತದೆ. ಕಾರ್ಡ್ ಹಿಂಪಡೆಯಲು ತಾಲೂಕು ಕಚೇರಿಗೆ ಪತ್ರವನ್ನು ಸಂಘದವರು ಬರೆಯಬಹುದು. |

Read back after "Job card:" when the card is with someone else:

| Piece | English | हिंदी | ଓଡ଼ିଆ | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|---|---|
| `held` | with the panchayat, number to be added later | पंचायत के पास है, नंबर बाद में जुड़ेगा | ପଞ୍ଚାୟତ ପାଖରେ ଅଛି, ନମ୍ବର ପରେ ଯୋଡ଼ାଯିବ | పంచాయతీ దగ్గర ఉంది, నంబర్ తర్వాత చేరుస్తారు | ಪಂಚಾಯಿತಿ ಬಳಿ ಇದೆ, ಸಂಖ್ಯೆ ನಂತರ ಸೇರಿಸಲಾಗುವುದು |
| `held_other` | with someone else, number to be added later | किसी और के पास है, नंबर बाद में जुड़ेगा | ଅନ୍ୟ କାହା ପାଖରେ ଅଛି, ନମ୍ବର ପରେ ଯୋଡ଼ାଯିବ | వేరే వ్యక్తి దగ్గర ఉంది, నంబర్ తర్వాత చేరుస్తారు | ಬೇರೆಯವರ ಬಳಿ ಇದೆ, ಸಂಖ್ಯೆ ನಂತರ ಸೇರಿಸಲಾಗುವುದು |

Also new in 1.6.0, further down: the PDF texts `po_*`, `a_amount*`, `card_held*` and `holders` (section 7), and the letters `refusal.*`, `ombudsperson.*`, `card_return.*` and `r4.*` (section 9).

New in 1.6.1: the letter to the district Ombudsperson drafted before the due date, about a refused application only (no allowance yet). Printed text, written from the Hindi; `{placeholders}` are filled in by the app:

| Text | हिंदी (source) | ଓଡ଼ିଆ | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|---|
| `ombudsperson.early.title` | लोकपाल को शिकायत: पंचायत ने काम की माँग का आवेदन नहीं लिया | ଲୋକପାଳଙ୍କୁ ଅଭିଯୋଗ: ପଞ୍ଚାୟତ କାମ ମାଗଣି ଆବେଦନ ନେଲେ ନାହିଁ | అంబుడ్స్‌పర్సన్‌కు ఫిర్యాదు: పంచాయతీ పని దరఖాస్తును తీసుకోలేదు | ಒಂಬುಡ್ಸ್‌ಪರ್ಸನ್‌ಗೆ ದೂರು: ಪಂಚಾಯಿತಿ ಕೆಲಸದ ಅರ್ಜಿಯನ್ನು ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ |
| `ombudsperson.early.subject` | विषय: रसीद {rid} के काम की माँग के आवेदन को ग्राम पंचायत द्वारा न लेना या तारीख़ वाली पावती न देना | ବିଷୟ: ରସିଦ {rid} ର କାମ ମାଗଣି ଆବେଦନ ଗ୍ରାମ ପଞ୍ଚାୟତ ନ ନେବା କିମ୍ବା ତାରିଖ ଥିବା ପ୍ରାପ୍ତି ସ୍ୱୀକାର ନ ଦେବା | విషయం: రసీదు {rid} పని దరఖాస్తును గ్రామ పంచాయతీ తీసుకోకపోవడం లేదా తేదీతో కూడిన రసీదు ఇవ్వకపోవడం | ವಿಷಯ: ರಸೀದಿ {rid} ಕೆಲಸದ ಅರ್ಜಿಯನ್ನು ಗ್ರಾಮ ಪಂಚಾಯಿತಿ ತೆಗೆದುಕೊಳ್ಳದಿರುವುದು ಅಥವಾ ದಿನಾಂಕದ ರಸೀದಿ ನೀಡದಿರುವುದು |
| `ombudsperson.early.body` | हमने {recorded} को रोज़गार गारंटी के तहत काम की माँग दर्ज की थी (रसीद नंबर {rid})। {refused_on} को हमने बताया कि ग्राम पंचायत ने यह आवेदन नहीं लिया या इसकी तारीख़ वाली पावती नहीं दी।{history} | ଆମେ {recorded} ରେ ରୋଜଗାର ଗ୍ୟାରେଣ୍ଟି ଅଧୀନରେ କାମ ମାଗଣି ରେକର୍ଡ କରିଥିଲୁ (ରସିଦ ନମ୍ବର {rid})। {refused_on} ରେ ଆମେ ଜଣାଇଲୁ ଯେ ଗ୍ରାମ ପଞ୍ଚାୟତ ଏହି ଆବେଦନ ନେଲେ ନାହିଁ କିମ୍ବା ଏହାର ତାରିଖ ଥିବା ପ୍ରାପ୍ତି ସ୍ୱୀକାର ଦେଲେ ନାହିଁ।{history} | మేము {recorded} న ఉపాధి హామీ కింద పని కోసం అభ్యర్థన నమోదు చేశాం (రసీదు నంబర్ {rid}). గ్రామ పంచాయతీ ఈ దరఖాస్తును తీసుకోలేదని లేదా తేదీతో కూడిన రసీదు ఇవ్వలేదని {refused_on} న తెలియజేశాం.{history} | ನಾವು {recorded} ರಂದು ಉದ್ಯೋಗ ಖಾತರಿ ಅಡಿ ಕೆಲಸದ ಬೇಡಿಕೆ ದಾಖಲಿಸಿದ್ದೆವು (ರಸೀದಿ ಸಂಖ್ಯೆ {rid}). ಗ್ರಾಮ ಪಂಚಾಯಿತಿ ಈ ಅರ್ಜಿಯನ್ನು ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ ಅಥವಾ ದಿನಾಂಕದ ರಸೀದಿ ನೀಡಲಿಲ್ಲ ಎಂದು {refused_on} ರಂದು ತಿಳಿಸಿದೆವು.{history} |
| `ombudsperson.early.requests.1` | इस शिकायत को दर्ज करके पंजीकरण नंबर, तारीख़ और लेने वाले अधिकारी के पद के साथ पावती दी जाए। | ଏହି ଅଭିଯୋଗ ରେକର୍ଡ କରି ପଞ୍ଜୀକରଣ ନମ୍ବର, ତାରିଖ ଓ ଗ୍ରହଣକାରୀ ଅଧିକାରୀଙ୍କ ପଦବୀ ସହ ପ୍ରାପ୍ତି ସ୍ୱୀକାର ଦିଆଯାଉ। | ఈ ఫిర్యాదును నమోదు చేసి నమోదు నంబర్, తేదీ, తీసుకున్న అధికారి హోదాతో రసీదు ఇవ్వాలి. | ಈ ದೂರನ್ನು ದಾಖಲಿಸಿ ನೋಂದಣಿ ಸಂಖ್ಯೆ, ದಿನಾಂಕ ಮತ್ತು ಸ್ವೀಕರಿಸಿದ ಅಧಿಕಾರಿಯ ಹುದ್ದೆಯೊಂದಿಗೆ ರಸೀದಿ ನೀಡಬೇಕು. |
| `ombudsperson.early.requests.2` | काम की माँग का हमारा आवेदन दर्ज करवाकर हमें तारीख़ वाली पावती दिलाई जाए, और उसी तारीख़ से 15 दिन के अंदर काम दिलाया जाए। | ଆମ କାମ ମାଗଣି ଆବେଦନ ରେକର୍ଡ କରାଇ ଆମକୁ ତାରିଖ ଥିବା ପ୍ରାପ୍ତି ସ୍ୱୀକାର ଦିଆଯାଉ, ଏବଂ ସେହି ତାରିଖରୁ 15 ଦିନ ଭିତରେ କାମ ଦିଆଯାଉ। | మా పని దరఖాస్తును నమోదు చేయించి తేదీతో కూడిన రసీదు ఇప్పించాలి, ఆ తేదీ నుండి 15 రోజుల్లో పని ఇప్పించాలి. | ನಮ್ಮ ಕೆಲಸದ ಅರ್ಜಿಯನ್ನು ದಾಖಲಿಸಿ ದಿನಾಂಕದ ರಸೀದಿ ಕೊಡಿಸಬೇಕು, ಆ ದಿನಾಂಕದಿಂದ 15 ದಿನಗಳಲ್ಲಿ ಕೆಲಸ ಕೊಡಿಸಬೇಕು. |
| `ombudsperson.early.requests.3` | आवेदन न लेने या पावती न देने की ज़िम्मेदारी तय की जाए और धारा 27 के तहत कार्रवाई हो। | ଆବେଦନ ନ ନେବା କିମ୍ବା ପ୍ରାପ୍ତି ସ୍ୱୀକାର ନ ଦେବାର ଦାୟିତ୍ୱ ସ୍ଥିର କରାଯାଉ ଏବଂ ଧାରା 27 ଅଧୀନରେ କାର୍ଯ୍ୟାନୁଷ୍ଠାନ ନିଆଯାଉ। | దరఖాస్తు తీసుకోకపోవడం లేదా రసీదు ఇవ్వకపోవడానికి బాధ్యత నిర్ణయించి, సెక్షన్ 27 ప్రకారం చర్య తీసుకోవాలి. | ಅರ್ಜಿ ತೆಗೆದುಕೊಳ್ಳದಿರುವುದು ಅಥವಾ ರಸೀದಿ ನೀಡದಿರುವುದಕ್ಕೆ ಹೊಣೆ ನಿರ್ಧರಿಸಿ, ಸೆಕ್ಷನ್ 27 ರ ಪ್ರಕಾರ ಕ್ರಮ ಕೈಗೊಳ್ಳಬೇಕು. |
| `ombudsperson.early.law.1` | अनुसूची I, पैरा 29: हर ज़िले के लोकपाल मज़दूरों की शिकायतें सुनते हैं। | ଅନୁସୂଚୀ I, ଅନୁଚ୍ଛେଦ 29: ପ୍ରତ୍ୟେକ ଜିଲ୍ଲାର ଲୋକପାଳ ଶ୍ରମିକଙ୍କ ଅଭିଯୋଗ ଶୁଣନ୍ତି। | షెడ్యూల్ I, పేరా 29: ప్రతి జిల్లా అంబుడ్స్‌పర్సన్ కూలీల ఫిర్యాదులను వింటారు. | ಅನುಸೂಚಿ I, ಪ್ಯಾರಾ 29: ಪ್ರತಿ ಜಿಲ್ಲೆಯ ಒಂಬುಡ್ಸ್‌ಪರ್ಸನ್ ಕಾರ್ಮಿಕರ ದೂರುಗಳನ್ನು ಕೇಳುತ್ತಾರೆ. |
| `ombudsperson.early.law.2` | अनुसूची II, पैरा 2(1): हर माँग दर्ज हो और तारीख़ वाली पावती मिले। पैरा 2(3): आवेदन सीधे कार्यक्रम अधिकारी को भी दिया जा सकता है। धारा 11(1): काम आवेदन मिलने के 15 दिन के अंदर। | ଅନୁସୂଚୀ II, ଅନୁଚ୍ଛେଦ 2(1): ପ୍ରତ୍ୟେକ ମାଗଣି ରେକର୍ଡ ହେବ ଓ ତାରିଖ ଥିବା ପ୍ରାପ୍ତି ସ୍ୱୀକାର ମିଳିବ। ଅନୁଚ୍ଛେଦ 2(3): ଆବେଦନ ସିଧାସଳଖ କାର୍ଯ୍ୟକ୍ରମ ଅଧିକାରୀଙ୍କୁ ମଧ୍ୟ ଦିଆଯାଇପାରେ। ଧାରା 11(1): ଆବେଦନ ମିଳିବାର 15 ଦିନ ଭିତରେ କାମ। | షెడ్యూల్ II, పేరా 2(1): ప్రతి అభ్యర్థన నమోదు కావాలి, తేదీతో రసీదు ఇవ్వాలి. పేరా 2(3): దరఖాస్తును నేరుగా కార్యక్రమ అధికారికి కూడా ఇవ్వవచ్చు. సెక్షన్ 11(1): దరఖాస్తు అందిన 15 రోజుల్లో పని. | ಅನುಸೂಚಿ II, ಪ್ಯಾರಾ 2(1): ಪ್ರತಿ ಬೇಡಿಕೆ ದಾಖಲಾಗಬೇಕು ಮತ್ತು ದಿನಾಂಕವಿರುವ ರಸೀದಿ ಸಿಗಬೇಕು. ಪ್ಯಾರಾ 2(3): ಅರ್ಜಿಯನ್ನು ನೇರವಾಗಿ ಕಾರ್ಯಕ್ರಮ ಅಧಿಕಾರಿಗೂ ನೀಡಬಹುದು. ಸೆಕ್ಷನ್ 11(1): ಅರ್ಜಿ ಸಿಕ್ಕ 15 ದಿನಗಳಲ್ಲಿ ಕೆಲಸ. |
| `ombudsperson.early.law.3` | अनुसूची I, पैरा 28(e): शिकायत निवारण के इन प्रावधानों का पालन न करना अधिनियम का उल्लंघन है। धारा 27: उल्लंघन पर 10,000 रुपये तक का जुर्माना। | ଅନୁସୂଚୀ I, ଅନୁଚ୍ଛେଦ 28(e): ଅଭିଯୋଗ ନିବାରଣର ଏହି ବ୍ୟବସ୍ଥା ପାଳନ ନ କରିବା ଆଇନର ଉଲ୍ଲଂଘନ। ଧାରା 27: ଉଲ୍ଲଂଘନ ପାଇଁ 10,000 ଟଙ୍କା ପର୍ଯ୍ୟନ୍ତ ଜୋରିମାନା। | షెడ్యూల్ I, పేరా 28(e): ఫిర్యాదుల పరిష్కార నిబంధనలను పాటించకపోవడం చట్ట ఉల్లంఘన. సెక్షన్ 27: ఉల్లంఘనకు 10,000 రూపాయల వరకు జరిమానా. | ಅನುಸೂಚಿ I, ಪ್ಯಾರಾ 28(e): ದೂರು ಪರಿಹಾರದ ಈ ನಿಯಮಗಳನ್ನು ಪಾಲಿಸದಿರುವುದು ಕಾನೂನಿನ ಉಲ್ಲಂಘನೆ. ಸೆಕ್ಷನ್ 27: ಉಲ್ಲಂಘನೆಗೆ 10,000 ರೂಪಾಯಿವರೆಗೆ ದಂಡ. |
| `ombudsperson.early.law.4` | शिकायत निवारण नियम, 2026, नियम 4(4), 4(5): पावती में पंजीकरण नंबर, तारीख़ और लेने वाले अधिकारी का पद; भाषा, तरीक़े या प्रक्रिया की कमी के कारण शिकायत लेने से मना नहीं किया जा सकता। | ଅଭିଯୋଗ ନିବାରଣ ନିୟମ, 2026, ନିୟମ 4(4), 4(5): ପ୍ରାପ୍ତି ସ୍ୱୀକାରରେ ପଞ୍ଜୀକରଣ ନମ୍ବର, ତାରିଖ ଓ ଗ୍ରହଣକାରୀ ଅଧିକାରୀଙ୍କ ପଦବୀ; ଭାଷା, ପଦ୍ଧତି କିମ୍ବା ପ୍ରକ୍ରିୟାଗତ ତ୍ରୁଟି ପାଇଁ ଅଭିଯୋଗ ନେବାକୁ ମନା କରାଯାଇପାରିବ ନାହିଁ। | ఫిర్యాదుల పరిష్కార నియమాలు, 2026, నియమం 4(4), 4(5): రసీదులో నమోదు నంబర్, తేదీ, తీసుకున్న అధికారి హోదా; భాష, పద్ధతి లేదా ప్రక్రియ లోపం కారణంగా ఫిర్యాదును తిరస్కరించకూడదు. | ದೂರು ಪರಿಹಾರ ನಿಯಮಗಳು, 2026, ನಿಯಮ 4(4), 4(5): ರಸೀದಿಯಲ್ಲಿ ನೋಂದಣಿ ಸಂಖ್ಯೆ, ದಿನಾಂಕ ಮತ್ತು ಸ್ವೀಕರಿಸಿದ ಅಧಿಕಾರಿಯ ಹುದ್ದೆ; ಭಾಷೆ, ರೀತಿ ಅಥವಾ ಪ್ರಕ್ರಿಯೆಯ ಲೋಪದ ಕಾರಣಕ್ಕೆ ದೂರನ್ನು ನಿರಾಕರಿಸುವಂತಿಲ್ಲ. |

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
| `proof_phone` | Your request is recorded. Receipt number {rid}. Once more: {rid}. With this number, the application can be printed and stamped at the panchayat. | మీ అభ్యర్థన నమోదైంది, రసీదు నంబర్ {rid}. మళ్ళీ ఒకసారి: {rid}. ఈ నంబర్‌తో దరఖాస్తు ప్రింట్ తీసి పంచాయతీలో ముద్ర వేయించుకోవచ్చు. | ನಿಮ್ಮ ಬೇಡಿಕೆ ದಾಖಲಾಗಿದೆ, ರಸೀದಿ ಸಂಖ್ಯೆ {rid}. ಮತ್ತೊಮ್ಮೆ: {rid}. ಈ ಸಂಖ್ಯೆಯಿಂದ ಅರ್ಜಿ ಪ್ರಿಂಟ್ ತೆಗೆದು ಪಂಚಾಯಿತಿಯಲ್ಲಿ ಮುದ್ರೆ ಹಾಕಿಸಬಹುದು. |
| `share_ask` | Shall we send a copy to the workers' union? | కాపీని కూలీల సంఘానికి పంపమంటారా? | ಕಾಪಿಯನ್ನು ಕಾರ್ಮಿಕರ ಸಂಘಕ್ಕೆ ಕಳುಹಿಸಲೇ? |
| `share_yes` | A copy has been sent to the union. | కాపీ సంఘానికి పంపించాం. | ಕಾಪಿಯನ್ನು ಸಂಘಕ್ಕೆ ಕಳುಹಿಸಲಾಗಿದೆ. |
| `share_no` | Okay, the copy has not been shared with anyone. | సరే, కాపీ ఎవరికీ పంపలేదు. | ಸರಿ, ಕಾಪಿಯನ್ನು ಯಾರಿಗೂ ಕಳುಹಿಸಿಲ್ಲ. |
| `deadline` | You should get work by {due}. If you don't, tell the union volunteer. | {due} లోపు మీకు పని దొరకాలి. దొరకకపోతే, సంఘం వారికి చెప్పండి. | {due} ಒಳಗೆ ನಿಮಗೆ ಕೆಲಸ ಸಿಗಬೇಕು. ಸಿಗದಿದ್ದರೆ, ಸಂಘದವರಿಗೆ ತಿಳಿಸಿ. |
| `goodbye` | Thank you. Goodbye. | ధన్యవాదాలు. నమస్కారం. | ಧನ್ಯವಾದಗಳು. ನಮಸ್ಕಾರ. |
| `incomplete` | No problem. What we have so far is saved as an incomplete request, receipt number {rid}. Would you like a union volunteer to call you back? | పరవాలేదు. ఇప్పటివరకు ఇచ్చిన వివరాలు అసంపూర్ణ అభ్యర్థనగా సేవ్ అయ్యాయి, రసీదు నంబర్ {rid}. సంఘం నుండి ఎవరైనా మీకు తిరిగి కాల్ చేయాలా? | ಪರವಾಗಿಲ್ಲ. ಇಲ್ಲಿಯವರೆಗಿನ ಮಾಹಿತಿ ಅಪೂರ್ಣ ಬೇಡಿಕೆಯಾಗಿ ಸೇವ್ ಆಗಿದೆ, ರಸೀದಿ ಸಂಖ್ಯೆ {rid}. ಸಂಘದಿಂದ ಯಾರಾದರೂ ನಿಮಗೆ ಮರಳಿ ಕರೆ ಮಾಡಲೇ? |
| `callback_yes` | Okay, the union will call you back on this number. | సరే, సంఘం నుండి ఇదే నంబర్‌కు కాల్ వస్తుంది. | ಸರಿ, ಸಂಘದಿಂದ ಇದೇ ಸಂಖ್ಯೆಗೆ ಕರೆ ಬರುತ್ತದೆ. |
| `callback_no` | Okay. You can call again any time. | సరే. మీకు ఎప్పుడు కావాలంటే అప్పుడు మళ్ళీ కాల్ చేయవచ్చు. | ಸರಿ. ನಿಮಗೆ ಬೇಕಾದಾಗ ಮತ್ತೆ ಕರೆ ಮಾಡಬಹುದು. |
| `jobcard_photo_offer` | I couldn't get the job card number clearly. Can you send a photo of the job card? | జాబ్ కార్డు నంబర్ స్పష్టంగా దొరకలేదు. జాబ్ కార్డు ఫోటో పంపగలరా? | ಜಾಬ್ ಕಾರ್ಡ್ ಸಂಖ್ಯೆ ಸ್ಪಷ್ಟವಾಗಿ ಸಿಗಲಿಲ್ಲ. ಜಾಬ್ ಕಾರ್ಡ್‌ನ ಫೋಟೋ ಕಳುಹಿಸಬಹುದೇ? |
| `photo_button` | Press the photo button and send a photo of the job card. | ఫోటో బటన్ నొక్కి జాబ్ కార్డు ఫోటో పంపండి. | ಫೋಟೋ ಬಟನ್ ಒತ್ತಿ ಜಾಬ್ ಕಾರ್ಡ್‌ನ ಫೋಟೋ ಕಳುಹಿಸಿ. |
| `photo_not_now` | No photo is needed right now. | ఇప్పుడు ఫోటో అవసరం లేదు. | ಈಗ ಫೋಟೋ ಬೇಕಾಗಿಲ್ಲ. |
| `photo_received` | Photo received. The job card number will be checked from the photo. | ఫోటో అందింది. జాబ్ కార్డు నంబర్‌ను ఫోటో నుండి తనిఖీ చేస్తాం. | ಫೋಟೋ ಸಿಕ್ಕಿತು. ಜಾಬ್ ಕಾರ್ಡ್ ಸಂಖ್ಯೆಯನ್ನು ಫೋಟೋದಿಂದ ಪರಿಶೀಲಿಸಲಾಗುವುದು. |
| `silence_end` | I can't hear you, so I'm ending the call. Please call again when it suits you. | మీ మాట వినపడటం లేదు, అందుకే కాల్ ముగిస్తున్నాం. వీలైనప్పుడు మళ్ళీ కాల్ చేయండి. | ನಿಮ್ಮ ಧ್ವನಿ ಕೇಳಿಸುತ್ತಿಲ್ಲ, ಹಾಗಾಗಿ ಕರೆ ಮುಗಿಸುತ್ತಿದ್ದೇವೆ. ಅನುಕೂಲವಾದಾಗ ಮತ್ತೆ ಕರೆ ಮಾಡಿ. |
| `consent_unclear_end` | I couldn't hear clearly. Nothing has been saved. Please call again. | మాట స్పష్టంగా వినపడలేదు. ఏదీ సేవ్ చేయలేదు. మళ్ళీ కాల్ చేయండి. | ಧ್ವನಿ ಸ್ಪಷ್ಟವಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ. ಏನನ್ನೂ ಸೇವ್ ಮಾಡಿಲ್ಲ. ಮತ್ತೆ ಕರೆ ಮಾಡಿ. |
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
| `repeat_lead` | Sure, here it is again. | తప్పకుండా, మళ్ళీ వినండి. | ಖಂಡಿತ, ಮತ್ತೆ ಕೇಳಿ. |
| `confused_lead` | No problem, let me ask it more simply. | పరవాలేదు, సులభంగా అడుగుతాను. | ಪರವಾಗಿಲ್ಲ, ಸುಲಭವಾಗಿ ಕೇಳುತ್ತೇನೆ. |
| `consent_simple` | This call is to ask the panchayat for work, and you will get a receipt for it. The call will be recorded. Shall we start? Say yes or no. | ఈ కాల్ పంచాయతీని పని అడగడానికి, దానికి మీకు రసీదు వస్తుంది. మాటలు రికార్డ్ అవుతాయి. మొదలు పెడదామా? అవును లేదా కాదు అని చెప్పండి. | ಈ ಕರೆ ಪಂಚಾಯಿತಿಯಿಂದ ಕೆಲಸ ಕೇಳಲು, ಅದಕ್ಕೆ ನಿಮಗೆ ರಸೀದಿ ಸಿಗುತ್ತದೆ. ಮಾತು ರೆಕಾರ್ಡ್ ಆಗುತ್ತದೆ. ಶುರು ಮಾಡೋಣವೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. |
| `checkin_simple` | Did the panchayat give you work? Say yes or no. | పంచాయతీ నుండి పని దొరికిందా? అవును లేదా కాదు అని చెప్పండి. | ಪಂಚಾಯಿತಿಯಿಂದ ಕೆಲಸ ಸಿಕ್ಕಿತೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. |
| `drafts_offer_simple` | Since you didn't get work, you can get an allowance. Shall we write the allowance request and a complaint for you? Say yes or no. | పని దొరకలేదు కాబట్టి మీకు భృతి రావచ్చు. భృతి దరఖాస్తు, ఫిర్యాదు మేము రాసి పెట్టమంటారా? అవును లేదా కాదు అని చెప్పండి. | ಕೆಲಸ ಸಿಗದ ಕಾರಣ ನಿಮಗೆ ಭತ್ಯೆ ಸಿಗಬಹುದು. ಭತ್ಯೆ ಅರ್ಜಿ ಮತ್ತು ದೂರು ನಾವು ಬರೆದುಕೊಡಲೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. |
| `allowance_offer_simple` | Since you didn't get work, you can get an allowance. Shall we write the allowance request for you? Say yes or no. | పని దొరకలేదు కాబట్టి మీకు భృతి రావచ్చు. భృతి దరఖాస్తు మేము రాసి పెట్టమంటారా? అవును లేదా కాదు అని చెప్పండి. | ಕೆಲಸ ಸಿಗದ ಕಾರಣ ನಿಮಗೆ ಭತ್ಯೆ ಸಿಗಬಹುದು. ಭತ್ಯೆ ಅರ್ಜಿ ನಾವು ಬರೆದುಕೊಡಲೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. |
| `wages_simple` | Did you get the money for your work? Say yes or no. | మీ పని డబ్బులు వచ్చాయా? అవును లేదా కాదు అని చెప్పండి. | ನಿಮ್ಮ ಕೆಲಸದ ಹಣ ಬಂತೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. |
| `grievance_simple` | After the complaint, did you get work or the allowance? Say yes or no. | ఫిర్యాదు తర్వాత మీకు పని లేదా భృతి దొరికిందా? అవును లేదా కాదు అని చెప్పండి. | ದೂರಿನ ನಂತರ ನಿಮಗೆ ಕೆಲಸ ಅಥವಾ ಭತ್ಯೆ ಸಿಕ್ಕಿತೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. |
| `consent_confused_end` | No problem. Nothing has been saved. A union volunteer can explain this to you: {union_phone}. Call again whenever you like. | పరవాలేదు. ఇప్పుడు ఏదీ సేవ్ కాలేదు. సంఘం వారు మీకు ఇది వివరిస్తారు: {union_phone}. ఎప్పుడైనా మళ్ళీ కాల్ చేయండి. | ಪರವಾಗಿಲ್ಲ. ಈಗ ಏನೂ ಸೇವ್ ಆಗಿಲ್ಲ. ಸಂಘದವರು ನಿಮಗೆ ಇದನ್ನು ವಿವರಿಸುತ್ತಾರೆ: {union_phone}. ಯಾವಾಗ ಬೇಕಾದರೂ ಮತ್ತೆ ಕರೆ ಮಾಡಿ. |
| `checkin_confused_end` | No problem. Nothing on your receipt has changed. A union volunteer will talk to you and find out. Goodbye. | పరవాలేదు. మీ రసీదులో ఏమీ మారలేదు. సంఘం వారు మీతో మాట్లాడి తెలుసుకుంటారు. నమస్కారం. | ಪರವಾಗಿಲ್ಲ. ನಿಮ್ಮ ರಸೀದಿಯಲ್ಲಿ ಏನೂ ಬದಲಾಗಿಲ್ಲ. ಸಂಘದವರು ನಿಮ್ಮ ಜೊತೆ ಮಾತಾಡಿ ತಿಳಿದುಕೊಳ್ಳುತ್ತಾರೆ. ನಮಸ್ಕಾರ. |
| `checkin_clarify_work` | Understood, the money hasn't come. First tell me: did you get work? Say yes or no. | అర్థమైంది, డబ్బులు రాలేదు. ముందు ఇది చెప్పండి: మీకు పని దొరికిందా? అవును లేదా కాదు అని చెప్పండి. | ಅರ್ಥವಾಯಿತು, ಹಣ ಬಂದಿಲ್ಲ. ಮೊದಲು ಇದು ಹೇಳಿ: ನಿಮಗೆ ಕೆಲಸ ಸಿಕ್ಕಿತೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. |
| `wages_noted` | Wages must be paid within 15 days of the muster roll closing, and a delay earns compensation. We've noted that the money hasn't come. A union volunteer will add the muster roll date and prepare a wage-delay claim. | మస్టర్ రోల్ మూసిన 15 రోజుల్లో కూలి డబ్బులు ఇవ్వాలి, ఆలస్యమైతే పరిహారం కూడా వస్తుంది. డబ్బులు రాలేదని మేము నమోదు చేశాం. సంఘం వారు మస్టర్ రోల్ తేదీ చేర్చి, కూలి ఆలస్యంపై ఫిర్యాదు సిద్ధం చేస్తారు. | ಮಸ್ಟರ್ ರೋಲ್ ಮುಚ್ಚಿದ 15 ದಿನಗಳಲ್ಲಿ ಕೂಲಿ ಹಣ ಕೊಡಬೇಕು, ತಡವಾದರೆ ಪರಿಹಾರವೂ ಸಿಗುತ್ತದೆ. ಹಣ ಬಂದಿಲ್ಲ ಎಂದು ನಾವು ಬರೆದುಕೊಂಡಿದ್ದೇವೆ. ಸಂಘದವರು ಮಸ್ಟರ್ ರೋಲ್ ದಿನಾಂಕ ಸೇರಿಸಿ, ಕೂಲಿ ತಡದ ಬಗ್ಗೆ ದೂರು ಸಿದ್ಧಮಾಡುತ್ತಾರೆ. |
| `steps_end_saved` | This call has to end now. What you told me so far is saved as an incomplete request, receipt number {rid}. Once more: {rid}. A union volunteer will call you back on this number to finish it. | ఈ కాల్ ఇప్పుడు ముగించాల్సి వస్తోంది. ఇప్పటివరకు ఇచ్చిన వివరాలు అసంపూర్ణ అభ్యర్థనగా సేవ్ అయ్యాయి, రసీదు నంబర్ {rid}. మళ్ళీ ఒకసారి: {rid}. సంఘం వారు ఇదే నంబర్‌కు కాల్ చేసి దీన్ని పూర్తి చేస్తారు. | ಈ ಕರೆಯನ್ನು ಈಗ ಮುಗಿಸಬೇಕಾಗಿದೆ. ಇಲ್ಲಿಯವರೆಗಿನ ಮಾಹಿತಿ ಅಪೂರ್ಣ ಬೇಡಿಕೆಯಾಗಿ ಸೇವ್ ಆಗಿದೆ, ರಸೀದಿ ಸಂಖ್ಯೆ {rid}. ಮತ್ತೊಮ್ಮೆ: {rid}. ಸಂಘದವರು ಇದೇ ಸಂಖ್ಯೆಗೆ ಕರೆ ಮಾಡಿ ಇದನ್ನು ಪೂರ್ಣಗೊಳಿಸುತ್ತಾರೆ. |
| `steps_end_receipt` | This call has to end now. Your receipt number is {rid}. Once more: {rid}. Thank you. | ఈ కాల్ ఇప్పుడు ముగించాల్సి వస్తోంది. మీ రసీదు నంబర్ {rid}. మళ్ళీ ఒకసారి: {rid}. ధన్యవాదాలు. | ಈ ಕರೆಯನ್ನು ಈಗ ಮುಗಿಸಬೇಕಾಗಿದೆ. ನಿಮ್ಮ ರಸೀದಿ ಸಂಖ್ಯೆ {rid}. ಮತ್ತೊಮ್ಮೆ: {rid}. ಧನ್ಯವಾದಗಳು. |
| `steps_end_nothing` | This call has to end now. Nothing has been saved. Please call again. | ఈ కాల్ ఇప్పుడు ముగించాల్సి వస్తోంది. ఏదీ సేవ్ చేయలేదు. దయచేసి మళ్ళీ కాల్ చేయండి. | ಈ ಕರೆಯನ್ನು ಈಗ ಮುಗಿಸಬೇಕಾಗಿದೆ. ಏನನ್ನೂ ಸೇವ್ ಮಾಡಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಕರೆ ಮಾಡಿ. |
| `steps_end_checkin` | This call has to end now. Your answers so far are saved. A union volunteer will call you on this number. | ఈ కాల్ ఇప్పుడు ముగించాల్సి వస్తోంది. ఇప్పటివరకు మీ జవాబులు సేవ్ అయ్యాయి. సంఘం నుండి ఇదే నంబర్‌కు కాల్ వస్తుంది. | ಈ ಕರೆಯನ್ನು ಈಗ ಮುಗಿಸಬೇಕಾಗಿದೆ. ಇಲ್ಲಿಯವರೆಗಿನ ನಿಮ್ಮ ಉತ್ತರಗಳು ಸೇವ್ ಆಗಿವೆ. ಸಂಘದಿಂದ ಇದೇ ಸಂಖ್ಯೆಗೆ ಕರೆ ಬರುತ್ತದೆ. |
| `checkin_no_due_amount` | You may be eligible for an unemployment allowance. If you get no work for the {days} days you asked for, by law it comes to at least {amount} rupees. | మీకు నిరుద్యోగ భృతి రావచ్చు. మీరు అడిగిన {days} రోజుల పని దొరకకపోతే, చట్టం ప్రకారం ఇది కనీసం {amount} రూపాయలు అవుతుంది. | ನಿಮಗೆ ನಿರುದ್ಯೋಗ ಭತ್ಯೆ ಸಿಗಬಹುದು. ನೀವು ಕೇಳಿದ {days} ದಿನಗಳ ಕೆಲಸ ಸಿಗದಿದ್ದರೆ, ಕಾನೂನಿನ ಪ್ರಕಾರ ಇದು ಕನಿಷ್ಠ {amount} ರೂಪಾಯಿ ಆಗುತ್ತದೆ. |
| `complaint_summary` | If you say yes, the complaint will say that you asked for work on {asked} and got none by {due}, and it will ask the block office for work and the allowance. | మీరు అవును అంటే, మీరు {asked} న పని అడిగారని, {due} వరకు పని దొరకలేదని ఫిర్యాదులో రాస్తాం, మండల కార్యాలయాన్ని పని, భృతి ఇవ్వమని కోరతాం. | ನೀವು ಹೌದು ಎಂದರೆ, ನೀವು {asked} ರಂದು ಕೆಲಸ ಕೇಳಿದ್ದೀರಿ, {due} ರವರೆಗೆ ಕೆಲಸ ಸಿಗಲಿಲ್ಲ ಎಂದು ದೂರಿನಲ್ಲಿ ಬರೆಯುತ್ತೇವೆ, ತಾಲೂಕು ಕಚೇರಿಯಿಂದ ಕೆಲಸ ಮತ್ತು ಭತ್ಯೆ ಕೇಳುತ್ತೇವೆ. |
| `refusal_heard` | The panchayat must accept every application and give a dated receipt. Refusing is against the law. You can also apply directly to the block Programme Officer. | పంచాయతీ ప్రతి దరఖాస్తును తీసుకుని, తేదీతో రసీదు ఇవ్వాలి. నిరాకరించడం చట్ట విరుద్ధం. మీరు నేరుగా మండల కార్యక్రమ అధికారికి కూడా దరఖాస్తు ఇవ్వవచ్చు. | ಪಂಚಾಯಿತಿ ಪ್ರತಿಯೊಂದು ಅರ್ಜಿಯನ್ನು ತೆಗೆದುಕೊಂಡು, ದಿನಾಂಕದ ರಸೀದಿ ಕೊಡಬೇಕು. ನಿರಾಕರಿಸುವುದು ಕಾನೂನಿಗೆ ವಿರುದ್ಧ. ನೀವು ನೇರವಾಗಿ ತಾಲೂಕು ಕಾರ್ಯಕ್ರಮ ಅಧಿಕಾರಿಗೂ ಅರ್ಜಿ ಕೊಡಬಹುದು. |
| `refusal_offer` | Shall we prepare the application for the block office and a complaint about the refusal? The union will submit them with you. | మండల కార్యాలయానికి దరఖాస్తు, నిరాకరణపై ఫిర్యాదు తయారు చేయమంటారా? సంఘం వాటిని మీతో కలిసి సమర్పిస్తుంది. | ತಾಲೂಕು ಕಚೇರಿಗೆ ಅರ್ಜಿ ಮತ್ತು ನಿರಾಕರಣೆಯ ಬಗ್ಗೆ ದೂರು ತಯಾರಿಸಲೇ? ಸಂಘ ಅವನ್ನು ನಿಮ್ಮೊಂದಿಗೆ ಸಲ್ಲಿಸುತ್ತದೆ. |
| `refusal_offer_simple` | Shall we make the application for the block office and the complaint? Say yes or no. | మండల కార్యాలయానికి దరఖాస్తు, ఫిర్యాదు తయారు చేయమంటారా? అవును లేదా కాదు అని చెప్పండి. | ತಾಲೂಕು ಕಚೇರಿಗೆ ಅರ್ಜಿ ಮತ್ತು ದೂರು ತಯಾರಿಸಲೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. |
| `refusal_drafted` | The application for the block office and the complaint are ready and have been sent to the union. You should get work within 15 days of the block office's dated receipt. | మండల కార్యాలయానికి దరఖాస్తు, ఫిర్యాదు సిద్ధంగా ఉన్నాయి, సంఘానికి పంపాం. మండల కార్యాలయం ఇచ్చే రసీదు తేదీ నుండి 15 రోజుల్లో పని దొరకాలి. | ತಾಲೂಕು ಕಚೇರಿಗೆ ಅರ್ಜಿ ಮತ್ತು ದೂರು ಸಿದ್ಧವಾಗಿವೆ, ಸಂಘಕ್ಕೆ ಕಳುಹಿಸಿದ್ದೇವೆ. ತಾಲೂಕು ಕಚೇರಿಯ ರಸೀದಿಯ ದಿನಾಂಕದಿಂದ 15 ದಿನಗಳಲ್ಲಿ ಕೆಲಸ ಸಿಗಬೇಕು. |
| `pickup` | You can collect the printed application from {name}: {where}. | ముద్రించిన దరఖాస్తు {name} దగ్గర దొరుకుతుంది: {where}. | ಮುದ್ರಿಸಿದ ಅರ್ಜಿ {name} ಅವರ ಬಳಿ ಸಿಗುತ್ತದೆ: {where}. |
| `grievance_day` | There is a grievance day every {day}. You can also raise your complaint in person that day. | ప్రతి {day} ఫిర్యాదుల దినం ఉంటుంది. ఆ రోజు మీరు స్వయంగా కూడా ఫిర్యాదు చెప్పవచ్చు. | ಪ್ರತಿ {day} ದೂರು ದಿನ ಇರುತ್ತದೆ. ಆ ದಿನ ನೀವೇ ಖುದ್ದಾಗಿ ದೂರು ಹೇಳಬಹುದು. |
| `returning_name` | Namaste, I am Kaam Ki Rasid. Am I speaking with {name}? | నమస్కారం, నేను కామ్ కీ రసీద్. మీరు {name} గారేనా? | ನಮಸ್ಕಾರ, ನಾನು ಕಾಮ್ ಕೀ ರಸೀದ್. ನೀವು {name} ಅವರೇನಾ? |
| `consent_again` | All right. This call will be recorded as proof of a request for work. Shall we start? | సరే. పని అడిగారని రుజువు కోసం ఈ కాల్ రికార్డ్ అవుతుంది. మొదలు పెడదామా? | ಸರಿ. ಕೆಲಸ ಕೇಳಿದ್ದಕ್ಕೆ ಪುರಾವೆಯಾಗಿ ಈ ಕರೆ ರೆಕಾರ್ಡ್ ಆಗುತ್ತದೆ. ಶುರು ಮಾಡೋಣವೇ? |
| `returning_waiting` | Your receipt {rid} is on record. Work is due by {due}. | మీ రసీదు {rid} నమోదై ఉంది. పని ఇవ్వాల్సిన చివరి తేదీ {due}. | ನಿಮ್ಮ ರಸೀದಿ {rid} ದಾಖಲಾಗಿದೆ. ಕೆಲಸ ಕೊಡಬೇಕಾದ ಕೊನೆಯ ದಿನಾಂಕ {due}. |
| `returning_late` | On your receipt {rid}, the date for work, {due}, has passed. | మీ రసీదు {rid} పై పని చివరి తేదీ, {due}, దాటిపోయింది. | ನಿಮ್ಮ ರಸೀದಿ {rid} ನಲ್ಲಿ ಕೆಲಸದ ಕೊನೆಯ ದಿನಾಂಕ, {due}, ಮುಗಿದಿದೆ. |
| `returning_complaint` | On your receipt {rid}, a complaint was filed on {date}. | మీ రసీదు {rid} పై {date} న ఫిర్యాదు ఇచ్చారు. | ನಿಮ್ಮ ರಸೀದಿ {rid} ಮೇಲೆ {date} ರಂದು ದೂರು ನೀಡಲಾಗಿದೆ. |
| `returning_work` | Your receipt {rid} shows that work was given. | మీ రసీదు {rid} పై పని దొరికిందని నమోదై ఉంది. | ನಿಮ್ಮ ರಸೀದಿ {rid} ನಲ್ಲಿ ಕೆಲಸ ಸಿಕ್ಕಿದೆ ಎಂದು ದಾಖಲಾಗಿದೆ. |
| `returning_incomplete` | Your receipt {rid} is incomplete. A union volunteer can help you complete it. | మీ రసీదు {rid} అసంపూర్తిగా ఉంది. సంఘం సభ్యుల సహాయంతో దాన్ని పూర్తి చేయవచ్చు. | ನಿಮ್ಮ ರಸೀದಿ {rid} ಅಪೂರ್ಣವಾಗಿದೆ. ಸಂಘದ ಸದಸ್ಯರ ಸಹಾಯದಿಂದ ಅದನ್ನು ಪೂರ್ಣಗೊಳಿಸಬಹುದು. |
| `returning_new` | Do you want to ask for work again? If you say yes, this call will also be recorded as proof. | మీరు మళ్ళీ పని అడగాలనుకుంటున్నారా? అవును అంటే, ఈ కాల్ కూడా రుజువు కోసం రికార్డ్ అవుతుంది. | ನೀವು ಮತ್ತೆ ಕೆಲಸ ಕೇಳಬೇಕೆ? ಹೌದು ಎಂದರೆ, ಈ ಕರೆಯೂ ಪುರಾವೆಗಾಗಿ ರೆಕಾರ್ಡ್ ಆಗುತ್ತದೆ. |
| `returning_new_simple` | Do you want to ask for work again? Say yes or no. | మళ్ళీ పని అడగాలా? అవును లేదా కాదు అని చెప్పండి. | ಮತ್ತೆ ಕೆಲಸ ಕೇಳಬೇಕೆ? ಹೌದು ಅಥವಾ ಇಲ್ಲ ಎಂದು ಹೇಳಿ. |
| `returning_bye` | All right. Your receipt {rid} is safe. Goodbye. | సరే. మీ రసీదు {rid} భద్రంగా ఉంది. నమస్కారం. | ಸರಿ. ನಿಮ್ಮ ರಸೀದಿ {rid} ಸುರಕ್ಷಿತವಾಗಿದೆ. ನಮಸ್ಕಾರ. |
| `farm_pause_kept` | All right, I am recording the date you gave. Work does not open during the pause, so the date for work counts from when the pause ends. | సరే, మీరు చెప్పిన తేదీనే నమోదు చేస్తున్నాం. విరామ సమయంలో పని మొదలవదు, కాబట్టి పని చివరి తేదీ విరామం ముగిసిన తర్వాత నుండి లెక్కిస్తారు. | ಸರಿ, ನೀವು ಹೇಳಿದ ದಿನಾಂಕವನ್ನೇ ದಾಖಲಿಸುತ್ತಿದ್ದೇವೆ. ವಿರಾಮದ ಸಮಯದಲ್ಲಿ ಕೆಲಸ ಶುರುವಾಗುವುದಿಲ್ಲ, ಆದ್ದರಿಂದ ಕೆಲಸದ ಕೊನೆಯ ದಿನಾಂಕವನ್ನು ವಿರಾಮ ಮುಗಿದ ನಂತರದಿಂದ ಎಣಿಸಲಾಗುತ್ತದೆ. |
| `card_held_noted` | That's all right. Your request is recorded with today's date even without the card; the card number can be added later. | పర్వాలేదు. కార్డు లేకపోయినా మీ అభ్యర్థన ఈ రోజు తేదీతో నమోదవుతుంది; కార్డు నంబర్‌ను తర్వాత చేర్చవచ్చు. | ಪರವಾಗಿಲ್ಲ. ಕಾರ್ಡ್ ಇಲ್ಲದಿದ್ದರೂ ನಿಮ್ಮ ಬೇಡಿಕೆ ಇಂದಿನ ದಿನಾಂಕದೊಂದಿಗೆ ದಾಖಲಾಗುತ್ತದೆ; ಕಾರ್ಡ್ ಸಂಖ್ಯೆಯನ್ನು ನಂತರ ಸೇರಿಸಬಹುದು. |
| `card_held_next` | Once the card number is added, the date for work will be fixed, counted from today. A union volunteer can write to the block office to get the card back. | కార్డు నంబర్ చేర్చగానే, ఈ రోజు నుండి లెక్కించి పని చివరి తేదీ నిర్ణయమవుతుంది. కార్డు తిరిగి ఇప్పించడానికి మండల కార్యాలయానికి లేఖను సంఘం సభ్యులు రాయగలరు. | ಕಾರ್ಡ್ ಸಂಖ್ಯೆ ಸೇರಿಸಿದ ತಕ್ಷಣ, ಇಂದಿನಿಂದ ಎಣಿಸಿ ಕೆಲಸದ ಕೊನೆಯ ದಿನಾಂಕ ನಿಗದಿಯಾಗುತ್ತದೆ. ಕಾರ್ಡ್ ಹಿಂಪಡೆಯಲು ತಾಲೂಕು ಕಚೇರಿಗೆ ಪತ್ರವನ್ನು ಸಂಘದವರು ಬರೆಯಬಹುದು. |
| `checkin_unclear_end` | I couldn't hear clearly. A union volunteer will call you on this number. | మాట స్పష్టంగా వినపడలేదు. సంఘం నుండి ఇదే నంబర్‌కు కాల్ వస్తుంది. | ಧ್ವನಿ ಸ್ಪಷ್ಟವಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ. ಸಂಘದಿಂದ ಇದೇ ಸಂಖ್ಯೆಗೆ ಕರೆ ಬರುತ್ತದೆ. |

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
| `held` | with the panchayat, number to be added later | పంచాయతీ దగ్గర ఉంది, నంబర్ తర్వాత చేరుస్తారు | ಪಂಚಾಯಿತಿ ಬಳಿ ಇದೆ, ಸಂಖ್ಯೆ ನಂತರ ಸೇರಿಸಲಾಗುವುದು |
| `held_other` | with someone else, number to be added later | వేరే వ్యక్తి దగ్గర ఉంది, నంబర్ తర్వాత చేరుస్తారు | ಬೇರೆಯವರ ಬಳಿ ಇದೆ, ಸಂಖ್ಯೆ ನಂತರ ಸೇರಿಸಲಾಗುವುದು |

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
| Card | కార్డు, కార్డుని, కార్డును, కార్డ్ | ಕಾರ್ಡನ್ನು, ಕಾರ್ಡು, ಕಾರ್ಡ್, ಕಾರ್ಡ್ನ್ನು |
| Slash in a job card | స్లాష, స్లాష్ | ಸ್ಲಾಶ್, ಸ್ಲಾಷ್, ಸ್ಲ್ಯಾಶ್, ಸ್ಲ್ಯಾಷ್ |
| "Leave it" / cancel (counts as no) | క్యాన్సల్, క్యాన్సిల్, వదిలెయ్, వదిలేయండి, వదిలేయి, వద్దులే | ಕ್ಯಾನ್ಸಲ್, ಬಿಟ್ಟು ಬಿಡಿ, ಬಿಟ್ಟುಬಿಡಿ, ಬಿಟ್ಬಿಡಿ |
| Language names ("తెలుగులో మాట్లాడండి") | ఒడియా, ఒరియా, కన్నడ, తెలుగు, హిందీ, హిందీలో | ಒಡಿಯಾ, ಒರಿಯಾ, ಕನ್ನಡ, ತೆಲುಗು, ಹಿಂದಿ, ಹಿಂದಿಯಲ್ಲಿ |

**New in 1.5.0: confusion, "say again" and wages.** A whole phrase must match, so "नहीं, समझ गया" (no, I understood) stays a plain no. Add any everyday way of saying these that is missing.

| Meaning | हिंदी | ଓଡ଼ିଆ | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|---|
| "I didn't understand" (asked again in simpler words, never a no) | क्या मतलब, नही पता, नही समझा, नही समझी, नहीं पता, नहीं मालूम, नहीं समझा, नहीं समझी, नहीं समझे, ना पता, ना बुझनी, ना बुझाइल, ना बुझाता, पता नही, पता नहीं, पता ना, बुझा ना, बुझाइल ना, मतलब क्या, मालूम नहीं, समझ नही, समझ नहीं, समझ मे नहीं, समझ में नहीं, समझा नहीं, समझी नहीं, समझे नहीं | ଜାଣି ନାହିଂ, ଜାଣିନାହିଂ, ଜାଣିନି, ଜାଣେ ନାହିଂ, ଜାଣେନା, ବୁଝି ପାରିଲି ନାହିଂ, ବୁଝିପାରିଲି ନାହିଂ, ବୁଝିପାରିଲିନି, ବୁଝିପାରୁନି, ବୁଝିଲି ନାହିଂ, ବୁଝିଲିନି | అర్థం కాలే, అర్థం కాలేదు, అర్థం కావడం లేదు, అర్థంకాలేదు, అర్ధం కాలేదు, అర్ధంకాలేదు, తెలియదండి, తెలియదు, తెలియలేదు, తెలీదండి, తెలీదు | ಅರ್ಥ ಆಗಲಿಲ್ಲ, ಅರ್ಥ ಆಗಿಲ್ಲ, ಅರ್ಥ ಆಗ್ಲಿಲ್ಲ, ಅರ್ಥವಾಗಲಿಲ್ಲ, ಅರ್ಥವಾಗಿಲ್ಲ, ಗೊತ್ತಾಗಲಿಲ್ಲ, ಗೊತ್ತಾಗಿಲ್ಲ, ಗೊತ್ತಿಲ್ರೀ, ಗೊತ್ತಿಲ್ಲ, ಗೊತ್ತಿಲ್ಲಾ |
| "Say it again" (the question is repeated) | एक बार और, एक बार फिर, क्या, क्या कहा, क्या बोला, क्या बोलीं, क्या बोले, दुबारा, दोबारा, धीमे, धीरे, फिर बोलिए, फिर बोलो, फिर से, फिरसे, हैं | ଆଉ ଥରେ, ଆଉଥରେ, କଅଣ, କଣ, କଣ କହିଲେ, ଧୀରେ, ପୁଣି, ପୁଣିଥରେ | ఇంకోసారి, ఏంటి, ఏమన్నారు, ఏమి, ఏమిటి, మరోసారి, మళ్లీ, మళ్ళీ, మెల్లగా | ಇನ್ನೊಮ್ಮೆ, ಏನಂದ್ರಿ, ಏನು, ಏನು ಹೇಳಿದ್ರಿ, ಏನ್, ನಿಧಾನ, ನಿಧಾನವಾಗಿ, ಮತ್ತೆ, ಮತ್ತೊಮ್ಮೆ |
| Work (in "work came, the money didn't") | काम | କାମ | పని, పనులు | ಕೆಲಸ, ಕೆಲ್ಸ |
| Money / wages | तनख्वाह, पइसा, पईसा, पगार, पेमेंट, पैसा, पैसे, भुगतान, मजदूरी, मजुरी, मजूरी | ଟଙ୍କା, ପଇସା, ପେମେଣ୍ଟ, ମଜୁରି, ମଜୁରୀ | కూలి, కూలీ, జీతం, డబ్బు, డబ్బులు, పేమెంట్, వేతనం | ಕೂಲಿ, ದುಡ್ಡು, ಪೇಮೆಂಟ್, ವೇತನ, ಸಂಬಳ, ಹಣ |

**New in 1.6.0: "the panchayat refused it" and "the card is with the mukhiya".** A refusal needs the application (or whoever refused) named; "the card is with ..." needs the card named (or the card question asked) and who holds it. Add any everyday way of saying these that is missing.

| Meaning | हिंदी | ଓଡ଼ିଆ | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|---|
| The application / receipt / stamp ("they didn't take the application") | अरजी, अर्जी, आवेदन, एप्लिकेशन, एप्लीकेशन, ठप्पा, पर्ची, पावती, फार्म, फॉर्म, मुहर, मोहर, रसीद, स्टांप, स्टाम्प | ଆବେଦନ, ଦରଖାସ୍ତ, ଫର୍ମ, ମୋହର, ରସିଦ, ଷ୍ଟାମ୍ପ | అప్లికేషన్, అర్జీ, అర్జీని, దరఖాస్తు, దరఖాస్తును, ఫారం, ఫారమ్, ముద్ర, రశీదు, రసీదు, స్టాంప్ | ಅಪ್ಲಿಕೇಶನ್, ಅರ್ಜಿ, ಅರ್ಜಿಯನ್ನು, ಫಾರ್ಮ್, ಮುದ್ರೆ, ರಶೀದಿ, ರಸೀದಿ, ಸ್ಟ್ಯಾಂಪ್ |
| Who (panchayat, mukhiya, secretary ...) | पंचायत, पंचायतवाले, प्रधान, मुखिया, सचिव, सरपंच, सेवक | ପଞ୍ଚାୟତ, ସଚିବ, ସରପଞ୍ଚ | కార్యదర్శి, పంచాయతీ, పంచాయతీ వాళ్ళు, పంచాయతీలో, సర్పంచ్ | ಅಧ್ಯಕ್ಷರು, ಪಂಚಾಯತ್, ಪಂಚಾಯಿತಿ, ಪಂಚಾಯ್ತಿ, ಪಿಡಿಒ |
| Refused | इंकार, इनकार, इन्कार, मना | ଅସ୍ୱୀକାର, ମନା | కాదన్నారు, నిరాకరించాడు, నిరాకరించారండి, నిరాకరించారు, నిరాకరించింది | ಒಪ್ಪಲಿಲ್ಲ, ನಿರಾಕರಿಸಿದ, ನಿರಾಕರಿಸಿದರು, ನಿರಾಕರಿಸಿದ್ರು |
| Didn't take / didn't give (one word) |  | ଦେଇନାହାନ୍ତି, ଦେଲାନି, ଦେଲେନି, ନେଇନାହାନ୍ତି, ନେଲାନି, ନେଲେନି, ମିଳିନାହିଂ, ମିଳିନି | అందలేదు, ఇవ్వలేదండి, ఇవ్వలేదు, తీసుకోరు, తీసుకోలేదండి, తీసుకోలేదు, తీసుకోవట్లేదు, పెట్టలేదు, వెయ్యలేదు, వేయలేదు | ಕೊಡಲಿಲ್ಲ, ತಗೊಳ್ಳಲಿಲ್ಲ, ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ, ತೊಗೊಳ್ಳಲಿಲ್ಲ, ಸಿಗಲಿಲ್ಲ, ಸ್ವೀಕರಿಸಲಿಲ್ಲ, ಹಾಕಲಿಲ್ಲ |
| Who holds the job card | ठेकेदार, दलाल, पंचायत, पंचायतवाले, प्रधान, बिचौलिया, मुखिया, मुखियाजी, मेट, सचिव, सरपंच, सेवक | ଠିକାଦାର, ଦଲାଲ, ପଞ୍ଚାୟତ, ମୁଖିଆ, ମୁଖିଆଙ୍କ, ମେଟ, ମେଟ୍, ସଚିବ, ସରପଞ୍ଚ, ସରପଞ୍ଚଙ୍କ, ସରପଞ୍ଚଙ୍କୁ, ସେବକ | కాంట్రాక్టర్, కార్యదర్శి, పంచాయతీ, పంచాయితీ, మేట్, మేస్త్రి, మేస్త్రీ, సర్పంచి, సర్పంచు, సర్పంచ్ | ಅಧ್ಯಕ್ಷ, ಅಧ್ಯಕ್ಷರ, ಅಧ್ಯಕ್ಷರಿಗೆ, ಅಧ್ಯಕ್ಷರು, ಕಾಂಟ್ರಾಕ್ಟರ್, ಕಾರ್ಯದರ್ಶಿ, ಗುತ್ತಿಗೆದಾರ, ಪಂಚಾಯತ್, ಪಂಚಾಯಿತಿ, ಪಂಚಾಯಿತಿಯಲ್ಲಿ, ಪಂಚಾಯ್ತಿ, ಪಿಡಿಒ, ಮೇಟ್ |
| "With" (के पास, దగ్గర, ಬಳಿ, ପାଖରେ) | पास | ପାଖରେ, ପାଖରେହିଂ, ପାଖେ | దగ్గర, దగ్గరా, దగ్గరే, వద్ద | ಬಳಿ, ಬಳಿಯೇ, ಹತ್ತಿರ, ಹತ್ರ |
| Kept / took / gave it to | जमा, दबा, दबाकर, दबाया, रख, रखवा, रखवाई, रखवाया, रखा, रखी, रखे, ले | ଜମା, ନେଇଗଲେ, ନେଇଛନ୍ତି, ରଖିଛନ୍ତି, ରଖିଛି, ରଖିଦେଇଛନ୍ତି, ରଖିଲେ | ఇచ్చాం, ఇచ్చాను, ఇచ్చాము, ఉంచుకున్నాడు, ఉంచుకున్నారు, తీసుకున్నాడు, తీసుకున్నారు, తీసుకెళ్లారు, పెట్టుకున్నాడు, పెట్టుకున్నారు | ಇಟ್ಕೊಂಡಿದ್ದಾರೆ, ಇಟ್ಟುಕೊಂಡಿದ್ದಾನೆ, ಇಟ್ಟುಕೊಂಡಿದ್ದಾರೆ, ಕೊಟ್ಟಿದ್ದೇನೆ, ಕೊಟ್ಟೆ, ತಗೊಂಡಿದ್ದಾರೆ, ತಗೊಂಡ್ರು, ತೆಗೆದುಕೊಂಡಿದ್ದಾರೆ |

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
| te | `refused` | panchayat refused it | పంచాయతీలో అర్జీ తీసుకోలేదు |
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
| kn | `refused` | panchayat refused it | ಪಂಚಾಯಿತಿ ಅರ್ಜಿ ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ |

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
| `card_held` | With the panchayat — number later | पंचायत के पास — नंबर बाद में | ପଞ୍ଚାୟତ ପାଖରେ — ନମ୍ବର ପରେ | పంచాయతీ దగ్గర — నంబర్ తర్వాత | ಪಂಚಾಯಿತಿ ಬಳಿ — ಸಂಖ್ಯೆ ನಂತರ |
| `card_due` | Fixed when the card number is added | कार्ड नंबर जुड़ने पर तय होगी | କାର୍ଡ ନମ୍ବର ଯୋଡ଼ାହେଲେ ସ୍ଥିର ହେବ | కార్డు నంబర్ చేర్చినప్పుడు నిర్ణయమవుతుంది | ಕಾರ್ಡ್ ಸಂಖ್ಯೆ ಸೇರಿಸಿದಾಗ ನಿಗದಿ |
| `l_card_return` | Return the job card | जॉब कार्ड वापसी | ଜବ୍ କାର୍ଡ ଫେରସ୍ତ | జాబ్ కార్డు వాపసు | ಜಾಬ್ ಕಾರ್ಡ್ ವಾಪಸ್ |
| `s_card_added` | Card number added | कार्ड नंबर जुड़ा | କାର୍ଡ ନମ୍ବର ଯୋଡ଼ାଗଲା | కార్డు నంబర్ చేర్చారు | ಕಾರ್ಡ್ ಸಂಖ್ಯೆ ಸೇರಿಸಲಾಗಿದೆ |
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
| `l_refusal` | Refusal complaint | मना करने की शिकायत | ମନା କରିବା ଅଭିଯୋଗ | నిరాకరణ ఫిర్యాదు | ನಿರಾಕರಣೆ ದೂರು |
| `l_ombudsperson` | Ombudsperson | लोकपाल | ଲୋକପାଳ | అంబుడ్స్‌పర్సన్ | ಒಂಬುಡ್ಸ್‌ಪರ್ಸನ್ |
| `po_app` | Application to the block office | प्रखंड को आवेदन | ବ୍ଲକକୁ ଆବେଦନ | మండలానికి దరఖాస్తు | ತಾಲೂಕಿಗೆ ಅರ್ಜಿ |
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
| `s_refused` | Panchayat refused it | पंचायत ने मना किया | ପଞ୍ଚାୟତ ମନା କଲେ | పంచాయతీ నిరాకరించింది | ಪಂಚಾಯಿತಿ ನಿರಾಕರಿಸಿತು |
| `s_stamped` | Dated receipt (stamp) | मोहर लगी | ମୋହର ଲାଗିଲା | ముద్ర వేశారు | ಮುದ್ರೆ ಹಾಕಿದರು |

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
| `po_title` | काम की माँग का आवेदन (सीधे कार्यक्रम अधिकारी को) | పని కోసం దరఖాస్తు (నేరుగా మండల కార్యక్రమ అధికారికి) | ಕೆಲಸಕ್ಕಾಗಿ ಅರ್ಜಿ (ನೇರವಾಗಿ ತಾಲೂಕು ಕಾರ್ಯಕ್ರಮ ಅಧಿಕಾರಿಗೆ) |
| `po_to` | सेवा में,<br>प्रखंड कार्यक्रम पदाधिकारी (कार्यक्रम अधिकारी) | గౌరవనీయులైన,<br>కార్యక్రమ అధికారి (బ్లాక్/మండలం) | ಇವರಿಗೆ,<br>ಕಾರ್ಯಕ್ರಮ ಅಧಿಕಾರಿ (ತಾಲೂಕು/ಬ್ಲಾಕ್) |
| `po_body` | हम नीचे लिखे लोग रोज़गार गारंटी क़ानून के तहत काम की माँग करते हैं। ग्राम पंचायत ने यह आवेदन नहीं लिया या तारीख़ वाली पावती नहीं दी, इसलिए अनुसूची II, पैरा 2(3) के तहत हम इसे सीधे आपको दे रहे हैं। कृपया इसकी तारीख़ वाली पावती दें। | కింద పేర్కొన్న మేము ఉపాధి హామీ చట్టం కింద పని కోరుతున్నాం. గ్రామ పంచాయతీ ఈ దరఖాస్తును తీసుకోలేదు లేదా తేదీతో కూడిన రసీదు ఇవ్వలేదు, కాబట్టి షెడ్యూల్ II, పేరా 2(3) ప్రకారం దీన్ని నేరుగా మీకు ఇస్తున్నాం. దయచేసి దీనికి తేదీతో కూడిన రసీదు ఇవ్వండి. | ಕೆಳಗೆ ಹೆಸರಿಸಿದ ನಾವು ಉದ್ಯೋಗ ಖಾತರಿ ಕಾನೂನಿನಡಿ ಕೆಲಸ ಕೇಳುತ್ತಿದ್ದೇವೆ. ಗ್ರಾಮ ಪಂಚಾಯಿತಿ ಈ ಅರ್ಜಿಯನ್ನು ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ ಅಥವಾ ದಿನಾಂಕದ ರಸೀದಿ ಕೊಡಲಿಲ್ಲ, ಆದ್ದರಿಂದ ಅನುಸೂಚಿ II, ಪ್ಯಾರಾ 2(3) ರ ಪ್ರಕಾರ ಇದನ್ನು ನೇರವಾಗಿ ನಿಮಗೆ ನೀಡುತ್ತಿದ್ದೇವೆ. ದಯವಿಟ್ಟು ಇದಕ್ಕೆ ದಿನಾಂಕದ ರಸೀದಿ ನೀಡಿ. |
| `po_due` | पावती की तारीख़ + 15 दिन, या काम शुरू होने की तारीख़ — जो बाद में हो | రసీదు తేదీ + 15 రోజులు, లేదా పని మొదలయ్యే తేదీ — ఏది తర్వాతైతే అది | ರಸೀದಿ ದಿನಾಂಕ + 15 ದಿನ, ಅಥವಾ ಕೆಲಸ ಆರಂಭದ ದಿನಾಂಕ — ಯಾವುದು ನಂತರವೋ ಅದು |
| `a_amount` | भत्ता, अगर माँगे गए दिनों का काम न मिले (कम से कम, अनुमान) | అడిగిన రోజుల పని దొరకకపోతే భృతి (కనీసం, అంచనా) | ಕೇಳಿದ ದಿನಗಳ ಕೆಲಸ ಸಿಗದಿದ್ದರೆ ಭತ್ಯೆ (ಕನಿಷ್ಠ, ಅಂದಾಜು) |
| `a_amount_q` | पहले {q} दिन × {rate} रुपये ÷ 4 = {qa} रुपये | మొదటి {q} రోజులు × {rate} రూపాయలు ÷ 4 = {qa} రూపాయలు | ಮೊದಲ {q} ದಿನ × {rate} ರೂಪಾಯಿ ÷ 4 = {qa} ರೂಪಾಯಿ |
| `a_amount_h` | अगले {h} दिन × {rate} रुपये ÷ 2 = {ha} रुपये | తర్వాతి {h} రోజులు × {rate} రూపాయలు ÷ 2 = {ha} రూపాయలు | ನಂತರದ {h} ದಿನ × {rate} ರೂಪಾಯಿ ÷ 2 = {ha} ರೂಪಾಯಿ |
| `a_amount_total` | कुल: कम से कम {amount} रुपये | మొత్తం: కనీసం {amount} రూపాయలు | ಒಟ್ಟು: ಕನಿಷ್ಠ {amount} ರೂಪಾಯಿ |
| `a_amount_note` | धारा 11(2): पहले 30 दिन मज़दूरी दर का कम से कम एक-चौथाई, उसके बाद कम से कम आधा। इस साल पहले मिला भत्ता इसमें नहीं जोड़ा गया है; यूनियन जाँच ले। | సెక్షన్ 11(2): మొదటి 30 రోజులు కూలి రేటులో కనీసం నాలుగో వంతు, ఆ తర్వాత కనీసం సగం. ఈ సంవత్సరం ఇంతకు ముందు వచ్చిన భృతి ఇందులో కలపలేదు; సంఘం తనిఖీ చేయాలి. | ಸೆಕ್ಷನ್ 11(2): ಮೊದಲ 30 ದಿನ ಕೂಲಿ ದರದ ಕನಿಷ್ಠ ನಾಲ್ಕನೇ ಒಂದು ಭಾಗ, ನಂತರ ಕನಿಷ್ಠ ಅರ್ಧ. ಈ ವರ್ಷ ಹಿಂದೆ ಸಿಕ್ಕ ಭತ್ಯೆಯನ್ನು ಇದರಲ್ಲಿ ಸೇರಿಸಿಲ್ಲ; ಸಂಘ ಪರಿಶೀಲಿಸಬೇಕು. |
| `v_title` | इस रसीद की जाँच करें | ఈ రసీదును తనిఖీ చేయండి | ಈ ರಸೀದಿಯನ್ನು ಪರಿಶೀಲಿಸಿ |
| `v_how` | फ़ोन के कैमरे से QR कोड स्कैन करें। रसीद बनने के बाद इसमें कुछ भी बदला गया हो, तो जाँच में दिख जाएगा। | ఫోన్ కెమెరాతో QR కోడ్ స్కాన్ చేయండి. రసీదు తయారైన తర్వాత ఏదైనా మారితే, తనిఖీలో తెలిసిపోతుంది. | ಫೋನ್ ಕ್ಯಾಮೆರಾದಿಂದ QR ಕೋಡ್ ಸ್ಕ್ಯಾನ್ ಮಾಡಿ. ರಸೀದಿ ತಯಾರಾದ ನಂತರ ಏನಾದರೂ ಬದಲಾದರೆ, ಪರಿಶೀಲನೆಯಲ್ಲಿ ತಿಳಿಯುತ್ತದೆ. |
| `v_code` | फ़िंगरप्रिंट | ఫింగర్‌ప్రింట్ | ಫಿಂಗರ್‌ಪ್ರಿಂಟ್ |
| `v_type` | QR न चले तो {url} खोलकर रसीद नंबर और फ़िंगरप्रिंट डालें। | QR పని చేయకపోతే {url} తెరిచి రసీదు నంబర్, ఫింగర్‌ప్రింట్ నమోదు చేయండి. | QR ಕೆಲಸ ಮಾಡದಿದ್ದರೆ {url} ತೆರೆದು ರಸೀದಿ ಸಂಖ್ಯೆ ಮತ್ತು ಫಿಂಗರ್‌ಪ್ರಿಂಟ್ ನಮೂದಿಸಿ. |
| `v_line` | रिकॉर्ड बुक की लाइन {n} | రికార్డ్ బుక్‌లో లైన్ {n} | ರೆಕಾರ್ಡ್ ಬುಕ್‌ನ ಸಾಲು {n} |
| `v_of` | मूल रसीद {rid} की जाँच करें | అసలు రసీదు {rid} ను తనిఖీ చేయండి | ಮೂಲ ರಸೀದಿ {rid} ಪರಿಶೀಲಿಸಿ |
| `card_held` | {holder} के पास (मज़दूर के अनुसार) — नंबर बाद में जुड़ेगा | {holder} దగ్గర (కూలీ చెప్పిన ప్రకారం) — నంబర్ తర్వాత చేరుస్తారు | {holder} ಬಳಿ (ಕಾರ್ಮಿಕರು ಹೇಳಿದಂತೆ) — ಸಂಖ್ಯೆ ನಂತರ ಸೇರಿಸಲಾಗುವುದು |
| `card_held_due` | कार्ड नंबर जुड़ने पर तय होगी, माँग की तारीख़ से गिनकर | కార్డు నంబర్ చేర్చినప్పుడు నిర్ణయమవుతుంది, అడిగిన తేదీ నుండి లెక్కించి | ಕಾರ್ಡ್ ಸಂಖ್ಯೆ ಸೇರಿಸಿದಾಗ ನಿಗದಿಯಾಗುತ್ತದೆ, ಬೇಡಿಕೆಯ ದಿನಾಂಕದಿಂದ ಎಣಿಸಿ |
| `holders` | {'head': 'मुखिया / सरपंच', 'panchayat': 'ग्राम पंचायत', 'staff': 'पंचायत सचिव / रोज़गार सेवक', 'other': 'मेट / ठेकेदार / कोई और'} | {'head': 'సర్పంచ్', 'panchayat': 'గ్రామ పంచాయతీ', 'staff': 'పంచాయతీ కార్యదర్శి / ఫీల్డ్ అసిస్టెంట్', 'other': 'మేట్ / కాంట్రాక్టర్ / వేరే వ్యక్తి'} | {'head': 'ಗ್ರಾಮ ಪಂಚಾಯಿತಿ ಅಧ್ಯಕ್ಷರು', 'panchayat': 'ಗ್ರಾಮ ಪಂಚಾಯಿತಿ', 'staff': 'ಪಿಡಿಒ / ಕಾರ್ಯದರ್ಶಿ', 'other': 'ಮೇಟ್ / ಗುತ್ತಿಗೆದಾರ / ಬೇರೆಯವರು'} |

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
| `refusal.to` | सेवा में,<br>प्रखंड कार्यक्रम पदाधिकारी (कार्यक्रम अधिकारी) | గౌరవనీయులైన,<br>కార్యక్రమ అధికారి (బ్లాక్/మండలం) | ಇವರಿಗೆ,<br>ಕಾರ್ಯಕ್ರಮ ಅಧಿಕಾರಿ (ತಾಲೂಕು/ಬ್ಲಾಕ್) |
| `refusal.cc` | प्रतिलिपि: ज़िला लोकपाल | ప్రతి: జిల్లా అంబుడ్స్‌పర్సన్ | ಪ್ರತಿ: ಜಿಲ್ಲಾ ಒಂಬುಡ್ಸ್‌ಪರ್ಸನ್ |
| `refusal.title` | शिकायत: पंचायत ने काम की माँग का आवेदन नहीं लिया | ఫిర్యాదు: పంచాయతీ పని దరఖాస్తును తీసుకోలేదు | ದೂರು: ಪಂಚಾಯಿತಿ ಕೆಲಸದ ಅರ್ಜಿಯನ್ನು ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ |
| `refusal.subject` | विषय: रसीद {rid} के काम की माँग के आवेदन को ग्राम पंचायत द्वारा न लेना या तारीख़ वाली पावती न देना | విషయం: రసీదు {rid} పని దరఖాస్తును గ్రామ పంచాయతీ తీసుకోకపోవడం లేదా తేదీతో కూడిన రసీదు ఇవ్వకపోవడం | ವಿಷಯ: ರಸೀದಿ {rid} ಕೆಲಸದ ಅರ್ಜಿಯನ್ನು ಗ್ರಾಮ ಪಂಚಾಯಿತಿ ತೆಗೆದುಕೊಳ್ಳದಿರುವುದು ಅಥವಾ ದಿನಾಂಕದ ರಸೀದಿ ನೀಡದಿರುವುದು |
| `refusal.body` | हमने {recorded} को रोज़गार गारंटी के तहत काम की माँग दर्ज की थी (रसीद नंबर {rid})। {refused_on} को हमने बताया कि ग्राम पंचायत ने यह आवेदन नहीं लिया या इसकी तारीख़ वाली पावती नहीं दी। इसलिए हम काम की माँग का आवेदन सीधे आपको दे रहे हैं (साथ संलग्न)। | మేము {recorded} న ఉపాధి హామీ కింద పని కోసం అభ్యర్థన నమోదు చేశాం (రసీదు నంబర్ {rid}). గ్రామ పంచాయతీ ఈ దరఖాస్తును తీసుకోలేదని లేదా తేదీతో కూడిన రసీదు ఇవ్వలేదని {refused_on} న తెలియజేశాం. అందుకే పని దరఖాస్తును నేరుగా మీకు ఇస్తున్నాం (జతపరిచాం). | ನಾವು {recorded} ರಂದು ಉದ್ಯೋಗ ಖಾತರಿ ಅಡಿ ಕೆಲಸದ ಬೇಡಿಕೆ ದಾಖಲಿಸಿದ್ದೆವು (ರಸೀದಿ ಸಂಖ್ಯೆ {rid}). ಗ್ರಾಮ ಪಂಚಾಯಿತಿ ಈ ಅರ್ಜಿಯನ್ನು ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ ಅಥವಾ ದಿನಾಂಕದ ರಸೀದಿ ನೀಡಲಿಲ್ಲ ಎಂದು {refused_on} ರಂದು ತಿಳಿಸಿದೆವು. ಆದ್ದರಿಂದ ಕೆಲಸದ ಅರ್ಜಿಯನ್ನು ನೇರವಾಗಿ ನಿಮಗೆ ನೀಡುತ್ತಿದ್ದೇವೆ (ಲಗತ್ತಿಸಲಾಗಿದೆ). |
| `refusal.requests` | ['संलग्न आवेदन दर्ज करके तारीख़ वाली पावती दी जाए, और उसी तारीख़ से 15 दिन के अंदर काम दिया जाए।', 'आवेदन न लेने या पावती न देने की जाँच की जाए और ज़िम्मेदार व्यक्ति पर धारा 27 के तहत कार्रवाई की जाए।', 'यह शिकायत उसी दिन या अगले कामकाजी दिन पोर्टल पर दर्ज की जाए, और पावती में पंजीकरण नंबर, तारीख़ और शिकायत लेने वाले अधिकारी का पद लिखा जाए।', 'जाँच और निपटारा सात कामकाजी दिनों में और हल पंद्रह दिनों में हो।'] | ['జతపరిచిన దరఖాస్తును నమోదు చేసి తేదీతో కూడిన రసీదు ఇవ్వాలి, ఆ తేదీ నుండి 15 రోజుల్లో పని ఇవ్వాలి.', 'దరఖాస్తు తీసుకోకపోవడం లేదా రసీదు ఇవ్వకపోవడంపై విచారణ జరిపి, బాధ్యులపై సెక్షన్ 27 ప్రకారం చర్య తీసుకోవాలి.', 'ఈ ఫిర్యాదును అదే రోజు లేదా మరుసటి పని దినం పోర్టల్\u200cలో నమోదు చేయాలి, రసీదులో నమోదు నంబర్, తేదీ, ఫిర్యాదు తీసుకున్న అధికారి హోదా రాయాలి.', 'విచారణ, నిర్ణయం ఏడు పని దినాల్లో, పరిష్కారం పదిహేను రోజుల్లో జరగాలి.'] | ['ಲಗತ್ತಿಸಿದ ಅರ್ಜಿಯನ್ನು ದಾಖಲಿಸಿ ದಿನಾಂಕದ ರಸೀದಿ ನೀಡಬೇಕು, ಆ ದಿನಾಂಕದಿಂದ 15 ದಿನಗಳಲ್ಲಿ ಕೆಲಸ ನೀಡಬೇಕು.', 'ಅರ್ಜಿ ತೆಗೆದುಕೊಳ್ಳದಿರುವುದು ಅಥವಾ ರಸೀದಿ ನೀಡದಿರುವುದರ ಬಗ್ಗೆ ವಿಚಾರಣೆ ನಡೆಸಿ, ಹೊಣೆಗಾರರ ಮೇಲೆ ಸೆಕ್ಷನ್ 27 ರ ಪ್ರಕಾರ ಕ್ರಮ ಕೈಗೊಳ್ಳಬೇಕು.', 'ಈ ದೂರನ್ನು ಅದೇ ದಿನ ಅಥವಾ ಮುಂದಿನ ಕೆಲಸದ ದಿನ ಪೋರ್ಟಲ್\u200cನಲ್ಲಿ ದಾಖಲಿಸಬೇಕು, ರಸೀದಿಯಲ್ಲಿ ನೋಂದಣಿ ಸಂಖ್ಯೆ, ದಿನಾಂಕ ಮತ್ತು ದೂರು ಸ್ವೀಕರಿಸಿದ ಅಧಿಕಾರಿಯ ಹುದ್ದೆ ಬರೆಯಬೇಕು.', 'ವಿಚಾರಣೆ ಮತ್ತು ತೀರ್ಮಾನ ಏಳು ಕೆಲಸದ ದಿನಗಳಲ್ಲಿ, ಪರಿಹಾರ ಹದಿನೈದು ದಿನಗಳಲ್ಲಿ ಆಗಬೇಕು.'] |
| `refusal.law` | ['अनुसूची II, पैरा 2(1): हर माँग दर्ज हो और तारीख़ वाली पावती मिले। पैरा 2(3): आवेदन सीधे कार्यक्रम अधिकारी को भी दिया जा सकता है।', 'धारा 11(1): काम आवेदन मिलने के 15 दिन के अंदर। अनुसूची I, पैरा 28(e): शिकायत निवारण के इन प्रावधानों का पालन न करना अधिनियम का उल्लंघन है। धारा 27: उल्लंघन पर 10,000 रुपये तक का जुर्माना।', 'शिकायत निवारण नियम, 2026, नियम 4(3): काग़ज़ पर दी गई शिकायत उसी दिन या अगले कामकाजी दिन पोर्टल पर; 4(4): पावती में पंजीकरण नंबर, तारीख़ और लेने वाले अधिकारी का पद; 4(5): भाषा, तरीक़े या प्रक्रिया की कमी के कारण शिकायत लेने से मना नहीं किया जा सकता।'] | ['షెడ్యూల్ II, పేరా 2(1): ప్రతి అభ్యర్థన నమోదు కావాలి, తేదీతో రసీదు ఇవ్వాలి. పేరా 2(3): దరఖాస్తును నేరుగా కార్యక్రమ అధికారికి కూడా ఇవ్వవచ్చు.', 'సెక్షన్ 11(1): దరఖాస్తు అందిన 15 రోజుల్లో పని. షెడ్యూల్ I, పేరా 28(e): ఫిర్యాదుల పరిష్కార నిబంధనలను పాటించకపోవడం చట్ట ఉల్లంఘన. సెక్షన్ 27: ఉల్లంఘనకు 10,000 రూపాయల వరకు జరిమానా.', 'ఫిర్యాదుల పరిష్కార నియమాలు, 2026, నియమం 4(3): కాగితంపై ఇచ్చిన ఫిర్యాదు అదే రోజు లేదా మరుసటి పని దినం పోర్టల్\u200cలో; 4(4): రసీదులో నమోదు నంబర్, తేదీ, తీసుకున్న అధికారి హోదా; 4(5): భాష, పద్ధతి లేదా ప్రక్రియ లోపం కారణంగా ఫిర్యాదును తిరస్కరించకూడదు.'] | ['ಅನುಸೂಚಿ II, ಪ್ಯಾರಾ 2(1): ಪ್ರತಿ ಬೇಡಿಕೆ ದಾಖಲಾಗಬೇಕು ಮತ್ತು ದಿನಾಂಕವಿರುವ ರಸೀದಿ ಸಿಗಬೇಕು. ಪ್ಯಾರಾ 2(3): ಅರ್ಜಿಯನ್ನು ನೇರವಾಗಿ ಕಾರ್ಯಕ್ರಮ ಅಧಿಕಾರಿಗೂ ನೀಡಬಹುದು.', 'ಸೆಕ್ಷನ್ 11(1): ಅರ್ಜಿ ಸಿಕ್ಕ 15 ದಿನಗಳಲ್ಲಿ ಕೆಲಸ. ಅನುಸೂಚಿ I, ಪ್ಯಾರಾ 28(e): ದೂರು ಪರಿಹಾರದ ಈ ನಿಯಮಗಳನ್ನು ಪಾಲಿಸದಿರುವುದು ಕಾನೂನಿನ ಉಲ್ಲಂಘನೆ. ಸೆಕ್ಷನ್ 27: ಉಲ್ಲಂಘನೆಗೆ 10,000 ರೂಪಾಯಿವರೆಗೆ ದಂಡ.', 'ದೂರು ಪರಿಹಾರ ನಿಯಮಗಳು, 2026, ನಿಯಮ 4(3): ಕಾಗದದಲ್ಲಿ ನೀಡಿದ ದೂರು ಅದೇ ದಿನ ಅಥವಾ ಮುಂದಿನ ಕೆಲಸದ ದಿನ ಪೋರ್ಟಲ್\u200cನಲ್ಲಿ; 4(4): ರಸೀದಿಯಲ್ಲಿ ನೋಂದಣಿ ಸಂಖ್ಯೆ, ದಿನಾಂಕ ಮತ್ತು ಸ್ವೀಕರಿಸಿದ ಅಧಿಕಾರಿಯ ಹುದ್ದೆ; 4(5): ಭಾಷೆ, ರೀತಿ ಅಥವಾ ಪ್ರಕ್ರಿಯೆಯ ಲೋಪದ ಕಾರಣಕ್ಕೆ ದೂರನ್ನು ನಿರಾಕರಿಸುವಂತಿಲ್ಲ.'] |
| `refusal.note` | पंचायत में किसने और कब मना किया: ______________________ (यूनियन भरे) | పంచాయతీలో ఎవరు, ఎప్పుడు నిరాకరించారు: ______________________ (సంఘం నింపాలి) | ಪಂಚಾಯಿತಿಯಲ್ಲಿ ಯಾರು, ಯಾವಾಗ ನಿರಾಕರಿಸಿದರು: ______________________ (ಸಂಘ ತುಂಬಬೇಕು) |
| `ombudsperson.to` | सेवा में,<br>ज़िला लोकपाल | గౌరవనీయులైన,<br>జిల్లా అంబుడ్స్‌పర్సన్ | ಇವರಿಗೆ,<br>ಜಿಲ್ಲಾ ಒಂಬುಡ್ಸ್‌ಪರ್ಸನ್ |
| `ombudsperson.title` | लोकपाल को शिकायत: काम और बेरोज़गारी भत्ता नहीं मिला | అంబుడ్స్‌పర్సన్‌కు ఫిర్యాదు: పని, నిరుద్యోగ భృతి అందలేదు | ಒಂಬುಡ್ಸ್‌ಪರ್ಸನ್‌ಗೆ ದೂರು: ಕೆಲಸ ಮತ್ತು ನಿರುದ್ಯೋಗ ಭತ್ಯೆ ಸಿಗಲಿಲ್ಲ |
| `ombudsperson.subject` | विषय: रसीद {rid} की काम की माँग पर तय समय में काम और भत्ता न मिलना | విషయం: రసీదు {rid} పని అభ్యర్థనపై గడువులో పని, భృతి అందకపోవడం | ವಿಷಯ: ರಸೀದಿ {rid} ಕೆಲಸದ ಬೇಡಿಕೆಗೆ ಗಡುವಿನಲ್ಲಿ ಕೆಲಸ ಮತ್ತು ಭತ್ಯೆ ಸಿಗದಿರುವುದು |
| `ombudsperson.body` | हमने {recorded} को रोज़गार गारंटी के तहत काम की माँग दर्ज की थी (रसीद नंबर {rid})। {due} तक हमें काम नहीं मिला।{history} | మేము {recorded} న ఉపాధి హామీ కింద పని కోసం అభ్యర్థన నమోదు చేశాం (రసీదు నంబర్ {rid}). {due} వరకు మాకు పని దొరకలేదు.{history} | ನಾವು {recorded} ರಂದು ಉದ್ಯೋಗ ಖಾತರಿ ಅಡಿ ಕೆಲಸದ ಬೇಡಿಕೆ ದಾಖಲಿಸಿದ್ದೆವು (ರಸೀದಿ ಸಂಖ್ಯೆ {rid}). {due} ರವರೆಗೆ ನಮಗೆ ಕೆಲಸ ಸಿಗಲಿಲ್ಲ.{history} |
| `ombudsperson.history` |  {filed} को प्रखंड कार्यक्रम पदाधिकारी के पास शिकायत दी गई{reg_part}, पर अब तक हल नहीं हुआ। |  {filed} న కార్యక్రమ అధికారికి ఫిర్యాదు ఇచ్చాం{reg_part}, కానీ ఇప్పటివరకు పరిష్కారం కాలేదు. |  {filed} ರಂದು ಕಾರ್ಯಕ್ರಮ ಅಧಿಕಾರಿಗೆ ದೂರು ನೀಡಿದೆವು{reg_part}, ಆದರೆ ಇನ್ನೂ ಪರಿಹಾರವಾಗಿಲ್ಲ. |
| `ombudsperson.refused` |  {refused_on} को हमने बताया कि ग्राम पंचायत ने आवेदन नहीं लिया या तारीख़ वाली पावती नहीं दी। |  గ్రామ పంచాయతీ దరఖాస్తు తీసుకోలేదని లేదా తేదీతో కూడిన రసీదు ఇవ్వలేదని {refused_on} న తెలియజేశాం. |  ಗ್ರಾಮ ಪಂಚಾಯಿತಿ ಅರ್ಜಿ ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ ಅಥವಾ ದಿನಾಂಕದ ರಸೀದಿ ನೀಡಲಿಲ್ಲ ಎಂದು {refused_on} ರಂದು ತಿಳಿಸಿದೆವು. |
| `ombudsperson.requests` | ['इस शिकायत को दर्ज करके पंजीकरण नंबर, तारीख़ और लेने वाले अधिकारी के पद के साथ पावती दी जाए।', 'हमें काम और धारा 11 के तहत बेरोज़गारी भत्ता दिलाया जाए।', 'तय समय में काम न देने की ज़िम्मेदारी तय की जाए और धारा 27 के तहत कार्रवाई हो।'] | ['ఈ ఫిర్యాదును నమోదు చేసి నమోదు నంబర్, తేదీ, తీసుకున్న అధికారి హోదాతో రసీదు ఇవ్వాలి.', 'మాకు పని, సెక్షన్ 11 ప్రకారం నిరుద్యోగ భృతి ఇప్పించాలి.', 'గడువులో పని ఇవ్వకపోవడానికి బాధ్యత నిర్ణయించి, సెక్షన్ 27 ప్రకారం చర్య తీసుకోవాలి.'] | ['ಈ ದೂರನ್ನು ದಾಖಲಿಸಿ ನೋಂದಣಿ ಸಂಖ್ಯೆ, ದಿನಾಂಕ ಮತ್ತು ಸ್ವೀಕರಿಸಿದ ಅಧಿಕಾರಿಯ ಹುದ್ದೆಯೊಂದಿಗೆ ರಸೀದಿ ನೀಡಬೇಕು.', 'ನಮಗೆ ಕೆಲಸ ಮತ್ತು ಸೆಕ್ಷನ್ 11 ರ ಪ್ರಕಾರ ನಿರುದ್ಯೋಗ ಭತ್ಯೆ ಕೊಡಿಸಬೇಕು.', 'ಗಡುವಿನಲ್ಲಿ ಕೆಲಸ ನೀಡದಿರುವುದಕ್ಕೆ ಹೊಣೆ ನಿರ್ಧರಿಸಿ, ಸೆಕ್ಷನ್ 27 ರ ಪ್ರಕಾರ ಕ್ರಮ ಕೈಗೊಳ್ಳಬೇಕು.'] |
| `ombudsperson.early.title` | लोकपाल को शिकायत: पंचायत ने काम की माँग का आवेदन नहीं लिया | అంబుడ్స్‌పర్సన్‌కు ఫిర్యాదు: పంచాయతీ పని దరఖాస్తును తీసుకోలేదు | ಒಂಬುಡ್ಸ್‌ಪರ್ಸನ್‌ಗೆ ದೂರು: ಪಂಚಾಯಿತಿ ಕೆಲಸದ ಅರ್ಜಿಯನ್ನು ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ |
| `ombudsperson.early.subject` | विषय: रसीद {rid} के काम की माँग के आवेदन को ग्राम पंचायत द्वारा न लेना या तारीख़ वाली पावती न देना | విషయం: రసీదు {rid} పని దరఖాస్తును గ్రామ పంచాయతీ తీసుకోకపోవడం లేదా తేదీతో కూడిన రసీదు ఇవ్వకపోవడం | ವಿಷಯ: ರಸೀದಿ {rid} ಕೆಲಸದ ಅರ್ಜಿಯನ್ನು ಗ್ರಾಮ ಪಂಚಾಯಿತಿ ತೆಗೆದುಕೊಳ್ಳದಿರುವುದು ಅಥವಾ ದಿನಾಂಕದ ರಸೀದಿ ನೀಡದಿರುವುದು |
| `ombudsperson.early.body` | हमने {recorded} को रोज़गार गारंटी के तहत काम की माँग दर्ज की थी (रसीद नंबर {rid})। {refused_on} को हमने बताया कि ग्राम पंचायत ने यह आवेदन नहीं लिया या इसकी तारीख़ वाली पावती नहीं दी।{history} | మేము {recorded} న ఉపాధి హామీ కింద పని కోసం అభ్యర్థన నమోదు చేశాం (రసీదు నంబర్ {rid}). గ్రామ పంచాయతీ ఈ దరఖాస్తును తీసుకోలేదని లేదా తేదీతో కూడిన రసీదు ఇవ్వలేదని {refused_on} న తెలియజేశాం.{history} | ನಾವು {recorded} ರಂದು ಉದ್ಯೋಗ ಖಾತರಿ ಅಡಿ ಕೆಲಸದ ಬೇಡಿಕೆ ದಾಖಲಿಸಿದ್ದೆವು (ರಸೀದಿ ಸಂಖ್ಯೆ {rid}). ಗ್ರಾಮ ಪಂಚಾಯಿತಿ ಈ ಅರ್ಜಿಯನ್ನು ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ ಅಥವಾ ದಿನಾಂಕದ ರಸೀದಿ ನೀಡಲಿಲ್ಲ ಎಂದು {refused_on} ರಂದು ತಿಳಿಸಿದೆವು.{history} |
| `ombudsperson.early.requests` | ['इस शिकायत को दर्ज करके पंजीकरण नंबर, तारीख़ और लेने वाले अधिकारी के पद के साथ पावती दी जाए।', 'काम की माँग का हमारा आवेदन दर्ज करवाकर हमें तारीख़ वाली पावती दिलाई जाए, और उसी तारीख़ से 15 दिन के अंदर काम दिलाया जाए।', 'आवेदन न लेने या पावती न देने की ज़िम्मेदारी तय की जाए और धारा 27 के तहत कार्रवाई हो।'] | ['ఈ ఫిర్యాదును నమోదు చేసి నమోదు నంబర్, తేదీ, తీసుకున్న అధికారి హోదాతో రసీదు ఇవ్వాలి.', 'మా పని దరఖాస్తును నమోదు చేయించి తేదీతో కూడిన రసీదు ఇప్పించాలి, ఆ తేదీ నుండి 15 రోజుల్లో పని ఇప్పించాలి.', 'దరఖాస్తు తీసుకోకపోవడం లేదా రసీదు ఇవ్వకపోవడానికి బాధ్యత నిర్ణయించి, సెక్షన్ 27 ప్రకారం చర్య తీసుకోవాలి.'] | ['ಈ ದೂರನ್ನು ದಾಖಲಿಸಿ ನೋಂದಣಿ ಸಂಖ್ಯೆ, ದಿನಾಂಕ ಮತ್ತು ಸ್ವೀಕರಿಸಿದ ಅಧಿಕಾರಿಯ ಹುದ್ದೆಯೊಂದಿಗೆ ರಸೀದಿ ನೀಡಬೇಕು.', 'ನಮ್ಮ ಕೆಲಸದ ಅರ್ಜಿಯನ್ನು ದಾಖಲಿಸಿ ದಿನಾಂಕದ ರಸೀದಿ ಕೊಡಿಸಬೇಕು, ಆ ದಿನಾಂಕದಿಂದ 15 ದಿನಗಳಲ್ಲಿ ಕೆಲಸ ಕೊಡಿಸಬೇಕು.', 'ಅರ್ಜಿ ತೆಗೆದುಕೊಳ್ಳದಿರುವುದು ಅಥವಾ ರಸೀದಿ ನೀಡದಿರುವುದಕ್ಕೆ ಹೊಣೆ ನಿರ್ಧರಿಸಿ, ಸೆಕ್ಷನ್ 27 ರ ಪ್ರಕಾರ ಕ್ರಮ ಕೈಗೊಳ್ಳಬೇಕು.'] |
| `ombudsperson.early.law` | ['अनुसूची I, पैरा 29: हर ज़िले के लोकपाल मज़दूरों की शिकायतें सुनते हैं।', 'अनुसूची II, पैरा 2(1): हर माँग दर्ज हो और तारीख़ वाली पावती मिले। पैरा 2(3): आवेदन सीधे कार्यक्रम अधिकारी को भी दिया जा सकता है। धारा 11(1): काम आवेदन मिलने के 15 दिन के अंदर।', 'अनुसूची I, पैरा 28(e): शिकायत निवारण के इन प्रावधानों का पालन न करना अधिनियम का उल्लंघन है। धारा 27: उल्लंघन पर 10,000 रुपये तक का जुर्माना।', 'शिकायत निवारण नियम, 2026, नियम 4(4), 4(5): पावती में पंजीकरण नंबर, तारीख़ और लेने वाले अधिकारी का पद; भाषा, तरीक़े या प्रक्रिया की कमी के कारण शिकायत लेने से मना नहीं किया जा सकता।'] | ['షెడ్యూల్ I, పేరా 29: ప్రతి జిల్లా అంబుడ్స్\u200cపర్సన్ కూలీల ఫిర్యాదులను వింటారు.', 'షెడ్యూల్ II, పేరా 2(1): ప్రతి అభ్యర్థన నమోదు కావాలి, తేదీతో రసీదు ఇవ్వాలి. పేరా 2(3): దరఖాస్తును నేరుగా కార్యక్రమ అధికారికి కూడా ఇవ్వవచ్చు. సెక్షన్ 11(1): దరఖాస్తు అందిన 15 రోజుల్లో పని.', 'షెడ్యూల్ I, పేరా 28(e): ఫిర్యాదుల పరిష్కార నిబంధనలను పాటించకపోవడం చట్ట ఉల్లంఘన. సెక్షన్ 27: ఉల్లంఘనకు 10,000 రూపాయల వరకు జరిమానా.', 'ఫిర్యాదుల పరిష్కార నియమాలు, 2026, నియమం 4(4), 4(5): రసీదులో నమోదు నంబర్, తేదీ, తీసుకున్న అధికారి హోదా; భాష, పద్ధతి లేదా ప్రక్రియ లోపం కారణంగా ఫిర్యాదును తిరస్కరించకూడదు.'] | ['ಅನುಸೂಚಿ I, ಪ್ಯಾರಾ 29: ಪ್ರತಿ ಜಿಲ್ಲೆಯ ಒಂಬುಡ್ಸ್\u200cಪರ್ಸನ್ ಕಾರ್ಮಿಕರ ದೂರುಗಳನ್ನು ಕೇಳುತ್ತಾರೆ.', 'ಅನುಸೂಚಿ II, ಪ್ಯಾರಾ 2(1): ಪ್ರತಿ ಬೇಡಿಕೆ ದಾಖಲಾಗಬೇಕು ಮತ್ತು ದಿನಾಂಕವಿರುವ ರಸೀದಿ ಸಿಗಬೇಕು. ಪ್ಯಾರಾ 2(3): ಅರ್ಜಿಯನ್ನು ನೇರವಾಗಿ ಕಾರ್ಯಕ್ರಮ ಅಧಿಕಾರಿಗೂ ನೀಡಬಹುದು. ಸೆಕ್ಷನ್ 11(1): ಅರ್ಜಿ ಸಿಕ್ಕ 15 ದಿನಗಳಲ್ಲಿ ಕೆಲಸ.', 'ಅನುಸೂಚಿ I, ಪ್ಯಾರಾ 28(e): ದೂರು ಪರಿಹಾರದ ಈ ನಿಯಮಗಳನ್ನು ಪಾಲಿಸದಿರುವುದು ಕಾನೂನಿನ ಉಲ್ಲಂಘನೆ. ಸೆಕ್ಷನ್ 27: ಉಲ್ಲಂಘನೆಗೆ 10,000 ರೂಪಾಯಿವರೆಗೆ ದಂಡ.', 'ದೂರು ಪರಿಹಾರ ನಿಯಮಗಳು, 2026, ನಿಯಮ 4(4), 4(5): ರಸೀದಿಯಲ್ಲಿ ನೋಂದಣಿ ಸಂಖ್ಯೆ, ದಿನಾಂಕ ಮತ್ತು ಸ್ವೀಕರಿಸಿದ ಅಧಿಕಾರಿಯ ಹುದ್ದೆ; ಭಾಷೆ, ರೀತಿ ಅಥವಾ ಪ್ರಕ್ರಿಯೆಯ ಲೋಪದ ಕಾರಣಕ್ಕೆ ದೂರನ್ನು ನಿರಾಕರಿಸುವಂತಿಲ್ಲ.'] |
| `ombudsperson.law` | ['अनुसूची I, पैरा 29: हर ज़िले के लोकपाल मज़दूरों की शिकायतें सुनते हैं।', 'धारा 11(1), 11(2), 11(5): 15 दिन में काम न मिले तो बेरोज़गारी भत्ता; पहले 30 दिन मज़दूरी दर का कम से कम एक-चौथाई, उसके बाद कम से कम आधा; भत्ता देय होने के 15 दिन में।', 'अनुसूची I, पैरा 28(e): शिकायत निवारण के इन प्रावधानों का पालन न करना अधिनियम का उल्लंघन है। धारा 27: उल्लंघन पर 10,000 रुपये तक का जुर्माना।', 'शिकायत निवारण नियम, 2026, नियम 4(4), 4(5): पावती में पंजीकरण नंबर, तारीख़ और लेने वाले अधिकारी का पद; भाषा, तरीक़े या प्रक्रिया की कमी के कारण शिकायत लेने से मना नहीं किया जा सकता।'] | ['షెడ్యూల్ I, పేరా 29: ప్రతి జిల్లా అంబుడ్స్\u200cపర్సన్ కూలీల ఫిర్యాదులను వింటారు.', 'సెక్షన్ 11(1), 11(2), 11(5): 15 రోజుల్లో పని దొరకకపోతే నిరుద్యోగ భృతి; మొదటి 30 రోజులు కూలి రేటులో కనీసం నాలుగో వంతు, ఆ తర్వాత కనీసం సగం; భృతి చెల్లించాల్సిన తేదీ నుండి 15 రోజుల్లో.', 'షెడ్యూల్ I, పేరా 28(e): ఫిర్యాదుల పరిష్కార నిబంధనలను పాటించకపోవడం చట్ట ఉల్లంఘన. సెక్షన్ 27: ఉల్లంఘనకు 10,000 రూపాయల వరకు జరిమానా.', 'ఫిర్యాదుల పరిష్కార నియమాలు, 2026, నియమం 4(4), 4(5): రసీదులో నమోదు నంబర్, తేదీ, తీసుకున్న అధికారి హోదా; భాష, పద్ధతి లేదా ప్రక్రియ లోపం కారణంగా ఫిర్యాదును తిరస్కరించకూడదు.'] | ['ಅನುಸೂಚಿ I, ಪ್ಯಾರಾ 29: ಪ್ರತಿ ಜಿಲ್ಲೆಯ ಒಂಬುಡ್ಸ್\u200cಪರ್ಸನ್ ಕಾರ್ಮಿಕರ ದೂರುಗಳನ್ನು ಕೇಳುತ್ತಾರೆ.', 'ಸೆಕ್ಷನ್ 11(1), 11(2), 11(5): 15 ದಿನಗಳಲ್ಲಿ ಕೆಲಸ ಸಿಗದಿದ್ದರೆ ನಿರುದ್ಯೋಗ ಭತ್ಯೆ; ಮೊದಲ 30 ದಿನ ಕೂಲಿ ದರದ ಕನಿಷ್ಠ ನಾಲ್ಕನೇ ಒಂದು ಭಾಗ, ನಂತರ ಕನಿಷ್ಠ ಅರ್ಧ; ಭತ್ಯೆ ಬಾಕಿಯಾದ 15 ದಿನಗಳಲ್ಲಿ.', 'ಅನುಸೂಚಿ I, ಪ್ಯಾರಾ 28(e): ದೂರು ಪರಿಹಾರದ ಈ ನಿಯಮಗಳನ್ನು ಪಾಲಿಸದಿರುವುದು ಕಾನೂನಿನ ಉಲ್ಲಂಘನೆ. ಸೆಕ್ಷನ್ 27: ಉಲ್ಲಂಘನೆಗೆ 10,000 ರೂಪಾಯಿವರೆಗೆ ದಂಡ.', 'ದೂರು ಪರಿಹಾರ ನಿಯಮಗಳು, 2026, ನಿಯಮ 4(4), 4(5): ರಸೀದಿಯಲ್ಲಿ ನೋಂದಣಿ ಸಂಖ್ಯೆ, ದಿನಾಂಕ ಮತ್ತು ಸ್ವೀಕರಿಸಿದ ಅಧಿಕಾರಿಯ ಹುದ್ದೆ; ಭಾಷೆ, ರೀತಿ ಅಥವಾ ಪ್ರಕ್ರಿಯೆಯ ಲೋಪದ ಕಾರಣಕ್ಕೆ ದೂರನ್ನು ನಿರಾಕರಿಸುವಂತಿಲ್ಲ.'] |
| `card_return.to` | सेवा में,<br>प्रखंड कार्यक्रम पदाधिकारी (कार्यक्रम अधिकारी) | గౌరవనీయులైన,<br>కార్యక్రమ అధికారి (బ్లాక్/మండలం) | ಇವರಿಗೆ,<br>ಕಾರ್ಯಕ್ರಮ ಅಧಿಕಾರಿ (ತಾಲೂಕು/ಬ್ಲಾಕ್) |
| `card_return.title` | आवेदन: जॉब कार्ड लौटाया जाए | దరఖాస్తు: జాబ్ కార్డు తిరిగి ఇవ్వాలి | ಅರ್ಜಿ: ಜಾಬ್ ಕಾರ್ಡ್ ಹಿಂದಿರುಗಿಸಬೇಕು |
| `card_return.subject` | विषय: रसीद {rid} के आवेदकों का जॉब कार्ड लौटाने या नया जारी करने के बारे में | విషయం: రసీదు {rid} దరఖాస్తుదారుల జాబ్ కార్డు తిరిగి ఇవ్వడం లేదా కొత్తది జారీ చేయడం గురించి | ವಿಷಯ: ರಸೀದಿ {rid} ಅರ್ಜಿದಾರರ ಜಾಬ್ ಕಾರ್ಡ್ ಹಿಂದಿರುಗಿಸುವ ಅಥವಾ ಹೊಸದನ್ನು ನೀಡುವ ಬಗ್ಗೆ |
| `card_return.body` | हमने {recorded} को रोज़गार गारंटी के तहत काम की माँग दर्ज की थी (रसीद नंबर {rid})। हमारा जॉब कार्ड हमारे पास नहीं है: हमारे अनुसार यह {holder} के पास है। जॉब कार्ड परिवार को जारी होता है और परिवार के पास ही रहना चाहिए। | మేము {recorded} న ఉపాధి హామీ కింద పని కోసం అభ్యర్థన నమోదు చేశాము (రసీదు నంబర్ {rid}). మా జాబ్ కార్డు మా దగ్గర లేదు: మాకు తెలిసినంతవరకు అది {holder} దగ్గర ఉంది. జాబ్ కార్డు కుటుంబానికి జారీ అవుతుంది, కుటుంబం దగ్గరే ఉండాలి. | ನಾವು {recorded} ರಂದು ಉದ್ಯೋಗ ಖಾತರಿ ಅಡಿಯಲ್ಲಿ ಕೆಲಸದ ಬೇಡಿಕೆಯನ್ನು ದಾಖಲಿಸಿದ್ದೇವೆ (ರಸೀದಿ ಸಂಖ್ಯೆ {rid}). ನಮ್ಮ ಜಾಬ್ ಕಾರ್ಡ್ ನಮ್ಮ ಬಳಿ ಇಲ್ಲ: ನಮಗೆ ತಿಳಿದಂತೆ ಅದು {holder} ಬಳಿ ಇದೆ. ಜಾಬ್ ಕಾರ್ಡ್ ಕುಟುಂಬಕ್ಕೆ ನೀಡಲಾಗುತ್ತದೆ ಮತ್ತು ಕುಟುಂಬದ ಬಳಿಯೇ ಇರಬೇಕು. |
| `card_return.requests` | ['हमारा जॉब कार्ड 15 दिन के अंदर हमें लौटाया जाए, या वह न मिल सके तो नया (डुप्लिकेट) जॉब कार्ड जारी किया जाए।', 'कार्ड पास न होने के कारण हमारी काम की माँग न रोकी जाए: रसीद {rid} वाला आवेदन दर्ज करके तारीख़ वाली पावती दी जाए।', 'बिना वजह जॉब कार्ड रखने की जाँच हो और ज़िम्मेदार व्यक्ति पर धारा 27 के तहत कार्रवाई की जाए।', 'इस आवेदन की पावती तारीख़ और पंजीकरण नंबर के साथ दी जाए।'] | ['మా జాబ్ కార్డును 15 రోజుల్లో మాకు తిరిగి ఇవ్వాలి, లేదా అది దొరకకపోతే కొత్త (డూప్లికేట్) జాబ్ కార్డు జారీ చేయాలి.', 'కార్డు మా దగ్గర లేదన్న కారణంతో మా పని అభ్యర్థనను ఆపకూడదు: రసీదు {rid} దరఖాస్తును నమోదు చేసి తేదీతో రసీదు ఇవ్వాలి.', 'కారణం లేకుండా జాబ్ కార్డు ఉంచుకోవడంపై విచారణ జరిపి, బాధ్యులపై సెక్షన్ 27 ప్రకారం చర్య తీసుకోవాలి.', 'ఈ దరఖాస్తుకు తేదీ, నమోదు నంబర్\u200cతో రసీదు ఇవ్వాలి.'] | ['ನಮ್ಮ ಜಾಬ್ ಕಾರ್ಡ್ ಅನ್ನು 15 ದಿನಗಳಲ್ಲಿ ನಮಗೆ ಹಿಂದಿರುಗಿಸಬೇಕು, ಅಥವಾ ಅದು ಸಿಗದಿದ್ದರೆ ಹೊಸ (ನಕಲು) ಜಾಬ್ ಕಾರ್ಡ್ ನೀಡಬೇಕು.', 'ಕಾರ್ಡ್ ನಮ್ಮ ಬಳಿ ಇಲ್ಲ ಎಂಬ ಕಾರಣಕ್ಕೆ ನಮ್ಮ ಕೆಲಸದ ಬೇಡಿಕೆಯನ್ನು ತಡೆಯಬಾರದು: ರಸೀದಿ {rid} ಅರ್ಜಿಯನ್ನು ದಾಖಲಿಸಿ ದಿನಾಂಕವಿರುವ ರಸೀದಿ ನೀಡಬೇಕು.', 'ಕಾರಣವಿಲ್ಲದೆ ಜಾಬ್ ಕಾರ್ಡ್ ಇಟ್ಟುಕೊಂಡಿರುವುದರ ಬಗ್ಗೆ ವಿಚಾರಣೆ ನಡೆಸಿ, ಹೊಣೆಗಾರರ ಮೇಲೆ ಸೆಕ್ಷನ್ 27 ರ ಪ್ರಕಾರ ಕ್ರಮ ಕೈಗೊಳ್ಳಬೇಕು.', 'ಈ ಅರ್ಜಿಗೆ ದಿನಾಂಕ ಮತ್ತು ನೋಂದಣಿ ಸಂಖ್ಯೆಯೊಂದಿಗೆ ರಸೀದಿ ನೀಡಬೇಕು.'] |
| `card_return.law` | ['अनुसूची II, पैरा 1(4): पंजीकरण के 15 दिन के अंदर परिवार को जॉब कार्ड दिया जाना चाहिए।', 'अनुसूची II, पैरा 2(1): काम की हर माँग दर्ज हो और तारीख़ वाली पावती मिले। धारा 11(1): काम आवेदन मिलने के 15 दिन के अंदर।', 'धारा 27: अधिनियम के उल्लंघन पर 10,000 रुपये तक का जुर्माना।'] | ['షెడ్యూల్ II, పేరా 1(4): నమోదైన 15 రోజుల్లో కుటుంబానికి జాబ్ కార్డు ఇవ్వాలి.', 'షెడ్యూల్ II, పేరా 2(1): ప్రతి అభ్యర్థన నమోదు కావాలి, తేదీతో రసీదు ఇవ్వాలి. సెక్షన్ 11(1): దరఖాస్తు అందిన 15 రోజుల్లో పని.', 'సెక్షన్ 27: చట్ట ఉల్లంఘనకు 10,000 రూపాయల వరకు జరిమానా.'] | ['ಅನುಸೂಚಿ II, ಪ್ಯಾರಾ 1(4): ನೋಂದಣಿಯಾದ 15 ದಿನಗಳಲ್ಲಿ ಕುಟುಂಬಕ್ಕೆ ಜಾಬ್ ಕಾರ್ಡ್ ನೀಡಬೇಕು.', 'ಅನುಸೂಚಿ II, ಪ್ಯಾರಾ 2(1): ಪ್ರತಿ ಬೇಡಿಕೆ ದಾಖಲಾಗಬೇಕು ಮತ್ತು ದಿನಾಂಕವಿರುವ ರಸೀದಿ ಸಿಗಬೇಕು. ಸೆಕ್ಷನ್ 11(1): ಅರ್ಜಿ ಸಿಕ್ಕ 15 ದಿನಗಳಲ್ಲಿ ಕೆಲಸ.', 'ಸೆಕ್ಷನ್ 27: ಕಾನೂನು ಉಲ್ಲಂಘನೆಗೆ 10,000 ರೂಪಾಯಿವರೆಗೆ ದಂಡ.'] |
| `card_return.note` | जॉब कार्ड किसके पास है और कब से: ______________________ (यूनियन भरे) | జాబ్ కార్డు ఎవరి దగ్గర, ఎప్పటి నుండి: ______________________ (సంఘం నింపాలి) | ಜಾಬ್ ಕಾರ್ಡ್ ಯಾರ ಬಳಿ, ಯಾವಾಗಿನಿಂದ: ______________________ (ಸಂಘ ತುಂಬಬೇಕು) |
| `card_return.row` | जॉब कार्ड किसके पास (मज़दूर के अनुसार) | జాబ్ కార్డు ఎవరి దగ్గర (కూలీ చెప్పిన ప్రకారం) | ಜಾಬ್ ಕಾರ್ಡ್ ಯಾರ ಬಳಿ (ಕಾರ್ಮಿಕರು ಹೇಳಿದಂತೆ) |
| `r4.req` | काग़ज़ पर दी गई यह शिकायत उसी दिन या अगले कामकाजी दिन पोर्टल पर दर्ज हो, और पावती में शिकायत लेने वाले अधिकारी का पद भी लिखा हो। | కాగితంపై ఇచ్చిన ఈ ఫిర్యాదును అదే రోజు లేదా మరుసటి పని దినం పోర్టల్‌లో నమోదు చేయాలి, రసీదులో ఫిర్యాదు తీసుకున్న అధికారి హోదా కూడా రాయాలి. | ಕಾಗದದಲ್ಲಿ ನೀಡಿದ ಈ ದೂರನ್ನು ಅದೇ ದಿನ ಅಥವಾ ಮುಂದಿನ ಕೆಲಸದ ದಿನ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ದಾಖಲಿಸಬೇಕು, ರಸೀದಿಯಲ್ಲಿ ದೂರು ಸ್ವೀಕರಿಸಿದ ಅಧಿಕಾರಿಯ ಹುದ್ದೆಯನ್ನೂ ಬರೆಯಬೇಕು. |
| `r4.law` | शिकायत निवारण नियम, 2026, नियम 4(3)–(5): काग़ज़ी शिकायत उसी दिन या अगले कामकाजी दिन पोर्टल पर; पावती में पंजीकरण नंबर, तारीख़ और लेने वाले अधिकारी का पद; भाषा, तरीक़े या प्रक्रिया की कमी पर शिकायत लेने से मना नहीं किया जा सकता। | ఫిర్యాదుల పరిష్కార నియమాలు, 2026, నియమం 4(3)–(5): కాగితం ఫిర్యాదు అదే రోజు లేదా మరుసటి పని దినం పోర్టల్‌లో; రసీదులో నమోదు నంబర్, తేదీ, తీసుకున్న అధికారి హోదా; భాష, పద్ధతి లేదా ప్రక్రియ లోపం కారణంగా ఫిర్యాదును తిరస్కరించకూడదు. | ದೂರು ಪರಿಹಾರ ನಿಯಮಗಳು, 2026, ನಿಯಮ 4(3)–(5): ಕಾಗದದ ದೂರು ಅದೇ ದಿನ ಅಥವಾ ಮುಂದಿನ ಕೆಲಸದ ದಿನ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ; ರಸೀದಿಯಲ್ಲಿ ನೋಂದಣಿ ಸಂಖ್ಯೆ, ದಿನಾಂಕ ಮತ್ತು ಸ್ವೀಕರಿಸಿದ ಅಧಿಕಾರಿಯ ಹುದ್ದೆ; ಭಾಷೆ, ರೀತಿ ಅಥವಾ ಪ್ರಕ್ರಿಯೆಯ ಲೋಪದ ಕಾರಣಕ್ಕೆ ದೂರನ್ನು ನಿರಾಕರಿಸುವಂತಿಲ್ಲ. |
| `r4.row` | पंचायत ने आवेदन नहीं लिया (बताया) | పంచాయతీ దరఖాస్తు తీసుకోలేదు (తెలిపిన తేదీ) | ಪಂಚಾಯಿತಿ ಅರ್ಜಿ ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ (ತಿಳಿಸಿದ ದಿನಾಂಕ) |

## 10. The SMS (simulated)

| SMS | English | తెలుగు | ಕನ್ನಡ |
|---|---|---|---|
| `callback` | Kaam Ki Rasid: your call could not be completed. Call again to record your request for work: {helpline} | కామ్ కీ రసీద్: మీ కాల్ పూర్తి కాలేదు. పని అభ్యర్థన నమోదు చేయడానికి మళ్ళీ కాల్ చేయండి: {helpline} | ಕಾಮ್ ಕೀ ರಸೀದ್: ನಿಮ್ಮ ಕರೆ ಪೂರ್ಣವಾಗಲಿಲ್ಲ. ಕೆಲಸದ ಬೇಡಿಕೆ ದಾಖಲಿಸಲು ಮತ್ತೆ ಕರೆ ಮಾಡಿ: {helpline} |

## 11. Hindi and Odia lines that are new or changed since 1.3.0

New in 1.4.0 (the check-in asks before drafting anything, and the call can switch language when asked), 1.5.0, 1.6.0 or 1.6.1. A Hindi speaker and an Odia speaker should read them too.

| Line |  | English | हिंदी | ଓଡ଼ିଆ |
|---|---|---|---|---|
| `proof_phone` | changed | Your request is recorded. Receipt number {rid}. Once more: {rid}. With this number, the application can be printed and stamped at the panchayat. | माँग रिकॉर्ड हो गई, रसीद नंबर {rid}। एक बार फिर: {rid}। इसी नंबर से आवेदन छापकर पंचायत में मोहर लगवाई जा सकती है। | ମାଗଣି ରେକର୍ଡ ହୋଇଗଲା, ରସିଦ ନମ୍ବର {rid}। ଆଉ ଥରେ: {rid}। ଏହି ନମ୍ବରରୁ ଆବେଦନ ଛାପି ପଞ୍ଚାୟତରେ ମୋହର ଲଗାଯାଇପାରିବ। |
| `deadline` | changed | You should get work by {due}. If you don't, tell the union volunteer. | {due} तक काम मिलना चाहिए। न मिले, तो यूनियन के साथी को बताइए। | {due} ସୁଦ୍ଧା କାମ ମିଳିବା ଉଚିତ। ନ ମିଳିଲେ, ସଂଘର ସାଥୀଙ୍କୁ କୁହନ୍ତୁ। |
| `silence_end` | changed | I can't hear you, so I'm ending the call. Please call again when it suits you. | आवाज़ नहीं आ रही, इसलिए कॉल ख़त्म की जा रही है। सुविधा हो तब दोबारा कॉल करें। | ସ୍ୱର ଶୁଣାଯାଉନାହିଁ, ତେଣୁ କଲ୍ ଶେଷ କରାଯାଉଛି। ସୁବିଧା ହେଲେ ପୁଣି କଲ୍ କରନ୍ତୁ। |
| `consent_unclear_end` | changed | I couldn't hear clearly. Nothing has been saved. Please call again. | आवाज़ साफ़ नहीं आई। कुछ भी सेव नहीं किया गया। दोबारा कॉल करें। | ସ୍ୱର ସ୍ପଷ୍ଟ ଶୁଣାଗଲା ନାହିଁ। କିଛି ସେଭ୍ କରାଯାଇନାହିଁ। ପୁଣି କଲ୍ କରନ୍ତୁ। |
| `unsupported_language` | changed | Right now this service works in Hindi, Odia, Telugu and Kannada. For help, contact the union: {union_phone}. | अभी यह सेवा हिंदी, ओड़िया, तेलुगु और कन्नड़ में है। मदद के लिए यूनियन से संपर्क करें: {union_phone}। | ଏବେ ଏହି ସେବା ହିନ୍ଦୀ, ଓଡ଼ିଆ, ତେଲୁଗୁ ଓ କନ୍ନଡରେ ଅଛି। ସାହାଯ୍ୟ ପାଇଁ ସଂଘ ସହ ଯୋଗାଯୋଗ କରନ୍ତୁ: {union_phone}। |
| `checkin_no_due` | changed | You may be eligible for an unemployment allowance. | आपको बेरोज़गारी भत्ता मिल सकता है। | ଆପଣ ବେକାରୀ ଭତ୍ତା ପାଇପାରନ୍ତି। |
| `drafts_offer` | new | Shall we prepare an allowance application and a complaint letter for you? The union will submit them with you. | क्या हम आपके लिए भत्ते का आवेदन और शिकायत की चिट्ठी बना दें? यूनियन उन्हें आपके साथ जमा करेगी। | ଆମେ ଆପଣଙ୍କ ପାଇଁ ଭତ୍ତା ଆବେଦନ ଓ ଅଭିଯୋଗ ଚିଠି ପ୍ରସ୍ତୁତ କରିଦେବୁ କି? ସଂଘ ଆପଣଙ୍କ ସହ ସେଗୁଡ଼ିକ ଦାଖଲ କରିବ। |
| `allowance_offer` | new | Shall we prepare the allowance application for you? | क्या हम आपके लिए भत्ते का आवेदन बना दें? | ଆମେ ଆପଣଙ୍କ ପାଇଁ ଭତ୍ତା ଆବେଦନ ପ୍ରସ୍ତୁତ କରିଦେବୁ କି? |
| `allowance_drafted` | new | The allowance application is ready. | भत्ते का आवेदन तैयार है। | ଭତ୍ତା ଆବେଦନ ପ୍ରସ୍ତୁତ। |
| `help_line` | new | For help, contact the union at {union_phone} or the block office at {block_phone}. | मदद के लिए यूनियन {union_phone} या ब्लॉक ऑफ़िस {block_phone} पर बात करें। | ସାହାଯ୍ୟ ପାଇଁ ସଂଘ {union_phone} କିମ୍ବା ବ୍ଲକ୍ ଅଫିସ୍ {block_phone} ସହ କଥା ହୁଅନ୍ତୁ। |
| `grievance_drafted` | changed | The complaint letter is ready and has been sent to the union. Once it is submitted, the law says it should be looked into within seven working days and resolved within fifteen days. We'll call again on {date}. | शिकायत की चिट्ठी तैयार है और यूनियन को भेज दी गई। जमा होने के बाद, क़ानून के हिसाब से सात कामकाजी दिनों में जाँच और पंद्रह दिन में हल होना चाहिए। हम {date} को फिर कॉल करेंगे। | ଅଭିଯୋଗ ଚିଠି ପ୍ରସ୍ତୁତ ଓ ସଂଘକୁ ପଠାଗଲା। ଦାଖଲ ପରେ, ଆଇନ ଅନୁସାରେ ସାତ କାର୍ଯ୍ୟ ଦିବସରେ ଯାଞ୍ଚ ଓ ପନ୍ଦର ଦିନରେ ସମାଧାନ ହେବା କଥା। ଆମେ {date} ରେ ପୁଣି କଲ୍ କରିବୁ। |
| `grievance_declined` | changed | Okay, nothing has been prepared or sent. For help, contact the union at {union_phone} or the block office at {block_phone}. | ठीक है, कुछ भी तैयार नहीं किया गया और कुछ नहीं भेजा गया। मदद के लिए यूनियन {union_phone} या ब्लॉक ऑफ़िस {block_phone} पर बात करें। | ଠିକ୍ ଅଛି, କିଛି ପ୍ରସ୍ତୁତ କରାଯାଇନାହିଁ କି ପଠାଯାଇନାହିଁ। ସାହାଯ୍ୟ ପାଇଁ ସଂଘ {union_phone} କିମ୍ବା ବ୍ଲକ୍ ଅଫିସ୍ {block_phone} ସହ କଥା ହୁଅନ୍ତୁ। |
| `repeat_lead` | new | Sure, here it is again. | ज़रूर, फिर से सुनिए। | ନିଶ୍ଚୟ, ପୁଣି ଶୁଣନ୍ତୁ। |
| `confused_lead` | new | No problem, let me ask it more simply. | कोई बात नहीं, आसान शब्दों में पूछते हैं। | କିଛି କଥା ନାହିଁ, ସହଜ ଭାଷାରେ ପଚାରୁଛି। |
| `consent_simple` | new | This call is to ask the panchayat for work, and you will get a receipt for it. The call will be recorded. Shall we start? Say yes or no. | यह कॉल पंचायत से काम माँगने के लिए है, और आपको इसकी रसीद मिलेगी। बात रिकॉर्ड होगी। शुरू करें? हाँ या ना बोलिए। | ଏହି କଲ୍ ପଞ୍ଚାୟତରୁ କାମ ମାଗିବା ପାଇଁ, ଆଉ ଆପଣ ଏହାର ରସିଦ ପାଇବେ। କଥା ରେକର୍ଡ ହେବ। ଆରମ୍ଭ କରିବା କି? ହଁ କିମ୍ବା ନା କୁହନ୍ତୁ। |
| `checkin_simple` | new | Did the panchayat give you work? Say yes or no. | पंचायत से काम मिला? हाँ या ना बोलिए। | ପଞ୍ଚାୟତରୁ କାମ ମିଳିଲା କି? ହଁ କିମ୍ବା ନା କୁହନ୍ତୁ। |
| `drafts_offer_simple` | new | Since you didn't get work, you can get an allowance. Shall we write the allowance request and a complaint for you? Say yes or no. | काम नहीं मिला तो आपको भत्ता मिल सकता है। क्या हम भत्ते की अर्ज़ी और शिकायत लिख दें? हाँ या ना बोलिए। | କାମ ମିଳିନଥିବାରୁ ଆପଣ ଭତ୍ତା ପାଇପାରିବେ। ଆମେ ଭତ୍ତା ଆବେଦନ ଓ ଅଭିଯୋଗ ଲେଖିଦେବୁ କି? ହଁ କିମ୍ବା ନା କୁହନ୍ତୁ। |
| `allowance_offer_simple` | new | Since you didn't get work, you can get an allowance. Shall we write the allowance request for you? Say yes or no. | काम नहीं मिला तो आपको भत्ता मिल सकता है। क्या हम भत्ते की अर्ज़ी लिख दें? हाँ या ना बोलिए। | କାମ ମିଳିନଥିବାରୁ ଆପଣ ଭତ୍ତା ପାଇପାରିବେ। ଆମେ ଭତ୍ତା ଆବେଦନ ଲେଖିଦେବୁ କି? ହଁ କିମ୍ବା ନା କୁହନ୍ତୁ। |
| `wages_simple` | new | Did you get the money for your work? Say yes or no. | क्या मज़दूरी का पैसा मिल गया? हाँ या ना बोलिए। | ମଜୁରି ଟଙ୍କା ମିଳିଗଲା କି? ହଁ କିମ୍ବା ନା କୁହନ୍ତୁ। |
| `grievance_simple` | new | After the complaint, did you get work or the allowance? Say yes or no. | शिकायत के बाद क्या आपको काम या भत्ता मिला? हाँ या ना बोलिए। | ଅଭିଯୋଗ ପରେ ଆପଣଙ୍କୁ କାମ କିମ୍ବା ଭତ୍ତା ମିଳିଲା କି? ହଁ କିମ୍ବା ନା କୁହନ୍ତୁ। |
| `consent_confused_end` | new | No problem. Nothing has been saved. A union volunteer can explain this to you: {union_phone}. Call again whenever you like. | कोई बात नहीं। अभी कुछ भी सेव नहीं हुआ। यूनियन के साथी आपको यह समझा सकते हैं: {union_phone}। जब चाहें दोबारा कॉल करें। | କିଛି କଥା ନାହିଁ। ଏବେ କିଛି ସେଭ୍ ହୋଇନାହିଁ। ସଂଘର ସାଥୀ ଆପଣଙ୍କୁ ଏହା ବୁଝାଇଦେବେ: {union_phone}। ଯେତେବେଳେ ଚାହିଁବେ ପୁଣି କଲ୍ କରନ୍ତୁ। |
| `checkin_confused_end` | new | No problem. Nothing on your receipt has changed. A union volunteer will talk to you and find out. Goodbye. | कोई बात नहीं। आपकी रसीद में कुछ नहीं बदला। यूनियन के साथी आपसे बात करके पता करेंगे। नमस्ते। | କିଛି କଥା ନାହିଁ। ଆପଣଙ୍କ ରସିଦରେ କିଛି ବଦଳିନାହିଁ। ସଂଘର ସାଥୀ ଆପଣଙ୍କ ସହ କଥା ହୋଇ ଜାଣିବେ। ନମସ୍କାର। |
| `checkin_clarify_work` | new | Understood, the money hasn't come. First tell me: did you get work? Say yes or no. | समझ गए, पैसा नहीं आया। पहले यह बताइए: क्या आपको काम मिला? हाँ या ना बोलिए। | ବୁଝିଲୁ, ଟଙ୍କା ଆସିନାହିଁ। ପ୍ରଥମେ କୁହନ୍ତୁ: ଆପଣଙ୍କୁ କାମ ମିଳିଲା କି? ହଁ କିମ୍ବା ନା କୁହନ୍ତୁ। |
| `wages_noted` | new | Wages must be paid within 15 days of the muster roll closing, and a delay earns compensation. We've noted that the money hasn't come. A union volunteer will add the muster roll date and prepare a wage-delay claim. | मज़दूरी मस्टर रोल बंद होने के 15 दिन में मिलनी चाहिए, देर होने पर हर्जाना भी बनता है। हमने नोट कर लिया है कि पैसा नहीं आया। यूनियन के साथी मस्टर रोल की तारीख़ जोड़कर मज़दूरी में देरी की शिकायत तैयार करेंगे। | ମଷ୍ଟର ରୋଲ୍ ବନ୍ଦ ହେବାର 15 ଦିନ ଭିତରେ ମଜୁରି ମିଳିବା କଥା, ଡେରି ହେଲେ କ୍ଷତିପୂରଣ ମଧ୍ୟ ମିଳେ। ଟଙ୍କା ଆସିନାହିଁ ବୋଲି ଆମେ ନୋଟ୍ କରିଛୁ। ସଂଘର ସାଥୀ ମଷ୍ଟର ରୋଲ୍ ତାରିଖ ଯୋଡ଼ି ମଜୁରି ଡେରି ଅଭିଯୋଗ ପ୍ରସ୍ତୁତ କରିବେ। |
| `steps_end_saved` | new | This call has to end now. What you told me so far is saved as an incomplete request, receipt number {rid}. Once more: {rid}. A union volunteer will call you back on this number to finish it. | यह कॉल अब ख़त्म करनी होगी। अब तक की जानकारी अधूरी माँग के रूप में सेव हो गई है, रसीद नंबर {rid}। एक बार फिर: {rid}। यूनियन का साथी इसी नंबर पर कॉल करके इसे पूरा करेगा। | ଏହି କଲ୍ ଏବେ ଶେଷ କରିବାକୁ ପଡ଼ିବ। ଏଯାଏଁ ମିଳିଥିବା ତଥ୍ୟ ଅସମ୍ପୂର୍ଣ୍ଣ ମାଗଣି ଭାବେ ସେଭ୍ ହେଲା, ରସିଦ ନମ୍ବର {rid}। ଆଉ ଥରେ: {rid}। ସଂଘର ଜଣେ ସାଥୀ ଏହି ନମ୍ବରକୁ କଲ୍ କରି ଏହାକୁ ପୂରା କରିବେ। |
| `steps_end_receipt` | new | This call has to end now. Your receipt number is {rid}. Once more: {rid}. Thank you. | यह कॉल अब ख़त्म करनी होगी। आपकी रसीद का नंबर है {rid}। एक बार फिर: {rid}। धन्यवाद। | ଏହି କଲ୍ ଏବେ ଶେଷ କରିବାକୁ ପଡ଼ିବ। ଆପଣଙ୍କ ରସିଦ ନମ୍ବର {rid}। ଆଉ ଥରେ: {rid}। ଧନ୍ୟବାଦ। |
| `steps_end_nothing` | new | This call has to end now. Nothing has been saved. Please call again. | यह कॉल अब ख़त्म करनी होगी। कुछ भी सेव नहीं किया गया। कृपया दोबारा कॉल करें। | ଏହି କଲ୍ ଏବେ ଶେଷ କରିବାକୁ ପଡ଼ିବ। କିଛି ସେଭ୍ କରାଯାଇନାହିଁ। ଦୟାକରି ପୁଣି କଲ୍ କରନ୍ତୁ। |
| `steps_end_checkin` | new | This call has to end now. Your answers so far are saved. A union volunteer will call you on this number. | यह कॉल अब ख़त्म करनी होगी। आपके अब तक के जवाब सेव हैं। यूनियन का साथी इसी नंबर पर आपको कॉल करेगा। | ଏହି କଲ୍ ଏବେ ଶେଷ କରିବାକୁ ପଡ଼ିବ। ଆପଣଙ୍କ ଏଯାଏଁର ଉତ୍ତର ସେଭ୍ ହୋଇଛି। ସଂଘର ଜଣେ ସାଥୀ ଏହି ନମ୍ବରକୁ କଲ୍ କରିବେ। |
| `checkin_no_due_amount` | new | You may be eligible for an unemployment allowance. If you get no work for the {days} days you asked for, by law it comes to at least {amount} rupees. | आपको बेरोज़गारी भत्ता मिल सकता है। माँगे गए {days} दिन का काम न मिले, तो क़ानून के हिसाब से यह कम से कम {amount} रुपये बनता है। | ଆପଣ ବେକାରୀ ଭତ୍ତା ପାଇପାରନ୍ତି। ମାଗିଥିବା {days} ଦିନର କାମ ନ ମିଳିଲେ, ଆଇନ ଅନୁସାରେ ଏହା ଅତି କମରେ {amount} ଟଙ୍କା ହୁଏ। |
| `complaint_summary` | new | If you say yes, the complaint will say that you asked for work on {asked} and got none by {due}, and it will ask the block office for work and the allowance. | हाँ कहें, तो शिकायत में लिखा होगा कि आपने {asked} को काम माँगा और {due} तक नहीं मिला, और प्रखंड से काम और भत्ता माँगा जाएगा। | ହଁ କହିଲେ, ଅଭିଯୋଗରେ ଲେଖାଯିବ ଯେ ଆପଣ {asked}ରେ କାମ ମାଗିଥିଲେ ଓ {due} ସୁଦ୍ଧା ପାଇନାହାନ୍ତି, ଏବଂ ବ୍ଲକରୁ କାମ ଓ ଭତ୍ତା ମଗାଯିବ। |
| `refusal_heard` | new | The panchayat must accept every application and give a dated receipt. Refusing is against the law. You can also apply directly to the block Programme Officer. | पंचायत को हर आवेदन लेना होता है और तारीख़ वाली पावती देनी होती है। मना करना क़ानून के ख़िलाफ़ है। आप सीधे प्रखंड कार्यक्रम अधिकारी को भी आवेदन दे सकते हैं। | ପଞ୍ଚାୟତକୁ ପ୍ରତ୍ୟେକ ଆବେଦନ ନେବାକୁ ଓ ତାରିଖ ଥିବା ପ୍ରାପ୍ତି ରସିଦ ଦେବାକୁ ପଡ଼େ। ମନା କରିବା ଆଇନ ବିରୁଦ୍ଧ। ଆପଣ ସିଧାସଳଖ ବ୍ଲକ କାର୍ଯ୍ୟକ୍ରମ ଅଧିକାରୀଙ୍କୁ ମଧ୍ୟ ଆବେଦନ ଦେଇପାରିବେ। |
| `refusal_offer` | new | Shall we prepare the application for the block office and a complaint about the refusal? The union will submit them with you. | क्या हम प्रखंड के लिए आवेदन और मना करने की शिकायत बना दें? यूनियन उन्हें आपके साथ जमा करेगी। | ଆମେ ବ୍ଲକ ପାଇଁ ଆବେଦନ ଓ ମନା କରିବା ବିଷୟରେ ଅଭିଯୋଗ ପ୍ରସ୍ତୁତ କରିଦେବୁ କି? ସଂଘ ଆପଣଙ୍କ ସହ ସେଗୁଡ଼ିକ ଦାଖଲ କରିବ। |
| `refusal_offer_simple` | new | Shall we make the application for the block office and the complaint? Say yes or no. | प्रखंड के लिए आवेदन और शिकायत बना दें? हाँ या ना बोलिए। | ବ୍ଲକ ପାଇଁ ଆବେଦନ ଓ ଅଭିଯୋଗ ପ୍ରସ୍ତୁତ କରିବୁ କି? ହଁ କିମ୍ବା ନା କୁହନ୍ତୁ। |
| `refusal_drafted` | new | The application for the block office and the complaint are ready and have been sent to the union. You should get work within 15 days of the block office's dated receipt. | प्रखंड के लिए आवेदन और शिकायत तैयार हैं, और यूनियन को भेज दिए गए हैं। प्रखंड की पावती की तारीख़ से 15 दिन में काम मिलना चाहिए। | ବ୍ଲକ ପାଇଁ ଆବେଦନ ଓ ଅଭିଯୋଗ ପ୍ରସ୍ତୁତ, ଏବଂ ସଂଘକୁ ପଠାଯାଇଛି। ବ୍ଲକର ପ୍ରାପ୍ତି ରସିଦର ତାରିଖଠାରୁ 15 ଦିନ ଭିତରେ କାମ ମିଳିବା କଥା। |
| `pickup` | new | You can collect the printed application from {name}: {where}. | छपा हुआ आवेदन {name} के पास मिलेगा: {where}। | ଛପା ଆବେଦନ {name}ଙ୍କ ପାଖରେ ମିଳିବ: {where}। |
| `grievance_day` | new | There is a grievance day every {day}. You can also raise your complaint in person that day. | हर {day} को शिकायत दिवस होता है। उस दिन आप अपनी शिकायत ख़ुद भी रख सकते हैं। | ପ୍ରତି {day} ଅଭିଯୋଗ ଦିବସ ହୁଏ। ସେଦିନ ଆପଣ ନିଜେ ମଧ୍ୟ ଅଭିଯୋଗ କହିପାରିବେ। |
| `returning_name` | new | Namaste, I am Kaam Ki Rasid. Am I speaking with {name}? | नमस्ते, मैं काम की रसीद हूँ। क्या आप {name} बोल रहे हैं? | ନମସ୍କାର, ମୁଁ କାମ କି ରସିଦ। ଆପଣ କ'ଣ {name} କହୁଛନ୍ତି? |
| `consent_again` | new | All right. This call will be recorded as proof of a request for work. Shall we start? | ठीक है। यह बात काम की माँग के सबूत के लिए रिकॉर्ड होगी। शुरू करें? | ଠିକ୍ ଅଛି। ଏହି କଥାବାର୍ତ୍ତା କାମ ମାଗିବାର ପ୍ରମାଣ ପାଇଁ ରେକର୍ଡ ହେବ। ଆରମ୍ଭ କରିବା କି? |
| `returning_waiting` | new | Your receipt {rid} is on record. Work is due by {due}. | आपकी रसीद {rid} दर्ज है। काम मिलने की आख़िरी तारीख़ {due} है। | ଆପଣଙ୍କ ରସିଦ {rid} ରେକର୍ଡ ହୋଇଛି। କାମ ମିଳିବାର ଶେଷ ତାରିଖ {due}। |
| `returning_late` | new | On your receipt {rid}, the date for work, {due}, has passed. | आपकी रसीद {rid} पर काम की आख़िरी तारीख़, {due}, निकल चुकी है। | ଆପଣଙ୍କ ରସିଦ {rid} ରେ କାମର ଶେଷ ତାରିଖ, {due}, ପାର ହୋଇଯାଇଛି। |
| `returning_complaint` | new | On your receipt {rid}, a complaint was filed on {date}. | आपकी रसीद {rid} पर शिकायत {date} को दी गई है। | ଆପଣଙ୍କ ରସିଦ {rid} ରେ {date} ରେ ଅଭିଯୋଗ ଦିଆଯାଇଛି। |
| `returning_work` | new | Your receipt {rid} shows that work was given. | आपकी रसीद {rid} पर काम मिलना दर्ज है। | ଆପଣଙ୍କ ରସିଦ {rid} ରେ କାମ ମିଳିଛି ବୋଲି ରେକର୍ଡ ଅଛି। |
| `returning_incomplete` | new | Your receipt {rid} is incomplete. A union volunteer can help you complete it. | आपकी रसीद {rid} अधूरी है। यूनियन के साथी से इसे पूरा करवा सकते हैं। | ଆପଣଙ୍କ ରସିଦ {rid} ଅସମ୍ପୂର୍ଣ୍ଣ। ସଂଘର ଜଣେ ସାଥୀଙ୍କ ସାହାଯ୍ୟରେ ଏହାକୁ ପୂରା କରିପାରିବେ। |
| `returning_new` | new | Do you want to ask for work again? If you say yes, this call will also be recorded as proof. | क्या आप फिर से काम माँगना चाहते हैं? हाँ कहें, तो यह बात भी सबूत के लिए रिकॉर्ड होगी। | ଆପଣ ପୁଣି କାମ ମାଗିବାକୁ ଚାହାଁନ୍ତି କି? ହଁ କହିଲେ, ଏହି କଥାବାର୍ତ୍ତା ମଧ୍ୟ ପ୍ରମାଣ ପାଇଁ ରେକର୍ଡ ହେବ। |
| `returning_new_simple` | new | Do you want to ask for work again? Say yes or no. | फिर से काम माँगना है? हाँ या ना बोलिए। | ପୁଣି କାମ ମାଗିବେ କି? ହଁ କିମ୍ବା ନା କୁହନ୍ତୁ। |
| `returning_bye` | new | All right. Your receipt {rid} is safe. Goodbye. | ठीक है। आपकी रसीद {rid} सुरक्षित है। नमस्ते। | ଠିକ୍ ଅଛି। ଆପଣଙ୍କ ରସିଦ {rid} ସୁରକ୍ଷିତ ଅଛି। ନମସ୍କାର। |
| `farm_pause_kept` | new | All right, I am recording the date you gave. Work does not open during the pause, so the date for work counts from when the pause ends. | ठीक है, आपकी बताई तारीख़ ही दर्ज कर रहे हैं। रोक के दौरान काम नहीं खुलता, इसलिए काम की आख़िरी तारीख़ रोक ख़त्म होने के बाद से गिनी जाएगी। | ଠିକ୍ ଅଛି, ଆପଣ କହିଥିବା ତାରିଖ ହିଁ ରେକର୍ଡ କରୁଛୁ। ରୋକ ସମୟରେ କାମ ଖୋଲେ ନାହିଁ, ତେଣୁ କାମର ଶେଷ ତାରିଖ ରୋକ ଶେଷ ହେବା ପରଠାରୁ ଗଣାଯିବ। |
| `card_held_noted` | new | That's all right. Your request is recorded with today's date even without the card; the card number can be added later. | कोई बात नहीं। कार्ड के बिना भी आपकी माँग आज की तारीख़ से दर्ज होगी; कार्ड नंबर बाद में जोड़ा जा सकता है। | କିଛି ଅସୁବିଧା ନାହିଁ। କାର୍ଡ ବିନା ମଧ୍ୟ ଆପଣଙ୍କ ମାଗଣି ଆଜିର ତାରିଖରେ ରେକର୍ଡ ହେବ; କାର୍ଡ ନମ୍ବର ପରେ ଯୋଡ଼ାଯାଇପାରିବ। |
| `card_held_next` | new | Once the card number is added, the date for work will be fixed, counted from today. A union volunteer can write to the block office to get the card back. | कार्ड नंबर जुड़ते ही काम की आख़िरी तारीख़ तय होगी, आज से गिनकर। कार्ड लौटवाने के लिए प्रखंड को चिट्ठी यूनियन का साथी बना सकता है। | କାର୍ଡ ନମ୍ବର ଯୋଡ଼ାହେବା ମାତ୍ରେ କାମର ଶେଷ ତାରିଖ ସ୍ଥିର ହେବ, ଆଜିଠାରୁ ଗଣି। କାର୍ଡ ଫେରାଇ ଆଣିବା ପାଇଁ ବ୍ଲକକୁ ଚିଠି ସଂଘର ସାଥୀ ଲେଖିପାରିବେ। |
| `checkin_unclear_end` | changed | I couldn't hear clearly. A union volunteer will call you on this number. | आवाज़ साफ़ नहीं आई। यूनियन का साथी आपको इसी नंबर पर कॉल करेगा। | ସ୍ୱର ସ୍ପଷ୍ଟ ଶୁଣାଗଲା ନାହିଁ। ସଂଘର ଜଣେ ସାଥୀ ଆପଣଙ୍କୁ ଏହି ନମ୍ବରକୁ କଲ୍ କରିବେ। |

