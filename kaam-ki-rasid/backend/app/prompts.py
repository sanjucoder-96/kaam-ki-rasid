"""Everything the agent says, in Hindi (Devanagari, spoken), romanised Hindi and English
(subtitles for helpers/judges), Odia, Telugu and Kannada. `text` is shown, `speak` is sent to
the voice (numbers and receipt IDs are spelled out so they are read digit by digit).

Telugu and Kannada live in lang/te.py and lang/kn.py (one file each, for native review) and are
merged in below. Odia, Telugu and Kannada lines were drafted for this prototype and should be
reviewed by a native speaker before a field pilot.
"""
from __future__ import annotations

from datetime import date

from .lang import BY_CODE as _MORE
from .nlu.translit import is_latin, to_roman

# The call languages. A call stays in the language it started in; only the caller (or the helper's
# language menu) can change it, never the speech recogniser.
LANGS = ("hi", "od", "te", "kn")
NAMES = {"hi": "हिंदी", "od": "ଓଡ଼ିଆ", **{c: m.NAME for c, m in _MORE.items()}}
NAMES_EN = {"hi": "Hindi", "od": "Odia", **{c: m.NAME_EN for c, m in _MORE.items()}}
SPEECH_CODES = {"hi": "hi-IN", "od": "od-IN", **{c: m.SPEECH_CODE for c, m in _MORE.items()}}  # Sarvam's codes
BCP47 = {"hi": "hi-IN", "od": "or-IN", "te": "te-IN", "kn": "kn-IN"}  # the browser's and Twilio's codes
HTML_LANG = {"hi": "hi", "od": "or", "te": "te", "kn": "kn"}


def norm_lang(lang: str | None) -> str:
    return lang if lang in LANGS else "hi"

