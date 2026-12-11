// v4-lang: the words on the call screen and on a receipt, in the call's (or the receipt's) language.
// English always sits next to them, so a helper or a judge can follow any of the four languages.
// Odia, Telugu and Kannada lines: NATIVE REVIEW NEEDED (docs/native-review-te-kn.md lists every line).

export const LANGS = ['hi', 'od', 'te', 'kn'];
export const HTML_LANG = { hi: 'hi', od: 'or', te: 'te', kn: 'kn' };

const UI = {
  hi: {
    call: 'कॉल करें', new_call: 'नई कॉल',
    brand: 'काम की रसीद', you: 'आप', heard: 'मैंने क्या सुना',
    f_names: 'नाम', f_job_card: 'जॉब कार्ड', f_village: 'गाँव', f_start: 'किस तारीख़ से', f_days: 'कितने दिन',
    days_unit: 'दिन', photo_check: 'फ़ोटो से जाँचा जाएगा', card_held: 'पंचायत के पास — नंबर बाद में', card_due: 'कार्ड नंबर जुड़ने पर तय होगी', l_card_return: 'जॉब कार्ड वापसी', s_card_added: 'कार्ड नंबर जुड़ा',
    mic_idle: 'टैप करके बोलें', mic_listening: 'बोलिए…', mic_speaking: 'बोल रहे हैं', mic_thinking: 'समझ रहे हैं…',
    mic_off: 'कॉल ख़त्म',
    steps: ['सहमति', 'जानकारी', 'पढ़कर सुनाया', 'रसीद', 'यूनियन कॉपी'],
    kp_yes_no: '1 = हाँ · 2 = ना', kp_days: 'दिन दबाएँ, फिर #', kp_start_date: 'तारीख़ और महीना, फिर #',
    kp_job_card: 'अंक, हर हिस्से के बाद *, आख़िर में #', kp_speech: 'यह जवाब बोलकर दें',
    delete_phrase: 'मेरा डेटा हटाओ', type_here: 'जो बोला गया, लिखें',
    receipt: 'रसीद', stamp_done: 'दर्ज', stamp_incomplete: 'अधूरी', title_done: 'काम की माँग दर्ज',
    title_incomplete: 'अधूरी माँग', recorded: 'दर्ज', r_from: 'से', r_days: 'दिन',
    st_green: 'काम मिला', st_amber: 'इंतज़ार', st_red: 'देर', st_grey: 'अधूरी', no_work: 'काम नहीं मिला',
    days_late: 'दिन देर', days_left: 'दिन बाकी', work_by: '{d} तक काम', application: 'आवेदन',
    stamped_saved: 'पंचायत की मोहर वाली कॉपी सेव', seal_ok: 'कोई भी जाँच सकता है', seal_bad: 'बनने के बाद बदला गया',
    fingerprint: 'फ़िंगरप्रिंट', check_now: 'जाँचें', share_text: 'काम की माँग — रसीद नंबर {id}',
    data_deleted: 'सारा डेटा हटा दिया गया।', nothing_saved: 'कुछ भी सेव नहीं हुआ।', drafted: 'इस कॉल में तैयार',
    allowance_app: 'बेरोज़गारी भत्ते का आवेदन', allowance: 'भत्ता', cut_off: 'कॉल कट गई',
    l_grievance: 'शिकायत', l_escalation: 'ज़िला स्तर', l_appeal: 'अपील', l_wages: 'मज़दूरी', l_refusal: 'मना करने की शिकायत', l_ombudsperson: 'लोकपाल', po_app: 'प्रखंड को आवेदन',
    s_asked: 'माँग दर्ज', s_due: 'काम की तारीख़', s_allowance: 'भत्ता', s_grievance: 'शिकायत', s_enquiry: 'जाँच',
    s_resolve: 'समाधान', s_escalated: 'ज़िला स्तर', s_appeal_decision: 'अपील पर फ़ैसला', s_order: 'आदेश', s_appeal: 'अपील', s_wages: 'मज़दूरी', s_refused: 'पंचायत ने मना किया', s_stamped: 'मोहर लगी',
  },
  od: {
    call: 'କଲ୍ କରନ୍ତୁ', new_call: 'ନୂଆ କଲ୍',
    brand: 'କାମ କି ରସିଦ', you: 'ଆପଣ', heard: 'ମୁଁ ଯାହା ଶୁଣିଲି',
    f_names: 'ନାମ', f_job_card: 'ଜବ୍ କାର୍ଡ', f_village: 'ଗାଁ', f_start: 'କେଉଁ ତାରିଖରୁ', f_days: 'କେତେ ଦିନ',
    days_unit: 'ଦିନ', photo_check: 'ଫଟୋରୁ ଯାଞ୍ଚ ହେବ', card_held: 'ପଞ୍ଚାୟତ ପାଖରେ — ନମ୍ବର ପରେ', card_due: 'କାର୍ଡ ନମ୍ବର ଯୋଡ଼ାହେଲେ ସ୍ଥିର ହେବ', l_card_return: 'ଜବ୍ କାର୍ଡ ଫେରସ୍ତ', s_card_added: 'କାର୍ଡ ନମ୍ବର ଯୋଡ଼ାଗଲା',
    mic_idle: 'ଟାପ୍ କରି କୁହନ୍ତୁ', mic_listening: 'କୁହନ୍ତୁ…', mic_speaking: 'କହୁଛି', mic_thinking: 'ବୁଝୁଛି…',
    mic_off: 'କଲ୍ ଶେଷ',
    steps: ['ସମ୍ମତି', 'ବିବରଣୀ', 'ପଢ଼ି ଶୁଣାଇଲୁ', 'ରସିଦ', 'ୟୁନିଅନ୍ କପି'],
    kp_yes_no: '1 = ହଁ · 2 = ନା', kp_days: 'ଦିନ ଦବାନ୍ତୁ, ତା\'ପରେ #', kp_start_date: 'ତାରିଖ ଓ ମାସ, ତା\'ପରେ #',
    kp_job_card: 'ଅଙ୍କ, ପ୍ରତି ଭାଗ ପରେ *, ଶେଷରେ #', kp_speech: 'ଏହି ଉତ୍ତର କହି ଦିଅନ୍ତୁ',
    delete_phrase: 'ମୋ ଡାଟା ହଟାନ୍ତୁ', type_here: 'ଯାହା କହିଲେ, ଲେଖନ୍ତୁ',
    receipt: 'ରସିଦ', stamp_done: 'ରେକର୍ଡ', stamp_incomplete: 'ଅଧୁରା', title_done: 'କାମ ମାଗଣି ରେକର୍ଡ ହେଲା',
    title_incomplete: 'ଅଧୁରା ମାଗଣି', recorded: 'ରେକର୍ଡ', r_from: 'କାମ କେବେଠାରୁ', r_days: 'ଦିନ',
    st_green: 'କାମ ମିଳିଲା', st_amber: 'ଅପେକ୍ଷା', st_red: 'ବିଳମ୍ବ', st_grey: 'ଅଧୁରା', no_work: 'କାମ ମିଳିଲା ନାହିଁ',
    days_late: 'ଦିନ ବିଳମ୍ବ', days_left: 'ଦିନ ବାକି', work_by: '{d} ସୁଦ୍ଧା କାମ', application: 'ଆବେଦନ',
    stamped_saved: 'ପଞ୍ଚାୟତ ମୋହର ଥିବା କପି ସେଭ୍ ହେଲା', seal_ok: 'ଯେ କେହି ଯାଞ୍ଚ କରିପାରିବେ',
    seal_bad: 'ତିଆରି ପରେ ବଦଳାଯାଇଛି', fingerprint: 'ଫିଙ୍ଗରପ୍ରିଣ୍ଟ', check_now: 'ଯାଞ୍ଚ କରନ୍ତୁ',
    share_text: 'କାମ ମାଗଣି — ରସିଦ ନମ୍ବର {id}',
    data_deleted: 'ସବୁ ଡାଟା ହଟାଇ ଦିଆଗଲା।', nothing_saved: 'କିଛି ସେଭ୍ ହୋଇନାହିଁ।', drafted: 'ଏହି କଲ୍‌ରେ ପ୍ରସ୍ତୁତ',
    allowance_app: 'ବେରୋଜଗାରି ଭତ୍ତା ଆବେଦନ', allowance: 'ଭତ୍ତା', cut_off: 'କଲ୍ କଟିଗଲା',
    l_grievance: 'ଅଭିଯୋଗ', l_escalation: 'ଜିଲ୍ଲା ସ୍ତର', l_appeal: 'ଆପିଲ', l_wages: 'ମଜୁରି', l_refusal: 'ମନା କରିବା ଅଭିଯୋଗ', l_ombudsperson: 'ଲୋକପାଳ', po_app: 'ବ୍ଲକକୁ ଆବେଦନ',
    s_asked: 'ମାଗଣି ରେକର୍ଡ', s_due: 'କାମ ତାରିଖ', s_allowance: 'ଭତ୍ତା', s_grievance: 'ଅଭିଯୋଗ', s_enquiry: 'ଯାଞ୍ଚ',
    s_resolve: 'ସମାଧାନ', s_escalated: 'ଜିଲ୍ଲା ସ୍ତର', s_appeal_decision: 'ଆପିଲ ନିଷ୍ପତ୍ତି', s_order: 'ଆଦେଶ', s_appeal: 'ଆପିଲ', s_wages: 'ମଜୁରି', s_refused: 'ପଞ୍ଚାୟତ ମନା କଲେ', s_stamped: 'ମୋହର ଲାଗିଲା',
  },
  te: {
    call: 'కాల్ చేయండి', new_call: 'కొత్త కాల్',
    brand: 'కామ్ కీ రసీద్', you: 'మీరు', heard: 'నేను విన్నది',
    f_names: 'పేర్లు', f_job_card: 'జాబ్ కార్డు', f_village: 'ఊరు', f_start: 'ఎప్పటి నుండి', f_days: 'ఎన్ని రోజులు',
    days_unit: 'రోజులు', photo_check: 'ఫోటో చూసి సరిచూస్తారు', card_held: 'పంచాయతీ దగ్గర — నంబర్ తర్వాత', card_due: 'కార్డు నంబర్ చేర్చినప్పుడు నిర్ణయమవుతుంది', l_card_return: 'జాబ్ కార్డు వాపసు', s_card_added: 'కార్డు నంబర్ చేర్చారు',
    mic_idle: 'నొక్కి మాట్లాడండి', mic_listening: 'చెప్పండి…', mic_speaking: 'మాట్లాడుతోంది',
    mic_thinking: 'అర్థం చేసుకుంటోంది…', mic_off: 'కాల్ ముగిసింది',
    steps: ['సమ్మతి', 'వివరాలు', 'చదివి వినిపించాం', 'రసీదు', 'సంఘానికి కాపీ'],
    kp_yes_no: '1 = అవును · 2 = కాదు', kp_days: 'రోజులు నొక్కి, తర్వాత #', kp_start_date: 'తేదీ, నెల, తర్వాత #',
    kp_job_card: 'అంకెలు, ప్రతి భాగం తర్వాత *, చివర #', kp_speech: 'ఈ సమాధానం మాట్లాడి చెప్పండి',
    delete_phrase: 'నా డేటా తీసేయండి', type_here: 'చెప్పినది ఇక్కడ రాయండి',
    receipt: 'రసీదు', stamp_done: 'నమోదు', stamp_incomplete: 'అసంపూర్ణం', title_done: 'పని అభ్యర్థన నమోదైంది',
    title_incomplete: 'అసంపూర్ణ అభ్యర్థన', recorded: 'నమోదు', r_from: 'పని ఎప్పటి నుండి', r_days: 'రోజులు',
    st_green: 'పని దొరికింది', st_amber: 'ఎదురుచూపు', st_red: 'ఆలస్యం', st_grey: 'అసంపూర్ణం', no_work: 'పని దొరకలేదు',
    days_late: 'రోజులు ఆలస్యం', days_left: 'రోజులు మిగిలాయి', work_by: '{d} లోపు పని', application: 'దరఖాస్తు',
    stamped_saved: 'పంచాయతీ ముద్ర ఉన్న కాపీ సేవ్ అయింది', seal_ok: 'ఎవరైనా తనిఖీ చేయవచ్చు',
    seal_bad: 'తయారైన తర్వాత మార్చబడింది', fingerprint: 'ఫింగర్‌ప్రింట్', check_now: 'తనిఖీ చేయండి',
    share_text: 'పని అభ్యర్థన — రసీదు నంబర్ {id}',
    data_deleted: 'మొత్తం డేటా తొలగించబడింది.', nothing_saved: 'ఏదీ సేవ్ కాలేదు.', drafted: 'ఈ కాల్‌లో తయారైనవి',
    allowance_app: 'నిరుద్యోగ భృతి దరఖాస్తు', allowance: 'భృతి', cut_off: 'కాల్ కట్ అయింది',
    l_grievance: 'ఫిర్యాదు', l_escalation: 'జిల్లా స్థాయి', l_appeal: 'అప్పీల్', l_wages: 'కూలి', l_refusal: 'నిరాకరణ ఫిర్యాదు', l_ombudsperson: 'అంబుడ్స్‌పర్సన్', po_app: 'మండలానికి దరఖాస్తు',
    s_asked: 'అభ్యర్థన నమోదు', s_due: 'పని తేదీ', s_allowance: 'భృతి', s_grievance: 'ఫిర్యాదు', s_enquiry: 'విచారణ',
    s_resolve: 'పరిష్కారం', s_escalated: 'జిల్లా స్థాయి', s_appeal_decision: 'అప్పీల్ నిర్ణయం', s_order: 'ఉత్తర్వు', s_appeal: 'అప్పీల్', s_wages: 'కూలి', s_refused: 'పంచాయతీ నిరాకరించింది', s_stamped: 'ముద్ర వేశారు',
  },
  kn: {
    call: 'ಕರೆ ಮಾಡಿ', new_call: 'ಹೊಸ ಕರೆ',
    brand: 'ಕಾಮ್ ಕೀ ರಸೀದ್', you: 'ನೀವು', heard: 'ನಾನು ಕೇಳಿದ್ದು',
    f_names: 'ಹೆಸರುಗಳು', f_job_card: 'ಜಾಬ್ ಕಾರ್ಡ್', f_village: 'ಊರು', f_start: 'ಯಾವಾಗಿನಿಂದ', f_days: 'ಎಷ್ಟು ದಿನ',
    days_unit: 'ದಿನ', photo_check: 'ಫೋಟೋ ನೋಡಿ ಪರಿಶೀಲಿಸುತ್ತಾರೆ', card_held: 'ಪಂಚಾಯಿತಿ ಬಳಿ — ಸಂಖ್ಯೆ ನಂತರ', card_due: 'ಕಾರ್ಡ್ ಸಂಖ್ಯೆ ಸೇರಿಸಿದಾಗ ನಿಗದಿ', l_card_return: 'ಜಾಬ್ ಕಾರ್ಡ್ ವಾಪಸ್', s_card_added: 'ಕಾರ್ಡ್ ಸಂಖ್ಯೆ ಸೇರಿಸಲಾಗಿದೆ',
    mic_idle: 'ಒತ್ತಿ ಮಾತನಾಡಿ', mic_listening: 'ಹೇಳಿ…', mic_speaking: 'ಮಾತನಾಡುತ್ತಿದೆ',
    mic_thinking: 'ಅರ್ಥ ಮಾಡಿಕೊಳ್ಳುತ್ತಿದೆ…', mic_off: 'ಕರೆ ಮುಗಿಯಿತು',
    steps: ['ಸಮ್ಮತಿ', 'ವಿವರಗಳು', 'ಓದಿ ಹೇಳಿದೆವು', 'ರಸೀದಿ', 'ಸಂಘಕ್ಕೆ ಪ್ರತಿ'],
    kp_yes_no: '1 = ಹೌದು · 2 = ಇಲ್ಲ', kp_days: 'ದಿನಗಳನ್ನು ಒತ್ತಿ, ನಂತರ #', kp_start_date: 'ದಿನಾಂಕ, ತಿಂಗಳು, ನಂತರ #',
    kp_job_card: 'ಅಂಕೆಗಳು, ಪ್ರತಿ ಭಾಗದ ನಂತರ *, ಕೊನೆಗೆ #', kp_speech: 'ಈ ಉತ್ತರವನ್ನು ಮಾತನಾಡಿ ಹೇಳಿ',
    delete_phrase: 'ನನ್ನ ಡೇಟಾ ಅಳಿಸಿ', type_here: 'ಹೇಳಿದ್ದನ್ನು ಇಲ್ಲಿ ಬರೆಯಿರಿ',
    receipt: 'ರಸೀದಿ', stamp_done: 'ದಾಖಲು', stamp_incomplete: 'ಅಪೂರ್ಣ', title_done: 'ಕೆಲಸದ ಬೇಡಿಕೆ ದಾಖಲಾಗಿದೆ',
    title_incomplete: 'ಅಪೂರ್ಣ ಬೇಡಿಕೆ', recorded: 'ದಾಖಲು', r_from: 'ಕೆಲಸ ಯಾವಾಗಿನಿಂದ', r_days: 'ದಿನ',
    st_green: 'ಕೆಲಸ ಸಿಕ್ಕಿದೆ', st_amber: 'ಕಾಯುತ್ತಿದೆ', st_red: 'ತಡ', st_grey: 'ಅಪೂರ್ಣ', no_work: 'ಕೆಲಸ ಸಿಕ್ಕಿಲ್ಲ',
    days_late: 'ದಿನ ತಡ', days_left: 'ದಿನ ಬಾಕಿ', work_by: '{d} ಒಳಗೆ ಕೆಲಸ', application: 'ಅರ್ಜಿ',
    stamped_saved: 'ಪಂಚಾಯಿತಿ ಮುದ್ರೆಯ ಪ್ರತಿ ಉಳಿಸಲಾಗಿದೆ', seal_ok: 'ಯಾರಾದರೂ ಪರಿಶೀಲಿಸಬಹುದು',
    seal_bad: 'ತಯಾರಾದ ನಂತರ ಬದಲಾಗಿದೆ', fingerprint: 'ಫಿಂಗರ್‌ಪ್ರಿಂಟ್', check_now: 'ಪರಿಶೀಲಿಸಿ',
    share_text: 'ಕೆಲಸದ ಬೇಡಿಕೆ — ರಸೀದಿ ಸಂಖ್ಯೆ {id}',
    data_deleted: 'ಎಲ್ಲಾ ಡೇಟಾ ಅಳಿಸಲಾಗಿದೆ.', nothing_saved: 'ಏನೂ ಉಳಿಸಲಾಗಿಲ್ಲ.', drafted: 'ಈ ಕರೆಯಲ್ಲಿ ತಯಾರಾದವು',
    allowance_app: 'ನಿರುದ್ಯೋಗ ಭತ್ಯೆ ಅರ್ಜಿ', allowance: 'ಭತ್ಯೆ', cut_off: 'ಕರೆ ಕಡಿತಗೊಂಡಿತು',
    l_grievance: 'ದೂರು', l_escalation: 'ಜಿಲ್ಲಾ ಮಟ್ಟ', l_appeal: 'ಮೇಲ್ಮನವಿ', l_wages: 'ಕೂಲಿ', l_refusal: 'ನಿರಾಕರಣೆ ದೂರು', l_ombudsperson: 'ಒಂಬುಡ್ಸ್‌ಪರ್ಸನ್', po_app: 'ತಾಲೂಕಿಗೆ ಅರ್ಜಿ',
    s_asked: 'ಬೇಡಿಕೆ ದಾಖಲು', s_due: 'ಕೆಲಸದ ದಿನಾಂಕ', s_allowance: 'ಭತ್ಯೆ', s_grievance: 'ದೂರು', s_enquiry: 'ವಿಚಾರಣೆ',
    s_resolve: 'ಇತ್ಯರ್ಥ', s_escalated: 'ಜಿಲ್ಲಾ ಮಟ್ಟ', s_appeal_decision: 'ಮೇಲ್ಮನವಿ ತೀರ್ಮಾನ', s_order: 'ಆದೇಶ', s_appeal: 'ಮೇಲ್ಮನವಿ', s_wages: 'ಕೂಲಿ', s_refused: 'ಪಂಚಾಯಿತಿ ನಿರಾಕರಿಸಿತು', s_stamped: 'ಮುದ್ರೆ ಹಾಕಿದರು',
  },
};

export const lang = (l) => (UI[l] ? l : 'hi');

// t('te', 'heard') -> 'నేను విన్నది'; t('te', 'work_by', { d: '28 డిసెంబర్' }) fills {d}.
export function t(l, key, vars) {
  const s = UI[lang(l)][key] ?? UI.hi[key] ?? key;
  return vars && typeof s === 'string' ? s.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : s;
}

export const UI_TABLE = UI;  // read when docs/native-review-te-kn.md is rebuilt
