"""Drafted letters for the Act's later clocks: the complaint, the district-level escalation, the appeal and the
wage-delay claim. Each is marked as a draft for the union (or a lawyer) to check, quotes only the receipt's
stored fields and dates, and cites the rule behind every deadline. No letter promises money."""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from . import prompts as P
from . import rules
from .lang import BY_CODE as _MORE
from .pdfgen import (INK, LINE, MUTED, SEAL_H, L, _boxes, _date_text, _Doc, _dt_text, _names_text, _one_at_a_time,
                     _seal_strip, _state_text)

FILE = {"grievance": "shikayat", "escalation": "zila-shikayat", "appeal": "appeal", "wages": "mazdoori-dava"}
KINDS = tuple(FILE)

T = {
    "hi": {
        "draft": "मसौदा — भेजने से पहले यूनियन या किसी जानकार से जाँच करवाएँ · DRAFT, check before sending",
        "demo": "डेमो: यह चिट्ठी {date} की तारीख़ मानकर बनाई गई है (असल तारीख़ नहीं)।",
        "via": "द्वारा: {union}",
        "date": "तारीख़: {date}",
        "requests": "अनुरोध",
        "law": "क़ानून क्या कहता है (VB-G RAM G अधिनियम, 2025; शिकायत निवारण नियम, 2026)",
        "sign": "शिकायतकर्ता के हस्ताक्षर / अँगूठे का निशान",
        "ack": "पावती: पंजीकरण नंबर, तारीख़ और मोहर",
        "receipt_row": "{rid}, दर्ज {recorded}",
        "rows": {"receipt": "माँग की रसीद", "filed": "शिकायत दी गई", "reg_no": "पंजीकरण नंबर",
                 "enquiry_by": "जाँच की आख़िरी तारीख़ (7 कामकाजी दिन)", "resolve_by": "हल की आख़िरी तारीख़ (15 दिन)",
                 "checks": "जाँच कॉल", "order_on": "आदेश की तारीख़", "appeal_by": "अपील की आख़िरी तारीख़ (45 दिन)",
                 "worked": "काम के दिन", "rate": "मज़दूरी दर", "unpaid": "बकाया मज़दूरी (अनुमान)",
                 "closed": "मस्टर रोल बंद", "wages_due": "मज़दूरी की आख़िरी तारीख़",
                 "late": "16वें दिन के बाद देरी", "comp": "मुआवज़ा अब तक (अनुमान)"},
        "no_work_on": "{t}: काम नहीं मिला",
        "not_given": "____ (यूनियन भरे)",
        "reg_part": " (पंजीकरण नंबर {reg_no})",
        "rate_val": "{rate} रुपये/दिन (अधिसूचना 30 जून 2026 से; जाँच लें)",
        "money": "{amount} रुपये",
        "comp_val": "{amount} रुपये ({days} दिन × {per_day} रुपये/दिन)",
        "days_val": "{n} दिन",
        "estimated": " (अनुमानित तारीख़)",
        "footer": "यह मसौदा 'काम की रसीद' प्रोटोटाइप से बना है।",
        "annex": "संलग्न (रसीद {rid}): क़ानून क्या कहता है, और मूल रसीद की जाँच",
        "grievance": {
            "to": "सेवा में,\nप्रखंड कार्यक्रम पदाधिकारी (कार्यक्रम अधिकारी)",
            "title": "शिकायत: माँग के 15 दिन में काम नहीं मिला",
            "subject": "विषय: रसीद {rid} की काम की माँग पर तय समय में काम न मिलना और बेरोज़गारी भत्ता",
            "body": "हमने {recorded} को रोज़गार गारंटी के तहत काम की माँग दर्ज की थी (रसीद नंबर {rid})। {due} तक हमें काम "
                    "नहीं मिला।{checkin}",
            "checkin": " {t} की जाँच कॉल में भी हमने बताया कि काम नहीं मिला।",
            "requests": ["हमें जल्द से जल्द काम दिया जाए।",
                         "धारा 11 के तहत बेरोज़गारी भत्ता दिया जाए। यह देय होने के 15 दिन के अंदर, यानी {allowance_by} तक, "
                         "दिया जाना चाहिए।",
                         "इस शिकायत की पावती पंजीकरण नंबर और तारीख़ के साथ दी जाए।",
                         "जाँच और निपटारा सात कामकाजी दिनों में ({enquiry_by} तक) और हल पंद्रह दिनों में ({resolve_by} तक) "
                         "हो।"],
            "law": ["अनुसूची II, पैरा 2: हर माँग दर्ज हो और तारीख़ वाली रसीद मिले; माँग मौखिक भी हो सकती है।",
                    "धारा 11(1), 11(2): 15 दिन में (या माँगी गई तारीख़ से) काम न मिले तो बेरोज़गारी भत्ता; पहले 30 दिन "
                    "मज़दूरी दर का कम से कम एक-चौथाई, उसके बाद कम से कम आधा। धारा 11(5): भत्ता देय होने के 15 दिन में।",
                    "अनुसूची II, पैरा 11; अनुसूची I, पैरा 28(c), (d), (l): शिकायत मौखिक या लिखित; जाँच 7 कामकाजी दिन में, "
                    "हल 15 दिन में, नहीं तो अपने-आप ऊपर के स्तर पर।"],
        },
        "escalation": {
            "to": "सेवा में,\nज़िला कार्यक्रम समन्वयक",
            "cc": "प्रतिलिपि: ज़िला लोकपाल",
            "title": "15 दिन में हल नहीं हुई शिकायत: ज़िला स्तर पर",
            "subject": "विषय: {filed} को दी गई शिकायत{reg_part} का 15 दिन में हल न होना",
            "body": "हमने {recorded} को काम की माँग दर्ज की थी (रसीद नंबर {rid})। {due} तक काम नहीं मिला। {filed} को "
                    "प्रखंड कार्यक्रम पदाधिकारी के पास शिकायत दी गई। {resolve_by} तक, यानी 15 दिन में, न काम मिला न "
                    "बेरोज़गारी भत्ता।",
            "requests": ["अनुसूची I, पैरा 28(l) के अनुसार 15 दिन में हल न हुई शिकायत अपने-आप ऊपर के स्तर पर आती है। कृपया "
                         "इस पर कार्रवाई करें।",
                         "हमें काम और धारा 11 के तहत बेरोज़गारी भत्ता दिलाया जाए।",
                         "इस चिट्ठी की पावती तारीख़ के साथ दी जाए।"],
            "law": ["अनुसूची I, पैरा 28(c), (d): जाँच और निपटारा 7 कामकाजी दिन में, हल 15 दिन में।",
                    "अनुसूची I, पैरा 28(l): 15 दिन में हल न हो तो शिकायत अपने-आप अगले ऊँचे स्तर पर।",
                    "अनुसूची I, पैरा 29: हर ज़िले के लोकपाल शिकायतें सुनते हैं।"],
        },
        "appeal": {
            "to": "सेवा में,\nज़िला कार्यक्रम समन्वयक (अपील)",
            "title": "अपील: {order_on} के आदेश के ख़िलाफ़",
            "subject": "विषय: रसीद {rid} से जुड़ी शिकायत पर {order_on} के आदेश के ख़िलाफ़ अपील",
            "body": "हमने {recorded} को काम की माँग दर्ज की थी (रसीद नंबर {rid}) और {filed} को शिकायत दी थी। उस पर "
                    "{order_on} को आदेश हुआ। हम उस आदेश से संतुष्ट नहीं हैं।",
            "requests": ["आदेश पर दोबारा विचार कर हमें काम और बेरोज़गारी भत्ता दिलाया जाए।",
                         "अपील पर 30 दिन के अंदर फ़ैसला किया जाए।",
                         "अपील के कारण: ______________________________________________"],
            "law": ["अनुसूची I, पैरा 28(i): प्रखंड कार्यक्रम पदाधिकारी के आदेश पर अपील ज़िला कार्यक्रम समन्वयक के पास।",
                    "अनुसूची I, पैरा 28(j), (k): अपील आदेश के 45 दिन के अंदर ({appeal_by} तक); निपटारा 30 दिन में।",
                    "अनुसूची I, पैरा 29: ज़िला लोकपाल के पास भी शिकायत की जा सकती है।"],
            "note": "आदेश की कॉपी साथ लगाएँ।",
        },
        "wages": {
            "to": "सेवा में,\nप्रखंड कार्यक्रम पदाधिकारी (कार्यक्रम अधिकारी)",
            "title": "मज़दूरी में देरी: मुआवज़े का दावा",
            "subject": "विषय: रसीद {rid} के काम की मज़दूरी में देरी और अनुसूची II, पैरा 6(1) के तहत मुआवज़ा",
            "body": "हमें रसीद नंबर {rid} की माँग पर {worked} दिन काम मिला। मस्टर रोल {closed} को बंद हुआ{est}। मज़दूरी "
                    "{wages_due} तक मिलनी चाहिए थी, पर {today} तक नहीं मिली।",
            "requests": ["बकाया मज़दूरी का भुगतान तुरंत किया जाए।",
                         "सोलहवें दिन के बाद ({comp_from} से) हर दिन की देरी के लिए बकाया मज़दूरी का 0.05% मुआवज़ा दिया "
                         "जाए।",
                         "इस चिट्ठी की पावती तारीख़ के साथ दी जाए।"],
            "law": ["अनुसूची II, पैरा 6(1): मज़दूरी मस्टर रोल बंद होने के 15 दिन में; 16वें दिन के बाद हर दिन की देरी पर "
                    "बकाया मज़दूरी का 0.05% मुआवज़ा।"],
            "note": "राशि अनुमान है। मस्टर रोल और अधिसूचित मज़दूरी दर से मिलाएँ।",
        },
    },
    "od": {
        "draft": "ଖସଡ଼ା — ପଠାଇବା ପୂର୍ବରୁ ସଂଘ ବା ଜଣେ ଜାଣିଥିବା ଲୋକଙ୍କ ଦ୍ୱାରା ଯାଞ୍ଚ କରାନ୍ତୁ · DRAFT, check before sending",
        "demo": "ଡେମୋ: ଏହି ଚିଠି {date} ତାରିଖ ଧରି ପ୍ରସ୍ତୁତ (ପ୍ରକୃତ ତାରିଖ ନୁହେଁ)।",
        "via": "ମାଧ୍ୟମରେ: {union}",
        "date": "ତାରିଖ: {date}",
        "requests": "ଅନୁରୋଧ",
        "law": "ଆଇନ କ'ଣ କହେ (VB-G RAM G ଆଇନ, 2025; ଅଭିଯୋଗ ନିବାରଣ ନିୟମ, 2026)",
        "sign": "ଅଭିଯୋଗକାରୀଙ୍କ ଦସ୍ତଖତ / ଆଙ୍ଗୁଠି ଚିହ୍ନ",
        "ack": "ପ୍ରାପ୍ତି: ପଞ୍ଜୀକରଣ ନମ୍ବର, ତାରିଖ ଓ ମୋହର",
        "receipt_row": "{rid}, ରେକର୍ଡ {recorded}",
        "rows": {"receipt": "ମାଗଣି ରସିଦ", "filed": "ଅଭିଯୋଗ ଦାଖଲ", "reg_no": "ପଞ୍ଜୀକରଣ ନମ୍ବର",
                 "enquiry_by": "ଯାଞ୍ଚର ଶେଷ ତାରିଖ (7 କାର୍ଯ୍ୟ ଦିବସ)", "resolve_by": "ସମାଧାନର ଶେଷ ତାରିଖ (15 ଦିନ)",
                 "checks": "ଯାଞ୍ଚ କଲ୍", "order_on": "ଆଦେଶ ତାରିଖ", "appeal_by": "ଆପିଲର ଶେଷ ତାରିଖ (45 ଦିନ)",
                 "worked": "କାମ ଦିନ", "rate": "ମଜୁରି ହାର", "unpaid": "ବାକି ମଜୁରି (ଆନୁମାନିକ)",
                 "closed": "ମଷ୍ଟର ରୋଲ୍ ବନ୍ଦ", "wages_due": "ମଜୁରିର ଶେଷ ତାରିଖ", "late": "16 ଦିନ ପରେ ବିଳମ୍ବ",
                 "comp": "ଏପର୍ଯ୍ୟନ୍ତ କ୍ଷତିପୂରଣ (ଆନୁମାନିକ)"},
        "no_work_on": "{t}: କାମ ମିଳିଲା ନାହିଁ",
        "not_given": "____ (ସଂଘ ପୂରଣ କରିବ)",
        "reg_part": " (ପଞ୍ଜୀକରଣ ନମ୍ବର {reg_no})",
        "rate_val": "{rate} ଟଙ୍କା/ଦିନ (30 ଜୁନ 2026 ବିଜ୍ଞପ୍ତି; ଯାଞ୍ଚ କରନ୍ତୁ)",
        "money": "{amount} ଟଙ୍କା",
        "comp_val": "{amount} ଟଙ୍କା ({days} ଦିନ × {per_day} ଟଙ୍କା/ଦିନ)",
        "days_val": "{n} ଦିନ",
        "estimated": " (ଆନୁମାନିକ ତାରିଖ)",
        "footer": "ଏହି ଖସଡ଼ା 'କାମ କି ରସିଦ' ପ୍ରୋଟୋଟାଇପରୁ ତିଆରି।",
        "annex": "ସଂଲଗ୍ନ (ରସିଦ {rid}): ଆଇନ କ'ଣ କହେ, ଓ ମୂଳ ରସିଦ ଯାଞ୍ଚ",
        "grievance": {
            "to": "ପ୍ରତି,\nବ୍ଲକ କାର୍ଯ୍ୟକ୍ରମ ଅଧିକାରୀ",
            "title": "ଅଭିଯୋଗ: ମାଗଣିର 15 ଦିନରେ କାମ ମିଳିଲା ନାହିଁ",
            "subject": "ବିଷୟ: ରସିଦ {rid} ର କାମ ମାଗଣିରେ ନିର୍ଦ୍ଧାରିତ ସମୟରେ କାମ ନ ମିଳିବା ଓ ବେକାରୀ ଭତ୍ତା",
            "body": "ଆମେ {recorded} ରେ ରୋଜଗାର ଗ୍ୟାରେଣ୍ଟି ଅଧୀନରେ କାମ ମାଗଣି ରେକର୍ଡ କରିଥିଲୁ (ରସିଦ ନମ୍ବର {rid})। {due} ସୁଦ୍ଧା "
                    "ଆମକୁ କାମ ମିଳିଲା ନାହିଁ।{checkin}",
            "checkin": " {t} ର ଯାଞ୍ଚ କଲ୍‌ରେ ମଧ୍ୟ ଆମେ କହିଥିଲୁ ଯେ କାମ ମିଳିନାହିଁ।",
            "requests": ["ଆମକୁ ଶୀଘ୍ର କାମ ଦିଆଯାଉ।",
                         "ଧାରା 11 ଅଧୀନରେ ବେକାରୀ ଭତ୍ତା ଦିଆଯାଉ। ଏହା ଦେୟ ହେବାର 15 ଦିନ ଭିତରେ, ଅର୍ଥାତ୍ {allowance_by} ସୁଦ୍ଧା "
                         "ଦିଆଯିବା କଥା।",
                         "ଏହି ଅଭିଯୋଗର ପ୍ରାପ୍ତି ପଞ୍ଜୀକରଣ ନମ୍ବର ଓ ତାରିଖ ସହ ଦିଆଯାଉ।",
                         "ଯାଞ୍ଚ ଓ ନିଷ୍ପତ୍ତି ସାତ କାର୍ଯ୍ୟ ଦିବସରେ ({enquiry_by} ସୁଦ୍ଧା) ଓ ସମାଧାନ ପନ୍ଦର ଦିନରେ ({resolve_by} ସୁଦ୍ଧା) "
                         "ହେଉ।"],
            "law": ["ଅନୁସୂଚୀ II, ଅନୁଚ୍ଛେଦ 2: ପ୍ରତି ମାଗଣି ରେକର୍ଡ ହେବ ଓ ତାରିଖ ଥିବା ରସିଦ ମିଳିବ; ମାଗଣି ମୌଖିକ ମଧ୍ୟ ହୋଇପାରେ।",
                    "ଧାରା 11(1), 11(2): 15 ଦିନରେ (ବା ମାଗିଥିବା ତାରିଖରୁ) କାମ ନ ମିଳିଲେ ବେକାରୀ ଭତ୍ତା; ପ୍ରଥମ 30 ଦିନ ମଜୁରି "
                    "ହାରର ଅତି କମରେ ଏକ-ଚତୁର୍ଥାଂଶ, ପରେ ଅତି କମରେ ଅଧା। ଧାରା 11(5): ଭତ୍ତା ଦେୟ ହେବାର 15 ଦିନରେ।",
                    "ଅନୁସୂଚୀ II, ଅନୁଚ୍ଛେଦ 11; ଅନୁସୂଚୀ I, ଅନୁଚ୍ଛେଦ 28(c), (d), (l): ଅଭିଯୋଗ ମୌଖିକ ବା ଲିଖିତ; ଯାଞ୍ଚ 7 କାର୍ଯ୍ୟ "
                    "ଦିବସରେ, ସମାଧାନ 15 ଦିନରେ, ନଚେତ୍ ନିଜେ ଉପର ସ୍ତରକୁ।"],
        },
        "escalation": {
            "to": "ପ୍ରତି,\nଜିଲ୍ଲା କାର୍ଯ୍ୟକ୍ରମ ସମନ୍ୱୟକ",
            "cc": "ପ୍ରତିଲିପି: ଜିଲ୍ଲା ଲୋକପାଳ",
            "title": "15 ଦିନରେ ସମାଧାନ ନ ହୋଇଥିବା ଅଭିଯୋଗ: ଜିଲ୍ଲା ସ୍ତରରେ",
            "subject": "ବିଷୟ: {filed} ରେ ଦାଖଲ ଅଭିଯୋଗ{reg_part} ର 15 ଦିନରେ ସମାଧାନ ନ ହେବା",
            "body": "ଆମେ {recorded} ରେ କାମ ମାଗଣି ରେକର୍ଡ କରିଥିଲୁ (ରସିଦ ନମ୍ବର {rid})। {due} ସୁଦ୍ଧା କାମ ମିଳିଲା ନାହିଁ। {filed} "
                    "ରେ ବ୍ଲକ କାର୍ଯ୍ୟକ୍ରମ ଅଧିକାରୀଙ୍କ ପାଖରେ ଅଭିଯୋଗ ଦାଖଲ ହେଲା। {resolve_by} ସୁଦ୍ଧା, ଅର୍ଥାତ୍ 15 ଦିନରେ, କାମ ବା "
                    "ବେକାରୀ ଭତ୍ତା କିଛି ମିଳିଲା ନାହିଁ।",
            "requests": ["ଅନୁସୂଚୀ I, ଅନୁଚ୍ଛେଦ 28(l) ଅନୁସାରେ 15 ଦିନରେ ସମାଧାନ ନ ହୋଇଥିବା ଅଭିଯୋଗ ନିଜେ ଉପର ସ୍ତରକୁ ଆସେ। ଦୟାକରି "
                         "ଏଥିରେ କାର୍ଯ୍ୟାନୁଷ୍ଠାନ ନିଅନ୍ତୁ।",
                         "ଆମକୁ କାମ ଓ ଧାରା 11 ଅଧୀନରେ ବେକାରୀ ଭତ୍ତା ଦିଆଯାଉ।",
                         "ଏହି ଚିଠିର ପ୍ରାପ୍ତି ତାରିଖ ସହ ଦିଆଯାଉ।"],
            "law": ["ଅନୁସୂଚୀ I, ଅନୁଚ୍ଛେଦ 28(c), (d): ଯାଞ୍ଚ ଓ ନିଷ୍ପତ୍ତି 7 କାର୍ଯ୍ୟ ଦିବସରେ, ସମାଧାନ 15 ଦିନରେ।",
                    "ଅନୁସୂଚୀ I, ଅନୁଚ୍ଛେଦ 28(l): 15 ଦିନରେ ସମାଧାନ ନ ହେଲେ ଅଭିଯୋଗ ନିଜେ ପରବର୍ତ୍ତୀ ଉଚ୍ଚ ସ୍ତରକୁ।",
                    "ଅନୁସୂଚୀ I, ଅନୁଚ୍ଛେଦ 29: ପ୍ରତି ଜିଲ୍ଲାର ଲୋକପାଳ ଅଭିଯୋଗ ଶୁଣନ୍ତି।"],
        },
        "appeal": {
            "to": "ପ୍ରତି,\nଜିଲ୍ଲା କାର୍ଯ୍ୟକ୍ରମ ସମନ୍ୱୟକ (ଆପିଲ)",
            "title": "ଆପିଲ: {order_on} ର ଆଦେଶ ବିରୁଦ୍ଧରେ",
            "subject": "ବିଷୟ: ରସିଦ {rid} ସମ୍ବନ୍ଧୀୟ ଅଭିଯୋଗରେ {order_on} ର ଆଦେଶ ବିରୁଦ୍ଧରେ ଆପିଲ",
            "body": "ଆମେ {recorded} ରେ କାମ ମାଗଣି ରେକର୍ଡ କରିଥିଲୁ (ରସିଦ ନମ୍ବର {rid}) ଓ {filed} ରେ ଅଭିଯୋଗ ଦାଖଲ କରିଥିଲୁ। "
                    "ସେଥିରେ {order_on} ରେ ଆଦେଶ ହେଲା। ଆମେ ସେହି ଆଦେଶରେ ସନ୍ତୁଷ୍ଟ ନୁହେଁ।",
            "requests": ["ଆଦେଶ ପୁନର୍ବିଚାର କରି ଆମକୁ କାମ ଓ ବେକାରୀ ଭତ୍ତା ଦିଆଯାଉ।",
                         "ଆପିଲର ନିଷ୍ପତ୍ତି 30 ଦିନ ଭିତରେ ହେଉ।",
                         "ଆପିଲର କାରଣ: ______________________________________________"],
            "law": ["ଅନୁସୂଚୀ I, ଅନୁଚ୍ଛେଦ 28(i): ବ୍ଲକ କାର୍ଯ୍ୟକ୍ରମ ଅଧିକାରୀଙ୍କ ଆଦେଶ ବିରୁଦ୍ଧରେ ଆପିଲ ଜିଲ୍ଲା କାର୍ଯ୍ୟକ୍ରମ ସମନ୍ୱୟକଙ୍କ "
                    "ପାଖରେ।",
                    "ଅନୁସୂଚୀ I, ଅନୁଚ୍ଛେଦ 28(j), (k): ଆପିଲ ଆଦେଶର 45 ଦିନ ଭିତରେ ({appeal_by} ସୁଦ୍ଧା); ନିଷ୍ପତ୍ତି 30 ଦିନରେ।",
                    "ଅନୁସୂଚୀ I, ଅନୁଚ୍ଛେଦ 29: ଜିଲ୍ଲା ଲୋକପାଳଙ୍କ ପାଖରେ ମଧ୍ୟ ଅଭିଯୋଗ କରାଯାଇପାରେ।"],
            "note": "ଆଦେଶର କପି ସାଙ୍ଗରେ ଲଗାନ୍ତୁ।",
        },
        "wages": {
            "to": "ପ୍ରତି,\nବ୍ଲକ କାର୍ଯ୍ୟକ୍ରମ ଅଧିକାରୀ",
            "title": "ମଜୁରିରେ ବିଳମ୍ବ: କ୍ଷତିପୂରଣ ଦାବି",
            "subject": "ବିଷୟ: ରସିଦ {rid} ର କାମର ମଜୁରିରେ ବିଳମ୍ବ ଓ ଅନୁସୂଚୀ II, ଅନୁଚ୍ଛେଦ 6(1) ଅଧୀନରେ କ୍ଷତିପୂରଣ",
            "body": "ରସିଦ ନମ୍ବର {rid} ର ମାଗଣିରେ ଆମକୁ {worked} ଦିନ କାମ ମିଳିଲା। ମଷ୍ଟର ରୋଲ୍ {closed} ରେ ବନ୍ଦ ହେଲା{est}। "
                    "ମଜୁରି {wages_due} ସୁଦ୍ଧା ମିଳିବା କଥା, କିନ୍ତୁ {today} ସୁଦ୍ଧା ମିଳିନାହିଁ।",
            "requests": ["ବାକି ମଜୁରି ତୁରନ୍ତ ଦିଆଯାଉ।",
                         "ଷୋହଳ ଦିନ ପରେ ({comp_from} ଠାରୁ) ପ୍ରତି ଦିନର ବିଳମ୍ବ ପାଇଁ ବାକି ମଜୁରିର 0.05% କ୍ଷତିପୂରଣ ଦିଆଯାଉ।",
                         "ଏହି ଚିଠିର ପ୍ରାପ୍ତି ତାରିଖ ସହ ଦିଆଯାଉ।"],
            "law": ["ଅନୁସୂଚୀ II, ଅନୁଚ୍ଛେଦ 6(1): ମଷ୍ଟର ରୋଲ୍ ବନ୍ଦ ହେବାର 15 ଦିନରେ ମଜୁରି; 16 ଦିନ ପରେ ପ୍ରତି ଦିନର ବିଳମ୍ବ ପାଇଁ "
                    "ବାକି ମଜୁରିର 0.05% କ୍ଷତିପୂରଣ।"],
            "note": "ରାଶି ଆନୁମାନିକ। ମଷ୍ଟର ରୋଲ୍ ଓ ବିଜ୍ଞପ୍ତି ମଜୁରି ହାର ସହ ମିଳାନ୍ତୁ।",
        },
    },
}