T: dict[str, dict[str, str]] = {
    "consent": {
        "hi": "नमस्ते, मैं काम की रसीद हूँ। यह बात आपकी काम की माँग के सबूत के लिए रिकॉर्ड होगी। शुरू करें?",
        "roman": "Namaste, main Kaam Ki Rasid hoon. Yeh baat aapki kaam ki maang ke saboot ke liye record hogi. "
                 "Shuru karein?",
        "en": "Namaste, I am Kaam Ki Rasid. This call will be recorded as proof of your request for work. "
              "Shall we start?",
        "od": "ନମସ୍କାର, ମୁଁ କାମ କି ରସିଦ। ଏହି କଥାବାର୍ତ୍ତା ଆପଣଙ୍କ କାମ ମାଗିବାର ପ୍ରମାଣ ପାଇଁ ରେକର୍ଡ ହେବ। ଆରମ୍ଭ କରିବା କି?",
    },
    "consent_declined": {
        "hi": "ठीक है। कुछ भी सेव नहीं किया गया। नमस्ते।",
        "roman": "Theek hai. Kuch bhi save nahi kiya gaya. Namaste.",
        "en": "Okay. Nothing has been saved. Goodbye.",
        "od": "ଠିକ୍ ଅଛି। କିଛି ସେଭ୍ କରାଯାଇନାହିଁ। ନମସ୍କାର।",
    },
    "say_yes_no": {
        "hi": "कृपया हाँ या ना बोलिए।",
        "roman": "Kripya haan ya na boliye.",
        "en": "Please say yes or no.",
        "od": "ଦୟାକରି ହଁ କିମ୍ବା ନା କୁହନ୍ତୁ।",
    },
    "request": {
        "hi": "अपना नाम, जॉब कार्ड नंबर, किन लोगों को, किस तारीख़ से और कितने दिन काम चाहिए, बताइए।",
        "roman": "Apna naam, job card number, kin logon ko, kis tareekh se aur kitne din kaam chahiye, bataiye.",
        "en": "Tell me your name, your job card number, who needs work, from which date, and for how many days.",
        "od": "ଆପଣଙ୍କ ନାମ, ଜବ୍ କାର୍ଡ ନମ୍ବର, କାହା କାହାକୁ, କେଉଁ ତାରିଖରୁ ଆଉ କେତେ ଦିନ କାମ ଦରକାର, କୁହନ୍ତୁ।",
    },
    "ask_names": {
        "hi": "आपका नाम क्या है?", "roman": "Aapka naam kya hai?", "en": "What is your name?",
        "od": "ଆପଣଙ୍କ ନାମ କଣ?",
    },
    "ask_names_again": {
        "hi": "कृपया उन सभी लोगों के नाम दोबारा बोलिए, जिन्हें काम चाहिए।",
        "roman": "Kripya un sabhi logon ke naam dobara boliye, jinhein kaam chahiye.",
        "en": "Please say again the names of everyone who needs work.",
        "od": "ଦୟାକରି ଯେଉଁମାନଙ୍କୁ କାମ ଦରକାର, ସମସ୍ତଙ୍କ ନାମ ପୁଣି କୁହନ୍ତୁ।",
    },
    "ask_job_card": {
        "hi": "अपना जॉब कार्ड नंबर बोलिए, एक-एक हिस्सा रुककर।",
        "roman": "Apna job card number boliye, ek-ek hissa rukkar.",
        "en": "Say your job card number, one part at a time.",
        "od": "ଆପଣଙ୍କ ଜବ୍ କାର୍ଡ ନମ୍ବର କୁହନ୍ତୁ, ଗୋଟିଏ ଗୋଟିଏ ଭାଗ ଅଟକି ଅଟକି।",
    },
    "ask_village": {
        "hi": "आपका गाँव कौन-सा है?", "roman": "Aapka gaon kaunsa hai?", "en": "Which is your village?",
        "od": "ଆପଣଙ୍କ ଗାଁ କେଉଁଟା?",
    },
    "ask_start_date": {
        "hi": "किस तारीख़ से काम चाहिए?", "roman": "Kis tareekh se kaam chahiye?",
        "en": "From which date do you need work?", "od": "କେଉଁ ତାରିଖରୁ କାମ ଦରକାର?",
    },
    "ask_days": {
        "hi": "कितने दिन काम चाहिए?", "roman": "Kitne din kaam chahiye?",
        "en": "For how many days do you need work?", "od": "କେତେ ଦିନ କାମ ଦରକାର?",
    },
    "unclear": {
        "hi": "आवाज़ साफ़ नहीं आई, थोड़ा पास आकर दोबारा बोलिए।",
        "roman": "Aawaz saaf nahi aayi, thoda paas aakar dobara boliye.",
        "en": "I couldn't hear that clearly. Please come a little closer and say it again.",
        "od": "ସ୍ୱର ସ୍ପଷ୍ଟ ଶୁଣାଗଲା ନାହିଁ, ଟିକେ ପାଖକୁ ଆସି ପୁଣି କୁହନ୍ତୁ।",
    },
    "not_understood": {
        "hi": "माफ़ कीजिए, समझ नहीं आया।", "roman": "Maaf kijiye, samajh nahi aaya.",
        "en": "Sorry, I didn't understand.", "od": "କ୍ଷମା କରନ୍ତୁ, ବୁଝିପାରିଲି ନାହିଁ।",
    },
    "days_range": {
        "hi": "दिन 1 से 125 के बीच होने चाहिए।", "roman": "Din 1 se 125 ke beech hone chahiye.",
        "en": "The number of days must be between 1 and 125.", "od": "ଦିନ 1 ରୁ 125 ମଧ୍ୟରେ ହେବା ଦରକାର।",
    },
    "date_past": {
        "hi": "यह तारीख़ बीत चुकी है।", "roman": "Yeh tareekh beet chuki hai.",
        "en": "That date has already passed.", "od": "ଏହି ତାରିଖ ବିତିଗଲାଣି।",
    },
    "date_far": {
        "hi": "तारीख़ अगले 60 दिनों के अंदर होनी चाहिए।", "roman": "Tareekh agle 60 dinon ke andar honi chahiye.",
        "en": "The date must be within the next 60 days.", "od": "ତାରିଖ ଆସନ୍ତା 60 ଦିନ ଭିତରେ ହେବା ଦରକାର।",
    },
    "jobcard_invalid": {
        "hi": "जॉब कार्ड नंबर में पहले दो अक्षर और फिर अंकों के हिस्से होते हैं।",
        "roman": "Job card number mein pehle do akshar aur phir ankon ke hisse hote hain.",
        "en": "A job card number has two letters first, then groups of digits.",
        "od": "ଜବ୍ କାର୍ଡ ନମ୍ବରରେ ପ୍ରଥମେ ଦୁଇଟି ଅକ୍ଷର ଓ ତା'ପରେ ଅଙ୍କର ଭାଗ ଥାଏ।",
    },
    "readback": {
        "hi": "मैंने सुना: {names}, गाँव {village}, {date}, {weekday}, से {days} दिन। जॉब कार्ड: {jobcard}। सही है?",
        "roman": "Maine suna: {names}, gaon {village}, {date}, {weekday}, se {days} din. Job card: {jobcard}. "
                 "Sahi hai?",
        "en": "I heard: {names}, village {village}, from {weekday}, {date}, for {days} days. Job card: {jobcard}. "
              "Is that right?",
        "od": "ମୁଁ ଶୁଣିଲି: {names}, ଗାଁ {village}, {date}, {weekday} ରୁ {days} ଦିନ। ଜବ୍ କାର୍ଡ: {jobcard}। "
              "ଠିକ୍ ଅଛି କି?",
    },
    "what_wrong": {
        "hi": "क्या ग़लत है?", "roman": "Kya galat hai?", "en": "What is wrong?", "od": "କଣ ଭୁଲ୍ ଅଛି?",
    },
    "which_field": {
        "hi": "नाम, जॉब कार्ड, गाँव, तारीख़ या दिन — क्या ग़लत है?",
        "roman": "Naam, job card, gaon, tareekh ya din — kya galat hai?",
        "en": "Name, job card, village, date or days — which one is wrong?",
        "od": "ନାମ, ଜବ୍ କାର୍ଡ, ଗାଁ, ତାରିଖ କିମ୍ବା ଦିନ — କେଉଁଟା ଭୁଲ୍?",
    },
    "field_confirm": {
        "hi": "ठीक है, {value}। सही है?", "roman": "Theek hai, {value}. Sahi hai?",
        "en": "Okay, {value}. Is that right?", "od": "ବୁଝିଲି, {value}। ଠିକ୍ ଅଛି କି?",
    },
    "anything_else": {
        "hi": "और कुछ ग़लत है?", "roman": "Aur kuch galat hai?", "en": "Is anything else wrong?",
        "od": "ଆଉ କିଛି ଭୁଲ୍ ଅଛି କି?",
    },
    "farm_pause": {
        "hi": "{date} को खेती के मौसम की रोक है। यह रोक {end} को ख़त्म होगी। क्या {resume}, {weekday}, से माँग दर्ज "
              "कर दूँ?",
        "roman": "{date} ko kheti ke mausam ki rok hai. Yeh rok {end} ko khatam hogi. Kya {resume}, {weekday}, se "
                 "maang darj kar doon?",
        "en": "{date} falls in the farm-season pause. The pause ends on {end}. Shall I record your request from "
              "{weekday}, {resume}?",
        "od": "{date} ରେ ଚାଷ ଋତୁ ପାଇଁ କାମ ବନ୍ଦ ଅଛି। ଏହି ବିରତି {end} ରେ ଶେଷ ହେବ। {resume}, {weekday} ରୁ ମାଗଣି ରେକର୍ଡ "
              "କରିବି କି?",
    },
    "farm_pause_yes": {
        "hi": "ठीक है, {resume}, {weekday}, से {days} दिन।", "roman": "Theek hai, {resume}, {weekday}, se {days} din.",
        "en": "Okay, from {weekday}, {resume}, for {days} days.", "od": "ଠିକ୍ ଅଛି, {resume}, {weekday} ରୁ {days} ଦିନ।",
    },
    "farm_pause_no": {
        "hi": "ठीक है, तो कोई दूसरी तारीख़ बताइए।", "roman": "Theek hai, to koi doosri tareekh bataiye.",
        "en": "Okay, then please tell me another date.", "od": "ଠିକ୍ ଅଛି, ତେବେ ଅନ୍ୟ ଏକ ତାରିଖ କୁହନ୍ତୁ।",
    },
    "proof": {
        "hi": "माँग रिकॉर्ड हो गई, रसीद नंबर {rid}। यह आवेदन पंचायत में दें और तारीख़ वाली मोहर लगवाएँ।",
        "roman": "Maang record ho gayi, rasid number {rid}. Yeh aavedan panchayat mein dein aur tareekh wali mohar "
                 "lagwayein.",
        "en": "Your request is recorded. Receipt number {rid}. Hand this application to the panchayat and get it "
              "stamped with the date.",
        "od": "ମାଗଣି ରେକର୍ଡ ହୋଇଗଲା, ରସିଦ ନମ୍ବର {rid}। ଏହି ଆବେଦନ ପଞ୍ଚାୟତରେ ଦିଅନ୍ତୁ ଓ ତାରିଖ ଥିବା ମୋହର ଲଗାନ୍ତୁ।",
    },
    "proof_phone": {  # a phone caller has no paper in hand: the number is what they keep
        "hi": "माँग रिकॉर्ड हो गई, रसीद नंबर {rid}। यह नंबर लिख लीजिए। इसी नंबर से आवेदन छापकर पंचायत में मोहर लगवाई "
              "जा सकती है।",
        "roman": "Maang record ho gayi, rasid number {rid}. Yeh number likh lijiye. Isi number se aavedan chhaapkar "
                 "panchayat mein mohar lagwayi ja sakti hai.",
        "en": "Your request is recorded. Receipt number {rid}. Please note this number down. With it, the application "
              "can be printed and stamped at the panchayat.",
        "od": "ମାଗଣି ରେକର୍ଡ ହୋଇଗଲା, ରସିଦ ନମ୍ବର {rid}। ଏହି ନମ୍ବର ଲେଖି ରଖନ୍ତୁ। ଏହି ନମ୍ବରରୁ ଆବେଦନ ଛାପି ପଞ୍ଚାୟତରେ ମୋହର "
              "ଲଗାଯାଇପାରିବ।",
    },
    "share_ask": {
        "hi": "कॉपी मज़दूर यूनियन को भेजें?", "roman": "Copy mazdoor union ko bhejein?",
        "en": "Shall we send a copy to the workers' union?", "od": "କପି ଶ୍ରମିକ ସଂଘକୁ ପଠାଇବି କି?",
    },
    "share_yes": {
        "hi": "कॉपी यूनियन को भेज दी गई।", "roman": "Copy union ko bhej di gayi.",
        "en": "A copy has been sent to the union.", "od": "କପି ସଂଘକୁ ପଠାଗଲା।",
    },
    "share_no": {
        "hi": "ठीक है, कॉपी किसी को नहीं भेजी गई।", "roman": "Theek hai, copy kisi ko nahi bheji gayi.",
        "en": "Okay, the copy has not been shared with anyone.", "od": "ଠିକ୍ ଅଛି, କପି କାହାକୁ ପଠାଯାଇନାହିଁ।",
    },
    "deadline": {
        "hi": "{due} तक काम मिलना चाहिए। हम याद दिलाएँगे।", "roman": "{due} tak kaam milna chahiye. Hum yaad dilayenge.",
        "en": "You should get work by {due}. We will remind you.", "od": "{due} ସୁଦ୍ଧା କାମ ମିଳିବା ଉଚିତ। ଆମେ ମନେ ପକାଇ ଦେବୁ।",
    },
    "goodbye": {
        "hi": "धन्यवाद। नमस्ते।", "roman": "Dhanyavaad. Namaste.", "en": "Thank you. Goodbye.",
        "od": "ଧନ୍ୟବାଦ। ନମସ୍କାର।",
    },
    "incomplete": {
        "hi": "कोई बात नहीं। अब तक की जानकारी अधूरी माँग के रूप में सेव कर ली गई है, रसीद नंबर {rid}। क्या यूनियन का कोई "
              "साथी आपको वापस कॉल करे?",
        "roman": "Koi baat nahi. Ab tak ki jaankari adhoori maang ke roop mein save kar li gayi hai, rasid number "
                 "{rid}. Kya union ka koi saathi aapko wapas call kare?",
        "en": "No problem. What we have so far is saved as an incomplete request, receipt number {rid}. Would you "
              "like a union volunteer to call you back?",
        "od": "କିଛି କଥା ନାହିଁ। ଏଯାଏଁ ମିଳିଥିବା ତଥ୍ୟ ଅସମ୍ପୂର୍ଣ୍ଣ ମାଗଣି ଭାବେ ସେଭ୍ ହେଲା, ରସିଦ ନମ୍ବର {rid}। ସଂଘର ଜଣେ ସାଥୀ "
              "ଆପଣଙ୍କୁ ଫେରି କଲ୍ କରିବେ କି?",
    },
    "callback_yes": {
        "hi": "ठीक है, यूनियन से इसी नंबर पर कॉल आएगी।", "roman": "Theek hai, union se isi number par call aayegi.",
        "en": "Okay, the union will call you back on this number.", "od": "ଠିକ୍ ଅଛି, ସଂଘରୁ ଏହି ନମ୍ବରକୁ କଲ୍ ଆସିବ।",
    },
    "callback_no": {
        "hi": "ठीक है। आप जब चाहें दोबारा कॉल कर सकते हैं।", "roman": "Theek hai. Aap jab chahein dobara call kar sakte hain.",
        "en": "Okay. You can call again any time.", "od": "ଠିକ୍ ଅଛି। ଆପଣ ଯେତେବେଳେ ଚାହିଁବେ ପୁଣି କଲ୍ କରିପାରିବେ।",
    },
    "jobcard_photo_offer": {
        "hi": "जॉब कार्ड नंबर साफ़ नहीं मिला। क्या जॉब कार्ड की फ़ोटो भेज सकते हैं?",
        "roman": "Job card number saaf nahi mila. Kya job card ki photo bhej sakte hain?",
        "en": "I couldn't get the job card number clearly. Can you send a photo of the job card?",
        "od": "ଜବ୍ କାର୍ଡ ନମ୍ବର ସ୍ପଷ୍ଟ ମିଳିଲା ନାହିଁ। ଜବ୍ କାର୍ଡର ଫଟୋ ପଠାଇ ପାରିବେ କି?",
    },
    "photo_button": {
        "hi": "फ़ोटो वाला बटन दबाकर जॉब कार्ड की फ़ोटो भेजिए।", "roman": "Photo wala button dabakar job card ki photo bhejiye.",
        "en": "Press the photo button and send a photo of the job card.", "od": "ଫଟୋ ବଟନ୍ ଦବାଇ ଜବ୍ କାର୍ଡର ଫଟୋ ପଠାନ୍ତୁ।",
    },
    "photo_not_now": {
        "hi": "अभी फ़ोटो की ज़रूरत नहीं है।", "roman": "Abhi photo ki zaroorat nahi hai.",
        "en": "No photo is needed right now.", "od": "ଏବେ ଫଟୋର ଦରକାର ନାହିଁ।",
    },
    "photo_received": {
        "hi": "फ़ोटो मिल गई। जॉब कार्ड नंबर फ़ोटो से जाँचा जाएगा।", "roman": "Photo mil gayi. Job card number photo se jaancha jayega.",
        "en": "Photo received. The job card number will be checked from the photo.",
        "od": "ଫଟୋ ମିଳିଗଲା। ଜବ୍ କାର୍ଡ ନମ୍ବର ଫଟୋରୁ ଯାଞ୍ଚ କରାଯିବ।",
    },
    "silence_end": {
        "hi": "आवाज़ नहीं आ रही, इसलिए कॉल ख़त्म की जा रही है। आपको एसएमएस भेजा जा रहा है, सुविधा हो तब दोबारा कॉल करें।",
        "roman": "Aawaz nahi aa rahi, isliye call khatam ki ja rahi hai. Aapko SMS bheja ja raha hai, suvidha ho tab "
                 "dobara call karein.",
        "en": "I can't hear you, so I'm ending the call. We're sending you an SMS — please call again when it "
              "suits you.",
        "od": "ସ୍ୱର ଶୁଣାଯାଉନାହିଁ, ତେଣୁ କଲ୍ ଶେଷ କରାଯାଉଛି। ଆପଣଙ୍କୁ SMS ପଠାଯାଉଛି, ସୁବିଧା ହେଲେ ପୁଣି କଲ୍ କରନ୍ତୁ।",
    },
    "consent_unclear_end": {
        "hi": "आवाज़ साफ़ नहीं आई। कुछ भी सेव नहीं किया गया। आपको एसएमएस भेजा जा रहा है, दोबारा कॉल करें।",
        "roman": "Aawaz saaf nahi aayi. Kuch bhi save nahi kiya gaya. Aapko SMS bheja ja raha hai, dobara call "
                 "karein.",
        "en": "I couldn't hear clearly. Nothing has been saved. We're sending you an SMS — please call again.",
        "od": "ସ୍ୱର ସ୍ପଷ୍ଟ ଶୁଣାଗଲା ନାହିଁ। କିଛି ସେଭ୍ କରାଯାଇନାହିଁ। ଆପଣଙ୍କୁ SMS ପଠାଯାଉଛି, ପୁଣି କଲ୍ କରନ୍ତୁ।",
    },
    # the phone line sends no SMS, so it never says one is on the way
    "silence_end_phone": {
        "hi": "आवाज़ नहीं आ रही, इसलिए कॉल ख़त्म की जा रही है। सुविधा हो तब दोबारा कॉल करें।",
        "roman": "Aawaz nahi aa rahi, isliye call khatam ki ja rahi hai. Suvidha ho tab dobara call karein.",
        "en": "I can't hear you, so I'm ending the call. Please call again when it suits you.",
        "od": "ସ୍ୱର ଶୁଣାଯାଉନାହିଁ, ତେଣୁ କଲ୍ ଶେଷ କରାଯାଉଛି। ସୁବିଧା ହେଲେ ପୁଣି କଲ୍ କରନ୍ତୁ।",
    },
    "consent_unclear_end_phone": {
        "hi": "आवाज़ साफ़ नहीं आई। कुछ भी सेव नहीं किया गया। दोबारा कॉल करें।",
        "roman": "Aawaz saaf nahi aayi. Kuch bhi save nahi kiya gaya. Dobara call karein.",
        "en": "I couldn't hear clearly. Nothing has been saved. Please call again.",
        "od": "ସ୍ୱର ସ୍ପଷ୍ଟ ଶୁଣାଗଲା ନାହିଁ। କିଛି ସେଭ୍ କରାଯାଇନାହିଁ। ପୁଣି କଲ୍ କରନ୍ତୁ।",
    },
    "off_topic": {
        "hi": "यह सेवा सिर्फ़ रोज़गार गारंटी में काम की माँग दर्ज करने के लिए है। दूसरी मदद के लिए यूनियन से बात करें: "
              "{union_phone}।",
        "roman": "Yeh seva sirf rozgar guarantee mein kaam ki maang darj karne ke liye hai. Doosri madad ke liye "
                 "union se baat karein: {union_phone}.",
        "en": "This service only records requests for job-guarantee work. For other help, talk to the union: "
              "{union_phone}.",
        "od": "ଏହି ସେବା କେବଳ ରୋଜଗାର ଗ୍ୟାରେଣ୍ଟିରେ କାମ ମାଗଣି ରେକର୍ଡ କରିବା ପାଇଁ। ଅନ୍ୟ ସାହାଯ୍ୟ ପାଇଁ ସଂଘ ସହ କଥା ହୁଅନ୍ତୁ: "
              "{union_phone}।",
    },
    "unsupported_language": {
        "hi": "अभी यह सेवा हिंदी, ओड़िया, तेलुगु और कन्नड़ में है। मदद के लिए यूनियन से संपर्क करें: {union_phone}।",
        "roman": "Abhi yeh seva Hindi, Odia, Telugu aur Kannada mein hai. Madad ke liye union se sampark karein: "
                 "{union_phone}.",
        "en": "Right now this service works in Hindi, Odia, Telugu and Kannada. For help, contact the union: "
              "{union_phone}.",
        "od": "ଏବେ ଏହି ସେବା ହିନ୍ଦୀ, ଓଡ଼ିଆ, ତେଲୁଗୁ ଓ କନ୍ନଡରେ ଅଛି। ସାହାଯ୍ୟ ପାଇଁ ସଂଘ ସହ ଯୋଗାଯୋଗ କରନ୍ତୁ: {union_phone}।",
    },
    "sensitive": {
        "hi": "कृपया ओटीपी, पिन या बैंक की जानकारी न बताइए। हम यह कभी नहीं माँगते।",
        "roman": "Kripya OTP, PIN ya bank ki jaankari na bataiye. Hum yeh kabhi nahi maangte.",
        "en": "Please don't share any OTP, PIN or bank details. We never ask for these.",
        "od": "ଦୟାକରି ଓଟିପି, ପିନ୍ କିମ୍ବା ବ୍ୟାଙ୍କ ତଥ୍ୟ କୁହନ୍ତୁ ନାହିଁ। ଆମେ ଏହା କେବେ ମାଗୁନାହୁଁ।",
    },
    "delete_confirm": {
        "hi": "क्या आप सच में इस नंबर का सारा डेटा हटाना चाहते हैं? रसीदें और रिकॉर्डिंग वापस नहीं आएँगी। हाँ या ना?",
        "roman": "Kya aap sach mein is number ka saara data hatana chahte hain? Rasidein aur recording wapas nahi "
                 "aayengi. Haan ya na?",
        "en": "Do you really want to delete all data for this number? Receipts and recordings cannot be brought "
              "back. Yes or no?",
        "od": "ଆପଣ ସତରେ ଏହି ନମ୍ବରର ସମସ୍ତ ତଥ୍ୟ ହଟାଇବାକୁ ଚାହାଁନ୍ତି କି? ରସିଦ ଓ ରେକର୍ଡିଂ ଆଉ ଫେରିବ ନାହିଁ। ହଁ କି ନା?",
    },
    "delete_cancelled": {
        "hi": "ठीक है, कुछ नहीं हटाया गया।", "roman": "Theek hai, kuch nahi hataya gaya.",
        "en": "Okay, nothing has been deleted.", "od": "ଠିକ୍ ଅଛି, କିଛି ହଟାଯାଇନାହିଁ।",
    },
    "data_deleted": {
        "hi": "आपका सारा डेटा हटा दिया गया है। नमस्ते।", "roman": "Aapka saara data hata diya gaya hai. Namaste.",
        "en": "All your data has been deleted. Goodbye.", "od": "ଆପଣଙ୍କ ସମସ୍ତ ତଥ୍ୟ ହଟାଇ ଦିଆଗଲା। ନମସ୍କାର।",
    },
    "lang_switched": {  # said in the new language, after the caller or the helper chose it
        "hi": "ठीक है, हिंदी में बात करते हैं।", "roman": "Theek hai, Hindi mein baat karte hain.",
        "en": "Okay, let's continue in this language.", "od": "ଠିକ୍ ଅଛି, ଓଡ଼ିଆରେ କଥା ହେବା।",
    },
    "checkin_intro": {
        "hi": "नमस्ते, काम की रसीद से बात हो रही है। आपकी माँग, रसीद नंबर {rid}, के बारे में — काम मिला?",
        "roman": "Namaste, Kaam Ki Rasid se baat ho rahi hai. Aapki maang, rasid number {rid}, ke baare mein — "
                 "kaam mila?",
        "en": "Namaste, this is Kaam Ki Rasid calling about your request, receipt number {rid}. Did you get work?",
        "od": "ନମସ୍କାର, କାମ କି ରସିଦରୁ କହୁଛି। ଆପଣଙ୍କ ମାଗଣି, ରସିଦ ନମ୍ବର {rid} ବିଷୟରେ — କାମ ମିଳିଲା କି?",
    },
    "checkin_ask_days": {
        "hi": "कितने दिन काम मिला?", "roman": "Kitne din kaam mila?", "en": "How many days of work did you get?",
        "od": "କେତେ ଦିନ କାମ ମିଳିଲା?",
    },
    "checkin_logged": {
        "hi": "ठीक है, {n} दिन काम दर्ज कर लिया गया।", "roman": "Theek hai, {n} din kaam darj kar liya gaya.",
        "en": "Okay, {n} days of work have been logged.", "od": "ଠିକ୍ ଅଛି, {n} ଦିନ କାମ ରେକର୍ଡ ହେଲା।",
    },
    "checkin_logged_unknown": {
        "hi": "ठीक है, काम मिलना दर्ज कर लिया गया।", "roman": "Theek hai, kaam milna darj kar liya gaya.",
        "en": "Okay, we've logged that you got work.", "od": "ଠିକ୍ ଅଛି, କାମ ମିଳିବା ରେକର୍ଡ ହେଲା।",
    },
    "checkin_no_early": {
        "hi": "ठीक है। {due} तक काम मिलना चाहिए। उस दिन हम फिर कॉल करेंगे।",
        "roman": "Theek hai. {due} tak kaam milna chahiye. Us din hum phir call karenge.",
        "en": "Okay. You should get work by {due}. We'll call again that day.",
        "od": "ଠିକ୍ ଅଛି। {due} ସୁଦ୍ଧା କାମ ମିଳିବା ଉଚିତ। ସେଦିନ ଆମେ ପୁଣି କଲ୍ କରିବୁ।",
    },
    # due date, no work: say what the law allows, then ASK. Nothing is prepared unless the caller says yes.
    "checkin_no_due": {
        "hi": "आपको बेरोज़गारी भत्ता मिल सकता है।", "roman": "Aapko berozgari bhatta mil sakta hai.",
        "en": "You may be eligible for an unemployment allowance.", "od": "ଆପଣ ବେକାରୀ ଭତ୍ତା ପାଇପାରନ୍ତି।",
    },
    "drafts_offer": {
        "hi": "क्या हम आपके लिए भत्ते का आवेदन और शिकायत की चिट्ठी बना दें? यूनियन उन्हें आपके साथ जमा करेगी।",
        "roman": "Kya hum aapke liye bhatte ka aavedan aur shikayat ki chitthi bana dein? Union unhein aapke saath "
                 "jama karegi.",
        "en": "Shall we prepare an allowance application and a complaint letter for you? The union will submit "
              "them with you.",
        "od": "ଆମେ ଆପଣଙ୍କ ପାଇଁ ଭତ୍ତା ଆବେଦନ ଓ ଅଭିଯୋଗ ଚିଠି ପ୍ରସ୍ତୁତ କରିଦେବୁ କି? ସଂଘ ଆପଣଙ୍କ ସହ ସେଗୁଡ଼ିକ ଦାଖଲ କରିବ।",
    },
    "allowance_offer": {  # a complaint is already under way: only the allowance application is offered
        "hi": "क्या हम आपके लिए भत्ते का आवेदन बना दें?", "roman": "Kya hum aapke liye bhatte ka aavedan bana dein?",
        "en": "Shall we prepare the allowance application for you?",
        "od": "ଆମେ ଆପଣଙ୍କ ପାଇଁ ଭତ୍ତା ଆବେଦନ ପ୍ରସ୍ତୁତ କରିଦେବୁ କି?",
    },
    "allowance_drafted": {
        "hi": "भत्ते का आवेदन तैयार है।", "roman": "Bhatte ka aavedan taiyaar hai.",
        "en": "The allowance application is ready.", "od": "ଭତ୍ତା ଆବେଦନ ପ୍ରସ୍ତୁତ।",
    },
    "help_line": {
        "hi": "मदद के लिए यूनियन {union_phone} या ब्लॉक ऑफ़िस {block_phone} पर बात करें।",
        "roman": "Madad ke liye union {union_phone} ya block office {block_phone} par baat karein.",
        "en": "For help, contact the union at {union_phone} or the block office at {block_phone}.",
        "od": "ସାହାଯ୍ୟ ପାଇଁ ସଂଘ {union_phone} କିମ୍ବା ବ୍ଲକ୍ ଅଫିସ୍ {block_phone} ସହ କଥା ହୁଅନ୍ତୁ।",
    },
    # ---- after the due date: the Act's other clocks. Facts only: what the law says and what happens
    # next, never that money will come, never a warning about losing out.
    "checkin_intro_grievance": {
        "hi": "नमस्ते, काम की रसीद से बात हो रही है। रसीद नंबर {rid} की शिकायत के बारे में — क्या आपको काम या "
              "बेरोज़गारी भत्ता मिला?",
        "roman": "Namaste, Kaam Ki Rasid se baat ho rahi hai. Rasid number {rid} ki shikayat ke baare mein — kya "
                 "aapko kaam ya berozgari bhatta mila?",
        "en": "Namaste, this is Kaam Ki Rasid calling about the complaint for receipt number {rid}. Did you get "
              "work or the unemployment allowance?",
        "od": "ନମସ୍କାର, କାମ କି ରସିଦରୁ କହୁଛି। ରସିଦ ନମ୍ବର {rid} ର ଅଭିଯୋଗ ବିଷୟରେ — ଆପଣଙ୍କୁ କାମ କିମ୍ବା ବେକାରୀ ଭତ୍ତା "
              "ମିଳିଲା କି?",
    },
    "checkin_intro_wages": {
        "hi": "नमस्ते, काम की रसीद से बात हो रही है। रसीद नंबर {rid} के काम की मज़दूरी के बारे में — क्या आपको मज़दूरी "
              "का पैसा मिल गया?",
        "roman": "Namaste, Kaam Ki Rasid se baat ho rahi hai. Rasid number {rid} ke kaam ki mazdoori ke baare mein — "
                 "kya aapko mazdoori ka paisa mil gaya?",
        "en": "Namaste, this is Kaam Ki Rasid calling about the wages for the work on receipt number {rid}. Have "
              "you received your wages?",
        "od": "ନମସ୍କାର, କାମ କି ରସିଦରୁ କହୁଛି। ରସିଦ ନମ୍ବର {rid} ର କାମର ମଜୁରି ବିଷୟରେ — ଆପଣଙ୍କୁ ମଜୁରି ଟଙ୍କା ମିଳିଗଲା କି?",
    },
    "grievance_drafted": {
        "hi": "शिकायत की चिट्ठी तैयार है और यूनियन को भेज दी गई। जमा होने के बाद, क़ानून के हिसाब से सात कामकाजी दिनों में "
              "जाँच और पंद्रह दिन में हल होना चाहिए। हम {date} को फिर कॉल करेंगे।",
        "roman": "Shikayat ki chitthi taiyaar hai aur union ko bhej di gayi. Jama hone ke baad, qanoon ke hisaab se saat "
                 "kaamkaaji dinon mein jaanch aur pandrah din mein hal hona chahiye. Hum {date} ko phir call karenge.",
        "en": "The complaint letter is ready and has been sent to the union. Once it is submitted, the law says it "
              "should be looked into within seven working days and resolved within fifteen days. We'll call again on "
              "{date}.",
        "od": "ଅଭିଯୋଗ ଚିଠି ପ୍ରସ୍ତୁତ ଓ ସଂଘକୁ ପଠାଗଲା। ଦାଖଲ ପରେ, ଆଇନ ଅନୁସାରେ ସାତ କାର୍ଯ୍ୟ ଦିବସରେ ଯାଞ୍ଚ ଓ ପନ୍ଦର ଦିନରେ "
              "ସମାଧାନ ହେବା କଥା। ଆମେ {date} ରେ ପୁଣି କଲ୍ କରିବୁ।",
    },
    "grievance_declined": {  # no, silence, unclear twice or a hang-up at the offer: nothing is prepared or sent
        "hi": "ठीक है, कुछ भी तैयार नहीं किया गया और कुछ नहीं भेजा गया। मदद के लिए यूनियन {union_phone} या ब्लॉक ऑफ़िस "
              "{block_phone} पर बात करें।",
        "roman": "Theek hai, kuch bhi taiyaar nahi kiya gaya aur kuch nahi bheja gaya. Madad ke liye union "
                 "{union_phone} ya block office {block_phone} par baat karein.",
        "en": "Okay, nothing has been prepared or sent. For help, contact the union at {union_phone} or the block "
              "office at {block_phone}.",
        "od": "ଠିକ୍ ଅଛି, କିଛି ପ୍ରସ୍ତୁତ କରାଯାଇନାହିଁ କି ପଠାଯାଇନାହିଁ। ସାହାଯ୍ୟ ପାଇଁ ସଂଘ {union_phone} କିମ୍ବା ବ୍ଲକ୍ ଅଫିସ୍ "
              "{block_phone} ସହ କଥା ହୁଅନ୍ତୁ।",
    },
    "case_resolved": {
        "hi": "अच्छी बात है। यह दर्ज कर लिया गया।", "roman": "Achchhi baat hai. Yeh darj kar liya gaya.",
        "en": "That's good to hear. We've noted it.", "od": "ଭଲ କଥା। ଏହା ରେକର୍ଡ ହେଲା।",
    },
    "enquiry_no": {
        "hi": "क़ानून के हिसाब से शिकायत की जाँच सात कामकाजी दिनों में होनी चाहिए। यह दर्ज कर लिया गया कि ऐसा नहीं हुआ। "
              "{date} तक हल न हो, तो शिकायत अपने-आप ऊपर के अधिकारी के पास जाती है। उस दिन हम फिर कॉल करेंगे।",
        "roman": "Qanoon ke hisaab se shikayat ki jaanch saat kaamkaaji dinon mein honi chahiye. Yeh darj kar liya gaya "
                 "ki aisa nahi hua. {date} tak hal na ho, to shikayat apne-aap upar ke adhikari ke paas jaati hai. Us "
                 "din hum phir call karenge.",
        "en": "The law says a complaint should be looked into within seven working days. We've noted that this "
              "didn't happen. If it isn't resolved by {date}, the complaint goes to the next higher officer by "
              "itself. We'll call again that day.",
        "od": "ଆଇନ ଅନୁସାରେ ଅଭିଯୋଗର ଯାଞ୍ଚ ସାତ କାର୍ଯ୍ୟ ଦିବସରେ ହେବା କଥା। ତାହା ହୋଇନାହିଁ ବୋଲି ରେକର୍ଡ ହେଲା। {date} ସୁଦ୍ଧା "
              "ସମାଧାନ ନ ହେଲେ, ଅଭିଯୋଗ ନିଜେ ଉପର ଅଧିକାରୀଙ୍କ ପାଖକୁ ଯାଏ। ସେଦିନ ଆମେ ପୁଣି କଲ୍ କରିବୁ।",
    },
    "resolve_no": {
        "hi": "पंद्रह दिन में हल नहीं हुआ, इसलिए क़ानून के हिसाब से शिकायत ज़िले के स्तर पर जानी चाहिए। हमने ज़िला "
              "कार्यक्रम समन्वयक के नाम चिट्ठी का मसौदा बना दिया है; यूनियन उसे भेजने में मदद करेगी। आप ज़िले के "
              "लोकपाल से भी शिकायत कर सकते हैं।",
        "roman": "Pandrah din mein hal nahi hua, isliye qanoon ke hisaab se shikayat zile ke star par jaani chahiye. "
                 "Humne zila karyakram samanvayak ke naam chitthi ka masauda bana diya hai; union use bhejne mein "
                 "madad karegi. Aap zile ke lokpal se bhi shikayat kar sakte hain.",
        "en": "It wasn't resolved in fifteen days, so under the law the complaint should go up to the district "
              "level. We've drafted a letter to the District Programme Coordinator; the union will help you send "
              "it. You can also complain to the district Ombudsperson.",
        "od": "ପନ୍ଦର ଦିନରେ ସମାଧାନ ହେଲା ନାହିଁ, ତେଣୁ ଆଇନ ଅନୁସାରେ ଅଭିଯୋଗ ଜିଲ୍ଲା ସ୍ତରକୁ ଯିବା କଥା। ଆମେ ଜିଲ୍ଲା କାର୍ଯ୍ୟକ୍ରମ "
              "ସମନ୍ୱୟକଙ୍କ ନାମରେ ଚିଠିର ଡ୍ରାଫ୍ଟ ପ୍ରସ୍ତୁତ କରିଛୁ; ସଂଘ ପଠାଇବାରେ ସାହାଯ୍ୟ କରିବ। ଆପଣ ଜିଲ୍ଲା ଲୋକପାଳଙ୍କ ପାଖରେ "
              "ମଧ୍ୟ ଅଭିଯୋଗ କରିପାରିବେ।",
    },
    "still_time": {
        "hi": "ठीक है। क़ानून में {date} तक का समय है। उस दिन हम फिर कॉल करेंगे।",
        "roman": "Theek hai. Qanoon mein {date} tak ka samay hai. Us din hum phir call karenge.",
        "en": "Okay. The law allows until {date}. We'll call again that day.",
        "od": "ଠିକ୍ ଅଛି। ଆଇନରେ {date} ପର୍ଯ୍ୟନ୍ତ ସମୟ ଅଛି। ସେଦିନ ଆମେ ପୁଣି କଲ୍ କରିବୁ।",
    },
    "wages_no": {
        "hi": "क़ानून के हिसाब से मज़दूरी मस्टर रोल बंद होने के पंद्रह दिन में मिलनी चाहिए। सोलहवें दिन के बाद हर दिन की "
              "देरी पर बकाया मज़दूरी का 0.05 प्रतिशत मुआवज़ा बनता है। हमने दावे की चिट्ठी का मसौदा बना दिया है; यूनियन "
              "के साथ भेजें।",
        "roman": "Qanoon ke hisaab se mazdoori muster roll band hone ke pandrah din mein milni chahiye. Solahven din "
                 "ke baad har din ki deri par bakaya mazdoori ka 0.05 pratishat muaavza banta hai. Humne daave ki "
                 "chitthi ka masauda bana diya hai; union ke saath bhejein.",
        "en": "The law says wages are due within fifteen days of the muster roll closing. For each day of delay "
              "beyond the sixteenth day, compensation of 0.05 percent of the unpaid wages applies. We've drafted a "
              "claim letter; send it with the union.",
        "od": "ଆଇନ ଅନୁସାରେ ମଷ୍ଟର ରୋଲ୍ ବନ୍ଦ ହେବାର ପନ୍ଦର ଦିନ ଭିତରେ ମଜୁରି ମିଳିବା କଥା। ଷୋହଳ ଦିନ ପରେ ପ୍ରତି ଦିନର ବିଳମ୍ବ "
              "ପାଇଁ ବାକି ମଜୁରିର 0.05 ପ୍ରତିଶତ କ୍ଷତିପୂରଣ ଅଛି। ଆମେ ଦାବି ଚିଠିର ଡ୍ରାଫ୍ଟ ପ୍ରସ୍ତୁତ କରିଛୁ; ସଂଘ ସହ ପଠାନ୍ତୁ।",
    },
    "calls_stopped": {
        "hi": "ठीक है, अब हम आपको कॉल नहीं करेंगे। आपकी रसीद सुरक्षित है। कभी भी मदद चाहिए, तो यूनियन से "
              "{union_phone} पर बात करें।",
        "roman": "Theek hai, ab hum aapko call nahi karenge. Aapki rasid surakshit hai. Kabhi bhi madad chahiye, to "
                 "union se {union_phone} par baat karein.",
        "en": "Okay, we won't call you again. Your receipt is safe. If you ever need help, talk to the union at "
              "{union_phone}.",
        "od": "ଠିକ୍ ଅଛି, ଆମେ ଆଉ ଆପଣଙ୍କୁ କଲ୍ କରିବୁ ନାହିଁ। ଆପଣଙ୍କ ରସିଦ ସୁରକ୍ଷିତ। କେବେ ସାହାଯ୍ୟ ଦରକାର ହେଲେ, ସଂଘ ସହ "
              "{union_phone} ରେ କଥା ହୁଅନ୍ତୁ।",
    },
    "checkin_unclear_end": {
        "hi": "आवाज़ साफ़ नहीं आई। हम बाद में फिर कॉल करेंगे।", "roman": "Aawaz saaf nahi aayi. Hum baad mein phir call karenge.",
        "en": "I couldn't hear clearly. We'll call again later.", "od": "ସ୍ୱର ସ୍ପଷ୍ଟ ଶୁଣାଗଲା ନାହିଁ। ଆମେ ପରେ ପୁଣି କଲ୍ କରିବୁ।",
    },
}

