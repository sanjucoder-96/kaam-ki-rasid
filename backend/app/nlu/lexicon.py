"""Word lists for Hindi (Devanagari + romanised), Bhojpuri/Magahi/Maithili variants,
English loanwords and Odia. Every entry is stored in normalised `key()` form."""
from __future__ import annotations

from .normalize import key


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

DELETE_OBJECT = K("data", "डेटा", "डाटा", "जानकारी", "jankari", "jaankari", "रिकॉर्डिंग", "recording", "ଡାଟା",
                  "ତଥ୍ୟ")
DELETE_VERB = K("hatao", "hata", "hatado", "hataiye", "hataen", "delete", "mitao", "mita", "हटाओ", "हटा",
                "हटाइए", "हटाएं", "हटाएँ", "मिटाओ", "मिटा", "डिलीट", "ହଟାନ୍ତୁ", "ହଟାଅ", "ଡିଲିଟ")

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
STATE_CODES = {"BH": "Bihar", "BR": "Bihar", "JH": "Jharkhand", "OR": "Odisha", "OD": "Odisha"}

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
