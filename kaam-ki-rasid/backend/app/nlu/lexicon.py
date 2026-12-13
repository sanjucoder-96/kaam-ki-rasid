"""Word lists for Hindi (Devanagari + romanised), Bhojpuri/Magahi/Maithili variants,
English loanwords and Odia. Every entry is stored in normalised `key()` form."""
from __future__ import annotations

from .normalize import key, tokenize


def K(*words: str) -> set[str]:
    return {key(w) for w in words}


# ---------------------------------------------------------------- numbers
_NUM_ROWS: list[tuple[int, tuple[str, ...]]] = [
    (0, ("शून्य", "जीरो", "ज़ीरो", "shunya", "sunya", "shoonya", "zero", "ଶୂନ", "ଶୂନ୍ୟ")),
    (1, ("एक", "ek", "one", "ଏକ")),
    (2, ("दो", "do", "two", "ଦୁଇ")),
    (3, ("तीन", "teen", "tin", "three", "ତିନି")),
    (4, ("चार", "char", "chaar", "four", "ଚାରି")),
    (5, ("पाँच", "पांच", "paanch", "panch", "paach", "five", "ପାଞ୍ଚ")),
    (6, ("छह", "छः", "छे", "छै", "chhah", "chhe", "che", "chah", "chhai", "six", "ଛଅ")),
    (7, ("सात", "saat", "sat", "seven", "ସାତ")),
    (8, ("आठ", "aath", "ath", "eight", "ଆଠ")),
    (9, ("नौ", "nau", "nine", "ନଅ")),
    (10, ("दस", "das", "dus", "ten", "ଦଶ")),
    (11, ("ग्यारह", "gyarah", "gyara", "eleven", "ଏଗାର")),
    (12, ("बारह", "barah", "bara", "baarah", "twelve", "ବାର")),
    (13, ("तेरह", "terah", "tera", "thirteen", "ତେର")),
    (14, ("चौदह", "chaudah", "chauda", "chodah", "choda", "chaudha", "fourteen", "ଚଉଦ")),
    (15, ("पंद्रह", "पन्द्रह", "pandrah", "pandra", "pandhra", "fifteen", "ପନ୍ଦର")),
    (16, ("सोलह", "solah", "sola", "sixteen", "ଷୋହଳ")),
    (17, ("सत्रह", "satrah", "satra", "seventeen", "ସତର")),
    (18, ("अठारह", "atharah", "athara", "attharah", "eighteen", "ଅଠର")),
    (19, ("उन्नीस", "unnees", "unnis", "unees", "nineteen", "ଊଣେଇଶି")),
    (20, ("बीस", "bees", "bis", "twenty", "କୋଡ଼ିଏ", "କୋଡିଏ")),
    (21, ("इक्कीस", "ikkees", "ikkis", "ଏକେଇଶି")),
    (22, ("बाईस", "baees", "bais", "baais", "ବାଇଶି")),
    (23, ("तेईस", "teis", "teyis", "ତେଇଶି")),
    (24, ("चौबीस", "chaubees", "chaubis", "chobis", "ଚବିଶି")),
    (25, ("पच्चीस", "pachchees", "pachees", "pachis", "pacchis", "ପଚିଶି")),
    (26, ("छब्बीस", "chhabbees", "chhabbis", "chabbis", "ଛବିଶି")),
    (27, ("सत्ताईस", "sattaees", "sattais", "ସତେଇଶି")),
    (28, ("अट्ठाईस", "अठाईस", "atthaees", "athais", "atthais", "ଅଠେଇଶି")),
    (29, ("उनतीस", "उन्तीस", "untees", "untis", "ଅଣତିରିଶି")),
    (30, ("तीस", "tees", "tis", "thirty", "ତିରିଶି", "ତିରିଶ")),
    (31, ("इकतीस", "इकत्तीस", "iktees", "ikattis", "iktis")),
    (32, ("बत्तीस", "battees", "battis")),
    (33, ("तैंतीस", "taintees", "taintis", "tetis")),
    (34, ("चौंतीस", "chauntees", "chautis", "chountis")),
    (35, ("पैंतीस", "paintees", "paintis", "pentis")),
    (36, ("छत्तीस", "chhattees", "chhattis", "chattis")),
    (37, ("सैंतीस", "saintees", "saintis", "sentis")),
    (38, ("अड़तीस", "adtees", "artis", "adtis")),
    (39, ("उनतालीस", "उनचालीस", "untalees", "untalis", "unchalis")),
    (40, ("चालीस", "chalees", "chalis", "chaalis", "forty", "ଚାଳିଶି", "ଚାଳିଶ")),
    (41, ("इकतालीस", "iktalees", "iktalis")),
    (42, ("बयालीस", "bayalees", "bayalis", "byalis")),
    (43, ("तैंतालीस", "taintalees", "taintalis", "tetalis")),
    (44, ("चवालीस", "चौवालीस", "chavalees", "chawalis", "chauvalis")),
    (45, ("पैंतालीस", "paintalees", "paintalis", "pentalis", "ପଞ୍ଚଚାଳିଶ")),
    (46, ("छियालीस", "chhiyalees", "chhiyalis", "chiyalis")),
    (47, ("सैंतालीस", "saintalees", "saintalis", "sentalis")),
    (48, ("अड़तालीस", "adtalees", "artalis", "adtalis")),
    (49, ("उनचास", "unchaas", "unchas")),
    (50, ("पचास", "pachaas", "pachas", "fifty", "ପଚାଶ")),
    (51, ("इक्यावन", "ikyavan", "ikyawan")),
    (52, ("बावन", "baavan", "bavan", "bawan")),
    (53, ("तिरपन", "तिरेपन", "tirpan", "tirepan")),
    (54, ("चौवन", "chauvan", "chauwan")),
    (55, ("पचपन", "pachpan")),
    (56, ("छप्पन", "chhappan", "chappan")),
    (57, ("सत्तावन", "sattavan", "sattawan")),
    (58, ("अट्ठावन", "atthavan", "athawan", "atthawan")),
    (59, ("उनसठ", "unsath")),
    (60, ("साठ", "saath", "sixty", "ଷାଠିଏ", "ଷାଠି")),
    (61, ("इकसठ", "iksath")),
    (62, ("बासठ", "baasath", "basath")),
    (63, ("तिरसठ", "तिरेसठ", "tirsath", "tiresath")),
    (64, ("चौंसठ", "chaunsath", "chausath")),
    (65, ("पैंसठ", "painsath", "pensath")),
    (66, ("छियासठ", "chhiyasath", "chiyasath")),
    (67, ("सड़सठ", "सरसठ", "sadsath", "sarsath")),
    (68, ("अड़सठ", "adsath", "arsath")),
    (69, ("उनहत्तर", "unhattar")),
    (70, ("सत्तर", "sattar", "seventy", "ସତୁରି", "ସତୁରୀ")),
    (71, ("इकहत्तर", "ikhattar")),
    (72, ("बहत्तर", "bahattar")),
    (73, ("तिहत्तर", "tihattar")),
    (74, ("चौहत्तर", "chauhattar")),
    (75, ("पचहत्तर", "pachhattar", "pachattar")),
    (76, ("छिहत्तर", "chhihattar")),
    (77, ("सतहत्तर", "sathattar", "satattar")),
    (78, ("अठहत्तर", "athhattar", "athattar")),
    (79, ("उन्यासी", "उनासी", "unyasi", "unasi")),
    (80, ("अस्सी", "assi", "eighty", "ଅଶୀ")),
    (81, ("इक्यासी", "ikyasi")),
    (82, ("बयासी", "bayasi")),
    (83, ("तिरासी", "tirasi")),
    (84, ("चौरासी", "chaurasi")),
    (85, ("पचासी", "pachasi")),
    (86, ("छियासी", "chhiyasi")),
    (87, ("सत्तासी", "sattasi")),
    (88, ("अट्ठासी", "atthasi", "athasi")),
    (89, ("नवासी", "navasi", "nawasi")),
    (90, ("नब्बे", "nabbe", "ninety", "ନବେ")),
    (91, ("इक्यानबे", "इक्यानवे", "ikyanve", "ikyanbe")),
    (92, ("बानबे", "बानवे", "baanve", "banve", "baanbe")),
    (93, ("तिरानबे", "तिरानवे", "tiranve", "tiranbe")),
    (94, ("चौरानबे", "चौरानवे", "chauranve", "chauranbe")),
    (95, ("पचानबे", "पंचानबे", "पचानवे", "pachanve", "pachanbe")),
    (96, ("छियानबे", "छियानवे", "chhiyanve", "chhiyanbe")),
    (97, ("सत्तानबे", "सत्तानवे", "sattanve", "sattanbe")),
    (98, ("अट्ठानबे", "अट्ठानवे", "atthanve", "atthanbe")),
    (99, ("निन्यानबे", "निन्यानवे", "ninyanve", "ninyanbe")),
    (100, ("सौ", "sau", "hundred", "ଶହେ")),
]
# English number words as Hindi speech-to-text writes them ("फाइव", "फोर्टीन").
_NUM_ROWS += [
    (0, ("जीरो", "ज़ीरो")), (1, ("वन",)), (2, ("टू",)), (3, ("थ्री",)), (4, ("फोर",)), (5, ("फाइव", "फ़ाइव")),
    (6, ("सिक्स",)), (7, ("सेवन",)), (8, ("एट",)), (9, ("नाइन",)), (10, ("टेन",)), (11, ("इलेवन",)),
    (12, ("ट्वेल्व",)), (13, ("थर्टीन",)), (14, ("फोर्टीन",)), (15, ("फिफ्टीन", "फ़िफ़्टीन")), (16, ("सिक्सटीन",)),
    (17, ("सेवनटीन",)), (18, ("एटीन",)), (19, ("नाइनटीन",)), (20, ("ट्वेंटी",)), (30, ("थर्टी",)), (40, ("फोर्टी",)),
    (50, ("फिफ्टी", "फ़िफ़्टी")), (60, ("सिक्सटी",)), (100, ("हंड्रेड",)),
]
NUMBER_WORDS: dict[str, int] = {}
for _v, _ws in _NUM_ROWS:
    for _w in _ws:
        NUMBER_WORDS[key(_w)] = _v

# Single digits spoken one by one (for job card numbers).
DIGIT_WORDS: dict[str, str] = {k: str(v) for k, v in NUMBER_WORDS.items() if v <= 9}