SMS = {
    "callback": {
        "hi": "काम की रसीद: आपकी कॉल पूरी नहीं हो पाई। काम की माँग दर्ज करने के लिए दोबारा कॉल करें: {helpline}",
        "od": "କାମ କି ରସିଦ: ଆପଣଙ୍କ କଲ୍ ପୂରା ହୋଇପାରିଲା ନାହିଁ। କାମ ମାଗଣି ରେକର୍ଡ ପାଇଁ ପୁଣି କଲ୍ କରନ୍ତୁ: {helpline}",
        "en": "Kaam Ki Rasid: your call could not be completed. Call again to record your request for work: "
              "{helpline}",
    },
}

# Telugu and Kannada: one file per language (lang/te.py, lang/kn.py), merged in here.
for _code, _m in _MORE.items():
    for _k, _v in _m.PROMPTS.items():
        T[_k][_code] = _v          # a KeyError here means te.py/kn.py has a line the app doesn't use
    for _k, _v in _m.SMS.items():
        SMS[_k][_code] = _v

# ---------------------------------------------------------------- formatting helpers
HI_MONTHS = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]
EN_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
             "November", "December"]
OD_MONTHS = ["ଜାନୁଆରୀ", "ଫେବୃଆରୀ", "ମାର୍ଚ୍ଚ", "ଅପ୍ରେଲ", "ମଇ", "ଜୁନ", "ଜୁଲାଇ", "ଅଗଷ୍ଟ", "ସେପ୍ଟେମ୍ବର", "ଅକ୍ଟୋବର",
             "ନଭେମ୍ବର", "ଡିସେମ୍ବର"]