T.update({c: m.LETTERS for c, m in _MORE.items()})  # Telugu and Kannada (lang/te.py, lang/kn.py)

AMBER = (254, 243, 199)
AMBER_INK = (120, 53, 15)
GREY = (243, 244, 246)


def _d(iso) -> date | None:
    try:
        return date.fromisoformat(str(iso)[:10]) if iso else None
    except ValueError:
        return None


def _money(x: float) -> str:
    return f"{x:,.2f}".rstrip("0").rstrip(".") if x % 1 else f"{int(x):,}"


def _room(doc: _Doc, h: float):
    """Start a new page if the next block would not fit."""
    if doc.get_y() + h > doc.h - 20:
        doc.add_page()
        doc.set_y(16)


def facts(kind: str, rec: dict, settings: dict, today: date) -> dict:
    """Every value the letter quotes, from the stored receipt only (never from dictation)."""
    case = rec.get("case") or {}
    dates = rules.case_dates(rec, settings)
    g = case.get("grievance") or {}
    f = {"rid": rec["id"], "today": today, "recorded": _d(rec.get("created_at")), "due": _d(rec.get("due_date")),
         "allowance_by": dates.get("allowance"), "filed": _d(g.get("filed_on")), "reg_no": g.get("reg_no"),
         "enquiry_by": dates.get("enquiry"), "resolve_by": dates.get("resolve"),
         "order_on": _d((case.get("order") or {}).get("on")), "appeal_by": dates.get("appeal"),
         "no_work": [c for c in rec.get("checkins") or [] if c.get("answer") == "no" and not c.get("early")]}
    if kind == "wages":
        worked = int(rec.get("days_worked") or rec.get("days") or 0)
        rate = float((settings.get("wage_rates") or {}).get(rec.get("state") or "", 0) or 0)
        closed = dates.get("muster_closed")
        unpaid = worked * rate
        late = max(0, (today - (closed + timedelta(days=rules.WAGE_COMP_AFTER))).days) if closed else 0
        f.update({"worked": worked, "rate": rate, "unpaid": unpaid, "closed": closed,
                  "estimated": not (case.get("wages") or {}).get("muster_closed_on"),
                  "wages_due": dates.get("wages_due"),
                  "comp_from": closed + timedelta(days=rules.WAGE_COMP_AFTER + 1) if closed else None,
                  "late": late, "per_day": round(unpaid * rules.WAGE_COMP_RATE, 2),
                  "comp": rules.wage_compensation(unpaid, late)})
    return f


