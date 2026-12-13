/* Bolo Khata v2: voice-first udhaar ledger. Plain JS, no build step, no third-party requests. */
(() => {
  "use strict";

  // ================================================================ strings
  const UI = {
    // chrome
    nav_home: { hi: "होम", mr: "होम", en: "Home" },
    nav_customers: { hi: "ग्राहक", mr: "ग्राहक", en: "Customers" },
    nav_collect: { hi: "वसूली", mr: "वसुली", en: "Collect" },
    nav_reports: { hi: "रिपोर्ट", mr: "अहवाल", en: "Reports" },
    nav_settings: { hi: "सेटिंग", mr: "सेटिंग", en: "Settings" },
    speak_cta: { hi: "बोलकर एंट्री करें", mr: "बोलून नोंद करा", en: "Speak an entry" },
    // home
    today: { hi: "आज का हिसाब", mr: "आजचा हिशोब", en: "Today" },
    k_outstanding: { hi: "कुल बाकी", mr: "एकूण बाकी", en: "To collect" },
    k_outstanding_sub: { hi: "{n} ग्राहकों से", mr: "{n} ग्राहकांकडून", en: "from {n} customers" },
    k_outstanding_sub1: { hi: "1 ग्राहक से", mr: "1 ग्राहकाकडून", en: "from 1 customer" },
    k_given: { hi: "आज उधार दिया", mr: "आज उधार दिले", en: "Credit given today" },
    k_got: { hi: "आज जमा हुआ", mr: "आज जमा झाले", en: "Collected today" },
    k_overdue: { hi: "वादे टूटे", mr: "मोडलेली वचने", en: "Broken promises" },
    k_entries: { hi: "{n} एंट्री", mr: "{n} नोंदी", en: "{n} entries" },
    k_overdue_sub: { hi: "{amt} अटका", mr: "{amt} अडकले", en: "{amt} held up" },
    k_none: { hi: "कोई नहीं", mr: "कोणी नाही", en: "None" },
    tap: { hi: "दबाइए और बोलिए", mr: "दाबा आणि बोला", en: "Tap and speak" },
    listening: { hi: "सुन रहा हूँ…", mr: "ऐकत आहे…", en: "Listening…" },
    thinking: { hi: "समझ रहा हूँ…", mr: "समजत आहे…", en: "Working it out…" },
    tap_stop: { hi: "बोल चुके? फिर दबाइए", mr: "बोलून झाले? पुन्हा दाबा", en: "Done speaking? Tap again" },
    try_saying: { hi: "ऐसे बोलिए, या दबाकर आज़माइए", mr: "असे बोला, किंवा दाबून पहा", en: "Say it like this, or tap one to try" },
    ex: {
      hi: ["रमेश ने 250 का सामान लिया, कल देगा", "सुनीता ने 500 जमा किए", "रमेश को याद दिलाओ", "आज किससे पैसे लेने हैं?"],
      mr: ["रमेशने 250 रुपयांचे सामान घेतले, उद्या देईल", "सुनीताने 500 जमा केले", "रमेशला आठवण करा", "आज कोणाकडून पैसे घ्यायचे आहेत?"],
      en: ["Ramesh took 250 on credit, will pay tomorrow", "Sunita paid 500", "Remind Ramesh", "Who should I remind today?"],
    },
    type_here: { hi: "या यहाँ लिखें…", mr: "किंवा इथे लिहा…", en: "Or type here…" },
    go: { hi: "भेजें", mr: "पाठवा", en: "Send" },
    collect_today: { hi: "आज किससे लेना है", mr: "आज कोणाकडून घ्यायचे", en: "Collect today" },
    see_all: { hi: "सब देखें", mr: "सर्व पहा", en: "See all" },
    nothing_to_collect: { hi: "किसी का कुछ बाकी नहीं।", mr: "कोणाचे काही बाकी नाही.", en: "Nobody owes anything right now." },
    recent: { hi: "हाल की एंट्री", mr: "अलीकडील नोंदी", en: "Recent entries" },
    no_entries: { hi: "अभी कोई एंट्री नहीं। माइक दबाकर पहली एंट्री बोलिए।", mr: "अजून नोंद नाही. माइक दाबून पहिली नोंद बोला.", en: "No entries yet. Tap the mic and say the first one." },
    age_title: { hi: "बाकी पैसा कितना पुराना है", mr: "बाकी पैसे किती जुने", en: "How old the money owed is" },
    age_0: { hi: "7 दिन तक", mr: "7 दिवसांपर्यंत", en: "Up to 7 days" },
    age_1: { hi: "8–30 दिन", mr: "8–30 दिवस", en: "8–30 days" },
    age_2: { hi: "31–60 दिन", mr: "31–60 दिवस", en: "31–60 days" },
    age_3: { hi: "60+ दिन", mr: "60+ दिवस", en: "Over 60 days" },
    age_old: { hi: "{amt} एक महीने से ज़्यादा से अटका है", mr: "{amt} महिन्याहून जास्त अडकले आहेत", en: "{amt} has been stuck for over a month" },
    age_fresh: { hi: "कोई पैसा एक महीने से पुराना नहीं", mr: "कोणतेही पैसे महिन्याहून जुने नाहीत", en: "Nothing owed for over a month" },
    welcome_title: { hi: "शुरू करें: तीन कदम", mr: "सुरुवात: तीन पावले", en: "Get started in three steps" },
    welcome_1: { hi: "माइक दबाइए और ब्राउज़र पूछे तो अनुमति दीजिए", mr: "माइक दाबा आणि ब्राउझरने विचारल्यास परवानगी द्या", en: "Tap the mic and allow the microphone" },
    welcome_2: { hi: "बोलिए: “रमेश ने 250 का सामान लिया, कल देगा”", mr: "बोला: “रमेशने 250 रुपयांचे सामान घेतले, उद्या देईल”", en: "Say: “Ramesh took 250 on credit, will pay tomorrow”" },
    welcome_3: { hi: "“हाँ” बोलिए या 5 सेकंड रुकिए, सेव हो जाएगा", mr: "“हो” बोला किंवा 5 सेकंद थांबा, सेव्ह होईल", en: "Say “yes” or wait 5 seconds and it saves" },
    got_it: { hi: "समझ गया", mr: "समजले", en: "Got it" },
    demo_banner: { hi: "ये नमूना खाते हैं, आपकी दुकान के नहीं।", mr: "ही नमुना खाती आहेत, तुमच्या दुकानाची नाहीत.", en: "These are sample accounts, not your shop's." },
    demo_clear: { hi: "नमूना हटाएँ", mr: "नमुना काढा", en: "Clear samples" },
    demo_sure: { hi: "पक्का? नमूना खाते हट जाएँगे। आपकी अपनी एंट्री नहीं हटेंगी।", mr: "नक्की? नमुना खाती जातील. तुमच्या स्वतःच्या नोंदी राहतील.", en: "Sure? Sample accounts go. Anything you entered yourself stays." },
    yes_clear: { hi: "हाँ, हटाएँ", mr: "हो, काढा", en: "Yes, clear them" },
    keep: { hi: "रहने दें", mr: "राहू द्या", en: "Keep them" },
    // entries
    credit: { hi: "उधार", mr: "उधार", en: "Credit" },
    payment: { hi: "जमा", mr: "जमा", en: "Payment" },
    save: { hi: "हाँ, सेव करें", mr: "हो, सेव्ह करा", en: "Yes, save" },
    save_all: { hi: "हाँ, सब सेव करें", mr: "हो, सर्व सेव्ह करा", en: "Yes, save all" },
    cancel: { hi: "नहीं", mr: "नाही", en: "No" },
    swap_to_payment: { hi: "यह जमा था? बदलें", mr: "हे जमा होते? बदला", en: "Was this a payment? Switch" },
    swap_to_credit: { hi: "यह उधार था? बदलें", mr: "हे उधार होते? बदला", en: "Was this credit? Switch" },
    say_haan: { hi: "“हाँ” या “नहीं” बोलिए। 5 सेकंड में अपने-आप सेव होगा।", mr: "“हो” किंवा “नाही” बोला. 5 सेकंदात आपोआप सेव्ह होईल.", en: "Say “yes” or “no”. Saves by itself in 5 seconds." },
    new_cust: { hi: "नया ग्राहक", mr: "नवीन ग्राहक", en: "New customer" },
    heard: { hi: "सुना", mr: "ऐकले", en: "Heard" },
    undo: { hi: "वापस लें", mr: "परत घ्या", en: "Undo" },
    undone: { hi: "एंट्री रद्द की गई", mr: "नोंद रद्द केली", en: "Entry cancelled" },
    multi_title: { hi: "{n} एंट्री एक साथ", mr: "{n} नोंदी एकत्र", en: "{n} entries at once" },
    new_with_name: { hi: "नया ग्राहक बनाएँ: {name}", mr: "नवीन ग्राहक: {name}", en: "New customer: {name}" },
    did_you_mean: { hi: "क्या ये पुराने ग्राहक हैं?", mr: "हे जुने ग्राहक आहेत का?", en: "Is this an existing customer?" },
    promise_line: { hi: "वादा: {when}", mr: "वचन: {when}", en: "Promised: {when}" },
    not_saved: { hi: "ठीक है, सेव नहीं किया।", mr: "ठीक आहे, सेव्ह केले नाही.", en: "Okay, not saved." },
    // manual entry
    new_entry: { hi: "नई एंट्री", mr: "नवीन नोंद", en: "New entry" },
    f_customer: { hi: "ग्राहक का नाम", mr: "ग्राहकाचे नाव", en: "Customer name" },
    f_amount: { hi: "रकम (₹)", mr: "रक्कम (₹)", en: "Amount (₹)" },
    f_note: { hi: "क्या लिया (वैकल्पिक)", mr: "काय घेतले (ऐच्छिक)", en: "Items (optional)" },
    f_promise: { hi: "कब देंगे (वैकल्पिक)", mr: "कधी देणार (ऐच्छिक)", en: "Will pay by (optional)" },
    f_save: { hi: "एंट्री सेव करें", mr: "नोंद सेव्ह करा", en: "Save entry" },
    f_close: { hi: "बंद करें", mr: "बंद करा", en: "Close" },
    f_bad: { hi: "नाम और रकम भरिए", mr: "नाव आणि रक्कम भरा", en: "Enter a name and an amount" },
    gave_credit: { hi: "उधार दिया", mr: "उधार दिले", en: "Gave credit" },
    got_payment: { hi: "पैसे मिले", mr: "पैसे मिळाले", en: "Got payment" },
    // customers
    customers: { hi: "ग्राहक", mr: "ग्राहक", en: "Customers" },
    customers_sub: { hi: "{n} खाते, {amt} बाकी", mr: "{n} खाती, {amt} बाकी", en: "{n} accounts, {amt} to collect" },
    search: { hi: "नाम या नंबर खोजें", mr: "नाव किंवा नंबर शोधा", en: "Search name or number" },
    f_all: { hi: "सभी", mr: "सर्व", en: "All" },
    f_due: { hi: "बाकी वाले", mr: "बाकी असलेले", en: "Owes" },
    f_overdue: { hi: "वादा टूटा", mr: "वचन मोडले", en: "Overdue" },
    f_clear: { hi: "हिसाब साफ़", mr: "हिशोब पूर्ण", en: "Settled" },
    sort_label: { hi: "क्रम", mr: "क्रम", en: "Sort" },
    sort_due: { hi: "सबसे ज़्यादा बाकी", mr: "सर्वात जास्त बाकी", en: "Highest due" },
    sort_old: { hi: "सबसे पुराना बाकी", mr: "सर्वात जुनी बाकी", en: "Oldest due" },
    sort_recent: { hi: "हाल का लेन-देन", mr: "अलीकडील व्यवहार", en: "Recent activity" },
    sort_name: { hi: "नाम", mr: "नाव", en: "Name (A–Z)" },
    no_match: { hi: "कोई ग्राहक नहीं मिला", mr: "ग्राहक सापडला नाही", en: "No customers match" },
    st_overdue: { hi: "वादा टूटा", mr: "वचन मोडले", en: "Overdue" },
    st_today: { hi: "आज का वादा", mr: "आजचे वचन", en: "Due today" },
    st_promised: { hi: "वादा {when}", mr: "वचन {when}", en: "Promised {when}" },
    st_old: { hi: "{d} दिन पुराना", mr: "{d} दिवस जुने", en: "{d} days old" },
    st_due: { hi: "बाकी", mr: "बाकी", en: "Due" },
    st_clear: { hi: "हिसाब साफ़", mr: "हिशोब पूर्ण", en: "Settled" },
    st_advance: { hi: "एडवांस", mr: "आगाऊ", en: "Advance" },
    last_activity: { hi: "आख़िरी लेन-देन {when}", mr: "शेवटचा व्यवहार {when}", en: "Last activity {when}" },
    // customer
    back: { hi: "ग्राहक", mr: "ग्राहक", en: "Customers" },
    owes: { hi: "बाकी", mr: "बाकी", en: "Owes" },
    advance_bal: { hi: "एडवांस जमा", mr: "आगाऊ जमा", en: "In advance" },
    settled: { hi: "हिसाब साफ़", mr: "हिशोब पूर्ण", en: "All settled" },
    remind: { hi: "WhatsApp पर याद दिलाएँ", mr: "WhatsApp वर आठवण करा", en: "Remind on WhatsApp" },
    statement: { hi: "हिसाब का लिंक", mr: "हिशोबाची लिंक", en: "Statement link" },
    copy_link: { hi: "लिंक कॉपी करें", mr: "लिंक कॉपी करा", en: "Copy link" },
    copied: { hi: "लिंक कॉपी हो गया", mr: "लिंक कॉपी झाली", en: "Link copied" },
    open_link: { hi: "खोलें", mr: "उघडा", en: "Open" },
    statement_help: { hi: "ग्राहक इस लिंक पर अपना पूरा हिसाब देख सकता है और UPI से भुगतान कर सकता है। WhatsApp याद-संदेश में यह अपने-आप जाता है।", mr: "ग्राहक या लिंकवर संपूर्ण हिशोब पाहू शकतो आणि UPI ने पैसे भरू शकतो. WhatsApp आठवणीत ही आपोआप जाते.", en: "The customer sees their full statement here and can pay by UPI. It goes in every WhatsApp reminder." },
    reset_link: { hi: "नया लिंक बनाएँ (पुराना बंद)", mr: "नवीन लिंक (जुनी बंद)", en: "Make a new link (old one stops)" },
    last_reminded: { hi: "पिछली याद {when}", mr: "शेवटची आठवण {when}", en: "Last reminded {when}" },
    never_reminded: { hi: "अभी तक याद नहीं दिलाया", mr: "अजून आठवण केली नाही", en: "Not reminded yet" },
    promise_box: { hi: "कब देंगे?", mr: "कधी देणार?", en: "When will they pay?" },
    clear_promise: { hi: "हटाएँ", mr: "काढा", en: "Remove" },
    p_overdue: { hi: "तारीख निकल गई", mr: "तारीख उलटली", en: "overdue" },
    phone: { hi: "मोबाइल नंबर", mr: "मोबाईल नंबर", en: "Mobile number" },
    phone_help: { hi: "नंबर हो तो WhatsApp सीधे इसी ग्राहक को खुलेगा।", mr: "नंबर असल्यास WhatsApp थेट या ग्राहकाला उघडेल.", en: "With a number, WhatsApp opens straight to this customer." },
    ledger: { hi: "पूरा हिसाब", mr: "संपूर्ण हिशोब", en: "Ledger" },
    col_date: { hi: "तारीख", mr: "तारीख", en: "Date" },
    col_detail: { hi: "विवरण", mr: "तपशील", en: "Details" },
    col_credit: { hi: "उधार", mr: "उधार", en: "Credit" },
    col_paid: { hi: "जमा", mr: "जमा", en: "Paid" },
    col_bal: { hi: "बाकी", mr: "बाकी", en: "Balance" },
    cancel_entry: { hi: "एंट्री रद्द करें", mr: "नोंद रद्द करा", en: "Cancel entry" },
    cancelled: { hi: "रद्द", mr: "रद्द", en: "Cancelled" },
    manage: { hi: "नाम ठीक करें / खाते मिलाएँ", mr: "नाव दुरुस्त करा / खाती जोडा", en: "Fix name or merge accounts" },
    rename: { hi: "सही नाम", mr: "बरोबर नाव", en: "Correct name" },
    nick: { hi: "दूसरा नाम (जैसे पिंटू)", mr: "दुसरे नाव (उदा. पिंटू)", en: "Nickname (e.g. Pintu)" },
    nick_help: { hi: "इस नाम से बोलने पर भी यही खाता खुलेगा।", mr: "या नावाने बोलले तरी हेच खाते उघडेल.", en: "Saying this name will also find this account." },
    nicks: { hi: "दूसरे नाम", mr: "दुसरी नावे", en: "Also called" },
    add_btn: { hi: "जोड़ें", mr: "जोडा", en: "Add" },
    merge_help: { hi: "गलत सुने नाम से दो खाते बन गए? इस खाते की सारी एंट्री दूसरे खाते में डालें।", mr: "चुकीच्या नावाने दोन खाती झाली? या खात्यातील सर्व नोंदी दुसऱ्या खात्यात टाका.", en: "A misheard name made two accounts? Move every entry of this one into the other." },
    merge_pick: { hi: "किस खाते में मिलाएँ?", mr: "कोणत्या खात्यात जोडायचे?", en: "Merge into which account?" },
    merge_btn: { hi: "मिलाएँ", mr: "जोडा", en: "Merge" },
    merge_sure: { hi: "पक्का? {a} की सारी एंट्री {b} में चली जाएँगी। फिर से “मिलाएँ” दबाइए।", mr: "नक्की? {a} यांच्या सर्व नोंदी {b} मध्ये जातील. पुन्हा “जोडा” दाबा.", en: "Sure? Every entry of {a} moves to {b}. Press Merge again." },
    save_btn: { hi: "सेव", mr: "सेव्ह", en: "Save" },
    // collect
    collect_title: { hi: "वसूली", mr: "वसुली", en: "Collect" },
    collect_sub: { hi: "{n} लोगों से {amt} लेना है", mr: "{n} जणांकडून {amt} घ्यायचे", en: "{amt} to collect from {n} people" },
    c_all: { hi: "सभी", mr: "सर्व", en: "All" },
    c_overdue: { hi: "वादा टूटा", mr: "वचन मोडले", en: "Promise broken" },
    c_today: { hi: "आज", mr: "आज", en: "Due today" },
    c_old: { hi: "30+ दिन", mr: "30+ दिवस", en: "30+ days" },
    reminded_today: { hi: "आज {n} को याद दिलाया", mr: "आज {n} जणांना आठवण केली", en: "Reminded {n} today" },
    send_wa: { hi: "WhatsApp", mr: "WhatsApp", en: "WhatsApp" },
    call: { hi: "कॉल", mr: "कॉल", en: "Call" },
    collect_empty: { hi: "किसी का कुछ बाकी नहीं।", mr: "कोणाचे काही बाकी नाही.", en: "Nobody owes anything. Nice." },
    upi_nudge: { hi: "अपना UPI ID डालिए: याद-संदेश के लिंक पर ग्राहक सीधे भुगतान कर पाएँगे।", mr: "तुमचा UPI ID टाका: आठवणीच्या लिंकवरून ग्राहक थेट पैसे भरू शकतील.", en: "Add your UPI ID so customers can pay straight from the reminder link." },
    set_upi_now: { hi: "UPI ID डालें", mr: "UPI ID टाका", en: "Add UPI ID" },
    // reports
    reports_title: { hi: "रिपोर्ट", mr: "अहवाल", en: "Reports" },
    reports_sub: { hi: "पिछले 30 दिन और 8 हफ़्ते", mr: "मागील 30 दिवस आणि 8 आठवडे", en: "The last 30 days and 8 weeks" },
    r_given: { hi: "30 दिन में उधार", mr: "30 दिवसांत उधार", en: "Credit, last 30 days" },
    r_collected: { hi: "30 दिन में वसूली", mr: "30 दिवसांत वसुली", en: "Collected, last 30 days" },
    r_rate: { hi: "वसूली दर", mr: "वसुली दर", en: "Collection rate" },
    r_rate_sub: { hi: "उधार में से कितना लौटा", mr: "उधारीपैकी किती परत आले", en: "Collected vs credit given" },
    r_out: { hi: "कुल बाकी", mr: "एकूण बाकी", en: "Outstanding" },
    r_chart: { hi: "हर हफ़्ते: उधार बनाम वसूली", mr: "दर आठवडा: उधार विरुद्ध वसुली", en: "Each week: credit given vs collected" },
    r_top: { hi: "सबसे ज़्यादा बाकी", mr: "सर्वात जास्त बाकी", en: "Largest dues" },
    r_export: { hi: "अपना डेटा", mr: "तुमचा डेटा", en: "Your data" },
    r_none: { hi: "अभी पर्याप्त एंट्री नहीं", mr: "अजून पुरेशा नोंदी नाहीत", en: "Not enough entries yet" },
    // settings
    s_shop: { hi: "दुकान", mr: "दुकान", en: "Shop" },
    s_shop_name: { hi: "दुकान का नाम", mr: "दुकानाचे नाव", en: "Shop name" },
    s_upi: { hi: "UPI ID", mr: "UPI ID", en: "UPI ID" },
    s_upi_help: { hi: "जैसे singhstore@okicici। ग्राहक के हिसाब-लिंक पर “UPI से भुगतान” बटन और QR इसी से बनते हैं।", mr: "उदा. singhstore@okicici. ग्राहकाच्या हिशोब लिंकवरील “UPI ने भरा” बटण आणि QR यावरून बनतात.", en: "Like singhstore@okicici. The “Pay by UPI” button and QR on each customer's statement use it." },
    s_upi_bad: { hi: "UPI ID ऐसा दिखता है: नाम@बैंक", mr: "UPI ID असा दिसतो: नाव@बँक", en: "A UPI ID looks like name@bank" },
    s_tone: { hi: "याद-संदेश का अंदाज़", mr: "आठवणीचा सूर", en: "Reminder tone" },
    s_polite: { hi: "नरम", mr: "नम्र", en: "Polite" },
    s_firm: { hi: "सख़्त", mr: "ठाम", en: "Firm" },
    s_tone_help: { hi: "पुराने बाकी के लिए सख़्त अंदाज़ चुन सकते हैं। हर संदेश भेजने से पहले WhatsApp में दिखता है।", mr: "जुन्या बाकीसाठी ठाम सूर निवडू शकता. प्रत्येक संदेश पाठवण्यापूर्वी WhatsApp मध्ये दिसतो.", en: "Use firm for long-pending dues. You always see the message in WhatsApp before it goes." },
    saved_ok: { hi: "सेव हो गया", mr: "सेव्ह झाले", en: "Saved" },
    s_security: { hi: "सुरक्षा", mr: "सुरक्षा", en: "Security" },
    set_pin_off: { hi: "अभी कोई PIN नहीं है: इस फ़ोन या लिंक से कोई भी खाता देख सकता है।", mr: "सध्या PIN नाही: या फोन किंवा लिंकवरून कोणीही खाते पाहू शकतो.", en: "No PIN yet: anyone with this phone or link can open the ledger." },
    set_pin_on: { hi: "PIN चालू है। बदलने या हटाने के लिए पुराना PIN चाहिए।", mr: "PIN चालू आहे. बदलण्यासाठी जुना PIN लागेल.", en: "PIN is on. Changing or removing it needs the current PIN." },
    cur_pin: { hi: "पुराना PIN", mr: "जुना PIN", en: "Current PIN" },
    new_pin: { hi: "नया PIN (4–8 अंक)", mr: "नवीन PIN (4–8 अंक)", en: "New PIN (4–8 digits)" },
    pin_set: { hi: "PIN लगाएँ", mr: "PIN लावा", en: "Set PIN" },
    pin_change: { hi: "PIN बदलें", mr: "PIN बदला", en: "Change PIN" },
    pin_remove: { hi: "PIN हटाएँ", mr: "PIN काढा", en: "Remove PIN" },
    lock_now: { hi: "अभी लॉक करें", mr: "आता लॉक करा", en: "Lock now" },
    pin_bad: { hi: "PIN 4 से 8 अंकों का होना चाहिए", mr: "PIN 4 ते 8 अंकी हवा", en: "PIN must be 4 to 8 digits" },
    s_data: { hi: "डेटा", mr: "डेटा", en: "Data" },
    export_btn: { hi: "CSV डाउनलोड (Excel)", mr: "CSV डाउनलोड (Excel)", en: "Download CSV (Excel)" },
    backup_btn: { hi: "पूरा बैकअप डाउनलोड", mr: "संपूर्ण बॅकअप डाउनलोड", en: "Download full backup" },
    data_help: { hi: "आपका डेटा आपका है। हफ़्ते में एक बार बैकअप पेन ड्राइव या Google Drive में रख लें।", mr: "तुमचा डेटा तुमचा आहे. आठवड्यातून एकदा बॅकअप पेन ड्राइव्ह किंवा Google Drive मध्ये ठेवा.", en: "Your data is yours. Keep a backup on a pen drive or Google Drive once a week." },
    s_privacy: { hi: "निजता", mr: "गोपनीयता", en: "Privacy" },
    privacy_help: { hi: "आवाज़ रिकॉर्ड या सेव नहीं होती, सिर्फ़ लिखा हुआ वाक्य। सारा डेटा आपके अपने सर्वर पर रहता है।", mr: "आवाज रेकॉर्ड होत नाही, फक्त लिहिलेले वाक्य. सर्व डेटा तुमच्या सर्व्हरवर राहतो.", en: "Audio is never recorded or stored, only the recognised sentence. All data stays on your own server." },
    privacy_stt: { hi: "इस सर्वर पर आवाज़ पहचान सेवा चालू है: बोलते समय आवाज़ उसे भेजी जाती है, सेव नहीं होती।", mr: "या सर्व्हरवर आवाज ओळख सेवा चालू आहे: बोलताना आवाज तिला पाठवला जातो, सेव्ह होत नाही.", en: "A speech recognition service is on for this server: your voice is sent to it while you speak, never stored." },
    // lock
    lock_title: { hi: "PIN डालिए", mr: "PIN टाका", en: "Enter PIN" },
    lock_wrong: { hi: "गलत PIN", mr: "चुकीचा PIN", en: "Wrong PIN" },
    lock_wait: { hi: "बहुत बार गलत PIN। {s} सेकंड बाद कोशिश करें।", mr: "खूप वेळा चुकीचा PIN. {s} सेकंदांनी प्रयत्न करा.", en: "Too many wrong PINs. Try again in {s} seconds." },
    unlock: { hi: "खोलें", mr: "उघडा", en: "Open" },
    // misc
    offline: { hi: "इंटरनेट नहीं है। एंट्री फ़ोन में रखी है, नेटवर्क आते ही भेज देंगे ({n})", mr: "इंटरनेट नाही. नोंदी फोनमध्ये ठेवल्या आहेत ({n})", en: "No internet. Entries are kept on this phone and sent when you're back online ({n})" },
    no_speech: { hi: "इस ब्राउज़र में आवाज़ नहीं चलती। Chrome खोलें या नीचे लिखें।", mr: "या ब्राउझरमध्ये आवाज चालत नाही. Chrome वापरा किंवा खाली लिहा.", en: "Voice isn't supported in this browser. Use Chrome, or type below." },
    mic_denied: { hi: "माइक की अनुमति दीजिए।", mr: "माइकची परवानगी द्या.", en: "Please allow microphone access." },
    didnt_hear: { hi: "कुछ सुनाई नहीं दिया। फिर से दबाइए।", mr: "काही ऐकू आले नाही. पुन्हा दाबा.", en: "Didn't catch anything. Tap again." },
    // spoken help, one per screen: what this screen is for, in plain words
    listen_help: { hi: "सुनिए", mr: "ऐका", en: "Listen" },
    help_home: { hi: "यह होम है। लाल माइक दबाइए और बोलिए, जैसे: रमेश ने ढाई सौ का सामान लिया, कल देगा। ऐप पढ़कर सुनाएगा और पाँच सेकंड में अपने-आप सेव कर देगा। ऊपर कुल बाकी दिखता है, दाईं ओर उन लोगों की लिस्ट है जिनसे आज पैसे लेने हैं।",
      mr: "हे होम आहे. लाल माइक दाबा आणि बोला, जसे: रमेशने अडीचशे रुपयांचे सामान घेतले, उद्या देईल. अॅप वाचून दाखवेल आणि पाच सेकंदात आपोआप सेव्ह करेल. वर एकूण बाकी दिसते, आणि ज्यांच्याकडून आज पैसे घ्यायचे त्यांची यादी दिसते.",
      en: "This is home. Tap the red mic and say something like: Ramesh took 250 on credit, will pay tomorrow. The app reads it back and saves it by itself in five seconds. At the top you see the total to collect, and the list of people to collect from today." },
    help_customers: { hi: "यह सब ग्राहकों की लिस्ट है। लाल रकम का मतलब ग्राहक को पैसे देने हैं। किसी नाम पर दबाइए, उसका पूरा हिसाब खुलेगा। ऊपर नाम खोज सकते हैं।",
      mr: "ही सर्व ग्राहकांची यादी आहे. लाल रक्कम म्हणजे ग्राहकाने पैसे द्यायचे आहेत. नावावर दाबा, संपूर्ण हिशोब उघडेल. वर नाव शोधू शकता.",
      en: "This is the list of all customers. A red amount means the customer owes you. Tap a name to open their full account. You can search for a name at the top." },
    help_customer: { hi: "यह एक ग्राहक का पूरा हिसाब है। बड़ी लाल रकम बाकी है। हरा WhatsApp बटन दबाइए, याद-संदेश तैयार मिलेगा, बस भेजना है। उधार दिया या पैसे मिले बटन से हाथ से भी एंट्री कर सकते हैं।",
      mr: "हा एका ग्राहकाचा संपूर्ण हिशोब आहे. मोठी लाल रक्कम बाकी आहे. हिरवे WhatsApp बटण दाबा, आठवण संदेश तयार मिळेल, फक्त पाठवा. उधार दिले किंवा पैसे मिळाले बटणाने हातानेही नोंद करू शकता.",
      en: "This is one customer's full account. The big red amount is what they owe. Tap the green WhatsApp button and the reminder is ready, just send it. You can also add an entry by hand with Gave credit or Got payment." },
    help_collect: { hi: "यह वसूली की लिस्ट है। सबसे ऊपर वे लोग हैं जिनका वादा टूट गया या जिनका पैसा सबसे पुराना है। हर नाम के आगे हरा WhatsApp बटन है। दबाइए और भेज दीजिए। ग्राहक को लिंक मिलेगा जिससे वह UPI से भुगतान कर सकता है।",
      mr: "ही वसुलीची यादी आहे. सर्वात वर ते लोक आहेत ज्यांचे वचन मोडले किंवा ज्यांचे पैसे सर्वात जुने आहेत. प्रत्येक नावापुढे हिरवे WhatsApp बटण आहे. दाबा आणि पाठवा. ग्राहकाला लिंक मिळेल ज्यावरून तो UPI ने पैसे भरू शकतो.",
      en: "This is your collection list. At the top are people who broke a promise or whose money is oldest. Each name has a green WhatsApp button. Tap it and send. The customer gets a link to pay you by UPI." },
    help_reports: { hi: "यह रिपोर्ट है। लाल डंडे बताते हैं हर हफ़्ते कितना उधार दिया, हरे बताते हैं कितना वापस आया। नीचे सबसे बड़े बाकी वाले लोग हैं।",
      mr: "हा अहवाल आहे. लाल खांब दर आठवड्याला किती उधार दिले ते दाखवतात, हिरवे किती परत आले ते. खाली सर्वात मोठी बाकी असलेले लोक आहेत.",
      en: "These are your reports. Red bars show the credit you gave each week, green bars what came back. Below are the people who owe the most." },
    help_settings: { hi: "यह सेटिंग है। यहाँ दुकान का नाम और UPI ID डालिए, ताकि ग्राहक सीधे भुगतान कर सके। बड़े अक्षर चालू कर सकते हैं, और PIN लगा सकते हैं।",
      mr: "हे सेटिंग आहे. इथे दुकानाचे नाव आणि UPI ID टाका, म्हणजे ग्राहक थेट पैसे भरू शकेल. मोठी अक्षरे चालू करू शकता, आणि PIN लावू शकता.",
      en: "These are settings. Add your shop name and UPI ID here so customers can pay you directly. You can turn on large text and set a PIN." },
    // onboarding
    ob_lang: { hi: "अपनी भाषा चुनिए", mr: "तुमची भाषा निवडा", en: "Choose your language" },
    ob_hello: { hi: "नमस्ते, बोलो खाता में आपका स्वागत है। अब उधार लिखने की ज़रूरत नहीं, बस बोलिए।", mr: "नमस्कार, बोलो खाता मध्ये तुमचे स्वागत आहे. आता उधार लिहायची गरज नाही, फक्त बोला.", en: "Welcome to Bolo Khata. No more writing down udhaar. Just say it." },
    ob_title: { hi: "उधार बोलिए, लिखिए मत", mr: "उधार बोला, लिहू नका", en: "Say the udhaar. Don't write it." },
    ob_s1: { hi: "माइक दबाइए", mr: "माइक दाबा", en: "Tap the mic" },
    ob_s1b: { hi: "ब्राउज़र पूछे तो “अनुमति दें”", mr: "ब्राउझरने विचारल्यास “परवानगी द्या”", en: "Allow the microphone when asked" },
    ob_s2: { hi: "बोलिए", mr: "बोला", en: "Say it" },
    ob_s2b: { hi: "“रमेश ने 250 का सामान लिया, कल देगा”", mr: "“रमेशने 250 चे सामान घेतले, उद्या देईल”", en: "“Ramesh took 250 on credit, will pay tomorrow”" },
    ob_s3: { hi: "सुनिए और रुकिए", mr: "ऐका आणि थांबा", en: "Listen and wait" },
    ob_s3b: { hi: "5 सेकंड में अपने-आप सेव", mr: "5 सेकंदात आपोआप सेव्ह", en: "It saves by itself in 5 seconds" },
    ob_s4: { hi: "WhatsApp से याद दिलाइए", mr: "WhatsApp ने आठवण करा", en: "Remind on WhatsApp" },
    ob_s4b: { hi: "ग्राहक लिंक से UPI भुगतान करेगा", mr: "ग्राहक लिंकवरून UPI ने पैसे भरेल", en: "The customer pays by UPI from the link" },
    ob_start: { hi: "शुरू करें", mr: "सुरू करा", en: "Start" },
    ob_next: { hi: "आगे", mr: "पुढे", en: "Next" },
    // settings additions
    s_display: { hi: "दिखावट", mr: "दिसणे", en: "Display" },
    s_text: { hi: "अक्षरों का आकार", mr: "अक्षरांचा आकार", en: "Text size" },
    s_lang: { hi: "ऐप की भाषा", mr: "अॅपची भाषा", en: "App language" },
    s_lang_help: { hi: "दुकान के हर फ़ोन पर यही भाषा खुलेगी।", mr: "दुकानाच्या प्रत्येक फोनवर हीच भाषा उघडेल.", en: "Every phone in the shop opens in this language." },
    s_text_n: { hi: "सामान्य", mr: "सामान्य", en: "Normal" },
    s_text_l: { hi: "बड़े अक्षर", mr: "मोठी अक्षरे", en: "Large" },
    s_install: { hi: "फ़ोन पर ऐप की तरह रखें", mr: "फोनवर अॅपसारखे ठेवा", en: "Add to your phone like an app" },
    s_install_help: { hi: "होम स्क्रीन पर आइकन बन जाएगा, बिना ब्राउज़र खोले खुलेगा।", mr: "होम स्क्रीनवर आयकॉन येईल, ब्राउझर न उघडता उघडेल.", en: "Puts an icon on your home screen that opens without the browser." },
    s_install_btn: { hi: "होम स्क्रीन पर जोड़ें", mr: "होम स्क्रीनवर जोडा", en: "Add to home screen" },
    s_install_ios: { hi: "Chrome मेनू (⋮) में “होम स्क्रीन पर जोड़ें” चुनिए।", mr: "Chrome मेनू (⋮) मध्ये “होम स्क्रीनवर जोडा” निवडा.", en: "In the Chrome menu (⋮) choose “Add to Home screen”." },
    s_tour: { hi: "शुरुआती परिचय फिर से देखें", mr: "सुरुवातीची ओळख पुन्हा पहा", en: "Show the welcome again" },
    saved_check: { hi: "सेव हो गया", mr: "सेव्ह झाले", en: "Saved" },
    error: { hi: "कुछ गड़बड़ हुई। फिर कोशिश करें।", mr: "काहीतरी चुकले. पुन्हा प्रयत्न करा.", en: "Something went wrong. Try again." },
    // v2.2: inferred amounts, past dates, and "how it understood you"
    say_haan_tap: { hi: "रकम खाते के बाकी से निकाली है, इसलिए अपने-आप सेव नहीं होगी। “हाँ” बोलिए या बटन दबाइए।", mr: "रक्कम खात्यातील बाकीवरून काढली आहे, त्यामुळे आपोआप सेव्ह होणार नाही. “हो” बोला किंवा बटण दाबा.", en: "The amount was worked out from the ledger, so it won't save by itself. Say “yes” or tap Save." },
    s_dated_1: { hi: "कल की तारीख में", mr: "कालच्या तारखेला", en: "Dated yesterday" },
    s_dated_n: { hi: "{n} दिन पहले की तारीख में", mr: "{n} दिवसांपूर्वीच्या तारखेला", en: "Dated {n} days ago" },
    s_settle_full: { hi: "पूरा बाकी ({bal}) चुकाया", mr: "पूर्ण बाकी ({bal}) भरले", en: "Full balance ({bal}) paid" },
    s_settle_half: { hi: "बाकी {bal} का आधा", mr: "बाकी {bal} पैकी अर्धे", en: "Half of the {bal} balance" },
    how_title: { hi: "कैसे समझा?", mr: "कसे समजले?", en: "How it understood you" },
    how_paused: { hi: "रुका हुआ है, पढ़ने के बाद सेव दबाइए", mr: "थांबवले आहे, वाचून झाल्यावर सेव्ह दाबा", en: "Paused while you read; tap Save when ready" },
    tr_heard: { hi: "सुना", mr: "ऐकले", en: "Heard" },
    tr_alts: { hi: "{n} रीडिंग में से सबसे साफ़ चुनी", mr: "{n} वाचनांपैकी सर्वात स्पष्ट निवडले", en: "Picked the clearest of {n} readings" },
    tr_alts_same: { hi: "{n} रीडिंग देखीं, पहली ही सही थी", mr: "{n} वाचने पाहिली, पहिलेच बरोबर", en: "Checked {n} readings; the first was best" },
    tr_engine: { hi: "किसने पढ़ा", mr: "कोणी वाचले", en: "Read by" },
    tr_engine_rules: { hi: "ऐप के अपने नियम (बिना AI)", mr: "ॲपचे स्वतःचे नियम (AI शिवाय)", en: "Rules parser (works with no AI key)" },
    tr_engine_llm: { hi: "AI ने पढ़ा, नियमों ने जाँचा", mr: "AI ने वाचले, नियमांनी तपासले", en: "AI read it; rules checked dates, amounts and direction" },
    tr_engine_fallback: { hi: "AI नहीं मिला, ऐप के नियमों ने संभाला", mr: "AI मिळाले नाही, ॲपच्या नियमांनी सांभाळले", en: "AI didn't answer; rules parser took over" },
    tr_intent: { hi: "मतलब", mr: "अर्थ", en: "Understood as" },
    tr_sure: { hi: "{c}% भरोसा", mr: "{c}% खात्री", en: "{c}% sure" },
    tr_name: { hi: "नाम", mr: "नाव", en: "Name" },
    tr_amount: { hi: "रकम", mr: "रक्कम", en: "Amount" },
    tr_words: { hi: "शब्दों से गिना", mr: "शब्दांवरून मोजले", en: "from number words" },
    tr_from_ledger: { hi: "खाते के बाकी से निकाली", mr: "खात्यातील बाकीवरून काढली", en: "worked out from the ledger balance" },
    tr_type: { hi: "उधार या जमा", mr: "उधार की जमा", en: "Credit or payment" },
    tr_date: { hi: "तारीख", mr: "तारीख", en: "Date" },
    tr_match: { hi: "ग्राहक", mr: "ग्राहक", en: "Customer" },
    tr_match_known: { hi: "पुराना ग्राहक, बाकी {bal}", mr: "जुने ग्राहक, बाकी {bal}", en: "Existing customer, owes {bal}" },
    tr_match_new: { hi: "नया ग्राहक बनेगा", mr: "नवीन ग्राहक होईल", en: "Will be a new customer" },
    tr_save: { hi: "सेव", mr: "सेव्ह", en: "Saving" },
    tr_save_auto: { hi: "5 सेकंड में अपने-आप, जब तक आप “नहीं” न कहें", mr: "5 सेकंदात आपोआप, जोपर्यंत तुम्ही “नाही” म्हणत नाही", en: "Automatic in 5 s unless you say no" },
    tr_save_tap: { hi: "आपके “हाँ” का इंतज़ार", mr: "तुमच्या “हो” ची वाट", en: "Waits for your yes" },
    tr_i_entry: { hi: "एंट्री", mr: "नोंद", en: "a ledger entry" },
    tr_i_open: { hi: "स्क्रीन खोलनी है", mr: "स्क्रीन उघडायची आहे", en: "open a screen" },
    tr_i_dues: { hi: "सबका बाकी पूछा", mr: "सर्वांचे बाकी विचारले", en: "who owes money" },
    tr_why_type_reduce: { hi: "“कम/घटाओ/काट” = बाकी घटाना", mr: "“कमी/वजा” = बाकी कमी करणे", en: "“kam / ghatao / kaat” means take it off the balance" },
    tr_why_type_paid_word: { hi: "जमा वाला शब्द (जमा, चुकाया, UPI…)", mr: "जमा शब्द (जमा, भरले, UPI…)", en: "a payment word (jama, chukaya, paid, UPI…)" },
    tr_why_type_increase: { hi: "“बढ़ाओ/जोड़ो” = बाकी बढ़ाना", mr: "“वाढवा/जोडा” = बाकी वाढवणे", en: "“badhao / jodo” means add to the balance" },
    tr_why_type_gave_to: { hi: "“…को दिया” = दुकान ने सामान दिया", mr: "“…ला दिले” = दुकानाने माल दिला", en: "“…ko diya”: the shop gave them goods" },
    tr_why_type_credit_word: { hi: "उधार वाला शब्द (उधार, लिया, सामान…)", mr: "उधार शब्द (उधार, घेतले, माल…)", en: "a credit word (udhaar, liya, saman…)" },
    tr_why_type_subject_gave: { hi: "“…ने दिए” = ग्राहक ने पैसे दिए", mr: "“…ने दिले” = ग्राहकाने पैसे दिले", en: "“…ne diye”: the customer gave money" },
    tr_why_type_context: { hi: "पिछले सवाल से", mr: "मागच्या प्रश्नावरून", en: "carried over from the last question" },
    tr_why_type_default: { hi: "वाक्य में कोई इशारा नहीं, उधार माना", mr: "वाक्यात संकेत नाही, उधार धरले", en: "no clue in the sentence, so assumed credit" },
  };
  const SPEECH_LANG = { hi: "hi-IN", mr: "mr-IN", en: "en-IN" };
  // latn digits everywhere: shopkeepers read 6 not ६ on dates, same as amounts
  const LOCALE = { hi: "hi-IN-u-nu-latn", mr: "mr-IN-u-nu-latn", en: "en-IN" };
  const REL = { hi: ["आज", "कल", "परसों"], mr: ["आज", "उद्या", "परवा"], en: ["today", "tomorrow", "day after tomorrow"] };

  // ================================================================ state + helpers
  const store = {
    get: (k) => { try { return localStorage.getItem(k); } catch (_) { return null; } },
    set: (k, v) => { try { localStorage.setItem(k, v); } catch (_) {} },
  };
  const S = {
    lang: store.get("bk_lang") || "hi",
    ctx: null, pendingEntry: null, timer: null, rec: null, listening: false, config: {}, locked: false,
    custFilter: "all", custSort: "due", collectFilter: "all",
  };
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const t = (k, vars = {}) => String(UI[k]?.[S.lang] ?? UI[k]?.hi ?? k).replace(/\{(\w+)\}/g, (_, v) => vars[v] ?? "");
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const inr = (x) => "₹" + Math.round(Math.abs(+x || 0)).toLocaleString("en-IN");
  const parseTs = (ts) => new Date(String(ts).replace(" ", "T"));
  const startOfDay = (d) => { const x = new Date(d); x.setHours(0, 0, 0, 0); return x; };
  const todayIso = () => new Date().toLocaleDateString("en-CA");
  function dayDiff(iso) { return Math.round((startOfDay(new Date(iso + "T00:00:00")) - startOfDay(new Date())) / 864e5); }
  function fmtDate(d, opts = { day: "numeric", month: "short" }) { return new Intl.DateTimeFormat(LOCALE[S.lang], opts).format(d); }
  function whenLabel(iso) { const diff = dayDiff(iso); return diff >= 0 && diff <= 2 ? REL[S.lang][diff] : fmtDate(new Date(iso + "T00:00:00")); }
  function timeLabel(ts) { return parseTs(ts).toLocaleTimeString(LOCALE[S.lang], { hour: "numeric", minute: "2-digit" }); }
  function relTime(ts) {
    const days = Math.round((startOfDay(new Date()) - startOfDay(parseTs(ts))) / 864e5);
    const rtf = new Intl.RelativeTimeFormat(LOCALE[S.lang], { numeric: "auto" });
    if (days < 7) return rtf.format(-days, "day");
    if (days < 60) return rtf.format(-Math.round(days / 7), "week");
    return rtf.format(-Math.round(days / 30), "month");
  }
  function initials(name) {
    const p = String(name || "?").trim().split(/\s+/);
    const first = (w) => { const m = /^[ऀ-ॿ]/.test(w) ? w.match(/^[ऀ-ॿ][ा-्ऀ-ः]*/) : null; return m ? m[0] : Array.from(w)[0] || ""; };
    return (first(p[0]) + (p[1] ? first(p[1]) : "")).toUpperCase() || "?";
  }
  function avatarTone(name) { let h = 0; for (const ch of String(name)) h = (h * 31 + ch.codePointAt(0)) >>> 0; return "t" + (h % 6); }
  const avatar = (name, size = "") => `<span class="avatar ${avatarTone(name)} ${size}" aria-hidden="true">${esc(initials(name))}</span>`;

  // ================================================================ icons (one stroke set)
  const svg = (d) => `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const ICON = {
    mic: svg(`<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.5 21h7"/>`),
    home: svg(`<path d="M4 10.5 12 4l8 6.5V20a1 1 0 0 1-1 1h-5v-6h-4v6H5a1 1 0 0 1-1-1z"/>`),
    users: svg(`<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6 6 0 0 1 3.5 6"/>`),
    bell: svg(`<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2 2 0 0 0 4 0"/>`),
    chart: svg(`<path d="M4 20V4M4 20h16"/><path d="M8 16v-5M12 16V8M16 16v-3"/>`),
    gear: svg(`<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.6 1.6 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.6 1.6 0 0 0-1.8-.3 1.6 1.6 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.6 1.6 0 0 0-1-1.5 1.6 1.6 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.6 1.6 0 0 0 .3-1.8 1.6 1.6 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.6 1.6 0 0 0 1.5-1 1.6 1.6 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.6 1.6 0 0 0 1.8.3H9a1.6 1.6 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.6 1.6 0 0 0 1 1.5 1.6 1.6 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.6 1.6 0 0 0-.3 1.8V9a1.6 1.6 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.6 1.6 0 0 0-1.5 1z"/>`),
    wa: svg(`<path d="M4 20l1.3-3.9A8 8 0 1 1 8 18.8z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5l1-1.6-2-1-1 .8a4 4 0 0 1-1.7-1.7l.8-1-1-2z"/>`),
    phone: svg(`<path d="M5 4h3l1.5 4-2 1.5a11 11 0 0 0 7 7l1.5-2 4 1.5v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>`),
    plus: svg(`<path d="M12 5v14M5 12h14"/>`),
    minus: svg(`<path d="M5 12h14"/>`),
    search: svg(`<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/>`),
    cal: svg(`<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/>`),
    copy: svg(`<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a1 1 0 0 1 1-1h10"/>`),
    ext: svg(`<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>`),
    back: svg(`<path d="M15 5l-7 7 7 7"/>`),
    chev: svg(`<path d="m9 5 7 7-7 7"/>`),
    lock: svg(`<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>`),
    down: svg(`<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>`),
    check: svg(`<path d="m5 12 5 5 9-10"/>`),
    x: svg(`<path d="M6 6l12 12M18 6 6 18"/>`),
    quote: svg(`<path d="M20 12a8 8 0 0 1-11.6 7.1L4 20l1-4.2A8 8 0 1 1 20 12z"/><path d="M9 10.5h6M9 13.5h4"/>`),
    speaker: svg(`<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"/>`),
    install: svg(`<rect x="7" y="2.5" width="10" height="19" rx="2"/><path d="M12 7v7M9 11l3 3 3-3M10.5 18.5h3"/>`),
    store: svg(`<path d="M4 9.5 5.5 4h13L20 9.5M4 9.5h16v1a2.7 2.7 0 0 1-5.3.7 2.7 2.7 0 0 1-5.4 0A2.7 2.7 0 0 1 4 10.5zM5 12.5V20h14v-7.5"/><path d="M10 20v-4h4v4"/>`),
  };
  function fillIcons(root = document) { $$("[data-icon]", root).forEach((el) => { el.outerHTML = ICON[el.dataset.icon] || ""; }); }

  // ================================================================ api
  async function api(path, opts = {}) {
    const method = opts.method || "GET";
    const r = await fetch(path, { method, headers: { "Content-Type": "application/json" },
      body: method === "GET" ? undefined : JSON.stringify(opts.body || {}) });
    if (r.status === 401 && !path.startsWith("/api/auth/")) { showLock(); throw new Error("locked"); }
    if (!r.ok) {
      let detail = r.statusText;
      try { const j = await r.json(); detail = j.detail || detail; if (j.retry_after) detail += "|" + j.retry_after; } catch (_) {}
      const err = new Error(detail); err.status = r.status; throw err;
    }
    return r.json();
  }

  // ================================================================ speech out
  let voices = [];
  const loadVoices = () => { voices = window.speechSynthesis ? speechSynthesis.getVoices() : []; };
  if (window.speechSynthesis) { loadVoices(); speechSynthesis.onvoiceschanged = loadVoices; }
  // Prefer the most natural voice the device has: "Natural"/"Neural"/"Online" (Edge, Windows), "Premium"/"Enhanced" (Mac), then Google voices (Chrome).
  const vlang = (v) => (v.lang || "").replace("_", "-");
  const vq = (v) => (/natural|neural|online|premium|enhanced/i.test(v.name) ? 3 : /google/i.test(v.name) ? 2 : 0);
  function pickVoice(want) {
    const same = voices.filter((v) => vlang(v) === want).sort((a, b) => vq(b) - vq(a));
    if (want.startsWith("en") && !(same[0] && vq(same[0]) >= 3)) {
      const en = voices.filter((v) => /^en-(IN|GB|US|AU)/.test(vlang(v)) && vq(v) >= 2)
        .sort((a, b) => vq(b) - vq(a) || (vlang(b) === "en-IN") - (vlang(a) === "en-IN"));
      if (en[0] && (!same[0] || vq(en[0]) > vq(same[0]))) return en[0];
    }
    return same[0] || voices.find((v) => vlang(v) === "hi-IN") || voices.find((v) => vlang(v).startsWith("en-IN")) || null;
  }
  function speak(text) {
    return new Promise((resolve) => {
      if (!window.speechSynthesis || !text) return resolve();
      speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text);
      const want = SPEECH_LANG[S.lang];
      u.lang = want;
      const v = pickVoice(want);
      u.voice = v; if (v?.lang) u.lang = v.lang.replace("_", "-");
      u.rate = want.startsWith("en") ? 1 : 1.02;
      let done = false;
      const fin = () => { if (!done) { done = true; resolve(); } };
      u.onend = fin; u.onerror = fin;
      setTimeout(fin, Math.min(12000, 1500 + text.length * 90));   // never hang the flow
      speechSynthesis.speak(u);
    });
  }

  // ================================================================ speech in
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  function listen({ onInterim, short = false } = {}) {
    return new Promise((resolve, reject) => {
      if (!SR) return canRecord() ? listenRecorded().then(resolve, reject) : reject(new Error("nospeech"));
      stopListening();
      const rec = new SR();
      rec.lang = SPEECH_LANG[S.lang];
      rec.interimResults = true;
      // Keep listening through short pauses: a shopkeeper stops mid-sentence to think ("Ramesh ne... 250 ka... kal dega").
      // The entry ends after HUSH ms of silence, a tap on the mic, or MAX ms. Android Chrome repeats results in continuous mode, so it keeps one-shot.
      const long = !short && !/Android/i.test(navigator.userAgent);
      rec.continuous = long;
      rec.maxAlternatives = 3;
      const HUSH = 2000, MAX = 15000;
      let finalText = "", quiet = null;
      const done = () => { try { rec.stop(); } catch (_) {} };
      const hard = long ? setTimeout(done, MAX) : null;
      const clear = () => { clearTimeout(quiet); clearTimeout(hard); };
      S.lastAlts = [];
      rec.onresult = (ev) => {
        let fin = "", interim = "";
        const join = (a, b) => (a && b && !/^\s/.test(b) ? a + " " + b : a + b);
        for (let i = 0; i < ev.results.length; i++) {
          const r = ev.results[i];
          if (r.isFinal) {
            // other readings of the same words; the server keeps the most complete one
            if (i >= ev.resultIndex && r.length > 1 && r[0].transcript) S.lastAlts = Array.from(r).slice(1, 3).map((a) => join(fin, a.transcript).trim());
            fin = join(fin, r[0].transcript);
          } else interim = join(interim, r[0].transcript);
        }
        finalText = fin;
        onInterim && onInterim(join(fin, interim));
        if (long) { clearTimeout(quiet); quiet = setTimeout(done, HUSH); }
      };
      rec.onerror = (ev) => { clear(); S.listening = false; setMic(false); reject(new Error(ev.error)); };
      rec.onend = () => { clear(); S.listening = false; setMic(false); resolve(finalText.trim()); };
      S.rec = rec; S.listening = true;
      if (!short) { setMic(true); if (long) setHint(t("tap_stop")); }
      try { rec.start(); } catch (e) { reject(e); }
    });
  }
  // Browsers without built-in recognition: record a clip and let the server transcribe it (only when STT_API_KEY is set).
  const canRecord = () => !!(S.config.stt && window.MediaRecorder && navigator.mediaDevices?.getUserMedia);
  const canListen = () => !!SR || canRecord();
  async function listenRecorded() {
    stopListening();
    let stream;
    try { stream = await navigator.mediaDevices.getUserMedia({ audio: true }); }
    catch (e) { throw new Error(e.name === "NotAllowedError" || e.name === "SecurityError" ? "not-allowed" : "audio-capture"); }
    const mime = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4", "audio/ogg;codecs=opus"].find((m) => MediaRecorder.isTypeSupported(m)) || "";
    const rec = new MediaRecorder(stream, mime ? { mimeType: mime } : undefined);
    const chunks = [];
    S.recorder = rec; S.recDiscard = false; S.listening = true; setMic(true);
    setHint(t("tap_stop"));
    let ac, timer;
    const t0 = Date.now(); let spoke = false, quietSince = Date.now();
    try {
      ac = new (window.AudioContext || window.webkitAudioContext)();
      const an = ac.createAnalyser(); an.fftSize = 512;
      ac.createMediaStreamSource(stream).connect(an);
      const buf = new Uint8Array(an.fftSize);
      timer = setInterval(() => {
        an.getByteTimeDomainData(buf);
        let sum = 0; for (const v of buf) sum += ((v - 128) / 128) ** 2;
        const loud = Math.sqrt(sum / buf.length) > 0.03, now = Date.now();
        if (loud) { spoke = true; quietSince = now; }
        if ((spoke && now - quietSince > 1200) || (!spoke && now - t0 > 6000) || now - t0 > 9000) { if (rec.state !== "inactive") rec.stop(); }
      }, 100);
    } catch (_) { timer = setTimeout(() => { if (rec.state !== "inactive") rec.stop(); }, 6000); }
    return new Promise((resolve, reject) => {
      rec.ondataavailable = (ev) => { if (ev.data && ev.data.size) chunks.push(ev.data); };
      rec.onerror = () => reject(new Error("audio-capture"));
      rec.onstop = async () => {
        clearInterval(timer); clearTimeout(timer);
        stream.getTracks().forEach((tr) => tr.stop()); try { ac && ac.close(); } catch (_) {}
        S.recorder = null; S.listening = false; setMic(false);
        const blob = new Blob(chunks, { type: rec.mimeType || mime || "audio/webm" });
        if (S.recDiscard || blob.size < 1500) return resolve("");
        setHint(t("thinking"));
        try {
          const r = await fetch(`/api/transcribe?lang=${S.lang}`, { method: "POST", headers: { "Content-Type": blob.type }, body: blob });
          if (r.status === 401) { showLock(); return reject(new Error("locked")); }
          if (!r.ok) return resolve("");
          resolve(((await r.json()).text || "").trim());
        } catch (_) { reject(new Error("network")); }
        finally { setHint(t("tap")); }
      };
      rec.start();
    });
  }
  function stopListening() {
    if (S.rec) { try { S.rec.abort(); } catch (_) {} S.rec = null; }
    if (S.recorder && S.recorder.state !== "inactive") { S.recDiscard = true; try { S.recorder.stop(); } catch (_) {} }
    S.listening = false; setMic(false);
  }
  function setHint(text) { const h = $("#micHint"); if (h) h.textContent = text; }
  function setMic(on) {
    for (const m of [$("#mic"), $("#fab"), $("#sideSpeak")]) {
      if (!m) continue;
      m.classList.toggle("listening", on);
      m.setAttribute("aria-pressed", on ? "true" : "false");
    }
    setHint(on ? t("listening") : t("tap"));
  }

  // ================================================================ offline queue
  const Q_KEY = "bk_queue";
  const queue = () => { try { return JSON.parse(store.get(Q_KEY) || "[]"); } catch (_) { return []; } };
  const setQueue = (q) => { store.set(Q_KEY, JSON.stringify(q)); renderOffline(); };
  function renderOffline() {
    const q = queue(); const el = $("#offline");
    if (!navigator.onLine || q.length) { el.hidden = false; el.textContent = t("offline", { n: q.length }); } else el.hidden = true;
  }
  async function flushQueue() {
    if (!navigator.onLine) return;
    const q = queue(); if (!q.length) return;
    setQueue([]);
    for (const item of q) { await handleText(item.text, { source: "offline" }); await waitForSheetClose(); }
  }
  function waitForSheetClose() {
    return new Promise((res) => { const iv = setInterval(() => { if ($("#sheet").hidden) { clearInterval(iv); res(); } }, 300); });
  }
  addEventListener("online", () => { renderOffline(); flushQueue(); });
  addEventListener("offline", renderOffline);

  // ================================================================ voice: the core flow
  async function onMic() {
    if (S.locked) return;
    if (!$("#mic")) { location.hash = "#/"; await new Promise((r) => setTimeout(r, 80)); }   // speak from any screen
    if (S.listening && S.recorder) { S.recorder.stop(); return; }                           // tap again = done
    if (S.listening && S.rec) { try { S.rec.stop(); } catch (_) { stopListening(); } return; }  // tap again = done, keep what was heard
    if (S.listening) { stopListening(); return; }
    if (!canListen()) { showReply(t("no_speech")); $("#typeInput")?.focus(); return; }
    window.speechSynthesis?.cancel();
    setHeard("");
    try {
      const text = await listen({ onInterim: (s) => setHeard(s, true) });
      if (!text) { showReply(t("didnt_hear")); return; }
      setHeard(text);
      await handleText(text, { alternatives: S.lastAlts });
    } catch (e) {
      if (e.message === "locked") return;
      if (e.message === "not-allowed" || e.message === "audio-capture") showReply(t("mic_denied"));
      else if (e.message === "network" && !navigator.onLine) showReply(t("offline", { n: queue().length }));
      else if (e.message !== "aborted") showReply(t("didnt_hear"));
    }
  }
  function setHeard(text, live = false) {
    const el = $("#heard"); if (!el) return;
    el.textContent = text ? (live ? text : "“" + text + "”") : "";
    el.classList.toggle("live", live);
  }

  async function handleText(text, opts = {}) {
    S.lastSource = opts.source || "voice";
    text = (text || "").trim();
    if (!text) return;
    if (!navigator.onLine) { setQueue([...queue(), { text, at: Date.now(), lang: S.lang }]); showReply(t("offline", { n: queue().length })); return; }
    setHint(t("thinking"));
    let res;
    try {
      const alts = (opts.alternatives || []).filter((a) => a && a !== text).slice(0, 2);
      res = await api("/api/interpret", { method: "POST", body: { text, lang: S.lang, context: S.ctx, ...(alts.length ? { alternatives: alts } : {}) } });
      S.lastTrace = res.trace || null;
      if (res.heard && res.heard !== text) setHeard(res.heard);
    } catch (e) {
      if (e.message === "locked") return;
      if (e.status && e.status < 500) { showReply(t("didnt_hear")); return; }
      setQueue([...queue(), { text, at: Date.now(), lang: S.lang }]);
      showReply(t("offline", { n: queue().length }));
      return;
    } finally { setHint(t("tap")); }
    await route(res);
  }

  async function route(res) {
    switch (res.kind) {
      case "confirm": S.ctx = null; return openConfirm(res.entry, res.say);
      case "multi": S.ctx = null; return openMulti(res.entries, res.say);
      case "sequence":
        S.ctx = null;
        for (const part of res.texts) { await handleText(part, { source: S.lastSource }); await waitForSheetClose(); }
        return;
      case "clarify":
        S.ctx = { awaiting: res.awaiting, ...res.pending };
        showReply(res.say); await speak(res.say); return followUp();
      case "choose": S.ctx = null; return openChoose(res);
      case "remind": S.ctx = null; showReply(res.say, remindHTML(res)); wireReminderButtons($("#reply")); return speak(res.say);
      case "brief": S.ctx = null; showReply(res.say, briefHTML(res.list)); return speak(res.say);
      case "open": S.ctx = null; showReply(""); location.hash = res.route; toast(res.say); return speak(res.say);   // "vasooli dikhao"
      case "promise": case "undone": S.ctx = null; showReply(res.say); refreshAll(); return speak(res.say);
      case "answer": S.ctx = null; showReply(res.say); return speak(res.say);
      default: S.ctx = null; showReply(res.say || t("didnt_hear")); return speak(res.say);
    }
  }
  async function followUp() {                      // ask for the missing piece and listen right away
    if (!canListen()) { $("#typeInput")?.focus(); return; }
    try {
      setHeard("");
      const text = await listen({ onInterim: (s) => setHeard(s, true) });
      if (text) { setHeard(text); await handleText(text); } else S.ctx = null;
    } catch (_) { /* the mic can be tapped again; context is kept */ }
  }

  // ================================================================ sheets
  function openSheet(html) {
    const card = $("#sheetCard");
    card.innerHTML = html;
    $("#toast").hidden = true;                       // never let an Undo bar cover the buttons
    $("#sheet").hidden = false;
    document.body.classList.add("sheet-open");
    return card;
  }
  function closeSheet() { $("#sheet").hidden = true; $("#sheetCard").innerHTML = ""; document.body.classList.remove("sheet-open"); }
  function dismissSheet() { S.pendingEntry = null; clearTimer(); stopListening(); closeSheet(); }
  $("#sheet").addEventListener("click", (ev) => { if (ev.target.id === "sheet") dismissSheet(); });
  addEventListener("keydown", (ev) => { if (ev.key === "Escape" && !$("#sheet").hidden) dismissSheet(); });
  // keep keyboard focus inside the open card (a dialog), wrapping at either end
  addEventListener("keydown", (ev) => {
    if (ev.key !== "Tab" || $("#sheet").hidden) return;
    const f = $$('#sheetCard button, #sheetCard a[href], #sheetCard input, #sheetCard summary, #sheetCard [tabindex]:not([tabindex="-1"])')
      .filter((e) => e.offsetParent !== null && !e.disabled);
    if (!f.length) return;
    const first = f[0], last = f[f.length - 1], inside = $("#sheetCard").contains(document.activeElement);
    if (ev.shiftKey && (document.activeElement === first || !inside)) { ev.preventDefault(); last.focus(); }
    else if (!ev.shiftKey && (document.activeElement === last || !inside)) { ev.preventDefault(); first.focus(); }
  });

  function slipHTML(e) {
    return `<div class="slip ${e.type}">
      <div class="slip-top">${avatar(e.name, "lg")}<div class="slip-who"><div class="s-name">${esc(e.name)}</div>
        ${e.is_new ? `<span class="pill neutral">${t("new_cust")}</span>` : (e.balance > 0 ? `<span class="s-bal">${t("owes")} ${inr(e.balance)}</span>` : "")}</div>
        <span class="pill ${e.type === "credit" ? "red" : "green"}">${t(e.type)}</span></div>
      <div class="s-amt num">${e.type === "credit" ? "+" : "−"}${inr(e.amount)}</div>
      ${e.inferred ? `<div class="s-infer">${esc(t(e.inferred === "settle_half" ? "s_settle_half" : "s_settle_full", { bal: inr(e.balance) }))}</div>` : ""}
      ${e.note ? `<div class="s-meta">${esc(e.note)}</div>` : ""}
      ${e.days_ago ? `<div class="s-promise">${ICON.cal}${esc(t(e.days_ago === 1 ? "s_dated_1" : "s_dated_n", { n: e.days_ago }))}</div>` : ""}
      ${e.promise_date && e.type === "credit" ? `<div class="s-promise">${ICON.cal}${esc(t("promise_line", { when: whenLabel(e.promise_date) }))}</div>` : ""}
      ${e.transcript ? `<div class="s-heard">${t("heard")}: “${esc(e.transcript)}”</div>` : ""}
    </div>`;
  }

  // "How it understood you": the steps behind one sentence, so the logic is visible, not just the result
  function traceHTML(steps) {
    if (!steps || !steps.length) return "";
    const row = (label, value, sub) => `<li><span class="tr-k">${esc(label)}</span><span class="tr-v">${value}${sub ? `<small>${esc(sub)}</small>` : ""}</span></li>`;
    const rows = steps.map((s) => {
      switch (s.k) {
        case "heard": return row(t("tr_heard"), `“${esc(s.v)}”`);
        case "alts": return row("", esc(t(s.picked ? "tr_alts" : "tr_alts_same", { n: s.v })));
        case "engine": return row(t("tr_engine"), esc(t("tr_engine_" + s.v)));
        case "intent": return row(t("tr_intent"), esc(UI["tr_i_" + s.v] ? t("tr_i_" + s.v) : s.v), s.conf != null ? t("tr_sure", { c: Math.round(s.conf * 100) }) : "");
        case "name": return row(t("tr_name"), esc(s.v));
        case "amount": return row(t("tr_amount"), `<b class="num">${inr(s.v)}</b>`, s.from ? t("tr_from_ledger") : s.words ? t("tr_words") : "");
        case "type": return row(t("tr_type"), `<b>${esc(t(s.v))}</b>`, UI["tr_why_" + s.why] ? t("tr_why_" + s.why) : "");
        case "date": return row(t("tr_date"), esc(t(s.v === 1 ? "s_dated_1" : "s_dated_n", { n: s.v })));
        case "promise": return row(t("tr_date"), esc(t("promise_line", { when: whenLabel(s.v) })));
        case "match": return s.v === "ambiguous" ? "" : row(t("tr_match"), esc(s.v === "new" ? t("tr_match_new") : t("tr_match_known", { bal: inr(s.bal || 0) })));
        case "save": return row(t("tr_save"), esc(t(s.v === "tap" ? "tr_save_tap" : "tr_save_auto")));
        default: return "";
      }
    }).join("");
    return `<details class="trace" id="trace"><summary>${ICON.info || ""}${t("how_title")}</summary><ol>${rows}</ol></details>`;
  }

  async function openConfirm(entry, sayText) {
    S.pendingEntry = entry;
    const card = openSheet(`${slipHTML(entry)}
      ${entry.needs_tap ? "" : `<div class="countdown" aria-hidden="true"><i id="cd"></i></div>`}
      <p class="note" id="confirmNote">${t(entry.needs_tap ? "say_haan_tap" : "say_haan")}</p>
      <div class="sheet-actions">
        <button class="btn outline lg" id="noBtn" type="button">${t("cancel")}</button>
        <button class="btn ink lg" id="yesBtn" type="button">${ICON.check}${t("save")}</button>
      </div>
      <button class="link-btn" id="swapBtn" type="button">${entry.type === "credit" ? t("swap_to_payment") : t("swap_to_credit")}</button>
      ${entry.is_new && entry.similar?.length ? `<div class="similar"><div class="label">${t("did_you_mean")}</div>
        <div class="chips">${entry.similar.slice(0, 3).map((c) => `<button class="chip" type="button" data-sim="${c.id}">${esc(c.name)} <span class="num muted">${inr(c.balance)}</span></button>`).join("")}</div></div>` : ""}
      ${traceHTML(S.lastTrace)}`);
    const tr = $("#trace", card);
    if (tr) tr.addEventListener("toggle", () => {             // reading the steps pauses the auto-save
      if (!tr.open || S.pendingEntry !== entry) return;
      clearTimer(); entry.needs_tap = true;
      const cd = $(".countdown", card); if (cd) cd.remove();
      const n = $("#confirmNote", card); if (n) n.textContent = t("how_paused");
    });
    $("#yesBtn").onclick = () => saveEntry();
    $("#noBtn").onclick = () => rejectEntry();
    $("#swapBtn").onclick = async () => {
      clearTimer(); stopListening();
      entry.type = entry.type === "credit" ? "payment" : "credit";
      entry.type_defaulted = false; S.lastTrace = null;                // the owner decided; the old reasoning no longer applies
      if (entry.type === "payment") entry.promise_date = null;          // a payment is not a promise
      const r = await api("/api/confirm-text", { method: "POST", body: { entry, lang: S.lang } });
      openConfirm(entry, r.say);
    };
    $$("[data-sim]", card).forEach((b) => b.onclick = async () => {
      clearTimer(); stopListening();
      const c = entry.similar.find((x) => String(x.id) === b.dataset.sim);
      const spoken = entry.name;
      Object.assign(entry, { customer_id: c.id, name: c.name, is_new: false, similar: [], balance: c.balance });
      api(`/api/customers/${c.id}/alias`, { method: "POST", body: { alias: spoken } }).catch(() => {});   // learn the nickname
      const r = await api("/api/confirm-text", { method: "POST", body: { entry, lang: S.lang } });
      openConfirm(entry, r.say);
    });
    $("#yesBtn").focus();
    await speak(sayText);
    if (S.pendingEntry !== entry) return;
    if (!entry.needs_tap) {
      startCountdown(entry, () => saveEntry());
      // WCAG 2.2.1: any key or touch on the card (other than Save / No) stops the clock, so nobody is rushed
      const pause = (ev) => {
        const onAction = ev.target.closest("#yesBtn, #noBtn");
        if (onAction && (ev.type === "pointerdown" || ev.key === "Enter" || ev.key === " ")) return;   // that is the answer
        if (S.pendingEntry !== entry || !S.timer) return;
        clearTimer(); entry.needs_tap = true;
        $(".countdown", card)?.remove();
        const n = $("#confirmNote", card); if (n) n.textContent = t("how_paused");
      };
      card.addEventListener("keydown", pause);
      card.addEventListener("pointerdown", pause);
    }
    listenYesNo(entry, () => saveEntry());
  }
  function startCountdown(token, onDone) {
    clearTimer();
    const bar = $("#cd"); const total = 5000; const start = Date.now();
    S.timer = setInterval(() => {
      const left = Math.max(0, total - (Date.now() - start));
      if (bar) bar.style.transform = `scaleX(${left / total})`;
      if (left <= 0) { clearTimer(); if (S.pendingEntry === token) onDone(); }
    }, 100);
  }
  function clearTimer() { if (S.timer) { clearInterval(S.timer); S.timer = null; } }
  async function listenYesNo(token, onYes) {
    if (!SR) return;
    try {
      const text = await listen({ short: true });
      if (S.pendingEntry !== token || !text) return;
      const r = await api("/api/interpret", { method: "POST", body: { text, lang: S.lang, context: { awaiting: "confirm", ...(entry.name ? { name: entry.name, type: entry.type, type_defaulted: !!entry.type_defaulted, promise_date: entry.promise_date || null } : {}) } } });
      if (S.pendingEntry !== token) return;
      if (r.kind === "confirm" || r.kind === "clarify") S.lastTrace = r.trace || null;   // a correction brings its own reasoning
      if (r.kind === "yes") onYes();
      else if (r.kind === "no") rejectEntry(r.say);
      else if (r.kind === "confirm" || r.kind === "clarify") { clearTimer(); S.pendingEntry = null; closeSheet(); route(r); }   // corrected themselves
    } catch (_) { /* the countdown still runs */ }
  }

  function entryBody(e) {
    return { customer_id: e.customer_id, name: e.name, amount: e.amount, type: e.type, note: e.note, transcript: e.transcript,
      lang: S.lang, source: S.lastSource || "voice", promise_date: e.type === "credit" ? (e.promise_date || null) : null,
      days_ago: e.days_ago || null };
  }
  async function saveEntry() {
    const e = S.pendingEntry; if (!e) return;
    S.pendingEntry = null; clearTimer(); stopListening(); closeSheet();
    try {
      const r = await api("/api/entries", { method: "POST", body: entryBody(e) });
      showReply(r.say);
      toast(r.say, async () => { await api(`/api/entries/${r.entry.id}/cancel`, { method: "POST" }); showReply(t("undone")); refreshAll(); });
      refreshAll(); speak(r.say);
    } catch (err) {
      if (err.message === "locked") return;
      setQueue([...queue(), { text: e.transcript || `${e.name} ${e.amount} ${e.type === "credit" ? "udhaar" : "jama"}`, at: Date.now() }]);
      showReply(t("offline", { n: queue().length }));
    }
  }
  function rejectEntry(sayText) {
    S.pendingEntry = null; clearTimer(); stopListening(); closeSheet();
    const msg = sayText || t("not_saved");
    showReply(msg); speak(msg);
  }

  async function openMulti(entries, sayText) {
    const token = { multi: entries };
    S.pendingEntry = token;
    openSheet(`<h2 class="sheet-title">${t("multi_title", { n: entries.length })}</h2>
      <ul class="multi">${entries.map((e) => `<li>${avatar(e.name)}<span class="who"><b>${esc(e.name)}</b>
        <small>${[e.is_new ? t("new_cust") : "", e.promise_date ? t("promise_line", { when: whenLabel(e.promise_date) }) : ""].filter(Boolean).map(esc).join(", ") || t(e.type)}</small></span>
        <span class="amt num ${e.type}">${e.type === "credit" ? "+" : "−"}${inr(e.amount)}</span></li>`).join("")}</ul>
      <div class="countdown" aria-hidden="true"><i id="cd"></i></div>
      <p class="note">${t("say_haan")}</p>
      <div class="sheet-actions">
        <button class="btn outline lg" id="noBtn" type="button">${t("cancel")}</button>
        <button class="btn ink lg" id="yesBtn" type="button">${ICON.check}${t("save_all")}</button>
      </div>`);
    const save = async () => {
      if (S.pendingEntry !== token) return;
      S.pendingEntry = null; clearTimer(); stopListening(); closeSheet();
      try {
        const r = await api("/api/entries/batch", { method: "POST", body: { lang: S.lang, entries: entries.map(entryBody) } });
        showReply(r.say);
        toast(r.say, async () => {
          for (const x of r.entries) await api(`/api/entries/${x.id}/cancel`, { method: "POST" });
          showReply(t("undone")); refreshAll();
        });
        refreshAll(); speak(r.say);
      } catch (err) { if (err.message !== "locked") showReply(t("error")); }
    };
    $("#yesBtn").onclick = save;
    $("#noBtn").onclick = () => rejectEntry();
    $("#yesBtn").focus();
    await speak(sayText);
    if (S.pendingEntry !== token) return;
    startCountdown(token, save);
    listenYesNo(token, save);
  }

  async function openChoose(res) {
    const pending = res.pending;
    const card = openSheet(`<h2 class="sheet-title">${esc(res.say)}</h2>
      <div class="choices">
        ${res.candidates.map((c) => `<button type="button" data-id="${c.id}">${avatar(c.name)}<span>${esc(c.name)}</span><span class="num muted">${inr(c.balance)}</span></button>`).join("")}
        ${res.for === "entry" ? `<button type="button" data-new="1"><span class="avatar plus">${ICON.plus}</span><span>${esc(t("new_with_name", { name: pending.name }))}</span><span></span></button>` : ""}
      </div>`);
    $$("button", card).forEach((b) => b.onclick = async () => {
      closeSheet();
      if (res.for === "balance") { location.hash = `#/c/${b.dataset.id}`; return; }
      const c = res.candidates.find((x) => String(x.id) === b.dataset.id);
      const entry = b.dataset.new ? { ...pending, customer_id: null, is_new: true } : { ...pending, customer_id: c.id, name: c.name, is_new: false, balance: c.balance };
      const r = await api("/api/confirm-text", { method: "POST", body: { entry, lang: S.lang } });
      openConfirm(entry, r.say);
    });
    speak(res.say);
  }

  // manual entry: for anyone who would rather type
  async function openEntryForm({ customer = null, type = "credit" } = {}) {
    let list = [];
    try { list = await api("/api/customers"); } catch (e) { if (e.message === "locked") return; }
    const card = openSheet(`<div class="sheet-head"><h2 class="sheet-title">${t("new_entry")}</h2>
        <button class="icon-btn" type="button" id="formClose" aria-label="${t("f_close")}">${ICON.x}</button></div>
      <form id="entryForm" class="form" autocomplete="off" novalidate>
        <div class="seg" role="radiogroup">
          <button type="button" role="radio" data-type="credit" class="seg-red">${ICON.plus}${t("gave_credit")}</button>
          <button type="button" role="radio" data-type="payment" class="seg-green">${ICON.minus}${t("got_payment")}</button>
        </div>
        <label class="field"><span>${t("f_customer")}</span>
          <input id="fName" list="custList" maxlength="60" required value="${esc(customer?.name || "")}" ${customer ? "readonly" : ""}>
          <datalist id="custList">${list.map((c) => `<option value="${esc(c.name)}"></option>`).join("")}</datalist></label>
        <label class="field"><span>${t("f_amount")}</span><input id="fAmt" inputmode="decimal" maxlength="10" required></label>
        <label class="field"><span>${t("f_note")}</span><input id="fNote" maxlength="120"></label>
        <label class="field" id="fPromiseWrap"><span>${t("f_promise")}</span><input id="fPromise" type="date" min="${todayIso()}"></label>
        <p class="form-err" id="fErr" role="alert"></p>
        <button class="btn ink lg block" type="submit">${t("f_save")}</button>
      </form>`);
    let ftype = type;
    const paint = () => {
      $$("[data-type]", card).forEach((b) => b.setAttribute("aria-checked", String(b.dataset.type === ftype)));
      $("#fPromiseWrap").hidden = ftype !== "credit";
    };
    $$("[data-type]", card).forEach((b) => b.onclick = () => { ftype = b.dataset.type; paint(); });
    paint();
    $("#formClose").onclick = closeSheet;
    (customer ? $("#fAmt") : $("#fName")).focus();
    $("#entryForm").onsubmit = async (ev) => {
      ev.preventDefault();
      const name = $("#fName").value.trim();
      const amount = parseFloat($("#fAmt").value.replace(/[,₹\s]/g, ""));
      if (!name || !(amount > 0) || amount > 1e7) { $("#fErr").textContent = t("f_bad"); return; }
      const match = customer || list.find((c) => c.name.toLowerCase() === name.toLowerCase());
      try {
        const r = await api("/api/entries", { method: "POST", body: {
          customer_id: match ? match.id : null, name: match ? null : name, amount, type: ftype,
          note: $("#fNote").value.trim() || null, lang: S.lang, source: "manual",
          promise_date: ftype === "credit" ? ($("#fPromise").value || null) : null } });
        closeSheet();
        toast(r.say, async () => { await api(`/api/entries/${r.entry.id}/cancel`, { method: "POST" }); refreshAll(); });
        refreshAll();
      } catch (e) { if (e.message !== "locked") $("#fErr").textContent = t("error"); }
    };
  }

  // ================================================================ reminders
  function remindHTML(r) {
    return `<div class="btn-row"><a class="btn wa" href="${esc(r.whatsapp_url)}" target="_blank" rel="noopener noreferrer" data-remind="${r.customer_id}">${ICON.wa}${t("remind")}</a>
      <a class="btn ghost" href="#/c/${r.customer_id}">${esc(r.name)}${ICON.chev}</a></div>`;
  }
  function wireReminderButtons(root) {
    if (!root) return;
    $$("[data-remind]", root).forEach((a) => a.addEventListener("click", () => {
      api(`/api/customers/${a.dataset.remind}/reminded`, { method: "POST", body: { channel: a.dataset.channel || "whatsapp" } })
        .then(() => setTimeout(() => { const h = location.hash || "#/"; if (h === "#/collect") viewCollect(); else refreshCounts(); }, 600))
        .catch(() => {});
    }));
  }
  function reasonPill(x) {
    if (x.reason === "overdue") return `<span class="pill red">${esc(t("st_overdue"))}, ${esc(whenLabel(x.promise_date))}</span>`;
    if (x.reason === "today") return `<span class="pill amber">${t("st_today")}</span>`;
    if (x.reason === "old") return `<span class="pill amber">${esc(t("st_old", { d: x.days }))}</span>`;
    return `<span class="pill neutral">${t("st_due")}</span>`;
  }
  function briefHTML(list) {
    return `<ul class="rows compact">${list.map((x) => `<li><a href="#/c/${x.customer_id}">${avatar(x.name, "sm")}
      <span class="row-main"><b>${esc(x.name)}</b>${reasonPill(x)}</span><span class="num amt credit">${inr(x.balance)}</span></a></li>`).join("")}</ul>`;
  }

  // ================================================================ toast + reply
  let toastTimer;
  function toast(msg, onUndo) {
    const el = $("#toast");
    el.innerHTML = `<span class="toast-msg">${onUndo ? `<span class="tick">${ICON.check}</span>` : ""}<span>${esc(msg)}</span></span>${onUndo ? `<button id="undoBtn" type="button">${t("undo")}</button>` : ""}`;
    el.classList.remove("in"); void el.offsetWidth; el.classList.add("in");
    el.hidden = false;
    if (onUndo) $("#undoBtn").onclick = () => { el.hidden = true; onUndo(); };
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { el.hidden = true; }, onUndo ? 30000 : 3000);    // 30 s to undo
  }
  function showReply(msg, extraHTML) {
    const el = $("#reply");
    if (!el) { if (msg) toast(msg); return; }
    el.innerHTML = msg ? `<p>${esc(msg)}</p>${extraHTML || ""}` : "";
    el.hidden = !msg;
  }

  // ================================================================ shared view parts
  const listenBtn = (key) => `<button class="btn ghost listen" type="button" data-help="${key}" aria-label="${t("listen_help")}">${ICON.speaker}<span>${t("listen_help")}</span></button>`;
  function pageHead(title, sub, actions = "", help = "") {
    return `<header class="page-head"><div class="ph-text"><h1>${title}</h1>${sub ? `<p class="sub">${sub}</p>` : ""}</div><div class="head-actions">${help ? listenBtn(help) : ""}${actions}</div></header>`;
  }
  // spoken help: tap "Listen" and the screen explains itself (for anyone who reads slowly or not at all)
  document.addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-help]"); if (!b) return;
    if (b.classList.contains("speaking")) { window.speechSynthesis?.cancel(); b.classList.remove("speaking"); return; }
    $$("[data-help].speaking").forEach((x) => x.classList.remove("speaking"));
    b.classList.add("speaking");
    speak(t(b.dataset.help)).then(() => b.classList.remove("speaking"));
  });
  // numbers count up once when a screen first shows them (skipped when the user prefers less motion)
  const calm = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
  function countUp(root) {
    if (calm()) return;
    $$("[data-count]", root).forEach((el) => {
      const to = +el.dataset.count, pre = el.dataset.prefix || "", t0 = performance.now(), dur = 600;
      if (!(to > 0)) return;
      const step = (now) => {
        const k = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - k, 3);
        el.textContent = pre + Math.round(to * e).toLocaleString("en-IN");
        if (k < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    });
  }
  const money = (v, cls = "") => `<div class="k-val num ${cls}" data-count="${Math.round(Math.abs(+v || 0))}" data-prefix="₹">${inr(v)}</div>`;
  function statusOf(c) {
    const today = todayIso();
    if (c.balance < 0) return ["blue", t("st_advance")];
    if (c.balance <= 0) return ["green", t("st_clear")];
    if (c.promise_date && c.promise_date < today) return ["red", t("st_overdue")];
    if (c.promise_date === today) return ["amber", t("st_today")];
    if (c.promise_date) return ["neutral", t("st_promised", { when: whenLabel(c.promise_date) })];
    if ((c.days || 0) > 30) return ["amber", t("st_old", { d: c.days })];
    return ["neutral", t("st_due")];
  }
  function entryRow(e) {
    return `<li class="${e.status === "cancelled" ? "cancelled" : ""}"><a href="#/c/${e.customer_id}">
      ${avatar(e.customer_name, "sm")}
      <span class="row-main"><b>${esc(e.customer_name)}</b><small>${t(e.type)}${e.note ? ", " + esc(e.note) : ""}</small></span>
      <span class="row-end"><span class="num amt ${e.type}">${e.type === "credit" ? "+" : "−"}${inr(e.amount)}</span>
      <small>${dayDiff(e.created_at.slice(0, 10)) === 0 ? esc(timeLabel(e.created_at)) : esc(fmtDate(parseTs(e.created_at)))}</small></span></a></li>`;
  }
  function ageBar(a, total) {
    const parts = [["d0_7", 0], ["d8_30", 1], ["d31_60", 2], ["d61", 3]];
    const sum = parts.reduce((s, [k]) => s + (a[k] || 0), 0) || 1;
    return `<div class="agebar" role="img" aria-label="${esc(t("age_title"))}">${parts.map(([k, i]) => a[k] > 0 ? `<i class="a${i}" data-w="${(a[k] / sum * 100).toFixed(2)}"></i>` : "").join("")}</div>
      <ul class="agekey">${parts.map(([k, i]) => `<li><i class="a${i}"></i><span>${t("age_" + i)}</span><b class="num">${inr(a[k] || 0)}</b></li>`).join("")}</ul>
      ${total > 0 ? `<p class="age-line ${a.old_total > 0 ? "warn" : "ok"}">${a.old_total > 0 ? esc(t("age_old", { amt: inr(a.old_total) })) : t("age_fresh")}</p>` : ""}`;
  }
  const sizeBars = (root) => $$("[data-w]", root).forEach((el) => { el.style.width = el.dataset.w + "%"; });   // CSSOM: allowed by the CSP

  // ================================================================ home
  async function viewHome() {
    const welcome = "";
    $("#view").innerHTML = `${pageHead(t("today"), esc(fmtDate(new Date(), { weekday: "long", day: "numeric", month: "long" })),
        `<button class="btn outline" id="newEntry" type="button" aria-label="${esc(t("new_entry"))}">${ICON.plus}<span>${t("new_entry")}</span></button>`, "help_home")}
      <section class="kpis" id="kpis">${[0, 1, 2, 3].map(() => `<div class="kpi skeleton"></div>`).join("")}</section>
      <div class="home-grid">
        <section class="card speak">
          <div class="mic-zone">
            <button class="mic" id="mic" type="button" aria-label="${t("tap")}" aria-pressed="false">${ICON.mic}</button>
            <div class="mic-hint" id="micHint">${t("tap")}</div>
            <div class="heard" id="heard" aria-live="polite"></div>
          </div>
          <div class="reply" id="reply" hidden role="status"></div>
          <div class="try"><div class="label">${t("try_saying")}</div>
            <div class="chips">${UI.ex[S.lang].map((x) => `<button class="chip" type="button" data-ex="${esc(x)}">${esc(x)}</button>`).join("")}</div></div>
          <form class="typebox" id="typeForm" autocomplete="off">
            <input id="typeInput" maxlength="300" placeholder="${t("type_here")}" aria-label="${t("type_here")}">
            <button class="btn ink" type="submit">${t("go")}</button>
          </form>
          ${welcome}
        </section>
        <div class="home-side">
          <section class="card"><div class="card-head"><h2>${t("collect_today")}</h2><a class="text-link" href="#/collect">${t("see_all")}${ICON.chev}</a></div>
            <div id="collectList"><div class="skeleton-rows"></div></div></section>
          <section class="card" id="agingCard" hidden><div class="card-head"><h2>${t("age_title")}</h2></div><div id="agingBody"></div></section>
          <section class="card"><div class="card-head"><h2>${t("recent")}</h2><a class="text-link" href="#/customers">${t("nav_customers")}${ICON.chev}</a></div>
            <ul class="rows" id="recent"></ul></section>
          <div id="demoSlot"></div>
        </div>
      </div>`;
    $("#mic").onclick = onMic;
    $("#newEntry").onclick = () => openEntryForm();
    if ($("#welcomeOk")) $("#welcomeOk").onclick = () => { store.set("bk_welcomed", "1"); $(".welcome").remove(); };
    $$("[data-ex]").forEach((b) => b.onclick = () => { setHeard(b.dataset.ex); handleText(b.dataset.ex, { source: "typed" }); });
    $("#typeForm").onsubmit = (ev) => {
      ev.preventDefault();
      const v = $("#typeInput").value; $("#typeInput").value = "";
      setHeard(v); handleText(v, { source: "typed" });
    };
    if (!canListen()) showReply(t("no_speech"));
    refreshHome();
  }

  async function refreshHome() {
    if (!$("#kpis")) return;
    let s, q;
    try { [s, q] = await Promise.all([api("/api/summary"), api(`/api/collect?lang=${S.lang}`)]); }
    catch (_) { return; }                             // offline or locked: keep what is shown
    if (!$("#kpis")) return;
    const overdue = s.promises.filter((p) => p.state === "overdue");
    $("#kpis").innerHTML = `
      <div class="kpi hero"><div class="k-label">${t("k_outstanding")}</div>${money(s.outstanding)}
        <div class="k-sub">${s.customers_due === 1 ? t("k_outstanding_sub1") : t("k_outstanding_sub", { n: s.customers_due })}</div></div>
      <div class="kpi"><div class="k-label">${t("k_given")}</div>${money(s.today_given, "credit")}<div class="k-sub">${t("k_entries", { n: s.today_count })}</div></div>
      <div class="kpi"><div class="k-label">${t("k_got")}</div>${money(s.today_collected, "payment")}<div class="k-sub">${esc(fmtDate(new Date()))}</div></div>
      <a class="kpi link" href="#/collect"><div class="k-label">${t("k_overdue")}</div><div class="k-val num ${overdue.length ? "credit" : ""}">${overdue.length || t("k_none")}</div>
        <div class="k-sub">${overdue.length ? esc(t("k_overdue_sub", { amt: inr(overdue.reduce((a, p) => a + p.balance, 0)) })) : esc(t("nothing_to_collect"))}</div></a>`;
    if (!S.counted) { S.counted = true; countUp($("#kpis")); }
    const urgent = q.queue.filter((x) => x.reason !== "due");
    const list = (urgent.length ? urgent : q.queue).slice(0, 5);
    $("#collectList").innerHTML = list.length ? `<ul class="rows">${list.map((x) => `<li class="collect-row">
        <a class="row-link" href="#/c/${x.customer_id}">${avatar(x.name, "sm")}<span class="row-main"><b>${esc(x.name)}</b>${reasonPill(x)}</span></a>
        <span class="num amt credit">${inr(x.balance)}</span>
        <a class="btn wa sm icon-only-sm" href="${esc(x.whatsapp_url)}" target="_blank" rel="noopener noreferrer" data-remind="${x.customer_id}" aria-label="${esc(t("remind"))}: ${esc(x.name)}">${ICON.wa}<span class="hide-sm">${t("send_wa")}</span></a></li>`).join("")}</ul>`
      : `<p class="empty">${t("nothing_to_collect")}</p>`;
    wireReminderButtons($("#collectList"));
    if (s.outstanding > 0 && s.aging) { $("#agingCard").hidden = false; $("#agingBody").innerHTML = ageBar(s.aging, s.outstanding); sizeBars($("#agingBody")); }
    $("#recent").innerHTML = s.recent.length ? s.recent.slice(0, 6).map(entryRow).join("") : `<li class="empty">${t("no_entries")}</li>`;
    $("#demoSlot").innerHTML = S.config.demo ? `<section class="demo"><p>${t("demo_banner")}</p><button class="btn ghost sm" id="demoClear" type="button">${t("demo_clear")}</button></section>` : "";
    if ($("#demoClear")) $("#demoClear").onclick = () => demoClearFlow($("#demoSlot .demo"));
    setCounts(urgent.length);
  }

  function demoClearFlow(host) {
    host.innerHTML = `<p>${t("demo_sure")}</p><div class="btn-row"><button class="btn danger sm" id="demoYes" type="button">${t("yes_clear")}</button><button class="btn ghost sm" id="demoNo" type="button">${t("keep")}</button></div>`;
    $("#demoNo").onclick = () => router();
    $("#demoYes").onclick = async () => {
      try { await api("/api/demo/clear", { method: "POST" }); S.config.demo = false; } catch (e) { if (e.message === "locked") return; }
      router();
    };
  }

  // ================================================================ customers
  async function viewCustomers() {
    $("#view").innerHTML = `${pageHead(t("customers"), `<span id="custSub">&nbsp;</span>`,
        `<button class="btn outline" id="newEntry" type="button" aria-label="${esc(t("new_entry"))}">${ICON.plus}<span>${t("new_entry")}</span></button>`, "help_customers")}
      <div class="toolbar">
        <label class="search">${ICON.search}<input id="search" type="search" maxlength="60" placeholder="${t("search")}" aria-label="${t("search")}"></label>
        <div class="chips" role="radiogroup">${["all", "due", "overdue", "clear"].map((f) => `<button class="chip" type="button" role="radio" data-f="${f}" aria-checked="${f === S.custFilter}">${t("f_" + f)}</button>`).join("")}</div>
        <select id="sort" aria-label="${t("sort_label")}">${["due", "old", "recent", "name"].map((k) => `<option value="${k}">${t("sort_" + k)}</option>`).join("")}</select>
      </div>
      <section class="card flush"><ul class="rows cust-rows" id="clist"><li><div class="skeleton-rows"></div></li></ul></section>`;
    $("#newEntry").onclick = () => openEntryForm();
    let all = [];
    try { all = await api("/api/customers"); } catch (_) { return; }
    if (!$("#clist")) return;
    const due = all.filter((c) => c.balance > 0);
    $("#custSub").textContent = t("customers_sub", { n: all.length, amt: inr(due.reduce((a, c) => a + c.balance, 0)) });
    const render = () => {
      const q = $("#search").value.trim().toLowerCase();
      const digits = q.replace(/\D/g, "");
      const today = todayIso();
      let list = all.filter((c) => !q || c.name.toLowerCase().includes(q) || (digits && (c.phone || "").replace(/\D/g, "").includes(digits)));
      if (S.custFilter === "due") list = list.filter((c) => c.balance > 0);
      if (S.custFilter === "overdue") list = list.filter((c) => c.balance > 0 && c.promise_date && c.promise_date < today);
      if (S.custFilter === "clear") list = list.filter((c) => c.balance <= 0);
      const by = { due: (a, b) => b.balance - a.balance, old: (a, b) => (b.days || 0) - (a.days || 0) || b.balance - a.balance,
        recent: (a, b) => String(b.last_at || "").localeCompare(String(a.last_at || "")), name: (a, b) => a.name.localeCompare(b.name) }[S.custSort];
      list.sort(by);
      $$("[data-f]").forEach((b) => b.setAttribute("aria-checked", String(b.dataset.f === S.custFilter)));
      $("#clist").innerHTML = list.length ? list.map((c) => {
        const [tone, label] = statusOf(c);
        return `<li><a href="#/c/${c.id}">${avatar(c.name)}
          <span class="row-main"><b>${esc(c.name)}</b><small>${c.last_at ? esc(t("last_activity", { when: relTime(c.last_at) })) : "&nbsp;"}</small></span>
          <span class="pill ${tone} hide-xs">${esc(label)}</span>
          <span class="row-end"><span class="num amt ${c.balance > 0 ? "credit" : c.balance < 0 ? "blue" : "muted"}">${inr(c.balance)}</span></span>
          <span class="chev">${ICON.chev}</span></a></li>`;
      }).join("") : `<li class="empty">${t("no_match")}</li>`;
    };
    $("#search").oninput = render;
    $("#sort").value = S.custSort;
    $("#sort").onchange = (ev) => { S.custSort = ev.target.value; render(); };
    $$("[data-f]").forEach((b) => b.onclick = () => { S.custFilter = b.dataset.f; render(); });
    render();
  }

  // ================================================================ one customer
  async function viewCustomer(id) {
    const c = await api(`/api/customers/${id}?lang=${S.lang}`);
    const due = c.balance > 0;
    const [tone, label] = statusOf({ ...c, days: c.oldest_due_days });
    const today = todayIso();
    const rows = c.entries.map((e) => `<tr class="${e.status === "cancelled" ? "cancelled" : ""}">
        <td class="d"><b>${esc(fmtDate(parseTs(e.created_at)))}</b><small>${esc(timeLabel(e.created_at))}</small></td>
        <td class="w"><span class="pill ${e.type === "credit" ? "red" : "green"} sm">${t(e.type)}</span><span class="w-amt amt ${e.type}">${e.type === "credit" ? "+" : "−"}${inr(e.amount)}</span>${e.note ? `<small>${esc(e.note)}</small>` : ""}${e.status === "cancelled" ? `<small class="muted">${t("cancelled")}</small>` : ""}</td>
        <td class="num cr">${e.type === "credit" ? inr(e.amount) : ""}</td>
        <td class="num pa">${e.type === "payment" ? inr(e.amount) : ""}</td>
        <td class="num runbal">${e.running < 0 ? "−" : ""}${inr(e.running)}</td>
        <td class="act">${e.status === "active" ? `<button class="icon-btn sm" type="button" data-cancel="${e.id}" aria-label="${t("cancel_entry")}" title="${t("cancel_entry")}">${ICON.x}</button>` : ""}</td></tr>`).join("");
    $("#view").innerHTML = `
      <div class="crumb-row"><a class="crumb" href="#/customers">${ICON.back}${t("back")}</a>${listenBtn("help_customer")}</div>
      <div class="cust-grid">
        <div class="cust-main">
          <section class="card cust-head">
            <div class="who">${avatar(c.name, "xl")}<div class="who-text"><h1>${esc(c.name)}</h1>
              <p class="sub">${[c.phone ? esc(c.phone) : "", c.aliases?.length ? `${t("nicks")}: ${c.aliases.map(esc).join(", ")}` : ""].filter(Boolean).join(", ") || "&nbsp;"}</p></div>
              <span class="pill ${tone}">${esc(label)}</span></div>
            <div class="bal-row"><div class="k-label">${due ? t("owes") : c.balance < 0 ? t("advance_bal") : t("settled")}</div>
              <div class="bal num ${due ? "credit" : c.balance < 0 ? "blue" : "payment"}">${inr(c.balance)}</div>
              ${due ? `<p class="meta-line">${c.last_reminded_at ? esc(t("last_reminded", { when: relTime(c.last_reminded_at) })) : t("never_reminded")}</p>` : ""}</div>
            <div class="cust-actions">
              <button class="btn red-soft" type="button" id="addCredit">${ICON.plus}${t("gave_credit")}</button>
              <button class="btn green-soft" type="button" id="addPay">${ICON.minus}${t("got_payment")}</button>
              ${due ? `<a class="btn wa" href="${esc(c.whatsapp_url)}" target="_blank" rel="noopener noreferrer" data-remind="${c.id}">${ICON.wa}${t("remind")}</a>` : ""}
              ${due && c.phone ? `<a class="btn ghost" href="tel:${esc(c.phone.replace(/[^\d+]/g, ""))}" data-remind="${c.id}" data-channel="call">${ICON.phone}${t("call")}</a>` : ""}
            </div>
          </section>
          <section class="card flush">
            <div class="card-head pad"><h2>${t("ledger")}</h2></div>
            ${rows ? `<div class="table-wrap"><table class="ledger-table">
              <thead><tr><th>${t("col_date")}</th><th>${t("col_detail")}</th><th class="num">${t("col_credit")}</th><th class="num">${t("col_paid")}</th><th class="num">${t("col_bal")}</th><th><span class="sr">${t("cancel_entry")}</span></th></tr></thead>
              <tbody>${rows}</tbody></table></div>` : `<p class="empty pad">${t("no_entries")}</p>`}
          </section>
        </div>
        <aside class="cust-side">
          ${due ? `<section class="card"><div class="card-head"><h2>${t("promise_box")}</h2></div>
            ${c.promise_date ? `<p class="promise-now ${c.promise_date < today ? "overdue" : ""}">${ICON.cal}${esc(t("promise_line", { when: whenLabel(c.promise_date) }))}${c.promise_date < today ? ", " + t("p_overdue") : ""}</p>` : ""}
            <form class="inline-form" id="promiseForm"><input type="date" id="pDate" required min="${today}" value="${esc(c.promise_date && c.promise_date >= today ? c.promise_date : "")}" aria-label="${t("promise_box")}">
              <button class="btn outline" type="submit">${t("save_btn")}</button>
              ${c.promise_date ? `<button type="button" class="btn ghost" id="pClear">${t("clear_promise")}</button>` : ""}</form></section>` : ""}
          <section class="card"><div class="card-head"><h2>${t("statement")}</h2></div>
            <p class="help">${t("statement_help")}</p>
            <div class="link-box"><code id="stUrl">${esc(c.statement_url)}</code></div>
            <div class="btn-row"><button class="btn outline sm" type="button" id="copyLink">${ICON.copy}${t("copy_link")}</button>
              <a class="btn ghost sm" href="${esc(c.statement_url)}" target="_blank" rel="noopener noreferrer">${ICON.ext}${t("open_link")}</a></div>
            <button class="link-btn" type="button" id="resetLink">${t("reset_link")}</button></section>
          <section class="card"><div class="card-head"><h2>${t("phone")}</h2></div>
            <p class="help">${t("phone_help")}</p>
            <form class="inline-form" id="phoneForm"><input id="phone" type="tel" inputmode="tel" maxlength="20" placeholder="98200 12345" value="${esc(c.phone || "")}" aria-label="${t("phone")}">
              <button class="btn outline" type="submit">${t("save_btn")}</button></form></section>
          <details class="card manage"><summary>${t("manage")}</summary>
            <form class="inline-form" id="renameForm"><input id="renameIn" maxlength="60" value="${esc(c.name)}" aria-label="${t("rename")}"><button class="btn outline" type="submit">${t("save_btn")}</button></form>
            <p class="help">${t("nick_help")}</p>
            <form class="inline-form" id="nickForm"><input id="nickIn" maxlength="60" placeholder="${t("nick")}" aria-label="${t("nick")}"><button class="btn outline" type="submit">${t("add_btn")}</button></form>
            <p class="help">${t("merge_help")}</p>
            <form class="inline-form" id="mergeForm"><select id="mergeSel" aria-label="${t("merge_pick")}"><option value="">${t("merge_pick")}</option></select><button class="btn outline" type="submit">${t("merge_btn")}</button></form>
            <p class="form-err" id="manageMsg" role="status"></p>
          </details>
        </aside>
      </div>`;
    $("#addCredit").onclick = () => openEntryForm({ customer: c, type: "credit" });
    $("#addPay").onclick = () => openEntryForm({ customer: c, type: "payment" });
    wireReminderButtons($("#view"));
    $("#copyLink").onclick = async () => {
      try { await navigator.clipboard.writeText(c.statement_url); toast(t("copied")); }
      catch (_) { const r = document.createRange(); r.selectNodeContents($("#stUrl")); getSelection().removeAllRanges(); getSelection().addRange(r); }
    };
    $("#resetLink").onclick = async () => { try { await api(`/api/customers/${id}/share/reset`, { method: "POST" }); viewCustomer(id); } catch (_) {} };
    $("#phoneForm").onsubmit = async (ev) => {
      ev.preventDefault();
      try { await api(`/api/customers/${id}`, { method: "PATCH", body: { phone: $("#phone").value.trim() } }); toast(t("saved_ok")); viewCustomer(id); }
      catch (e) { if (e.message !== "locked") { $("#phone").setCustomValidity(t("phone")); $("#phone").reportValidity(); setTimeout(() => $("#phone")?.setCustomValidity(""), 2000); } }
    };
    if ($("#promiseForm")) {
      const setP = async (v) => { try { await api(`/api/customers/${id}`, { method: "PATCH", body: { promise_date: v } }); viewCustomer(id); } catch (e) { if (e.message !== "locked") $("#pDate").reportValidity(); } };
      $("#promiseForm").onsubmit = (ev) => { ev.preventDefault(); setP($("#pDate").value); };
      if ($("#pClear")) $("#pClear").onclick = () => setP("");
    }
    $$("[data-cancel]").forEach((b) => b.onclick = async () => {
      try { await api(`/api/entries/${b.dataset.cancel}/cancel`, { method: "POST" }); toast(t("undone")); viewCustomer(id); } catch (_) {}
    });
    $("#renameForm").onsubmit = async (ev) => {
      ev.preventDefault();
      const v = $("#renameIn").value.trim(); if (!v || v === c.name) return;
      try { await api(`/api/customers/${id}`, { method: "PATCH", body: { name: v } }); viewCustomer(id); } catch (_) {}
    };
    $("#nickForm").onsubmit = async (ev) => {
      ev.preventDefault();
      const v = $("#nickIn").value.trim(); if (!v) return;
      try { await api(`/api/customers/${id}/alias`, { method: "POST", body: { alias: v } }); viewCustomer(id); } catch (_) {}
    };
    $(".manage").addEventListener("toggle", async (ev) => {
      if (!ev.target.open || $("#mergeSel").options.length > 1) return;
      const list = await api("/api/customers");
      $("#mergeSel").insertAdjacentHTML("beforeend", list.filter((x) => String(x.id) !== String(id)).sort((a, b) => a.name.localeCompare(b.name))
        .map((x) => `<option value="${x.id}" data-name="${esc(x.name)}">${esc(x.name)} (${inr(x.balance)})</option>`).join(""));
    });
    $("#mergeForm").onsubmit = async (ev) => {
      ev.preventDefault();
      const sel = $("#mergeSel"); const into = sel.value; if (!into) return;
      const m = $("#manageMsg");
      if (m.dataset.confirm !== into) { m.dataset.confirm = into; m.textContent = t("merge_sure", { a: c.name, b: sel.options[sel.selectedIndex].dataset.name }); return; }
      try { await api(`/api/customers/${id}/merge`, { method: "POST", body: { into: +into } }); location.hash = `#/c/${into}`; } catch (_) {}
    };
  }

  // ================================================================ collect
  async function viewCollect() {
    let q, s;
    try { [q, s] = await Promise.all([api(`/api/collect?lang=${S.lang}`), api("/api/settings")]); } catch (_) { return; }
    const today = todayIso();
    const remindedToday = q.queue.filter((x) => x.last_reminded_at && x.last_reminded_at.slice(0, 10) === today).length;
    const counts = { all: q.queue.length, overdue: 0, today: 0, old: 0 };
    q.queue.forEach((x) => { if (counts[x.reason] !== undefined) counts[x.reason]++; });
    const list = S.collectFilter === "all" ? q.queue : q.queue.filter((x) => x.reason === S.collectFilter);
    $("#view").innerHTML = `${pageHead(t("collect_title"), esc(t("collect_sub", { n: q.count, amt: inr(q.total) })),
        remindedToday ? `<span class="pill green lg">${ICON.check}${esc(t("reminded_today", { n: remindedToday }))}</span>` : "", "help_collect")}
      ${s.upi_id ? "" : `<div class="banner">${ICON.rupee || ""}<span>${t("upi_nudge")}</span><a class="btn outline sm" href="#/settings">${t("set_upi_now")}</a></div>`}
      <div class="chips scroll" role="radiogroup">${["all", "overdue", "today", "old"].map((f) => `<button class="chip" type="button" role="radio" data-cf="${f}" aria-checked="${f === S.collectFilter}">${t("c_" + f)}<span class="chip-count num">${counts[f]}</span></button>`).join("")}</div>
      <section class="card flush">${list.length ? `<ul class="rows collect-list">${list.map((x) => `<li>
          <a class="row-link" href="#/c/${x.customer_id}">${avatar(x.name)}<span class="row-main"><b>${esc(x.name)}</b>
            <span class="row-pills">${reasonPill(x)}<small>${x.last_reminded_at ? esc(t("last_reminded", { when: relTime(x.last_reminded_at) })) : t("never_reminded")}</small></span></span></a>
          <span class="num amt credit">${inr(x.balance)}</span>
          <span class="row-btns">
            <a class="btn wa sm" href="${esc(x.whatsapp_url)}" target="_blank" rel="noopener noreferrer" data-remind="${x.customer_id}" aria-label="${esc(t("remind"))}: ${esc(x.name)}">${ICON.wa}<span class="hide-sm">${t("send_wa")}</span></a>
            ${x.phone ? `<a class="btn ghost sm" href="tel:${esc(x.phone.replace(/[^\d+]/g, ""))}" data-remind="${x.customer_id}" data-channel="call" aria-label="${t("call")}: ${esc(x.name)}">${ICON.phone}<span class="hide-sm">${t("call")}</span></a>` : ""}
          </span></li>`).join("")}</ul>` : `<p class="empty pad">${t("collect_empty")}</p>`}</section>`;
    $$("[data-cf]").forEach((b) => b.onclick = () => { S.collectFilter = b.dataset.cf; viewCollect(); });
    wireReminderButtons($("#view"));
    setCounts(counts.overdue + counts.today + counts.old);
  }

  // ================================================================ reports
  async function viewReports() {
    let r; try { r = await api("/api/reports"); } catch (_) { return; }
    const weeks = r.weeks;
    const max = Math.max(1, ...weeks.map((w) => Math.max(w.given, w.collected)));
    const W = 640, H = 240, padL = 60, padB = 30, padT = 12, bw = (W - padL - 8) / weeks.length;
    const y = (v) => padT + (H - padT - padB) * (1 - v / max);
    const ticks = [0, 0.5, 1].map((f) => Math.round(max * f));
    const chart = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(t("r_chart"))}">
      ${ticks.map((v) => `<line x1="${padL}" x2="${W - 8}" y1="${y(v)}" y2="${y(v)}" class="grid"/><text x="${padL - 10}" y="${y(v) + 4}" class="tick" text-anchor="end">${inr(v)}</text>`).join("")}
      ${weeks.map((w, i) => { const x = padL + i * bw + bw * 0.16, b = bw * 0.32;
        return `<rect x="${x.toFixed(1)}" y="${y(w.given).toFixed(1)}" width="${b.toFixed(1)}" height="${Math.max(0, H - padB - y(w.given)).toFixed(1)}" rx="3" class="bar-given"><title>${t("credit")} ${inr(w.given)}</title></rect>
          <rect x="${(x + b + 3).toFixed(1)}" y="${y(w.collected).toFixed(1)}" width="${b.toFixed(1)}" height="${Math.max(0, H - padB - y(w.collected)).toFixed(1)}" rx="3" class="bar-got"><title>${t("payment")} ${inr(w.collected)}</title></rect>
          <text x="${(x + b + 1.5).toFixed(1)}" y="${H - 9}" class="tick" text-anchor="middle">${esc(fmtDate(new Date(w.week + "T00:00:00")))}</text>`; }).join("")}
    </svg>`;
    const rate = r.last30.rate;
    $("#view").innerHTML = `${pageHead(t("reports_title"), t("reports_sub"), "", "help_reports")}
      <section class="kpis">
        <div class="kpi hero"><div class="k-label">${t("r_out")}</div>${money(r.outstanding)}
          <div class="k-sub">${r.customers_due === 1 ? t("k_outstanding_sub1") : t("k_outstanding_sub", { n: r.customers_due })}</div></div>
        <div class="kpi"><div class="k-label">${t("r_collected")}</div>${money(r.last30.collected, "payment")}<div class="k-sub">&nbsp;</div></div>
        <div class="kpi"><div class="k-label">${t("r_given")}</div>${money(r.last30.given, "credit")}<div class="k-sub">&nbsp;</div></div>
        <div class="kpi"><div class="k-label">${t("r_rate")}</div><div class="k-val num">${rate === null ? "–" : rate + "%"}</div>
          <div class="meter"><i data-w="${Math.min(100, rate || 0)}"></i></div><div class="k-sub">${t("r_rate_sub")}</div></div>
      </section>
      <div class="report-grid">
        <section class="card chart-card"><div class="card-head"><h2>${t("r_chart")}</h2>
          <div class="legend"><span><i class="lg-given"></i>${t("credit")}</span><span><i class="lg-got"></i>${t("payment")}</span></div></div>
          ${weeks.some((w) => w.given || w.collected) ? chart : `<p class="empty">${t("r_none")}</p>`}</section>
        <section class="card"><div class="card-head"><h2>${t("r_top")}</h2></div>
          ${r.top.length ? `<ol class="rank">${r.top.map((x) => `<li><a href="#/c/${x.customer_id}">${avatar(x.name, "sm")}<span class="rk-name">${esc(x.name)}</span>
            <span class="rank-bar"><i data-w="${(x.balance / r.top[0].balance * 100).toFixed(1)}"></i></span><b class="num">${inr(x.balance)}</b></a></li>`).join("")}</ol>` : `<p class="empty">${t("collect_empty")}</p>`}</section>
        <section class="card"><div class="card-head"><h2>${t("age_title")}</h2></div>${ageBar(r.aging, r.outstanding)}</section>
        <section class="card"><div class="card-head"><h2>${t("r_export")}</h2></div><p class="help">${t("data_help")}</p>
          <div class="btn-row"><a class="btn outline sm" href="/api/export.csv" download>${ICON.down}${t("export_btn")}</a><a class="btn outline sm" href="/api/backup" download>${ICON.down}${t("backup_btn")}</a></div></section>
      </div>`;
    sizeBars($("#view")); countUp($("#view"));
  }

  // ================================================================ settings
  async function viewSettings() {
    const s = await api("/api/settings");
    $("#view").innerHTML = `${pageHead(t("nav_settings"), "", "", "help_settings")}
      <div class="settings">
        <section class="card"><h2>${t("s_shop")}</h2>
          <form id="shopForm" class="form" novalidate>
            <label class="field"><span>${t("s_shop_name")}</span><input id="shopIn" maxlength="60" value="${esc(s.shop_name)}"></label>
            <label class="field"><span>${t("s_upi")}</span><input id="upiIn" maxlength="100" placeholder="singhstore@okicici" value="${esc(s.upi_id)}" autocapitalize="off" autocomplete="off" spellcheck="false"><small>${t("s_upi_help")}</small></label>
            <div class="field"><span>${t("s_tone")}</span><div class="seg" role="radiogroup">
              <button type="button" role="radio" data-tone="polite">${t("s_polite")}</button><button type="button" role="radio" data-tone="firm">${t("s_firm")}</button></div>
              <small>${t("s_tone_help")}</small></div>
            <p class="form-err" id="shopMsg" role="status"></p>
            <div><button class="btn ink" type="submit">${t("save_btn")}</button></div>
          </form></section>
        <section class="card"><h2>${t("s_display")}</h2>
          <div class="field"><span>${t("s_lang")}</span><small>${t("s_lang_help")}</small><div class="seg three" role="radiogroup">
            <button type="button" role="radio" data-setlang="hi">हिंदी</button><button type="button" role="radio" data-setlang="mr">मराठी</button><button type="button" role="radio" data-setlang="en">English</button></div></div>
          <div class="field"><span>${t("s_text")}</span><div class="seg" role="radiogroup">
            <button type="button" role="radio" data-size="n">${t("s_text_n")}</button><button type="button" role="radio" data-size="l" class="big-a">${t("s_text_l")}</button></div></div>
          <div class="field install-field"><span>${t("s_install")}</span><small>${t("s_install_help")}</small>
            <div class="btn-row">${S.installEvt ? `<button class="btn outline sm" type="button" id="installBtn">${ICON.install}${t("s_install_btn")}</button>` : `<small class="muted">${t("s_install_ios")}</small>`}</div></div>
          <button class="link-btn" type="button" id="tourBtn">${t("s_tour")}</button></section>
        <section class="card"><h2>${t("s_security")}</h2><p class="help">${s.pin_enabled ? t("set_pin_on") : t("set_pin_off")}</p>
          <form class="inline-form" id="pinForm">
            ${s.pin_enabled ? `<input id="curPin" type="password" inputmode="numeric" autocomplete="current-password" maxlength="8" placeholder="${t("cur_pin")}" aria-label="${t("cur_pin")}">` : ""}
            <input id="newPin" type="password" inputmode="numeric" autocomplete="new-password" maxlength="8" placeholder="${t("new_pin")}" aria-label="${t("new_pin")}">
            <button class="btn ink" type="submit">${s.pin_enabled ? t("pin_change") : t("pin_set")}</button></form>
          ${s.pin_enabled ? `<div class="btn-row"><button class="btn ghost sm" type="button" id="pinRemove">${t("pin_remove")}</button><button class="btn ghost sm" type="button" id="lockNow">${ICON.lock}${t("lock_now")}</button></div>` : ""}
          <p class="form-err" id="pinMsg" role="status"></p></section>
        <section class="card"><h2>${t("s_data")}</h2><p class="help">${t("data_help")}</p>
          <div class="btn-row"><a class="btn outline sm" href="/api/export.csv" download>${ICON.down}${t("export_btn")}</a><a class="btn outline sm" href="/api/backup" download>${ICON.down}${t("backup_btn")}</a></div>
          ${s.demo ? `<div class="demo" id="demoBlock"><p>${t("demo_banner")}</p><button class="btn ghost sm" id="demoClear2" type="button">${t("demo_clear")}</button></div>` : ""}</section>
        <section class="card"><h2>${t("s_privacy")}</h2><p class="help">${t("privacy_help")}</p>${s.stt ? `<p class="help">${t("privacy_stt")}</p>` : ""}
          <p class="version">Bolo Khata v${esc(s.version)}</p></section>
      </div>`;
    $$("[data-setlang]").forEach((b) => { b.setAttribute("aria-checked", String(b.dataset.setlang === S.lang)); b.onclick = () => { setLang(b.dataset.setlang); viewSettings(); }; });
    const paintSize = () => $$("[data-size]").forEach((b) => b.setAttribute("aria-checked", String(b.dataset.size === (store.get("bk_large") ? "l" : "n"))));
    $$("[data-size]").forEach((b) => b.onclick = () => { store.set("bk_large", b.dataset.size === "l" ? "1" : ""); applySize(); paintSize(); });
    paintSize();
    if ($("#installBtn")) $("#installBtn").onclick = async () => { const e = S.installEvt; S.installEvt = null; e.prompt(); try { await e.userChoice; } catch (_) {} viewSettings(); };
    $("#tourBtn").onclick = () => showOnboarding(true);
    let tone = s.reminder_tone;
    const paintTone = () => $$("[data-tone]").forEach((b) => b.setAttribute("aria-checked", String(b.dataset.tone === tone)));
    $$("[data-tone]").forEach((b) => b.onclick = () => { tone = b.dataset.tone; paintTone(); });
    paintTone();
    if ($("#demoClear2")) $("#demoClear2").onclick = () => demoClearFlow($("#demoBlock"));
    const msg = (sel, text, err) => { const el = $(sel); el.textContent = text; el.classList.toggle("ok", !err); };
    $("#shopForm").onsubmit = async (ev) => {
      ev.preventDefault();
      const upi = $("#upiIn").value.trim();
      if (upi && !/^[A-Za-z0-9._-]{2,256}@[A-Za-z][A-Za-z0-9]{1,63}$/.test(upi)) return msg("#shopMsg", t("s_upi_bad"), true);
      try {
        const r = await api("/api/settings", { method: "PATCH", body: { shop_name: $("#shopIn").value, upi_id: upi, reminder_tone: tone } });
        S.config.shop_name = r.shop_name; paintShop(); msg("#shopMsg", t("saved_ok"));
      } catch (e) { if (e.message !== "locked") msg("#shopMsg", e.status === 422 ? t("s_upi_bad") : t("error"), true); }
    };
    const pinCall = async (body) => {
      try { await api("/api/auth/pin", { method: "POST", body }); viewSettings(); }
      catch (e) { if (e.message !== "locked") msg("#pinMsg", e.status === 422 ? t("pin_bad") : (e.status === 429 ? t("lock_wait", { s: String(e.message).split("|")[1] || 60 }) : t("lock_wrong")), true); }
    };
    $("#pinForm").onsubmit = (ev) => {
      ev.preventDefault();
      const np = $("#newPin").value.trim();
      if (!/^\d{4,8}$/.test(np)) return msg("#pinMsg", t("pin_bad"), true);
      pinCall({ current: $("#curPin")?.value.trim() || null, new: np });
    };
    if (s.pin_enabled) {
      $("#pinRemove").onclick = () => {
        const cur = $("#curPin").value.trim();
        if (!/^\d{4,8}$/.test(cur)) return msg("#pinMsg", t("pin_bad"), true);
        pinCall({ current: cur, new: null });
      };
      $("#lockNow").onclick = async () => { await api("/api/auth/logout", { method: "POST" }); showLock(); };
    }
  }

  // ================================================================ lock
  function showLock() {
    stopListening(); if (!$("#sheet").hidden) dismissSheet();
    S.locked = true;
    document.body.classList.add("is-locked");
    let pin = "";
    $("#view").innerHTML = `<section class="lock card">
      <span class="lock-ico">${ICON.lock}</span><h1>${t("lock_title")}</h1>
      <div class="dots" id="dots" aria-hidden="true"></div>
      <div class="lock-msg" id="lockMsg" role="alert"></div>
      <div class="keypad">
        ${[1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => `<button type="button" data-k="${n}">${n}</button>`).join("")}
        <button type="button" data-k="del" aria-label="Delete">${ICON.back}</button><button type="button" data-k="0">0</button>
        <button type="button" data-k="go" class="k-go">${t("unlock")}</button>
      </div></section>`;
    const draw = () => { $("#dots").innerHTML = Array.from({ length: Math.max(4, pin.length) }, (_, i) => `<i class="${i < pin.length ? "on" : ""}"></i>`).join(""); };
    const submit = async () => {
      if (pin.length < 4) return;
      try {
        await api("/api/auth/login", { method: "POST", body: { pin } });
        S.locked = false; document.body.classList.remove("is-locked"); location.hash = "#/"; router(); flushQueue();
      } catch (e) {
        const [, wait] = String(e.message).split("|");
        $("#lockMsg").textContent = e.status === 429 || (wait && +wait > 0) ? t("lock_wait", { s: wait || 60 }) : t("lock_wrong");
        pin = ""; draw();
      }
    };
    $$("[data-k]").forEach((b) => b.onclick = () => {
      const k = b.dataset.k;
      if (k === "del") pin = pin.slice(0, -1); else if (k === "go") return submit(); else if (pin.length < 8) pin += k;
      draw();
    });
    S.lockKeys = (ev) => {
      if (!S.locked) return;
      if (/^\d$/.test(ev.key) && pin.length < 8) { pin += ev.key; draw(); }
      else if (ev.key === "Backspace") { pin = pin.slice(0, -1); draw(); }
      else if (ev.key === "Enter") submit();
    };
    draw();
  }
  addEventListener("keydown", (ev) => S.lockKeys && S.lockKeys(ev));

  // ================================================================ first run: language, then four pictures
  function showOnboarding(again = false) {
    const ov = document.createElement("div");
    ov.className = "onboard"; ov.setAttribute("role", "dialog"); ov.setAttribute("aria-modal", "true");
    document.body.appendChild(ov);
    document.body.classList.add("sheet-open");
    const langs = [["hi", "हिंदी", "नमस्ते"], ["mr", "मराठी", "नमस्कार"], ["en", "English", "Hello"]];
    const step1 = () => {
      ov.innerHTML = `<div class="ob-card">
        <div class="ob-brand"><span class="logo-mark">${ICON.mic}</span><b>Bolo Khata</b></div>
        <h1 class="ob-multi">${langs.map(([k]) => `<span>${esc(UI.ob_lang[k])}</span>`).join("")}</h1>
        <div class="ob-langs">${langs.map(([k, name, hi]) => `<button type="button" data-ob-lang="${k}" class="${k === S.lang ? "on" : ""}" aria-pressed="${k === S.lang}"><b>${name}</b><span>${hi}</span>${k === S.lang ? `<span class="ob-tick">${ICON.check}</span>` : ICON.chev}</button>`).join("")}</div>
      </div>`;
      $$("[data-ob-lang]", ov).forEach((b) => b.onclick = () => {
        setLang(b.dataset.obLang); store.set("bk_onboarded", "1"); speak(t("ob_hello")); step2();
      });
    };
    const pics = [["mic", "ob_s1", "ob_s1b"], ["quote", "ob_s2", "ob_s2b"], ["check", "ob_s3", "ob_s3b"], ["wa", "ob_s4", "ob_s4b"]];
    const step2 = () => {
      ov.innerHTML = `<div class="ob-card">
        <h1>${t("ob_title")}</h1>
        <ol class="ob-steps">${pics.map(([ic, a, b], i) => `<li class="d${i}"><span class="ob-ico i-${ic}">${ICON[ic]}</span><span><b>${t(a)}</b><small>${t(b)}</small></span></li>`).join("")}</ol>
        <div class="ob-actions">${listenBtn("help_home")}<button class="btn brand lg" type="button" id="obStart">${t("ob_start")}</button></div>
      </div>`;
      $("#obStart").onclick = () => { window.speechSynthesis?.cancel(); store.set("bk_onboarded", "1"); store.set("bk_welcomed", "1"); ov.remove(); document.body.classList.remove("sheet-open"); router(); };
      $("#obStart").focus();
    };
    again ? step2() : step1();
  }
  function applySize() { document.documentElement.classList.toggle("large", !!store.get("bk_large")); }
  addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); S.installEvt = e; });

  // ================================================================ router + chrome
  function setCounts(n) {
    for (const el of [$("#collectCount"), $("#collectCountTab")]) { if (!el) continue; el.hidden = !n; el.textContent = n > 99 ? "99+" : String(n); }
  }
  async function refreshCounts() {
    try { const q = await api(`/api/collect?lang=${S.lang}`); setCounts(q.queue.filter((x) => x.reason !== "due").length); } catch (_) {}
  }
  function refreshAll() {
    const h = location.hash || "#/";
    if (h.startsWith("#/c/")) viewCustomer(h.split("/")[2]).catch(() => {});
    else if (h === "#/customers") viewCustomers();
    else if (h === "#/collect") viewCollect();
    else if (h === "#/reports") viewReports();
    else if (h === "#/" || h === "") refreshHome();
    if (h !== "#/" && h !== "" && h !== "#/collect") refreshCounts();
  }
  function router() {
    stopListening();
    if (!$("#sheet").hidden) dismissSheet();          // leaving a screen (e.g. Back) means "don't save that card"
    const h = location.hash || "#/";
    const tab = h.startsWith("#/c/") || h === "#/customers" ? "customers" : h === "#/collect" ? "collect" : h === "#/reports" ? "reports" : h === "#/settings" ? "settings" : "home";
    $$("[data-tab]").forEach((a) => { a.classList.toggle("on", a.dataset.tab === tab); if (a.dataset.tab === tab) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
    $("#view").dataset.view = tab;
    const v = $("#view"); v.classList.remove("enter"); void v.offsetWidth; v.classList.add("enter");
    window.scrollTo(0, 0);
    if (S.locked) return showLock();
    const go = h.startsWith("#/c/") ? viewCustomer(h.split("/")[2]) : h === "#/customers" ? viewCustomers() : h === "#/collect" ? viewCollect()
      : h === "#/reports" ? viewReports() : h === "#/settings" ? viewSettings() : viewHome();
    Promise.resolve(go).catch((e) => { if (e?.message !== "locked") $("#view").innerHTML = `<p class="empty">${t("error")}</p>`; });
    if (tab !== "home" && tab !== "collect") refreshCounts();
  }
  function paintShop() { $("#shopName").textContent = S.config.shop_name || ""; $("#shopNameTop").textContent = S.config.shop_name || ""; }
  // Language is remembered twice: on this phone (localStorage) and as the shop's default on the server,
  // so a refresh, a new phone, or a browser that clears storage still opens in the shop's language.
  function setLang(l, share = true) {
    if (!["hi", "mr", "en"].includes(l)) return;
    S.lang = l; store.set("bk_lang", l); applyLang();
    if (share) api("/api/settings", { method: "PATCH", body: { default_lang: l } }).then((r) => { if (r && S.config) S.config.default_lang = r.default_lang; }).catch(() => {});
  }
  function applyLang() {
    document.documentElement.lang = S.lang;
    $$(".langs button").forEach((b) => b.setAttribute("aria-checked", String(b.dataset.lang === S.lang)));
    $$("[data-t]").forEach((el) => { el.textContent = t(el.dataset.t); });
    $("#fab").setAttribute("aria-label", t("tap"));
    renderOffline();
  }
  $$(".langs button").forEach((b) => b.onclick = () => { setLang(b.dataset.lang); router(); });
  $("#fab").onclick = onMic;
  $("#sideSpeak").onclick = onMic;

  // Space bar = press the mic (handy on a counter laptop)
  addEventListener("keydown", (ev) => {
    const tag = document.activeElement?.tagName;
    if (ev.code === "Space" && !S.locked && !["INPUT", "BUTTON", "SELECT", "TEXTAREA", "A", "SUMMARY"].includes(tag) && $("#sheet").hidden) { ev.preventDefault(); onMic(); }
  });

  addEventListener("hashchange", router);
  fillIcons();
  (async () => {
    try { S.config = await api("/api/config"); paintShop(); } catch (_) {}
    if (!store.get("bk_lang") && S.config.default_lang) S.lang = S.config.default_lang;
    applySize();
    applyLang();
    try { const st = await api("/api/auth/status"); if (!st.unlocked) showLock(); else { router(); flushQueue(); if (!store.get("bk_onboarded") && !store.get("bk_welcomed")) showOnboarding(); } }
    catch (_) { router(); }
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});
  })();

  // for automated UI tests only
  window.BoloKhata = Object.freeze({ handleText });
})();