HI_WEEKDAYS = ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"]
ROMAN_WEEKDAYS = ["Somvar", "Mangalvar", "Budhvar", "Guruvar", "Shukravar", "Shanivar", "Ravivar"]
EN_WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
OD_WEEKDAYS = ["ସୋମବାର", "ମଙ୍ଗଳବାର", "ବୁଧବାର", "ଗୁରୁବାର", "ଶୁକ୍ରବାର", "ଶନିବାର", "ରବିବାର"]
HI_DIGITS = ["शून्य", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ"]
OD_DIGITS = ["ଶୂନ", "ଏକ", "ଦୁଇ", "ତିନି", "ଚାରି", "ପାଞ୍ଚ", "ଛଅ", "ସାତ", "ଆଠ", "ନଅ"]
HI_LETTERS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [
    "ए", "बी", "सी", "डी", "ई", "एफ़", "जी", "एच", "आई", "जे", "के", "एल", "एम", "एन", "ओ", "पी", "क्यू", "आर", "एस",
    "टी", "यू", "वी", "डब्ल्यू", "एक्स", "वाई", "ज़ेड"]))
OD_LETTERS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [
    "ଏ", "ବି", "ସି", "ଡି", "ଇ", "ଏଫ୍", "ଜି", "ଏଚ୍", "ଆଇ", "ଜେ", "କେ", "ଏଲ୍", "ଏମ୍", "ଏନ୍", "ଓ", "ପି", "କ୍ୟୁ", "ଆର୍",
    "ଏସ୍", "ଟି", "ୟୁ", "ଭି", "ଡବ୍ଲ୍ୟୁ", "ଏକ୍ସ", "ୱାଇ", "ଜେଡ୍"]))