@_one_at_a_time
def make_letter(kind: str, rec: dict, out_dir: Path, settings: dict, verify: dict | None = None,
                today: date | None = None, demo_date: date | None = None) -> dict:
    if kind not in KINDS:
        raise ValueError(f"unknown letter: {kind}")
    lang = P.norm_lang(rec.get("lang"))
    t, k, base = T[lang], T[lang][kind], L[lang]
    today = today or date.today()
    f = facts(kind, rec, settings, today)
    D = lambda d: _date_text(d, lang) if d else "—"  # noqa: E731
    slots = {key: (D(v) if isinstance(v, date) else v) for key, v in f.items() if not isinstance(v, list)}
    slots["reg_no"] = f.get("reg_no") or t["not_given"]
    slots["reg_part"] = t["reg_part"].format(reg_no=f["reg_no"]) if f.get("reg_no") else ""
    slots["checkin"] = ""
    due_no = [c for c in f["no_work"] if c.get("which") == "due"]
    if kind == "grievance" and due_no:
        slots["checkin"] = k["checkin"].format(t=D(_d(due_no[-1]["t"])) +
                                               (base["demo_tag"] if due_no[-1].get("demo_date") else ""))
    if kind == "wages":
        slots["est"] = t["estimated"] if f.get("estimated") else ""
        slots["worked"] = f["worked"]

    out_dir.mkdir(parents=True, exist_ok=True)
    doc = _LetterDoc(lang)
    doc.foot = f"{t['footer']}  ·  Kaam Ki Rasid prototype  ·  {rec['id']}"
    doc.set_auto_page_break(True, margin=20)
    doc.add_page()
    recorded = _dt_text(rec["created_at"], lang)
    doc.header_band(k["title"].format(**slots), rec["id"], recorded, lang)
    doc.ln(1)
    doc.set_fill_color(*AMBER)
    doc.font(9.5, bold=True, color=AMBER_INK)
    doc.multi_cell(0, 5.6, t["draft"], fill=True, new_x="LMARGIN", new_y="NEXT", padding=1.5)
    if demo_date:
        doc.ln(1)
        doc.para(t["demo"].format(date=D(demo_date)), 8.5, color=MUTED, h=4.6)
    doc.rule(2)
    doc.para(k["to"], 11)
    doc.para(base["block"], 10.5, color=MUTED)
    union = (settings.get("union") or {}).get("name")
    if union:
        doc.para(t["via"].format(union=union), 10.5)
    if k.get("cc"):
        doc.para(k["cc"], 10.5)
    doc.para(t["date"].format(date=D(today)), 10.5)
    doc.ln(1.5)
    doc.para(k["subject"].format(**slots), 11.5, bold=True)
    doc.ln(1)
    doc.para(k["body"].format(**slots), 11)
    doc.ln(1)
    doc.rule(1)

    rows = t["rows"]
    doc.row(base["applicants"], _names_text(rec.get("names"), lang))
    doc.row(base["job_card"], rec.get("job_card") or (base["photo"] if rec.get("job_card_photo") else "—"))
    doc.row(base["village"], rec.get("village") or "—")
    doc.row(base["state"], _state_text(rec.get("state"), lang))
    doc.row(base["phone"], rec.get("phone") or "—")
    doc.row(rows["receipt"], t["receipt_row"].format(rid=rec["id"], recorded=recorded))
    if kind in ("grievance", "escalation"):
        doc.row(base["due"], D(f["due"]))
    if kind in ("escalation", "appeal"):
        doc.row(rows["filed"], D(f["filed"]))
        doc.row(rows["reg_no"], slots["reg_no"])
    if kind == "escalation":
        doc.row(rows["enquiry_by"], D(f["enquiry_by"]))
        doc.row(rows["resolve_by"], D(f["resolve_by"]))
        if f["no_work"]:
            doc.row(rows["checks"], "\n".join(t["no_work_on"].format(t=_dt_text(c["t"], lang)) +
                                              (base["demo_tag"] if c.get("demo_date") else "") for c in f["no_work"]))
    if kind == "appeal":
        doc.row(rows["order_on"], D(f["order_on"]))
        doc.row(rows["appeal_by"], D(f["appeal_by"]))
    if kind == "wages":
        doc.row(rows["worked"], t["days_val"].format(n=f["worked"]))
        doc.row(rows["rate"], t["rate_val"].format(rate=_money(f["rate"])) if f["rate"] else t["not_given"])
        doc.row(rows["unpaid"], t["money"].format(amount=_money(f["unpaid"])) if f["unpaid"] else t["not_given"])
        doc.row(rows["closed"], D(f["closed"]) + (t["estimated"] if f["estimated"] else ""))
        doc.row(rows["wages_due"], D(f["wages_due"]))
        doc.row(rows["late"], t["days_val"].format(n=f["late"]))
        doc.row(rows["comp"], t["comp_val"].format(amount=_money(f["comp"]), days=f["late"],
                                                   per_day=_money(f["per_day"])))

    doc.ln(1)
    _room(doc, 20)
    doc.font(11, bold=True)
    doc.cell(0, 7, t["requests"], new_x="LMARGIN", new_y="NEXT")
    for i, line in enumerate(k["requests"], start=1):
        doc.para(f"{i}. " + line.format(**slots), 10.5, h=5.6)
    # signature and acknowledgement right under the requests
    _room(doc, 54)
    doc.set_draw_color(*LINE)
    _boxes(doc, t["sign"], t["ack"])

    # What the law says, any note, and the QR code of the original receipt: on this page if they all fit,
    # otherwise together on the next page.
    law = "\n".join("• " + line.format(**slots) for line in k["law"])
    need = _law_box(doc, t["law"], law, draw=False) + 4 + (SEAL_H + 4 if verify else 0)
    if k.get("note"):
        doc.font(9.5)
        need += doc.multi_cell(0, 5.4, k["note"], padding=1.5, dry_run=True, output="HEIGHT") + 1
    on_first = doc.get_y() + need <= doc.h - 20
    if not on_first:
        doc.add_page()
        doc.set_y(16)
        doc.para(t["annex"].format(rid=rec["id"]), 12, bold=True)
        doc.ln(1)
    else:
        doc.ln(2)
    _law_box(doc, t["law"], law)
    if k.get("note"):
        doc.ln(1)
        doc.set_fill_color(*AMBER)
        doc.font(9.5, color=AMBER_INK)
        doc.multi_cell(0, 5.4, k["note"], fill=True, new_x="LMARGIN", new_y="NEXT", padding=1.5)
    if verify:
        doc.set_auto_page_break(False)
        if doc.get_y() + 3 + SEAL_H > doc.h - 18:
            doc.add_page()
            doc.set_y(16)
        _seal_strip(doc, verify, rec["id"], title=base["v_of"].format(rid=rec["id"]),
                    title_en="Check the original receipt", bottom=on_first and doc.page_no() == 1)
    path = out_dir / f"{rec['id']}-{FILE[kind]}.pdf"
    doc.output(str(path))
    return {kind: str(path)}


def _law_box(doc: _Doc, title: str, text: str, draw: bool = True) -> float:
    """The grey box quoting the rules behind each deadline. Returns its height."""
    doc.set_fill_color(*GREY)
    doc.font(9, bold=True)
    h = doc.multi_cell(0, 5.2, title, padding=(1.5, 2, 0, 2), dry_run=True, output="HEIGHT")
    if draw:
        doc.multi_cell(0, 5.2, title, fill=True, new_x="LMARGIN", new_y="NEXT", padding=(1.5, 2, 0, 2))
    doc.font(8.6, color=INK)
    h += doc.multi_cell(0, 4.6, text, padding=(0.5, 2, 1.5, 2), dry_run=True, output="HEIGHT")
    if draw:
        doc.multi_cell(0, 4.6, text, fill=True, new_x="LMARGIN", new_y="NEXT", padding=(0.5, 2, 1.5, 2))
    return h


class _LetterDoc(_Doc):
    """A letter can run to a second page, so every page gets the footer, with page numbers."""
    foot = ""

    def footer(self):
        self.set_y(-14)
        self.font(8, color=MUTED)
        self.cell(0, 5, f"{self.foot}  ·  {self.page_no()}/{{nb}}", align="C")