ENGLISH_UNITS = {key(w): i for i, w in enumerate(
    ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"])}
ENGLISH_TENS = {key(w): v for w, v in [("twenty", 20), ("thirty", 30), ("forty", 40), ("fifty", 50),
                                       ("sixty", 60), ("seventy", 70), ("eighty", 80), ("ninety", 90)]}
HUNDRED = K("सौ", "sau", "hundred", "ଶହେ")
SAVA = K("सवा", "sava", "sawa")          # 1.25 x  ("sava sau" = 125)
DEDH = K("डेढ़", "डेढ", "dedh", "derh")   # 1.5 x

ORDINAL_WORDS: dict[str, int] = {}
for _v, _ws in [
    (1, ("पहली", "पहला", "पहले", "pehli", "pahli", "pehla", "pehle", "first", "ପ୍ରଥମ")),
    (2, ("दूसरी", "दूसरा", "doosri", "dusri", "doosra", "second", "ଦ୍ୱିତୀୟ")),
    (3, ("तीसरी", "तीसरा", "teesri", "tisri", "third", "ତୃତୀୟ")),
    (4, ("चौथी", "चौथा", "chauthi", "fourth")),
    (5, ("पांचवीं", "पाँचवीं", "पांचवी", "paanchvi", "panchvi", "fifth")),
    (6, ("छठी", "छठवीं", "chhathi", "sixth")),
    (7, ("सातवीं", "सातवी", "satvi", "saatvi", "seventh")),
    (8, ("आठवीं", "आठवी", "aathvi", "eighth")),
    (9, ("नौवीं", "नौवी", "nauvi", "ninth")),
    (10, ("दसवीं", "दसवी", "dasvi", "tenth")),
]:
    for _w in _ws:
        ORDINAL_WORDS[key(_w)] = _v

# ---------------------------------------------------------------- calendar
MONTHS: dict[str, int] = {}
for _m, _ws in [
    (1, ("january", "jan", "janvari", "janwari", "जनवरी", "जैनुअरी", "जनुअरी", "ଜାନୁଆରୀ", "ଜାନୁୟାରୀ")),
    (2, ("february", "feb", "febuary", "farvari", "farwari", "फ़रवरी", "फरवरी", "फेब्रुअरी", "ଫେବୃଆରୀ")),
    (3, ("march", "maarch", "मार्च", "ମାର୍ଚ୍ଚ", "ମାର୍ଚ")),
    (4, ("april", "apr", "aprail", "अप्रैल", "अप्रेल", "एप्रिल", "ଅପ୍ରେଲ", "ଏପ୍ରିଲ")),
    (5, ("may", "मई", "ମଇ", "ମେ")),
    (6, ("june", "jun", "joon", "जून", "ଜୁନ")),
    (7, ("july", "jul", "julai", "जुलाई", "ଜୁଲାଇ")),
    (8, ("august", "aug", "agast", "अगस्त", "ଅଗଷ୍ଟ")),
    (9, ("september", "sept", "sep", "sitambar", "सितंबर", "सितम्बर", "सेप्टेंबर", "सप्टेंबर", "ସେପ୍ଟେମ୍ବର")),
    (10, ("october", "oct", "aktubar", "aktoobar", "अक्टूबर", "अक्तूबर", "ऑक्टोबर", "ଅକ୍ଟୋବର")),
    (11, ("november", "nov", "navambar", "नवंबर", "नवम्बर", "नोव्हेंबर", "नवेंबर", "नोवेंबर", "ନଭେମ୍ବର")),
    (12, ("december", "dec", "disambar", "dishambar", "दिसंबर", "दिसम्बर", "डिसेंबर", "डिसेम्बर", "दिसेंबर", "ଡିସେମ୍ବର")),
]:
    for _w in _ws:
        MONTHS[key(_w)] = _m

WEEKDAYS: dict[str, int] = {}
for _d, _ws in [
    (0, ("monday", "somvar", "somwar", "sombar", "सोमवार", "ସୋମବାର")),
    (1, ("tuesday", "mangalvar", "mangalwar", "मंगलवार", "ମଙ୍ଗଳବାର")),
    (2, ("wednesday", "budhvar", "budhwar", "बुधवार", "ବୁଧବାର")),
    (3, ("thursday", "guruvar", "guruwar", "brihaspativar", "veervar", "virvar", "गुरुवार", "बृहस्पतिवार",
         "वीरवार", "ଗୁରୁବାର")),
    (4, ("friday", "shukravar", "shukrawar", "sukravar", "शुक्रवार", "ଶୁକ୍ରବାର")),
    (5, ("saturday", "shanivar", "shaniwar", "sanivar", "शनिवार", "शनिचर", "ଶନିବାର")),
    (6, ("sunday", "ravivar", "raviwar", "itvar", "itwar", "etwar", "रविवार", "इतवार", "ରବିବାର")),
]:
    for _w in _ws:
        WEEKDAYS[key(_w)] = _d

DATE_WORDS = K("tareekh", "tarikh", "tarik", "tareek", "date", "तारीख़", "तारीख", "तारिख", "दिनांक", "ତାରିଖ")
TODAY_WORDS = K("aaj", "aj", "today", "आज", "ଆଜି")
TOMORROW_WORDS = K("kal", "tomorrow", "कल", "ଆସନ୍ତାକାଲି", "କାଲି")
DAY_AFTER_WORDS = K("parson", "parso", "परसों", "परसो", "ପଅରଦିନ", "ପରଦିନ")
NEXT_WORDS = K("agle", "agla", "agli", "aane", "aanewale", "next", "coming", "अगले", "अगला", "अगली", "आने",
               "ଆସନ୍ତା")
THIS_WORDS = K("is", "iss", "this", "इस", "ଏହି")
MONTH_UNIT_WORDS = K("mahina", "mahine", "mahinon", "month", "months", "महीना", "महीने", "महिना", "महिने", "ମାସ")
WEEK_UNIT_WORDS = K("hafta", "hafte", "hapta", "hapte", "week", "weeks", "हफ्ता", "हफ्ते", "हफ़्ता", "हफ़्ते",
                    "सप्ताह", "ସପ୍ତାହ")
DAY_UNIT_WORDS = K("din", "dino", "dinon", "days", "day", "दिन", "दिनों", "दिनो", "डेज़", "डेज", "डे", "ଦିନ", "ଦିନର",
                   "ଦିନ୍")

# ---------------------------------------------------------------- yes / no / control
YES_STRONG = K(
    "haan", "haa", "ha", "han", "hanji", "haanji", "yes", "yeah", "yep", "ok", "okay", "theek", "thik", "thick",
    "sahi", "bilkul", "zaroor", "jarur", "jaroor", "chalo", "chaliye", "kariye", "karo", "kijiye", "shuru",
    "हाँ", "हां", "हा", "हाँजी", "हांजी", "ठीक", "सही", "बिल्कुल", "बिलकुल", "ज़रूर", "जरूर", "ओके", "यस",
    "शुरू", "करें", "करिए", "करिये", "कीजिए", "चलिए", "हँ", "हओ", "हव",
    "ହଁ", "ଆଜ୍ଞା", "ଠିକ୍", "ଠିକ", "ହଉ", "ହେଉ",
)
YES_WEAK = K("ji", "jee", "जी", "ଜୀ")
# These are complete replies, handled by the dialogue only when it expects a yes or no.
EXACT_AFFIRMATIONS = {
    "sure", "alright", "all right", "fine", "correct", "absolutely", "definitely", "proceed",
    "go ahead", "of course", "thats right", "that s right", "that is right",
}
CONSENT_IDENTITY_QUESTIONS = {
    "who are you", "what is kaam ki rasid", "is this government", "is this the government",
    "are you from the government", "is this a government call", "aap kaun hain", "aap kaun hai",
    "kya ye sarkari hai", "kya yeh sarkari hai", "आप कौन हैं", "आप कौन है", "क्या यह सरकारी है",
    "क्या ये सरकारी है", "क्या आप सरकार से हैं", "क्या यह सरकारी कॉल है",
}


def _replies(*texts: str) -> set[str]:
    """Whole replies, normalised exactly as dialogue.Call.turn normalises an answer (tokenize, then each token's key),
    so "Of course." and "ऑफ़ कोर्स" match whatever the punctuation, case or nukta."""
    return {" ".join(t.key for t in tokenize(x)) for x in texts}


# v1.8.0: more complete replies. Every list below is matched ONLY against the whole answer, never against words
# inside a longer answer, and each is used at one kind of question only (see dialogue.Call.turn). That is why a bare
# "go", "not" or "right" never becomes a yes, and why "start" here cannot turn "start from Monday" into a consent.
# Each phrase has a test both ways in tests/test_phrases_v180.py.
EXACT_AFFIRMATIONS |= _replies(
    # English, as a worker or a mentor says it to "Shall we start?" / "Is that right?"
    "yes please", "yes sure", "yeah sure", "ok sure", "okay sure", "sure sure", "sure thing", "sure go ahead",
    "ok go ahead", "okay go ahead", "please go ahead", "go ahead please", "yes go ahead", "please proceed",
    "you can proceed", "you may proceed", "go on", "please go on", "carry on", "please continue", "you can continue",
    "let's start", "lets start", "let us start", "please start", "start please", "you can start", "let's begin",
    "lets begin", "certainly", "yes certainly", "of course yes", "yes of course", "yes definitely", "yes absolutely",
    "that is correct", "that's correct", "thats correct", "exactly", "exactly right", "all correct",
    "everything is correct", "all good", "looks good", "perfect", "agreed", "i agree", "yes i agree", "i consent",
    "yes i consent", "i'm ready", "im ready", "i am ready", "ready", "yes ready",
    # English said in a Hindi call and written in Devanagari by the speech-to-text (Sarvam "transcribe" mode does this)
    "श्योर", "ओके श्योर", "यस श्योर", "यस प्लीज़", "ऑलराइट", "गो अहेड", "ऑफ़ कोर्स", "ऑफ कोर्स", "करेक्ट",
    "प्रोसीड", "एब्सोल्यूटली", "डेफिनेटली", "परफेक्ट", "दैट्स राइट", "दैट्स करेक्ट",
)
CONSENT_IDENTITY_QUESTIONS |= _replies(
    # Who is calling / is this the government? Answered with "consent_identity", then the consent question again.
    "who is this", "who is speaking", "who is calling", "what is this", "what is this call", "what is this call about",
    "what is this service", "is this a government service", "is this government service", "is this a government scheme",
    "is it government", "is it a government service", "are you government", "are you from government",
    "are you from the panchayat", "is this the panchayat",
    "आप कौन", "कौन बोल रहा है", "कौन बोल रही है", "आप कौन बोल रहे हैं", "आप कहाँ से बोल रहे हैं", "यह क्या है",
    "ये क्या है", "क्या यह पंचायत से है", "kaun bol raha hai", "kaun bol rahi hai", "aap kaun bol rahe hain",
    "ye kya hai", "yeh kya hai",
    "మీరు ఎవరు", "ఎవరు మాట్లాడుతున్నారు", "ನೀವು ಯಾರು", "ଆପଣ କିଏ",
    # Why is the call recorded? The same answer: who we are, then "the call will be recorded ... you get a receipt".
    "why record", "why recording", "why are you recording", "why do you record", "why will you record",
    "why record this call", "why is this call recorded", "why is it recorded",
    "रिकॉर्ड क्यों", "रिकॉर्ड क्यों करोगे", "रिकॉर्ड क्यों करेंगे", "रिकॉर्ड क्यों कर रहे हो", "रिकॉर्ड क्यों कर रहे हैं",
    "रिकॉर्डिंग क्यों", "रिकार्ड क्यों", "क्यों रिकॉर्ड करोगे", "record kyon", "record kyun", "record kyu",
    "record kyon karoge", "record kyun karoge", "record kyu karoge", "recording kyun", "recording kyon",
)
# v1.8.1: the informal and word-order variants mentors used in the 12 Dec off-script check ("आप कौन हो?" got
# "Sorry, I didn't understand" mid-call), answered the same way.
CONSENT_IDENTITY_QUESTIONS |= _replies(
    "आप कौन हो", "तुम कौन हो", "आप लोग कौन हो", "आप लोग कौन हैं", "aap kaun ho", "tum kaun ho", "aap log kaun ho",
    "यह सरकारी है क्या", "ये सरकारी है क्या", "सरकारी है क्या", "क्या ये सरकारी कॉल है", "ye sarkari hai kya",
    "yeh sarkari hai kya", "sarkari hai kya", "who are you people", "who is it",
)
# v1.8.1: "hello, can you hear me?" is a check that the line works, never an answer: the question comes again
# ("Sure, here it is again ..."), free twice per question like "फिर से बोलिए". Whole replies only, so
# "hello, my name is Ramesh" is still read as a name.
HEARING_CHECKS = _replies(
    "hello", "hello hello", "hello hello hello", "hello can you hear me", "hello hello can you hear me",
    "can you hear me", "are you there", "hello are you there", "is anyone there", "hello is anyone there",
    "हेलो", "हैलो", "हेलो हेलो", "हैलो हैलो", "हलो", "हेलो सुनाई दे रहा है", "सुनाई दे रहा है", "आवाज़ आ रही है",
    "आवाज आ रही है", "मेरी आवाज़ आ रही है", "क्या आप सुन रहे हैं", "सुन रहे हो", "आप सुन रहे हो", "hello sun rahe ho",
    "sun rahe ho", "awaaz aa rahi hai", "awaz aa rahi hai", "aawaz aa rahi hai",
    "హలో", "హలో హలో", "ಹಲೋ", "ಹಲೋ ಹಲೋ", "ହେଲୋ", "ହେଲୋ ହେଲୋ",
)
# "I need work" said where the agent asked for the details: it is what the call is for, not a wrong answer. Matched
# only as the whole answer at the details questions (REQUEST / ASK); the question then comes again without counting
# against the caller (see dialogue.Call.turn). "मुझे 14 दिन काम चाहिए" is not in here: it has an answer in it.
WORK_REQUEST_ONLY = _replies(
    "i need work", "need work", "i want work", "we need work", "i need a job", "i want a job", "i need job",
    "need a job", "i am looking for work", "i'm looking for work", "looking for work", "give me work",
    "please give me work", "i need some work", "i need work please",
    "मुझे काम चाहिए", "काम चाहिए", "हमें काम चाहिए", "हमको काम चाहिए", "मुझको काम चाहिए", "काम दीजिए", "काम दो",
    "मुझे काम दीजिए", "हमें काम दीजिए", "मुझे रोजगार चाहिए", "रोजगार चाहिए", "मुझे नौकरी चाहिए", "नौकरी चाहिए",
    "mujhe kaam chahiye", "kaam chahiye", "hame kaam chahiye", "hamein kaam chahiye", "humein kaam chahiye",
    "hume kaam chahiye", "humko kaam chahiye", "hamko kaam chahiye", "kaam do", "kaam dijiye", "mujhe kaam dijiye",
    "rozgar chahiye", "mujhe naukri chahiye",
    "నాకు పని కావాలి", "పని కావాలి", "మాకు పని కావాలి", "నాకు పని ఇవ్వండి",
    "ನನಗೆ ಕೆಲಸ ಬೇಕು", "ಕೆಲಸ ಬೇಕು", "ನಮಗೆ ಕೆಲಸ ಬೇಕು", "ನನಗೆ ಕೆಲಸ ಕೊಡಿ",
    "ମୋତେ କାମ ଦରକାର", "କାମ ଦରକାର", "ଆମକୁ କାମ ଦରକାର", "ମୋତେ କାମ ଦିଅନ୍ତୁ",
)
NO_WORDS = K(
    "na", "naa", "nahi", "nahin", "nai", "nahee", "no", "nope", "mat", "galat", "ghalat",
    "ना", "नहीं", "नही", "नहि", "नो", "मत", "गलत", "ग़लत", "नाहीं", "नाही", "नै", "नञ", "न",
    "ନା", "ନାହିଁ", "ନାହିଂ", "ଭୁଲ", "ଭୁଲ୍",
)
NOTHING_PHRASES = [
    ("kuch", "nahi"), ("kuchh", "nahi"), ("kuch", "galat", "nahi"), ("sab", "sahi"), ("sab", "theek"),
    ("sab", "thik"), ("कुछ", "नहीं"), ("कुछ", "गलत", "नहीं"), ("सब", "सही"), ("सब", "ठीक"), ("bas",),
    ("बस",), ("ସବୁ", "ଠିକ୍"), ("କିଛି", "ନାହିଁ"),
]
NOTHING_PHRASES = [tuple(key(w) for w in p) for p in NOTHING_PHRASES]

# A polite "no" with no "no" word in it: "leave it", "cancel". Only read where a yes/no answer is expected.
# (Kannada bare "ಬಿಡಿ" is left out: after a verb it means "go ahead", as in "ಮಾಡಿ ಬಿಡಿ".)
REFUSE_PHRASES = [tuple(key(w) for w in p) for p in [
    ("रहने", "दो"), ("रहने", "दीजिए"), ("रहने", "दीजिये"), ("रहने", "दें"), ("rehne", "do"), ("rahne", "do"),
    ("rehne", "dijiye"), ("rahne", "dijiye"), ("छोड़", "दो"), ("छोड़", "दीजिए"), ("छोड़ो",), ("छोड़िए",),
    ("chhodo",), ("chodo",), ("chhod", "do"), ("chod", "do"), ("cancel",), ("कैंसल",), ("कैंसिल",), ("कैन्सल",),
    ("ବାଦ୍", "ଦିଅ"), ("ବାଦ୍", "ଦିଅନ୍ତୁ"), ("ଛାଡ଼ିଦିଅ",), ("ଛାଡ଼ି", "ଦିଅ"), ("ଛାଡ଼ନ୍ତୁ",), ("କ୍ୟାନସେଲ",),
    ("వదిలేయండి",), ("వదిలేయి",), ("వదిలెయ్",), ("వద్దులే",), ("క్యాన్సల్",), ("క్యాన్సిల్",),
    ("ಬಿಟ್ಟುಬಿಡಿ",), ("ಬಿಟ್ಬಿಡಿ",), ("ಬಿಟ್ಟು", "ಬಿಡಿ"), ("ಕ್ಯಾನ್ಸಲ್",),
]]

DELETE_OBJECT = K("data", "डेटा", "डाटा", "जानकारी", "jankari", "jaankari", "रिकॉर्डिंग", "recording", "ଡାଟା",
                  "ତଥ୍ୟ")
DELETE_VERB = K("hatao", "hata", "hatado", "hataiye", "hataen", "delete", "mitao", "mita", "हटाओ", "हटा",
                "हटाइए", "हटाएं", "हटाएँ", "मिटाओ", "मिटा", "डिलीट", "ହଟାନ୍ତୁ", "ହଟାଅ", "ଡିଲିଟ")

# "ab call mat karo": stop the check-in calls
STOP_OBJECT = K("call", "calls", "kol", "phone", "fone", "कॉल", "काल", "कोल", "फ़ोन", "फोन", "ଫୋନ", "ଫୋନ୍", "କଲ",
                "କଲ୍")
STOP_FIRM = K("mat", "मत", "band", "बंद", "बन्द", "ବନ୍ଦ")
STOP_SOFT = K("nahi", "nahin", "nai", "na", "नहीं", "नही", "ना", "न", "ନାହିଁ", "ନାହି", "ନ")
STOP_VERB = K("karo", "karna", "karein", "karen", "kariye", "kijiye", "kare", "chahiye", "करो", "करना", "करें",
              "करिए", "कीजिए", "करे", "चाहिए", "କରନ୍ତୁ", "କର", "କରିବେ", "ଦରକାର")

SENSITIVE = K("otp", "ओटीपी", "pin", "पिन", "bank", "बैंक", "khata", "खाता", "account", "अकाउंट", "एकाउंट",
              "ifsc", "atm", "एटीएम", "password", "पासवर्ड", "cvv", "aadhaar", "aadhar", "आधार", "ଓଟିପି",
              "ପିନ୍", "ବ୍ୟାଙ୍କ", "ଆକାଉଣ୍ଟ", "ଆଧାର")

OFF_TOPIC = K("ration", "राशन", "pension", "पेंशन", "bijli", "बिजली", "bill", "बिल", "gas", "गैस", "loan", "लोन",
              "karz", "कर्ज", "कर्जा", "hospital", "अस्पताल", "doctor", "डॉक्टर", "school", "स्कूल", "cricket",
              "क्रिकेट", "gaana", "गाना", "film", "फिल्म", "mausam", "मौसम", "weather", "police", "पुलिस",
              "ଚାଉଳ", "ପେନସନ", "ବିଜୁଳି")

# ---------------------------------------------------------------- field words
JOB_CARD_ANCHOR = K("job", "jobcard", "जॉब", "जोब", "जॉबकार्ड", "जोबकार्ड", "ଜବ", "ଜବ୍", "ଜବକାର୍ଡ")
CARD_WORDS = K("card", "कार्ड", "କାର୍ଡ")
NUMBER_WORD = K("number", "no", "num", "nambar", "नंबर", "नम्बर", "ନମ୍ବର")
JC_FILLER = K("number", "no", "num", "nambar", "नंबर", "नम्बर", "ନମ୍ବର", "hai", "है", "mera", "मेरा", "ka", "का",
              "ki", "की", "ke", "के", "ଟି", "ହେଉଛି", "ଅଟେ", "is", "card", "कार्ड", "କାର୍ଡ", "ji", "जी")
SLASH_WORDS = K("/", "slash", "स्लैश", "बटा", "बट्टा", "batta", "bata", "ସ୍ଲାସ")
DASH_WORDS = K("-", "dash", "डैश", "hyphen", "हाइफन", "ଡ୍ୟାସ")
# Letter names as spoken in Hindi / Odia speech-to-text output.
LETTER_NAMES: dict[str, str] = {}
for _l, _ws in [
    ("A", ("ए", "ଏ")), ("B", ("बी", "ବି")), ("C", ("सी", "ସି")), ("D", ("डी", "ଡି")), ("E", ("ई", "ଇ")),
    ("F", ("एफ", "एफ़", "ଏଫ୍")), ("G", ("जी", "ଜି")), ("H", ("एच", "ଏଚ୍", "ଏଚ")), ("I", ("आई", "ଆଇ")),
    ("J", ("जे", "ଜେ")), ("K", ("के", "କେ")), ("L", ("एल", "ଏଲ୍")), ("M", ("एम", "ଏମ୍")), ("N", ("एन", "ଏନ୍")),
    ("O", ("ओ", "ଓ")), ("P", ("पी", "ପି")), ("Q", ("क्यू", "କ୍ୟୁ")), ("R", ("आर", "ଆର୍", "ଆର")),
    ("S", ("एस", "ଏସ୍")), ("T", ("टी", "ଟି")), ("U", ("यू", "ୟୁ")), ("V", ("वी", "ଭି")),
    ("W", ("डब्ल्यू", "ଡବ୍ଲ୍ୟୁ")), ("X", ("एक्स", "ଏକ୍ସ")), ("Y", ("वाई", "ୱାଇ")), ("Z", ("जेड", "ज़ेड", "ଜେଡ୍")),
]:
    for _w in _ws:
        LETTER_NAMES[key(_w)] = _l
# Job card state codes. AP and KN are the codes on NREGA job cards; Telangana cards are seen as TS and TG.
STATE_CODES = {"BH": "Bihar", "BR": "Bihar", "JH": "Jharkhand", "OR": "Odisha", "OD": "Odisha",
               "AP": "Andhra Pradesh", "TS": "Telangana", "TG": "Telangana", "KN": "Karnataka"}

VILLAGE_WORDS = K("gaon", "gaanv", "gaav", "gav", "gaw", "gaanw", "gaun", "village", "gram", "गाँव", "गांव", "गाव",
                  "ग्राम", "ଗାଁ", "ଗାଂ", "ଗ୍ରାମ")
NAME_WORDS = K("naam", "nam", "name", "नाम", "ନାମ", "ନାଁ", "ନାଂ")

RELATIONS: dict[str, str] = {}
for _rel, _ws in [
    ("पत्नी", ("patni", "wife", "gharwali", "mehraru", "पत्नी", "घरवाली", "मेहरारू", "मेहरारु", "जनाना", "ସ୍ତ୍ରୀ",
               "ପତ୍ନୀ")),
    ("पति", ("pati", "husband", "gharwala", "पति", "घरवाला", "मरद", "ସ୍ୱାମୀ")),
    ("बेटा", ("beta", "son", "ladka", "बेटा", "लड़का", "लडका", "ବେଟା", "ପୁଅ")),
    ("बेटी", ("beti", "daughter", "ladki", "बेटी", "लड़की", "लडकी", "ଝିଅ")),
    ("भाई", ("bhai", "brother", "भाई", "ଭାଇ")),
    ("बहन", ("behen", "bahan", "sister", "बहन", "बहिन", "ଭଉଣୀ")),
    ("बहू", ("bahu", "बहू", "बहु", "ବୋହୂ")),
    ("माँ", ("maa", "mata", "mother", "माँ", "मां", "माता", "ମା")),
    ("पिता", ("pita", "pitaji", "father", "babuji", "पिता", "पिताजी", "बाबूजी", "ବାପା")),
    ("सास", ("saas", "सास", "ଶାଶୂ")),
    ("ससुर", ("sasur", "ससुर", "ଶଶୁର")),
    ("देवर", ("devar", "देवर")),
    ("भाभी", ("bhabhi", "भाभी")),
]:
    for _w in _ws:
        RELATIONS[key(_w)] = _rel

POSSESSIVES = K("mera", "meri", "mere", "hamari", "hamara", "hamar", "hamra", "hamre", "apni", "apna", "apne",
                "मेरा", "मेरी", "मेरे", "हमारी", "हमारा", "हमार", "हमरा", "हमर", "अपनी", "अपना", "अपने", "ମୋ", "ମୋର",
                "ଆମ", "ଆମର")
SELF_PRONOUNS = K("main", "mai", "mein", "मैं", "मै", "हम", "ham", "hum", "ମୁଁ", "ମୁଂ")
COPULA = K("hoon", "hun", "hu", "hoo", "hai", "hain", "हूँ", "हूं", "हू", "हुं", "है", "हैं", "बानी", "बा", "ह",
           "हवे", "हईं", "हई", "हइ", "हे", "अछि", "छी", "ଅଟେ", "ଅଛି", "ଅଟନ୍ତି")
SPEAKING = K("bol", "बोल")  # "<name> bol raha hoon"

CONJ = K("aur", "or", "and", "evam", "तथा", "और", "एवं", "ଓ", "ଆଉ", ",")
POSTPOS = K("ka", "ki", "ke", "ko", "se", "me", "mein", "par", "tak", "का", "की", "के", "को", "से", "में", "पर", "तक",
            "ର", "କୁ", "ରୁ", "ରେ", "ଙ୍କୁ", "ଙ୍କ", "क", "के")
FROM_WORDS = K("se", "से", "ରୁ", "from")

STOPWORDS = (
    K("main", "mai", "mein", "me", "mera", "meri", "mere", "mujhe", "hum", "ham", "hamar", "hamara", "hamari", "hamra",
      "humko", "hamko", "hamke", "aap", "aapka", "aapki", "apna", "apni", "aur", "or", "ya", "ka", "ki", "ke", "ko",
      "se", "hai", "hain", "hu", "hoon", "hun", "ho", "tha", "thi", "the", "bhi", "to", "toh", "ji", "jee", "naam",
      "name", "card", "job", "number", "no", "gaon", "gaanv", "kaam", "kam", "chahiye", "chahie", "chahi", "chahte",
      "chahti", "chahta", "tareekh", "tarikh", "haan", "na", "nahi", "bas", "aaj", "kal", "tak", "wala", "wali", "wale",
      "raha", "rahi", "rahe", "bol", "bolta", "bolti", "sahab", "saab", "hamein", "liye", "lie", "family", "parivar",
      "log", "logon", "logo", "sab", "sabko", "dono", "teeno", "please", "kripya", "abhi", "ek", "kaun", "kya", "kaunsa",
      "rehne", "rahne", "wala", "village", "is", "my", "i", "am", "the", "from", "need", "work", "want", "days", "day",
      "din", "date", "a", "an", "of", "for", "with", "saath", "sath", "ke", "pass", "paas", "district", "block",
      "panchayat", "zila", "jila", "ward", "tola", "hamlet", "wo", "woh", "yeh", "ye",
      "ve", "koi", "kaun", "kuch", "kuchh", "sirf", "bas", "abhi")
    | K("मैं", "मै", "में", "मेरा", "मेरी", "मेरे", "मुझे", "हम", "हमार", "हमारा", "हमारी", "हमरा", "हमर", "हमको", "हमके",
        "हमरा", "आप", "आपका", "आपकी", "अपना", "अपनी", "और", "या", "का", "की", "के", "को", "से", "है", "हैं", "हूँ", "हूं",
        "हू", "हो", "था", "थी", "थे", "भी", "तो", "जी", "नाम", "कार्ड", "जॉब", "जोब", "नंबर", "नम्बर", "गाँव", "गांव", "गाव",
        "दिन", "काम", "चाहिए", "चाहिये", "चाही", "चाहीं", "चाहत", "तारीख", "तारीख़", "हाँ", "हां", "ना", "नहीं", "बस", "आज",
        "कल", "तक", "वाला", "वाली", "वाले", "रहा", "रही", "रहे", "बोल", "बानी", "बा", "ह", "हवे", "हईं", "हई", "अछि",
        "छी", "हइ", "हे", "लिए", "परिवार", "लोग", "लोगों", "लोगो", "सब", "सबको", "दोनों", "दोनो", "तीनों", "कृपया",
        "अभी", "कौन", "क्या", "कौनसा", "कौन-सा", "रहने", "ग्राम", "साथ", "पास", "जिला", "ज़िला", "प्रखंड", "ब्लॉक",
        "पंचायत", "वार्ड", "टोला", "मोर", "हमनी", "हमनीं", "कहे", "चाहत", "वह", "वो", "यह", "ये", "वे",
        "कोई", "कुछ", "सिर्फ", "सिर्फ़")
    | K("ମୁଁ", "ମୋ", "ମୋର", "ମୋତେ", "ଆମେ", "ଆମ", "ଆମର", "ଆପଣ", "ଆପଣଙ୍କ", "ଓ", "ଆଉ", "ର", "କୁ", "ରୁ", "ରେ", "ଅଛି",
        "ଅଟେ", "ନାମ", "ନାଁ", "କାମ", "ଦରକାର", "ଦିନ", "ଗାଁ", "ଗ୍ରାମ", "ହଁ", "ନା", "ନାହିଁ", "ଜବ୍", "କାର୍ଡ", "ନମ୍ବର",
        "ତାରିଖ", "ପାଇଁ", "ସହ", "ପଞ୍ଚାୟତ")
)

FIELD_MENTIONS = {
    "names": NAME_WORDS | set(RELATIONS),
    "job_card": JOB_CARD_ANCHOR | CARD_WORDS,
    "village": VILLAGE_WORDS,
    "start_date": DATE_WORDS | set(MONTHS) | set(WEEKDAYS),
    "days": DAY_UNIT_WORDS,
}


# ================================================================ Telugu and Kannada (1.4.0)
# NATIVE REVIEW NEEDED: drafted for the prototype; see docs/native-review-te-kn.md. Added to the tables above,
# so every rule that reads them understands Telugu and Kannada too. Telugu and Kannada glue endings onto words
# ("ಸೋಮವಾರದಿಂದ", "తెలుగులో"); normalize.stems() strips them before a lookup.
for _v, _ws in [
    (0, ("సున్నా", "సున్న", "ಸೊನ್ನೆ", "ಸೊನ್ನ", "ಶೂನ್ಯ")),
    (1, ("ఒకటి", "ఒక్కటి", "ఒక", "ಒಂದು", "ಒಂದ")),
    (2, ("రెండు", "ಎರಡು")),
    (3, ("మూడు", "ಮೂರು")),
    (4, ("నాలుగు", "నాల్గు", "ನಾಲ್ಕು")),
    (5, ("ఐదు", "అయిదు", "ಐದು")),
    (6, ("ఆరు", "ಆರು")),
    (7, ("ఏడు", "ಏಳು")),
    (8, ("ఎనిమిది", "ಎಂಟು")),
    (9, ("తొమ్మిది", "ಒಂಬತ್ತು")),
    (10, ("పది", "ಹತ್ತು")),
    (11, ("పదకొండు", "ಹನ್ನೊಂದು")),
    (12, ("పన్నెండు", "ಹನ್ನೆರಡು")),
    (13, ("పదమూడు", "ಹದಿಮೂರು")),
    (14, ("పద్నాలుగు", "పదునాలుగు", "ಹದಿನಾಲ್ಕು")),
    (15, ("పదిహేను", "పదైదు", "ಹದಿನೈದು")),
    (16, ("పదహారు", "పదారు", "ಹದಿನಾರು")),
    (17, ("పదిహేడు", "పదేడు", "ಹದಿನೇಳು")),
    (18, ("పద్దెనిమిది", "పదెనిమిది", "ಹದಿನೆಂಟು")),
    (19, ("పందొమ్మిది", "ಹತ್ತೊಂಬತ್ತು")),
    (20, ("ఇరవై", "ఇరవయి", "ಇಪ್ಪತ್ತು")),
    (21, ("ಇಪ್ಪತ್ತೊಂದು",)), (22, ("ಇಪ್ಪತ್ತೆರಡು",)), (23, ("ಇಪ್ಪತ್ಮೂರು", "ಇಪ್ಪತ್ತಮೂರು")),
    (24, ("ಇಪ್ಪತ್ನಾಲ್ಕು", "ಇಪ್ಪತ್ತನಾಲ್ಕು")), (25, ("ಇಪ್ಪತ್ತೈದು",)), (26, ("ಇಪ್ಪತ್ತಾರು",)), (27, ("ಇಪ್ಪತ್ತೇಳು",)),
    (28, ("ಇಪ್ಪತ್ತೆಂಟು",)), (29, ("ಇಪ್ಪತ್ತೊಂಬತ್ತು",)),
    (30, ("ముప్పై", "ముప్ఫై", "ముప్పయి", "ಮೂವತ್ತು")),
    (31, ("ಮೂವತ್ತೊಂದು",)),
    (40, ("నలభై", "నలబై", "ನಲವತ್ತು")),
    (50, ("యాభై", "యాబై", "ಐವತ್ತು")),
    (60, ("అరవై", "ಅರವತ್ತು")),
    (70, ("డెబ్బై", "ಎಪ್ಪತ್ತು")),
    (80, ("ఎనభై", "ఎనబై", "ಎಂಬತ್ತು")),
    (90, ("తొంభై", "తొంబై", "ತೊಂಬತ್ತು")),
    (100, ("వంద", "నూరు", "నూట", "ನೂರು", "ನೂರ")),
    # first / 20th / 30th, which the ending rules don't reach
    (1, ("మొదటి", "ಮೊದಲ", "ಮೊದಲನೇ")), (20, ("ఇరవయ్యో", "ఇరవయ్యవ")), (30, ("ముప్పయ్యో", "ముప్పయ్యవ")),
]:
    for _w in _ws:
        NUMBER_WORDS[key(_w)] = _v
DIGIT_WORDS.update({k: str(v) for k, v in NUMBER_WORDS.items() if v <= 9 and k not in DIGIT_WORDS})
for _w in ("మొదటి", "ಮೊದಲ", "ಮೊದಲನೇ"):  # "first" is not a digit when a job card is read out
    DIGIT_WORDS.pop(key(_w), None)
# tens + units said as two words: "ఇరవై ఒకటి" (21), "ముప్పై ఒకటి" (31), "ನೂರ ಇಪ್ಪತ್ತೈದು" (125)
TENS = dict(ENGLISH_TENS)
TENS.update({key(w): v for w, v in [
    ("ఇరవై", 20), ("ఇరవయి", 20), ("ముప్పై", 30), ("ముప్ఫై", 30), ("ముప్పయి", 30), ("నలభై", 40), ("నలబై", 40),
    ("యాభై", 50), ("యాబై", 50), ("అరవై", 60), ("డెబ్బై", 70), ("ఎనభై", 80), ("ఎనబై", 80), ("తొంభై", 90),
    ("తొంబై", 90), ("ಇಪ್ಪತ್ತು", 20), ("ಮೂವತ್ತು", 30), ("ನಲವತ್ತು", 40), ("ಐವತ್ತು", 50), ("ಅರವತ್ತು", 60),
    ("ಎಪ್ಪತ್ತು", 70), ("ಎಂಬತ್ತು", 80), ("ತೊಂಬತ್ತು", 90)]})
UNITS = dict(ENGLISH_UNITS)
UNITS.update({k: v for k, v in NUMBER_WORDS.items() if 1 <= v <= 9 and not k.isascii()})
HUNDRED |= K("వంద", "నూరు", "నూట", "ನೂರು", "ನೂರ")

for _m, _ws in [
    (1, ("జనవరి", "ಜನವರಿ")), (2, ("ఫిబ్రవరి", "ఫిబ్రవరీ", "ಫೆಬ್ರವರಿ", "ಫೆಬ್ರುವರಿ")), (3, ("మార్చి", "మార్చ్", "ಮಾರ್ಚ್")),
    (4, ("ఏప్రిల్", "ఏప్రిలు", "ಏಪ್ರಿಲ್")), (5, ("మే", "ಮೇ")), (6, ("జూన్", "జూను", "ಜೂನ್")),
    (7, ("జూలై", "జులై", "ಜುಲೈ", "ಜೂಲೈ")), (8, ("ఆగస్టు", "ఆగష్టు", "ఆగస్ట్", "ಆಗಸ್ಟ್", "ಆಗಸ್ಟು")),
    (9, ("సెప్టెంబర్", "సెప్టెంబరు", "ಸೆಪ್ಟೆಂಬರ್", "ಸೆಪ್ಟಂಬರ್")),
    (10, ("అక్టోబర్", "అక్టోబరు", "ಅಕ್ಟೋಬರ್", "ಅಕ್ಟೊಬರ್")), (11, ("నవంబర్", "నవంబరు", "ನವೆಂಬರ್", "ನವಂಬರ್")),
    (12, ("డిసెంబర్", "డిసెంబరు", "ಡಿಸೆಂಬರ್", "ಡಿಸಂಬರ್")),
]:
    for _w in _ws:
        MONTHS[key(_w)] = _m
for _d, _ws in [
    (0, ("సోమవారం", "సోమవారము", "ಸೋಮವಾರ")), (1, ("మంగళవారం", "మంగళవారము", "ಮಂಗಳವಾರ")),
    (2, ("బుధవారం", "బుధవారము", "ಬುಧವಾರ")), (3, ("గురువారం", "గురువారము", "ಗುರುವಾರ")),
    (4, ("శుక్రవారం", "శుక్రవారము", "ಶುಕ್ರವಾರ")), (5, ("శనివారం", "శనివారము", "ಶನಿವಾರ")),
    (6, ("ఆదివారం", "ఆదివారము", "ಭಾನುವಾರ", "ರವಿವಾರ")),
]:
    for _w in _ws:
        WEEKDAYS[key(_w)] = _d

DATE_WORDS |= K("తేదీ", "తేది", "తారీఖు", "తారీకు", "తారీఖ్", "ತಾರೀಖು", "ತಾರೀಕು", "ತಾರೀಖ್", "ದಿನಾಂಕ")
TODAY_WORDS |= K("ఈరోజు", "నేడు", "ఇవాళ", "ಇವತ್ತು", "ಇಂದು")
TOMORROW_WORDS |= K("రేపు", "రేపటి", "ನಾಳೆ")
DAY_AFTER_WORDS |= K("ఎల్లుండి", "ನಾಡಿದ್ದು")
NEXT_WORDS |= K("వచ్చే", "రాబోయే", "తర్వాతి", "ಮುಂದಿನ", "ಬರುವ")
THIS_WORDS |= K("ఈ", "ಈ")
MONTH_UNIT_WORDS |= K("నెల", "నెలలు", "నెలల", "ತಿಂಗಳು", "ತಿಂಗಳ")
WEEK_UNIT_WORDS |= K("వారం", "వారాలు", "వారాల", "ವಾರ", "ವಾರಗಳು", "ವಾರಗಳ")
DAY_UNIT_WORDS |= K("రోజులు", "రోజుల", "రోజు", "దినాలు", "ದಿನ", "ದಿನಗಳು", "ದಿನಗಳ", "ದಿವಸ")

YES_STRONG |= K(
    "అవును", "ఔను", "అవునండి", "సరే", "సరేనండి", "అలాగే", "హా", "ఓకే", "కరెక్ట్", "సరైనదే", "సరిగ్గా", "తప్పకుండా",
    "చేయండి", "చెయ్యండి", "పంపండి", "మొదలుపెట్టండి", "దొరికింది", "వచ్చింది", "అందింది",
    "ಹೌದು", "ಹೌದ್ರಿ", "ಹೌದ್ರೀ", "ಹೂಂ", "ಹೂ", "ಹಾ", "ಸರಿ", "ಸರೀ", "ಆಯ್ತು", "ಆಗಲಿ", "ಓಕೆ", "ಖಂಡಿತ", "ಮಾಡಿ",
    "ಕಳುಹಿಸಿ", "ಶುರು", "ಪ್ರಾರಂಭಿಸಿ", "ಸಿಕ್ಕಿದೆ", "ಸಿಕ್ಕಿತು", "ಬಂದಿದೆ", "ಬಂತು",
)
NO_WORDS |= K("కాదు", "కాదండి", "లేదు", "లేదండి", "లేవు", "వద్దు", "వద్దండి", "వొద్దు", "తప్పు", "నో",
              "ಇಲ್ಲ", "ಇಲ್ಲಾ", "ಇಲ್ಲರೀ", "ಇಲ್ರೀ", "ಬೇಡ", "ಬೇಡಾ", "ಬೇಡಿ", "ಬೇಡರೀ", "ತಪ್ಪು", "ಅಲ್ಲ", "ನೋ")
# "దొరకలేదు" (didn't get), "ಸಿಕ್ಕಿಲ್ಲ" (didn't get), "ಮಾಡಬೇಡಿ" (don't): a "no" glued onto a verb
NEG_ENDINGS = tuple(key(w) for w in ("లేదు", "లేదండి", "వద్దు", "ಇಲ್ಲ", "ಿಲ್ಲ", "ಬೇಡ", "ಬೇಡಿ"))
NOTHING_PHRASES += [tuple(key(w) for w in p) for p in [
    ("ఏమీ", "లేదు"), ("ఏమి", "లేదు"), ("అంతా", "సరిగ్గా"), ("అన్నీ", "సరిగ్గా"), ("అంతా", "సరే"), ("అన్నీ", "సరైనవే"),
    ("ఏమీ", "తప్పు", "లేదు"), ("అంతే",), ("ಏನೂ", "ಇಲ್ಲ"), ("ಎಲ್ಲಾ", "ಸರಿ"), ("ಎಲ್ಲ", "ಸರಿ"), ("ಏನೂ", "ತಪ್ಪಿಲ್ಲ"),
    ("ಎಲ್ಲಾ", "ಸರಿಯಾಗಿದೆ"), ("ಅಷ್ಟೇ",)]]

DELETE_OBJECT |= K("డేటా", "డాటా", "సమాచారం", "వివరాలు", "రికార్డింగ్", "ಡೇಟಾ", "ಡಾಟಾ", "ಮಾಹಿತಿ", "ರೆಕಾರ್ಡಿಂಗ್")
DELETE_VERB |= K("తీసేయండి", "తీసేయి", "తొలగించండి", "తొలగించు", "డిలీట్", "చెరిపేయండి", "ಅಳಿಸಿ", "ಅಳಿಸು",
                 "ತೆಗೆದುಹಾಕಿ", "ತೆಗೆಯಿರಿ", "ಡಿಲೀಟ್")
STOP_OBJECT |= K("కాల్", "కాల్స్", "ఫోన్", "ఫోను", "ಕಾಲ್", "ಕಾಲ್ಸ್", "ಫೋನ್", "ಕರೆ")
STOP_FIRM |= K("చేయకండి", "చేయొద్దు", "చేయవద్దు", "చెయ్యకండి", "వద్దు", "ఆపండి", "ఆపేయండి", "ಮಾಡಬೇಡಿ", "ಮಾಡಬೇಡ",
               "ಬೇಡ", "ನಿಲ್ಲಿಸಿ")
SENSITIVE |= K("ఓటీపీ", "పిన్", "బ్యాంకు", "బ్యాంక్", "ఖాతా", "అకౌంట్", "ఆధార్", "పాస్వర్డ్", "ಒಟಿಪಿ", "ಓಟಿಪಿ", "ಪಿನ್",
               "ಬ್ಯಾಂಕ್", "ಖಾತೆ", "ಅಕೌಂಟ್", "ಆಧಾರ್", "ಪಾಸ್ವರ್ಡ್")
OFF_TOPIC |= K("రేషన్", "పెన్షన్", "కరెంట్", "బిల్లు", "గ్యాస్", "లోన్", "అప్పు", "ఆసుపత్రి", "డాక్టర్", "స్కూల్",
               "క్రికెట్", "సినిమా", "వాతావరణం", "పోలీస్", "ರೇಷನ್", "ಪಿಂಚಣಿ", "ಪೆನ್ಷನ್", "ಕರೆಂಟ್", "ಬಿಲ್", "ಗ್ಯಾಸ್",
               "ಸಾಲ", "ಆಸ್ಪತ್ರೆ", "ಡಾಕ್ಟರ್", "ಶಾಲೆ", "ಕ್ರಿಕೆಟ್", "ಸಿನಿಮಾ", "ಹವಾಮಾನ", "ಪೊಲೀಸ್")

JOB_CARD_ANCHOR |= K("జాబ్", "జాబ్కార్డు", "జాబ్కార్డ్", "ಜಾಬ್", "ಜಾಬ್ಕಾರ್ಡ್")
CARD_WORDS |= K("కార్డు", "కార్డ్", "ಕಾರ್ಡ್", "ಕಾರ್ಡು")
NUMBER_WORD |= K("నంబర్", "నంబరు", "సంఖ్య", "ನಂಬರ್", "ನಂಬರು", "ಸಂಖ್ಯೆ")
JC_FILLER |= K("నంబర్", "నంబరు", "సంఖ్య", "నా", "మా", "కార్డు", "కార్డ్", "ఉంది", "అండి", "ನಂಬರ್", "ಸಂಖ್ಯೆ", "ನನ್ನ",
               "ನಮ್ಮ", "ಕಾರ್ಡ್", "ಇದೆ", "ಆಗಿದೆ")
SLASH_WORDS |= K("స్లాష్", "స్లాష", "ಸ್ಲ್ಯಾಶ್", "ಸ್ಲಾಶ್", "ಸ್ಲ್ಯಾಷ್", "ಸ್ಲಾಷ್")
DASH_WORDS |= K("డాష్", "హైఫన్", "ಡ್ಯಾಶ್", "ಹೈಫನ್")
for _l, _ws in [
    ("A", ("ఏ", "ಎ", "ಏ")), ("B", ("బీ", "బి", "ಬಿ", "ಬೀ")), ("C", ("సీ", "సి", "ಸಿ", "ಸೀ")), ("D", ("డీ", "డి", "ಡಿ", "ಡೀ")),
    ("E", ("ఇ", "ಇ")), ("F", ("ఎఫ్", "ಎಫ್")), ("G", ("జీ", "జి", "ಜಿ", "ಜೀ")),
    ("H", ("హెచ్", "ఎచ్", "ಎಚ್", "ಹೆಚ್")), ("I", ("ఐ", "ಐ")), ("J", ("జే", "జె", "ಜೆ", "ಜೇ")),
    ("K", ("కే", "కె", "ಕೆ", "ಕೇ")), ("L", ("ఎల్", "ಎಲ್")), ("M", ("ఎం", "ఎమ్", "ಎಂ", "ಎಮ್")), ("N", ("ఎన్", "ಎನ್")),
    ("O", ("ఓ", "ఒ", "ಒ", "ಓ")), ("P", ("పీ", "పి", "ಪಿ", "ಪೀ")), ("Q", ("క్యూ", "ಕ್ಯೂ", "ಕ್ಯು")), ("R", ("ఆర్", "ಆರ್")),
    ("S", ("ఎస్", "ಎಸ್")), ("T", ("టీ", "టి", "ಟಿ", "ಟೀ")), ("U", ("యూ", "యు", "ಯು", "ಯೂ")), ("V", ("వీ", "వి", "ವಿ", "ವೀ")),
    ("W", ("డబ్ల్యూ", "డబ్ల్యు", "ಡಬ್ಲ್ಯು", "ಡಬ್ಲ್ಯೂ")), ("X", ("ఎక్స్", "ಎಕ್ಸ್")), ("Y", ("వై", "ವೈ")),
    ("Z", ("జెడ్", "జడ్", "ಜೆಡ್", "ಝೆಡ್")),
]:
    for _w in _ws:
        LETTER_NAMES[key(_w)] = _l

VILLAGE_WORDS |= K("ఊరు", "ఊరి", "గ్రామం", "గ్రామము", "పల్లె", "ಊರು", "ಊರ", "ಊರಿನ", "ನಮ್ಮೂರು", "ನಮ್ಮೂರ", "ಗ್ರಾಮ",
                   "ಹಳ್ಳಿ")
NAME_WORDS |= K("పేరు", "పేర్లు", "ಹೆಸರು", "ಹೆಸರುಗಳು")
for _rel, _ws in [
    ("पत्नी", ("భార్య", "పెళ్ళాం", "ಹೆಂಡತಿ", "ಹೆಂಡತಿಯ", "ಪತ್ನಿ")),
    ("पति", ("భర్త", "మొగుడు", "ಗಂಡ", "ಗಂಡನ", "ಪತಿ")),
    ("बेटा", ("కొడుకు", "అబ్బాయి", "ಮಗ", "ಮಗನ")),
    ("बेटी", ("కూతురు", "అమ్మాయి", "ಮಗಳು", "ಮಗಳ")),
    ("भाई", ("అన్న", "తమ్ముడు", "సోదరుడు", "ಅಣ್ಣ", "ಸಹೋದರ")),
    ("बहन", ("అక్క", "చెల్లి", "చెల్లెలు", "సోదరి", "ಅಕ್ಕ", "ತಂಗಿ", "ಸಹೋದರಿ")),
    ("बहू", ("కోడలు", "ಸೊಸೆ")),
    ("माँ", ("అమ్మ", "తల్లి", "ಅಮ್ಮ", "ತಾಯಿ")),
    ("पिता", ("నాన్న", "తండ్రి", "ಅಪ್ಪ", "ತಂದೆ")),
    ("सास", ("అత్త", "అత్తగారు", "ಅತ್ತೆ")),
    ("ससुर", ("మామ", "మామగారు", "ಮಾವ")),
    ("देवर", ("మరిది", "ಮೈದುನ")),
    ("भाभी", ("వదిన", "ಅತ್ತಿಗೆ")),
]:
    for _w in _ws:
        RELATIONS[key(_w)] = _rel
POSSESSIVES |= K("నా", "మా", "మన", "ನನ್ನ", "ನಮ್ಮ")
SELF_PRONOUNS |= K("నేను", "మేము", "ನಾನು", "ನಾವು")
# Telugu and Kannada need no "hoon" after "నేను రమేష్" / "ನಾನು ರಮೇಶ್"
SELF_NO_COPULA = K("నేను", "మేము", "ನಾನು", "ನಾವು")
COPULA |= K("అని", "ಅಂತ", "ಅಂತಾ", "ಎಂದು")
SPEAKING |= K("మాట్లాడుతున్నాను", "మాట్లాడుతున్నా", "ಮಾತಾಡ್ತಿದ್ದೀನಿ", "ಮಾತನಾಡುತ್ತಿದ್ದೇನೆ")
CONJ |= K("మరియు", "ఇంకా", "ಮತ್ತು", "ಹಾಗೂ")
FROM_WORDS |= K("నుండి", "నుంచి", "ರಿಂದ", "ಇಂದ", "ದಿಂದ", "ನಿಂದ")
ALSO_WORDS = K("bhi", "भी", "ବି", "కూడా", "ಕೂಡ", "ಕೂಡಾ")
TO_PERSON = K("mujhe", "मुझे", "hamko", "हमको", "humko", "हमके", "मोके", "ମୋତେ", "నాకు", "మాకు", "ನನಗೆ", "ನಮಗೆ")
STOPWORDS |= K(
    "నేను", "నా", "నాకు", "మేము", "మా", "మాకు", "మన", "మీ", "మీరు", "మీకు", "ఈ", "ఆ", "ఇది", "అది", "మరియు", "ఇంకా",
    "కూడా", "పని", "పనులు", "కావాలి", "కావాలండి", "కావాల", "చేయాలి", "ఉంది", "ఉన్నాయి", "ఉన్నారు", "అండి", "గారు",
    "పేరు", "పేర్లు", "జాబ్", "కార్డు", "కార్డ్", "నంబర్", "నంబరు", "ఊరు", "ఊరి", "గ్రామం", "రోజులు", "రోజుల", "రోజు",
    "తేదీ", "నుండి", "నుంచి", "అవును", "కాదు", "లేదు", "సరే", "అలాగే", "అంతే", "మాత్రమే", "ఇప్పుడు", "దయచేసి", "ఏమి",
    "ఏమీ", "ఎవరు", "ఏది", "మండలం", "జిల్లా", "పంచాయతీ", "వార్డు", "అని", "లో", "కి", "కు", "తో", "న", "వద్ద",
    "దగ్గర", "తెలియదు", "తెలీదు", "నమస్కారం", "నమస్తే",
    "ನಾನು", "ನನ್ನ", "ನನಗೆ", "ನಾವು", "ನಮ್ಮ", "ನಮಗೆ", "ನೀವು", "ನಿಮ್ಮ", "ಈ", "ಆ", "ಇದು", "ಅದು", "ಮತ್ತು", "ಹಾಗೂ",
    "ಕೂಡ", "ಕೂಡಾ", "ಕೆಲಸ", "ಬೇಕು", "ಬೇಕಾಗಿದೆ", "ಇದೆ", "ಆಗಿದೆ", "ಅವರು", "ಹೆಸರು", "ಜಾಬ್", "ಕಾರ್ಡ್", "ನಂಬರ್", "ಸಂಖ್ಯೆ",
    "ಊರು", "ಗ್ರಾಮ", "ದಿನ", "ದಿನಗಳು", "ದಿನಗಳ", "ತಾರೀಖು", "ದಿನಾಂಕ", "ರಿಂದ", "ಇಂದ", "ದಿಂದ", "ನಿಂದ", "ಹೌದು", "ಇಲ್ಲ",
    "ಸರಿ", "ಅಷ್ಟೇ", "ಮಾತ್ರ", "ಈಗ", "ದಯವಿಟ್ಟು", "ಏನು", "ಏನೂ", "ಯಾರು", "ಯಾವುದು", "ತಾಲೂಕು", "ಜಿಲ್ಲೆ", "ಪಂಚಾಯತಿ",
    "ಪಂಚಾಯಿತಿ", "ವಾರ್ಡ್", "ಅಂತ", "ಅಲ್ಲಿ", "ಗೆ", "ಜೊತೆ", "ಗೊತ್ತಿಲ್ಲ", "ನಮಸ್ಕಾರ",
)

# Asking for a language: "Telugu lo matladandi", "తెలుగులో మాట్లాడండి", "ಕನ್ನಡದಲ್ಲಿ ಮಾತಾಡಿ", "हिंदी में बोलिए".
# The word for each language, in each script (a word may carry an ending: "తెలుగులో", "ಕನ್ನಡದಲ್ಲಿ", "ଓଡ଼ିଆରେ").
LANG_WORDS: dict[str, str] = {}
for _code, _ws in [
    ("hi", ("hindi", "हिंदी", "हिन्दी", "ହିନ୍ଦୀ", "హిందీ", "హిందీలో", "ಹಿಂದಿ", "ಹಿಂದಿಯಲ್ಲಿ")),
    ("od", ("odia", "oriya", "odiya", "ओड़िया", "ओडिया", "उड़िया", "उड़िया", "ଓଡ଼ିଆ", "ଓଡିଆ", "ఒడియా", "ఒరియా", "ಒಡಿಯಾ",
            "ಒರಿಯಾ")),
    ("te", ("telugu", "तेलुगु", "तेलुगू", "तेलगु", "ତେଲୁଗୁ", "తెలుగు", "ತೆಲುಗು")),
    ("kn", ("kannada", "कन्नड़", "कन्नड", "कन्नडा", "କନ୍ନଡ", "కన్నడ", "ಕನ್ನಡ")),
]:
    for _w in _ws:
        LANG_WORDS[key(_w)] = _code
LANG_IN = K("mein", "me", "main", "में", "मे", "lo", "alli", "re", "in", "ରେ", "లో", "ಅಲ್ಲಿ", "ನಲ್ಲಿ")
LANG_VERBS = K(
    "bolo", "boliye", "bolie", "bolna", "baat", "karo", "kijiye", "speak", "talk", "switch", "please", "change",
    "बोलो", "बोलिए", "बोलिये", "बोलें", "बात", "बोलना", "matladandi", "matladu", "maatadi", "mathadi", "kuhantu",
    "మాట్లాడండి", "మాట్లాడు", "మాట్లాడదాం", "చెప్పండి", "ಮಾತಾಡಿ", "ಮಾತನಾಡಿ", "ಹೇಳಿ", "ಬೇಕು", "କୁହନ୍ତୁ", "କଥା", "କହନ୍ତୁ",
)

for _f, _words in (("names", NAME_WORDS | set(RELATIONS)), ("job_card", JOB_CARD_ANCHOR | CARD_WORDS),
                   ("village", VILLAGE_WORDS), ("start_date", DATE_WORDS | set(MONTHS) | set(WEEKDAYS)),
                   ("days", DAY_UNIT_WORDS)):
    FIELD_MENTIONS[_f] |= _words

# ---------------------------------------------------------------- v1.5.0: confusion, "say again", mixed answers
# "I didn't understand" / "I don't know" are never a "no": the question is asked again in simpler words, and a
# second time hands the caller to a helper. Whole phrases only, so "नहीं, समझ गया" (no, I understood) stays a no.
CONFUSED_PHRASES = [tuple(key(w) for w in p) for p in [
    ("समझ", "नहीं"), ("समझ", "नही"), ("समझ", "में", "नहीं"), ("समझ", "मे", "नहीं"), ("नहीं", "समझा"),
    ("नहीं", "समझी"), ("नहीं", "समझे"), ("नही", "समझा"), ("नही", "समझी"), ("समझा", "नहीं"), ("समझी", "नहीं"),
    ("समझे", "नहीं"), ("पता", "नहीं"), ("पता", "नही"), ("नहीं", "पता"), ("नही", "पता"), ("मालूम", "नहीं"),
    ("नहीं", "मालूम"), ("क्या", "मतलब"), ("मतलब", "क्या"), ("बुझाइल", "ना"), ("ना", "बुझाइल"), ("ना", "बुझनी"),
    ("ना", "बुझाता"), ("पता", "ना"), ("ना", "पता"), ("बुझा", "ना"),
    ("samajh", "nahi"), ("samajh", "nahin"), ("samajh", "nai"), ("samjh", "nahi"), ("samaj", "nahi"),
    ("samajh", "me", "nahi"), ("samajh", "mein", "nahi"), ("nahi", "samjha"), ("nahi", "samjhi"),
    ("nahi", "samjhe"), ("samjha", "nahi"), ("samjhi", "nahi"), ("samjhe", "nahi"), ("pata", "nahi"),
    ("pata", "nahin"), ("pata", "nai"), ("nahi", "pata"), ("maloom", "nahi"), ("malum", "nahi"),
    ("kya", "matlab"), ("pata", "na"), ("bujhail", "na"),
    ("dont", "know"), ("don", "t", "know"), ("do", "not", "know"), ("didnt", "understand"),
    ("didn", "t", "understand"), ("not", "understand"), ("not", "clear"), ("no", "idea"),
    ("not", "sure"), ("याद", "नहीं"), ("याद", "नही"), ("नहीं", "याद"),
    ("yaad", "nahi"), ("yaad", "nahin"), ("yaad", "nai"), ("nahi", "yaad"), ("yad", "nahi"),
    ("అర్థం", "కాలేదు"), ("అర్ధం", "కాలేదు"), ("అర్థం", "కాలే"), ("అర్థంకాలేదు",), ("అర్ధంకాలేదు",),
    ("అర్థం", "కావడం", "లేదు"), ("తెలియదు",), ("తెలీదు",), ("తెలియదండి",), ("తెలీదండి",), ("తెలియలేదు",),
    ("ಅರ್ಥ", "ಆಗಲಿಲ್ಲ"), ("ಅರ್ಥ", "ಆಗಿಲ್ಲ"), ("ಅರ್ಥ", "ಆಗ್ಲಿಲ್ಲ"), ("ಅರ್ಥವಾಗಲಿಲ್ಲ",), ("ಅರ್ಥವಾಗಿಲ್ಲ",),
    ("ಗೊತ್ತಿಲ್ಲ",), ("ಗೊತ್ತಿಲ್ಲಾ",), ("ಗೊತ್ತಾಗಲಿಲ್ಲ",), ("ಗೊತ್ತಾಗಿಲ್ಲ",), ("ಗೊತ್ತಿಲ್ರೀ",),
    ("ବୁଝିପାରିଲି", "ନାହିଁ"), ("ବୁଝି", "ପାରିଲି", "ନାହିଁ"), ("ବୁଝିଲି", "ନାହିଁ"), ("ବୁଝିପାରିଲିନି",),
    ("ବୁଝିଲିନି",), ("ବୁଝିପାରୁନି",), ("ଜାଣିନି",), ("ଜାଣେନା",), ("ଜାଣି", "ନାହିଁ"), ("ଜାଣିନାହିଁ",), ("ଜାଣେ", "ନାହିଁ"),
]]
# "Say that again": the question is repeated, and it doesn't count as a failed answer (twice per question).
REPEAT_PHRASES = [tuple(key(w) for w in p) for p in [
    ("फिर", "से"), ("फिरसे",), ("दोबारा",), ("दुबारा",), ("एक", "बार", "और"), ("एक", "बार", "फिर"),
    ("फिर", "बोलिए"), ("फिर", "बोलो"), ("धीरे",), ("धीमे",), ("क्या", "बोले"), ("क्या", "बोला"), ("क्या", "कहा"),
    ("क्या", "बोलीं"), ("phir", "se"), ("fir", "se"), ("phirse",), ("dobara",), ("dubara",), ("ek", "baar", "aur"),
    ("dheere",), ("dhire",), ("kya", "bole"), ("kya", "bola"), ("kya", "kaha"), ("repeat",), ("again",),
    ("pardon",), ("మళ్ళీ",), ("మళ్లీ",), ("మరోసారి",), ("ఇంకోసారి",), ("మెల్లగా",), ("ఏమన్నారు",), ("ಮತ್ತೆ",),
    ("ಮತ್ತೊಮ್ಮೆ",), ("ಇನ್ನೊಮ್ಮೆ",), ("ನಿಧಾನವಾಗಿ",), ("ನಿಧಾನ",), ("ಏನಂದ್ರಿ",), ("ಏನು", "ಹೇಳಿದ್ರಿ"), ("ପୁଣି",),
    ("ପୁଣିଥରେ",), ("ଆଉ", "ଥରେ"), ("ଆଉଥରେ",), ("ଧୀରେ",), ("କଣ", "କହିଲେ"),
]]
# A bare "what?" / "huh?" said alone is also a request to hear the question again.
REPEAT_ALONE = K("क्या", "हैं", "kya", "what", "huh", "sorry", "ఏమిటి", "ఏంటి", "ఏమి", "ಏನು", "ಏನ್", "କଣ", "କଅଣ")
# Verbs of saying that make "phir se" a request to repeat even in a longer sentence ("phir se boliye na").
SAY_VERBS = K("बोलिए", "बोलिये", "बोलो", "बोलें", "बोल", "कहिए", "कहिये", "कहो", "बताइए", "बताइये", "बताओ", "सुनाइए",
              "boliye", "bolie", "bolo", "bol", "kahiye", "kaho", "bataiye", "batao", "say", "tell", "speak",
              "చెప్పండి", "చెప్పు", "చెప్తారా", "ಹೇಳಿ", "ಹೇಳು", "ಹೇಳ್ರಿ", "କୁହନ୍ତୁ", "କୁହ", "କହନ୍ତୁ")

# The check-in's "did you get work?" can be answered about the work and the wages at once:
# "काम मिला पर पैसा नहीं मिला" (work came, the wages didn't) is a yes for work and a no for wages.
WORK_WORDS = K("काम", "kaam", "work", "పని", "పనులు", "ಕೆಲಸ", "ಕೆಲ್ಸ", "କାମ")
MONEY_WORDS = K("पैसा", "पैसे", "पइसा", "पईसा", "मजदूरी", "मज़दूरी", "मजूरी", "मजुरी", "भुगतान", "पेमेंट", "पगार",
                "तनख्वाह", "paisa", "paise", "paisaa", "paiso", "mazdoori", "majdoori", "majduri", "majoori",
                "mazduri", "payment", "wage", "wages", "money", "pagar", "డబ్బు", "డబ్బులు", "కూలి", "కూలీ", "జీతం",
                "వేతనం", "పేమెంట్", "ಹಣ", "ದುಡ್ಡು", "ಕೂಲಿ", "ಸಂಬಳ", "ವೇತನ", "ಪೇಮೆಂಟ್", "ଟଙ୍କା", "ପଇସା", "ମଜୁରି",
                "ମଜୁରୀ", "ପେମେଣ୍ଟ")
# "मिला" (got it) is a yes to "did you get work / wages?"; the no forms are listed for Odia, where "not" is glued on.
YES_STRONG |= K("मिला", "मिली", "mila", "mili", "ମିଳିଲା", "ମିଳିଛି", "ପାଇଲି", "ପାଇଛି", "ଆସିଲା")
NO_WORDS |= K("ମିଳିନି", "ମିଳିନାହିଁ", "ପାଇନି", "ପାଇନାହିଁ", "ଆସିନି", "ଆସିନାହିଁ", "ହେଲାନି", "ହୋଇନି")
GOT_PHRASES = [tuple(key(w) for w in p) for p in [
    ("मिल", "गया"), ("मिल", "गई"), ("मिल", "गयी"), ("mil", "gaya"), ("mil", "gayi"), ("mil", "gai")]]
# English tens as Hindi speech-to-text writes them, so "बटा थर्टी वन" is /31 ("thirty" + "one").
TENS.update({key(w): v for w, v in [("ट्वेंटी", 20), ("थर्टी", 30), ("फोर्टी", 40), ("फ़ोर्टी", 40), ("फिफ्टी", 50),
                                     ("फ़िफ़्टी", 50), ("सिक्सटी", 60), ("सेवेंटी", 70), ("सेवनटी", 70), ("एटी", 80),
                                     ("नाइंटी", 90), ("नाइनटी", 90)]})

# v1.6.0: "the panchayat refused / didn't take the application / gave no dated receipt" at a check-in.
# A refusal word with the application (or whoever refused) named, or the application / receipt / stamp with a
# "didn't take / didn't give" verb right after it. "काम देने से मना" (refused work) is a no-work answer, not this.
APP_OBJECT = K("आवेदन", "अर्जी", "अरजी", "फॉर्म", "फार्म", "एप्लीकेशन", "एप्लिकेशन", "पावती", "पर्ची", "रसीद",
               "मोहर", "मुहर", "ठप्पा", "स्टाम्प", "स्टांप", "application", "aavedan", "avedan", "aawedan", "arji",
               "arzi", "form", "paavati", "pavati", "parchi", "rasid", "raseed", "receipt", "mohar", "muhar", "thappa",
               "stamp", "దరఖాస్తు", "దరఖాస్తును", "అర్జీ", "అర్జీని", "ఫారం", "ఫారమ్", "అప్లికేషన్", "రసీదు", "రశీదు",
               "ముద్ర", "స్టాంప్", "ಅರ್ಜಿ", "ಅರ್ಜಿಯನ್ನು", "ಫಾರ್ಮ್", "ಅಪ್ಲಿಕೇಶನ್", "ರಸೀದಿ", "ರಶೀದಿ", "ಮುದ್ರೆ",
               "ಸ್ಟ್ಯಾಂಪ್", "ଆବେଦନ", "ଦରଖାସ୍ତ", "ଫର୍ମ", "ରସିଦ", "ମୋହର", "ଷ୍ଟାମ୍ପ")
AUTHORITY = K("पंचायत", "मुखिया", "सचिव", "सेवक", "सरपंच", "प्रधान", "पंचायतवाले", "panchayat", "mukhiya",
              "sachiv", "sevak", "sarpanch", "pradhan", "పంచాయతీ", "పంచాయతీలో", "పంచాయతీ వాళ్ళు", "సర్పంచ్",
              "కార్యదర్శి", "ಪಂಚಾಯತ್", "ಪಂಚಾಯಿತಿ", "ಪಂಚಾಯ್ತಿ", "ಪಿಡಿಒ", "ಅಧ್ಯಕ್ಷರು", "ପଞ୍ଚାୟତ", "ସରପଞ୍ଚ", "ସଚିବ")
REFUSE_WORDS = K("मना", "इनकार", "इंकार", "इन्कार", "inkar", "inkaar", "mana", "refused", "refuse", "rejected",
                 "నిరాకరించారు", "నిరాకరించాడు", "నిరాకరించింది", "నిరాకరించారండి", "కాదన్నారు",
                 "ನಿರಾಕರಿಸಿದರು", "ನಿರಾಕರಿಸಿದ", "ನಿರಾಕರಿಸಿದ್ರು", "ಒಪ್ಪಲಿಲ್ಲ", "ମନା", "ଅସ୍ୱୀକାର")
# Hindi / Odia "took / gave / got / put" (with a "not" next to it); Telugu, Kannada and Odia forms with "not" glued on
TAKE_VERBS = K("लिया", "ली", "लिए", "लिये", "लेते", "लेता", "दी", "दिया", "दिए", "दिये", "देते", "मिली", "मिला",
               "लगाई", "लगाया", "लगाए", "लगी", "liya", "li", "liye", "di", "diya", "diye", "mili", "mila", "lagayi",
               "lagaya", "lagai", "ନେଲେ", "ନେଲା", "ଦେଲେ", "ଦେଲା", "ମିଳିଲା", "ଲଗାଇଲେ", "took", "gave", "give", "take")
NOT_WORDS = K("नहीं", "नही", "ना", "न", "nahi", "nahin", "nai", "na", "not", "ନାହିଁ", "ନାହିଂ", "ନାହି")
NEG_TAKE = K("తీసుకోలేదు", "తీసుకోలేదండి", "తీసుకోవట్లేదు", "తీసుకోరు", "ఇవ్వలేదు", "ఇవ్వలేదండి", "వేయలేదు",
             "వెయ్యలేదు", "పెట్టలేదు", "అందలేదు", "ತೆಗೆದುಕೊಳ್ಳಲಿಲ್ಲ", "ತಗೊಳ್ಳಲಿಲ್ಲ", "ತೊಗೊಳ್ಳಲಿಲ್ಲ", "ಸ್ವೀಕರಿಸಲಿಲ್ಲ",
             "ಕೊಡಲಿಲ್ಲ", "ಹಾಕಲಿಲ್ಲ", "ಸಿಗಲಿಲ್ಲ", "ନେଲେନି", "ଦେଲେନି", "ନେଇନାହାନ୍ତି", "ଦେଇନାହାନ୍ତି", "ମିଳିନି",
             "ମିଳିନାହିଁ", "ନେଲାନି", "ଦେଲାନି")

# v1.6.0 item 7: "my job card is with the mukhiya": "कार्ड मुखिया जी के पास है", "mukhiya ne rakh liya",
# "కార్డు సర్పంచ్ దగ్గర ఉంది", "ಕಾರ್ಡ್ ಪಂಚಾಯಿತಿಯಲ್ಲಿ ಇದೆ", "କାର୍ଡ ସରପଞ୍ଚଙ୍କ ପାଖରେ ଅଛି". Who holds it, by role (the
# head of the panchayat, the panchayat, its staff, or someone else such as a mate or contractor) ...
HOLDER_ROLE: dict[str, str] = {}
for _role, _words in (
        ("head", ("मुखिया", "मुखियाजी", "सरपंच", "प्रधान", "mukhiya", "mukhia", "mukhiyaji", "sarpanch", "pradhan",
                  "సర్పంచ్", "సర్పంచి", "సర్పంచు", "ಅಧ್ಯಕ್ಷರು", "ಅಧ್ಯಕ್ಷ", "ಅಧ್ಯಕ್ಷರ", "ಅಧ್ಯಕ್ಷರಿಗೆ", "ସରପଞ୍ଚ",
                  "ସରପଞ୍ଚଙ୍କ", "ସରପଞ୍ଚଙ୍କୁ", "ମୁଖିଆ", "ମୁଖିଆଙ୍କ")),
        ("panchayat", ("पंचायत", "पंचायतवाले", "panchayat", "పంచాయతీ", "పంచాయితీ", "ಪಂಚಾಯತ್", "ಪಂಚಾಯಿತಿ", "ಪಂಚಾಯ್ತಿ",
                       "ಪಂಚಾಯಿತಿಯಲ್ಲಿ", "ପଞ୍ଚାୟତ")),
        ("staff", ("सचिव", "सेवक", "sachiv", "sevak", "కార్యదర్శి", "ಪಿಡಿಒ", "ಕಾರ್ಯದರ್ಶಿ", "ସଚିବ", "ସେବକ")),
        ("other", ("ठेकेदार", "मेट", "दलाल", "बिचौलिया", "thekedar", "thekedaar", "contractor", "dalal", "కాంట్రాక్టర్",
                   "మేట్", "మేస్త్రి", "మేస్త్రీ", "ಗುತ್ತಿಗೆದಾರ", "ಕಾಂಟ್ರಾಕ್ಟರ್", "ಮೇಟ್", "ଠିକାଦାର", "ମେଟ", "ମେଟ୍", "ଦଲାଲ"))):
    for _w in _words:
        HOLDER_ROLE[key(_w)] = _role
# ... and the words that say it is with them: "के पास", "దగ్గర", "ಬಳಿ", "ପାଖରେ" (negated right after: "पास नहीं") ...
HELD_AT = K("पास", "paas", "pass", "pas", "with", "వద్ద", "దగ్గర", "దగ్గరే", "దగ్గరా", "ಹತ್ತಿರ", "ಹತ್ರ", "ಬಳಿ", "ಬಳಿಯೇ",
            "ପାଖରେ", "ପାଖେ", "ପାଖରେହିଁ")
# ... or that they kept / took / were given it ("रख लिया", "జమా", "తీసుకున్నారు", "ಇಟ್ಟುಕೊಂಡಿದ್ದಾರೆ", "ରଖିଛନ୍ତି") ...
HELD_VERBS = K("रख", "रखा", "रखी", "रखे", "रखवा", "रखवाया", "रखवाई", "जमा", "दबा", "दबाया", "दबाकर", "ले", "rakh",
               "rakha", "rakhi", "rakhe", "rakhwa", "rakhwaya", "jama", "daba", "dabaya", "le", "kept", "took", "taken",
               "keeps", "ఉంచుకున్నారు", "ఉంచుకున్నాడు", "పెట్టుకున్నారు", "పెట్టుకున్నాడు", "తీసుకున్నారు",
               "తీసుకున్నాడు", "తీసుకెళ్లారు", "ఇచ్చాను", "ఇచ్చాం", "ఇచ్చాము", "ಇಟ್ಟುಕೊಂಡಿದ್ದಾರೆ",
               "ಇಟ್ಕೊಂಡಿದ್ದಾರೆ", "ಇಟ್ಟುಕೊಂಡಿದ್ದಾನೆ", "ತಗೊಂಡಿದ್ದಾರೆ", "ತೆಗೆದುಕೊಂಡಿದ್ದಾರೆ", "ತಗೊಂಡ್ರು", "ಕೊಟ್ಟಿದ್ದೇನೆ",
               "ಕೊಟ್ಟೆ", "ରଖିଛନ୍ତି", "ରଖିଛି", "ରଖିଦେଇଛନ୍ତି", "ରଖିଲେ", "ନେଇଛନ୍ତି", "ନେଇଗଲେ", "ଜମା")
# ... or that it sits in the panchayat ("पंचायत में है", "పంచాయతీలో ఉంది", "ಪಂಚಾಯಿತಿಯಲ್ಲಿ ಇದೆ", "ପଞ୍ଚାୟତରେ ଅଛି") ...
IN_WORDS = K("में", "mein", "me", "mai", "andar")
IS_WORDS = K("है", "हैं", "hai", "hain", "ఉంది", "ఉన్నది", "ఉన్నాయి", "ಇದೆ", "ಐತೆ", "ಇವೆ", "ଅଛି", "ଅଛନ୍ତି", "ପଡ଼ିଛି")
# ... or that they won't give it back ("मुखिया ने कार्ड नहीं दिया", "वापस नहीं किया", "సర్పంచ్ కార్డు ఇవ్వలేదు").
RETURN_VERBS = K("वापस", "लौटाया", "लौटाई", "लौटा", "लौटाते", "wapas", "vapas", "lautaya", "lautai", "return", "returned",
                 "give", "gave")
HELD_NOT = K("नहीं", "नही", "nahi", "nahin", "not", "ନାହିଁ", "ନାହିଂ", "లేదు", "లేవు", "ಇಲ್ಲ")
CARD_WORDS |= K("కార్డును", "కార్డుని", "ಕಾರ್ಡನ್ನು", "ಕಾರ್ಡ್‌ನ್ನು", "जॉबकार्ड", "jobcard")