REL_EN = {"पत्नी": "wife", "पति": "husband", "बेटा": "son", "बेटी": "daughter", "भाई": "brother", "बहन": "sister",
          "बहू": "daughter-in-law", "माँ": "mother", "पिता": "father", "सास": "mother-in-law",
          "ससुर": "father-in-law", "देवर": "brother-in-law", "भाभी": "sister-in-law"}
REL_ROMAN = {"पत्नी": "patni", "पति": "pati", "बेटा": "beta", "बेटी": "beti", "भाई": "bhai", "बहन": "behen",
             "बहू": "bahu", "माँ": "maa", "पिता": "pita", "सास": "saas", "ससुर": "sasur", "देवर": "devar",
             "भाभी": "bhabhi"}
REL_OD = {"पत्नी": "ସ୍ତ୍ରୀ", "पति": "ସ୍ୱାମୀ", "बेटा": "ପୁଅ", "बेटी": "ଝିଅ", "भाई": "ଭାଇ", "बहन": "ଭଉଣୀ", "बहू": "ବୋହୂ",
          "माँ": "ମା", "पिता": "ବାପା", "सास": "ଶାଶୂ", "ससुर": "ଶଶୁର", "देवर": "ଦିଅର", "भाभी": "ଭାଉଜ"}


_ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
MONTHS = {"hi": HI_MONTHS, "od": OD_MONTHS, "en": EN_MONTHS, **{c: m.MONTHS for c, m in _MORE.items()}}
WEEKDAYS = {"hi": HI_WEEKDAYS, "od": OD_WEEKDAYS, "en": EN_WEEKDAYS, "roman": ROMAN_WEEKDAYS,
            **{c: m.WEEKDAYS for c, m in _MORE.items()}}
