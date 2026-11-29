"""Everything the agent says, in Hindi (Devanagari, spoken), romanised Hindi and English
(subtitles for helpers/judges) and Odia. `text` is shown, `speak` is sent to the voice
(numbers and receipt IDs are spelled out so they are read digit by digit).

Odia lines were drafted for this prototype and should be reviewed by a native speaker
before a field pilot.
"""
from __future__ import annotations

from datetime import date

from .nlu.translit import is_latin, to_roman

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
        "hi": "अभी यह सेवा हिंदी और ओड़िया में है। मदद के लिए यूनियन से संपर्क करें: {union_phone}।",
        "roman": "Abhi yeh seva Hindi aur Odia mein hai. Madad ke liye union se sampark karein: {union_phone}.",
        "en": "Right now this service works in Hindi and Odia. For help, contact the union: {union_phone}.",
        "od": "ଏବେ ଏହି ସେବା ହିନ୍ଦୀ ଓ ଓଡ଼ିଆରେ ଅଛି। ସାହାଯ୍ୟ ପାଇଁ ସଂଘ ସହ ଯୋଗାଯୋଗ କରନ୍ତୁ: {union_phone}।",
    },
    "sensitive": {
        "hi": "कृपया ओटीपी, पिन या बैंक की जानकारी न बताइए। हम यह कभी नहीं माँगते।",
        "roman": "Kripya OTP, PIN ya bank ki jaankari na bataiye. Hum yeh kabhi nahi maangte.",
        "en": "Please don't share any OTP, PIN or bank details. We never ask for these.",
        "od": "ଦୟାକରି ଓଟିପି, ପିନ୍ କିମ୍ବା ବ୍ୟାଙ୍କ ତଥ୍ୟ କୁହନ୍ତୁ ନାହିଁ। ଆମେ ଏହା କେବେ ମାଗୁନାହୁଁ।",
    },
    "data_deleted": {
        "hi": "आपका सारा डेटा हटा दिया गया है। नमस्ते।", "roman": "Aapka saara data hata diya gaya hai. Namaste.",
        "en": "All your data has been deleted. Goodbye.", "od": "ଆପଣଙ୍କ ସମସ୍ତ ତଥ୍ୟ ହଟାଇ ଦିଆଗଲା। ନମସ୍କାର।",
    },
    "lang_switched": {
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
    "checkin_no_due": {
        "hi": "आपको बेरोज़गारी भत्ता मिल सकता है। भत्ते का आवेदन तैयार कर दिया गया है। मदद के लिए यूनियन {union_phone} "
              "या ब्लॉक ऑफ़िस {block_phone} पर बात करें।",
        "roman": "Aapko berozgari bhatta mil sakta hai. Bhatte ka aavedan taiyaar kar diya gaya hai. Madad ke liye "
                 "union {union_phone} ya block office {block_phone} par baat karein.",
        "en": "You may be eligible for an unemployment allowance. An allowance application has been drafted. For "
              "help, contact the union at {union_phone} or the block office at {block_phone}.",
        "od": "ଆପଣ ବେକାରୀ ଭତ୍ତା ପାଇପାରନ୍ତି। ଭତ୍ତା ପାଇଁ ଆବେଦନ ପ୍ରସ୍ତୁତ କରାଯାଇଛି। ସାହାଯ୍ୟ ପାଇଁ ସଂଘ {union_phone} କିମ୍ବା "
              "ବ୍ଲକ୍ ଅଫିସ୍ {block_phone} ସହ କଥା ହୁଅନ୍ତୁ।",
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


def slot(hi, roman=None, en=None, od=None, hi_speak=None, od_speak=None) -> dict:
    return {"hi": hi, "roman": roman if roman is not None else hi, "en": en if en is not None else hi,
            "od": od if od is not None else hi, "hi_speak": hi_speak, "od_speak": od_speak}


def render(key: str, lang: str, **slots) -> dict:
    tpl = T[key]
    lang = lang if lang in ("hi", "od") else "hi"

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

    return slot(join(ns, "और"), roman=join([roman_name(n) for n in ns], "aur"),
                en=join([roman_name(n) for n in ns], "and"), od=join(ns, "ଓ"))


def village_slot(village: str) -> dict:
    return slot(village, roman=roman_name(village), en=roman_name(village), od=village)


def date_slot(d: date, with_year: bool = False) -> dict:
    y = f" {d.year}" if with_year else ""
    return slot(f"{d.day} {HI_MONTHS[d.month - 1]}{y}", roman=f"{d.day} {EN_MONTHS[d.month - 1]}{y}",
                en=f"{d.day} {EN_MONTHS[d.month - 1]}{y}", od=f"{d.day} {OD_MONTHS[d.month - 1]}{y}")


def weekday_slot(d: date) -> dict:
    w = d.weekday()
    return slot(HI_WEEKDAYS[w], roman=ROMAN_WEEKDAYS[w], en=EN_WEEKDAYS[w], od=OD_WEEKDAYS[w])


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


def job_card_slot(jc: str | None, photo: bool = False) -> dict:
    if not jc:
        if photo:
            return slot("फ़ोटो से जाँचा जाएगा", roman="photo se jaancha jayega", en="to be checked from the photo",
                        od="ଫଟୋରୁ ଯାଞ୍ଚ କରାଯିବ")
        return slot("—")
    groups = job_card_groups(jc)
    hi_speak = "। ".join(_spell(g, HI_DIGITS, HI_LETTERS, "स्लैश") for g in groups)
    od_speak = "। ".join(_spell(g, OD_DIGITS, OD_LETTERS, "ସ୍ଲାସ୍") for g in groups)
    return slot(jc, roman=jc, en=jc, od=jc, hi_speak=hi_speak, od_speak=od_speak)


def receipt_slot(rid: str) -> dict:
    prefix, _, num = (rid or "").partition("-")

    def spoken(letters: dict, digits: list[str]) -> str:
        a = " ".join(letters.get(c, c) for c in prefix)
        b = " ".join(digits[int(c)] for c in num if c.isdigit())
        return f"{a}, {b}" if b else a

    return slot(rid, hi_speak=spoken(HI_LETTERS, HI_DIGITS), od_speak=spoken(OD_LETTERS, OD_DIGITS))


def phone_slot(phone: str) -> dict:
    digits_spaced = ", ".join(" ".join(part) for part in phone.replace("+", "").split())
    return slot(phone, hi_speak=digits_spaced, od_speak=digits_spaced)


def days_slot(n: int) -> dict:
    return slot(str(n))


def field_value_slot(field: str, f: dict) -> dict:
    """Spoken form of a single field for 'ठीक है, ... । सही है?'"""
    if field == "names":
        return names_slot(f["names"])
    if field == "village":
        v = village_slot(f["village"])
        return slot(f"गाँव {v['hi']}", roman=f"gaon {v['roman']}", en=f"village {v['en']}", od=f"ଗାଁ {v['od']}")
    if field == "start_date":
        d = f["start_date"]
        ds, ws = date_slot(d), weekday_slot(d)
        return slot(f"{ds['hi']}, {ws['hi']}, से", roman=f"{ds['roman']}, {ws['roman']}, se",
                    en=f"from {ws['en']}, {ds['en']}", od=f"{ds['od']}, {ws['od']} ରୁ")
    if field == "days":
        n = f["days"]
        return slot(f"{n} दिन", roman=f"{n} din", en=f"{n} days", od=f"{n} ଦିନ")
    if field == "job_card":
        j = job_card_slot(f.get("job_card"), bool(f.get("job_card_photo")))
        return slot(f"जॉब कार्ड {j['hi']}", roman=f"job card {j['roman']}", en=f"job card {j['en']}",
                    od=f"ଜବ୍ କାର୍ଡ {j['od']}",
                    hi_speak=f"जॉब कार्ड {j['hi_speak'] or j['hi']}", od_speak=f"ଜବ୍ କାର୍ଡ {j['od_speak'] or j['od']}")
    return slot("")


def join_slots(slots: list[dict]) -> dict:
    out = {}
    for variant in ("hi", "roman", "en", "od"):
        out[variant] = ", ".join(s[variant] for s in slots)
    for variant in ("hi_speak", "od_speak"):
        out[variant] = ", ".join((s.get(variant) or s[variant.split("_")[0]]) for s in slots)
    return out


def sms_text(key: str, lang: str, **kw) -> dict:
    t = SMS[key]
    return {"text": t["od" if lang == "od" else "hi"].format(**kw), "en": t["en"].format(**kw)}