DIGITS = {"hi": HI_DIGITS, "od": OD_DIGITS, **{c: m.DIGITS for c, m in _MORE.items()}}
LETTERS = {"hi": HI_LETTERS, "od": OD_LETTERS, **{c: dict(zip(_ABC, m.ALPHABET)) for c, m in _MORE.items()}}
SLASH = {"hi": "स्लैश", "od": "ସ୍ଲାସ୍", **{c: m.SLASH for c, m in _MORE.items()}}
AND = {"hi": "और", "od": "ଓ", **{c: m.AND for c, m in _MORE.items()}}
REL = {"hi": {}, "od": REL_OD, **{c: m.REL for c, m in _MORE.items()}}  # relation word in each language
# pieces of the read-back ("ठीक है, {value}। सही है?") in each language; {v} {date} {weekday} {n} {j}
SLOT_TEXT = {
    "hi": {"village": "गाँव {v}", "from": "{date}, {weekday}, से", "days": "{n} दिन", "job_card": "जॉब कार्ड {j}",
           "photo": "फ़ोटो से जाँचा जाएगा"},
    "roman": {"village": "gaon {v}", "from": "{date}, {weekday}, se", "days": "{n} din", "job_card": "job card {j}",
              "photo": "photo se jaancha jayega"},
    "en": {"village": "village {v}", "from": "from {weekday}, {date}", "days": "{n} days", "job_card": "job card {j}",
           "photo": "to be checked from the photo"},
    "od": {"village": "ଗାଁ {v}", "from": "{date}, {weekday} ରୁ", "days": "{n} ଦିନ", "job_card": "ଜବ୍ କାର୍ଡ {j}",
           "photo": "ଫଟୋରୁ ଯାଞ୍ଚ କରାଯିବ"},
    **{c: m.SLOTS for c, m in _MORE.items()},
}
VARIANTS = ("hi", "roman", "en", "od", "te", "kn")   # every text a slot carries
SPOKEN = ("hi", "od", "te", "kn")                     # the ones that also have a spelled-out spoken form


def slot(hi, roman=None, en=None, od=None, hi_speak=None, od_speak=None, **more) -> dict:
    """One value in every language. Anything not given falls back to `hi` (names, numbers and villages are
    the same in every language; dates and words are not, so callers pass those for each language).
    `more` takes te=, kn=, te_speak=, kn_speak=."""
    out = {"hi": hi, "roman": roman if roman is not None else hi, "en": en if en is not None else hi,
           "od": od if od is not None else hi, "hi_speak": hi_speak, "od_speak": od_speak}
    for code in ("te", "kn"):
        out[code] = more.get(code) if more.get(code) is not None else hi
        out[f"{code}_speak"] = more.get(f"{code}_speak")
    return out


def render(key: str, lang: str, **slots) -> dict:
    tpl = T[key]
    lang = norm_lang(lang)

    def fill(variant: str, speak: bool = False) -> str:
        vals = {}
        for k, v in slots.items():
            if not isinstance(v, dict):
                v = slot(str(v))
            if speak and v.get(f"{variant}_speak"):
                vals[k] = v[f"{variant}_speak"]
            else:
                vals[k] = v[variant]
        return tpl[variant].format(**vals)

    return {
        "key": key, "lang": lang,
        "text": fill(lang), "speak": fill(lang, speak=True),
        "roman": fill("roman") if lang == "hi" else None,
        "en": fill("en"),
    }


def combine(*msgs: dict) -> dict:
    msgs = [m for m in msgs if m]
    out = {"key": "+".join(m["key"] for m in msgs), "lang": msgs[-1]["lang"]}
    for f in ("text", "speak", "en"):
        out[f] = " ".join(m[f] for m in msgs if m.get(f))
    romans = [m["roman"] for m in msgs if m.get("roman")]
    out["roman"] = " ".join(romans) if romans else None
    return out


def roman_name(name: str) -> str:
    return name if is_latin(name) else to_roman(name)


def names_slot(names: list[dict]) -> dict:
    ns = [n["name"] for n in names] or ["—"]

    def join(items, conj):
        return items[0] if len(items) == 1 else ", ".join(items[:-1]) + f" {conj} " + items[-1]

    romans = [roman_name(n) for n in ns]
    return slot(join(ns, AND["hi"]), roman=join(romans, "aur"), en=join(romans, "and"), od=join(ns, AND["od"]),
                te=join(ns, AND["te"]), kn=join(ns, AND["kn"]))


def village_slot(village: str) -> dict:
    return slot(village, roman=roman_name(village), en=roman_name(village), od=village)


def date_text(d: date, lang: str, with_year: bool = False) -> str:
    """'14 दिसंबर', '14 డిసెంబర్ 2026' ... in any language (en/roman: '14 December')."""
    months = MONTHS.get(lang) or MONTHS["en"]
    return f"{d.day} {months[d.month - 1]}" + (f" {d.year}" if with_year else "")


def weekday_text(d: date, lang: str) -> str:
    return (WEEKDAYS.get(lang) or WEEKDAYS["en"])[d.weekday()]


def date_slot(d: date, with_year: bool = False) -> dict:
    return slot(date_text(d, "hi", with_year), roman=date_text(d, "en", with_year), en=date_text(d, "en", with_year),
                od=date_text(d, "od", with_year), te=date_text(d, "te", with_year), kn=date_text(d, "kn", with_year))


def weekday_slot(d: date) -> dict:
    return slot(weekday_text(d, "hi"), roman=weekday_text(d, "roman"), en=weekday_text(d, "en"),
                od=weekday_text(d, "od"), te=weekday_text(d, "te"), kn=weekday_text(d, "kn"))


def job_card_groups(jc: str) -> list[str]:
    main, _, fam = jc.partition("/")
    parts = main.split("-")
    groups = [parts[0]] + parts[1:]
    if fam:
        groups.append("/" + fam)
    return groups


def _spell(group: str, digits: list[str], letters: dict, slash_word: str) -> str:
    out = []
    for ch in group:
        if ch == "/":
            out.append(slash_word)
        elif ch.isdigit():
            out.append(digits[int(ch)])
        elif ch.upper() in letters:
            out.append(letters[ch.upper()])
    return ", ".join(out)


_PAUSE = {"hi": "। ", "od": "। ", "te": ". ", "kn": ". "}  # a short pause between the groups when spoken


def job_card_slot(jc: str | None, photo: bool = False) -> dict:
    if not jc:
        if photo:
            return slot(SLOT_TEXT["hi"]["photo"], roman=SLOT_TEXT["roman"]["photo"], en=SLOT_TEXT["en"]["photo"],
                        od=SLOT_TEXT["od"]["photo"], te=SLOT_TEXT["te"]["photo"], kn=SLOT_TEXT["kn"]["photo"])
        return slot("—")
    groups = job_card_groups(jc)
    speak = {f"{c}_speak": _PAUSE[c].join(_spell(g, DIGITS[c], LETTERS[c], SLASH[c]) for g in groups) for c in SPOKEN}
    return slot(jc, roman=jc, en=jc, od=jc, **speak)


def receipt_slot(rid: str) -> dict:
    prefix, _, num = (rid or "").partition("-")

    def spoken(c: str) -> str:
        a = " ".join(LETTERS[c].get(ch, ch) for ch in prefix)
        b = " ".join(DIGITS[c][int(ch)] for ch in num if ch.isdigit())
        return f"{a}, {b}" if b else a

    return slot(rid, **{f"{c}_speak": spoken(c) for c in SPOKEN})


def phone_slot(phone: str) -> dict:
    digits_spaced = ", ".join(" ".join(part) for part in phone.replace("+", "").split())
    return slot(phone, **{f"{c}_speak": digits_spaced for c in SPOKEN})


def days_slot(n: int) -> dict:
    return slot(str(n))


def _piece(name: str, variant: str, **kw) -> str:
    return SLOT_TEXT[variant][name].format(**kw)


def field_value_slot(field: str, f: dict) -> dict:
    """Spoken form of a single field for 'ठीक है, ... । सही है?'"""
    if field == "names":
        return names_slot(f["names"])
    if field == "village":
        v = village_slot(f["village"])
        return slot(*[_piece("village", x, v=v[x]) for x in ("hi", "roman", "en", "od")],
                    te=_piece("village", "te", v=v["te"]), kn=_piece("village", "kn", v=v["kn"]))
    if field == "start_date":
        d = f["start_date"]
        ds, ws = date_slot(d), weekday_slot(d)
        texts = {x: _piece("from", x, date=ds[x], weekday=ws[x]) for x in VARIANTS}
        return slot(texts["hi"], roman=texts["roman"], en=texts["en"], od=texts["od"], te=texts["te"], kn=texts["kn"])
    if field == "days":
        texts = {x: _piece("days", x, n=f["days"]) for x in VARIANTS}
        return slot(texts["hi"], roman=texts["roman"], en=texts["en"], od=texts["od"], te=texts["te"], kn=texts["kn"])
    if field == "job_card":
        j = job_card_slot(f.get("job_card"), bool(f.get("job_card_photo")))
        texts = {x: _piece("job_card", x, j=j[x]) for x in VARIANTS}
        speaks = {f"{c}_speak": _piece("job_card", c, j=j[f"{c}_speak"] or j[c]) for c in SPOKEN}
        return slot(texts["hi"], roman=texts["roman"], en=texts["en"], od=texts["od"], te=texts["te"],
                    kn=texts["kn"], **speaks)
    return slot("")


def join_slots(slots: list[dict]) -> dict:
    out = {}
    for variant in VARIANTS:
        out[variant] = ", ".join(s[variant] for s in slots)
    for c in SPOKEN:
        out[f"{c}_speak"] = ", ".join((s.get(f"{c}_speak") or s[c]) for s in slots)
    return out


def sms_text(key: str, lang: str, **kw) -> dict:
    t = SMS[key]
    return {"text": t[norm_lang(lang)].format(**kw), "en": t["en"].format(**kw)}
