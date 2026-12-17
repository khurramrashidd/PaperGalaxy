"""Interface text in English, Hindi and Urdu. Paper titles and abstracts stay in their own language."""

from __future__ import annotations

LANGUAGES = {"en": "English", "hi": "हिन्दी", "ur": "اردو"}


def _t(en: str, hi: str, ur: str) -> dict:
    return {"en": en, "hi": hi, "ur": ur}


S: dict[str, dict[str, str]] = {
    # ----------------------------------------------------------- shell
    "tagline": _t("See the shape of any research field: map papers by meaning, find themes, trends and gaps, and ask "
                  "them questions.", "किसी भी शोध क्षेत्र का आकार देखें: पेपर अर्थ से मैप करें, विषय, रुझान और कमियाँ खोजें, "
                  "और उनसे सवाल पूछें।", "کسی بھی تحقیقی میدان کی شکل دیکھیں: مقالوں کو معنی سے نقشے پر رکھیں، موضوعات، رجحانات "
                  "اور خلا تلاش کریں، اور ان سے سوال پوچھیں۔"),
    "by": _t("by Ibtidaa Tech", "Ibtidaa Tech की पेशकश", "Ibtidaa Tech کی پیشکش"),
    "rights": _t("Ibtidaa Tech · From Beginning to Impact", "Ibtidaa Tech · शुरुआत से असर तक", "Ibtidaa Tech · آغاز سے اثر تک"),
    "disclaimer": _t("PaperGalaxy reads titles and abstracts, not full papers. Themes, answers and reviews are starting "
                     "points: read the cited papers before you rely on them, and check every reference.",
                     "PaperGalaxy शीर्षक और सार पढ़ता है, पूरे पेपर नहीं। विषय, जवाब और समीक्षा शुरुआत भर हैं: भरोसा करने से "
                     "पहले उद्धृत पेपर पढ़ें और हर संदर्भ जाँचें।",
                     "PaperGalaxy عنوان اور خلاصے پڑھتا ہے، پورے مقالے نہیں۔ موضوعات، جوابات اور جائزے صرف آغاز ہیں: بھروسہ "
                     "کرنے سے پہلے حوالہ دیے گئے مقالے پڑھیں اور ہر حوالہ جانچیں۔"),
    "attribution": _t("Paper data from arXiv, OpenAlex, Semantic Scholar, PubMed, Europe PMC, Crossref, DOAJ and CORE. "
                      "Each paper links back to its source. Thank you to arXiv for use of its open access "
                      "interoperability.", "पेपर डेटा arXiv, OpenAlex, Semantic Scholar, PubMed, Europe PMC, Crossref, DOAJ "
                      "और CORE से। हर पेपर अपने स्रोत से जुड़ा है। arXiv की खुली पहुँच के लिए धन्यवाद।",
                      "مقالوں کا ڈیٹا arXiv، OpenAlex، Semantic Scholar، PubMed، Europe PMC، Crossref، DOAJ اور CORE سے۔ "
                      "ہر مقالہ اپنے ذریعے سے جڑا ہے۔ arXiv کی کھلی رسائی کا شکریہ۔"),
    "sec_map": _t("Map", "मैप", "نقشہ"),
    "sec_write": _t("Read & write", "पढ़ें और लिखें", "پڑھیں اور لکھیں"),
    "sec_more": _t("More", "और", "مزید"),
    "nav_explore": _t("Explore", "खोजें", "تلاش"),
    "nav_themes": _t("Themes", "विषय", "موضوعات"),
    "nav_trends": _t("Trends", "रुझान", "رجحانات"),
    "nav_authors": _t("Authors & citations", "लेखक और उद्धरण", "مصنفین اور حوالے"),
    "nav_compare": _t("Compare topics", "विषयों की तुलना", "موضوعات کا موازنہ"),
    "nav_ask": _t("Ask the papers", "पेपरों से पूछें", "مقالوں سے پوچھیں"),
    "nav_review": _t("Literature review", "साहित्य समीक्षा", "ادبی جائزہ"),
    "nav_gaps": _t("Research gaps", "शोध की कमियाँ", "تحقیقی خلا"),
    "nav_library": _t("Reading list", "पढ़ने की सूची", "مطالعے کی فہرست"),
    "nav_report": _t("Report & card", "रिपोर्ट और कार्ड", "رپورٹ اور کارڈ"),
    "nav_mcp": _t("MCP tools", "MCP टूल्स", "MCP ٹولز"),
    "nav_about": _t("About", "परिचय", "تعارف"),
    "ui_language": _t("App language", "ऐप की भाषा", "ایپ کی زبان"),
    "sb_galaxy": _t("Your galaxy", "आपकी गैलेक्सी", "آپ کی کہکشاں"),
    "sb_library": _t("Reading list", "पढ़ने की सूची", "مطالعے کی فہرست"),
    "sb_embed": _t("Meaning model", "अर्थ मॉडल", "معنی ماڈل"),
    "sb_sources": _t("Paper sources", "पेपर स्रोत", "مقالوں کے ذرائع"),
    "papers_word": _t("papers", "पेपर", "مقالے"),
    "themes_word": _t("themes", "विषय", "موضوعات"),
    "emb_minilm": _t("all-MiniLM-L6-v2, reads meaning", "all-MiniLM-L6-v2, अर्थ पढ़ता है", "all-MiniLM-L6-v2، معنی پڑھتا ہے"),
    "emb_fallback": _t("model not available, using word overlap", "मॉडल उपलब्ध नहीं, शब्दों के मेल का उपयोग",
                       "ماڈل دستیاب نہیں، الفاظ کے میل کا استعمال"),
    "emb_waiting": _t("loads with your first map", "आपके पहले मैप के साथ लोड होगा", "آپ کے پہلے نقشے کے ساتھ لوڈ ہوگا"),
    "src_needs_key": _t("needs a free key", "मुफ़्त key चाहिए", "مفت key چاہیے"),
    "src_err_key": _t("needs a key", "key चाहिए", "key چاہیے"),
    "src_err_busy": _t("not reachable now", "अभी नहीं मिल रहा", "ابھی دستیاب نہیں"),
    "src_err_cap": _t("today's limit reached", "आज की सीमा पूरी", "آج کی حد پوری"),
    "ai_services": _t("Free AI, tried in this order", "मुफ़्त AI, इसी क्रम में", "مفت AI، اسی ترتیب میں"),
    "ai_on": _t("on", "चालू", "چالو"),
    "ai_no_key": _t("no key", "key नहीं", "key نہیں"),
    "ai_rules": _t("Built-in rules (always on)", "बिल्ट-इन नियम (हमेशा चालू)", "بلٹ اِن اصول (ہمیشہ چالو)"),
    "limit_reached": _t("You have used this hour's {limit} {what}. Try again in about {minutes} min.",
                        "आपने इस घंटे के {limit} {what} इस्तेमाल कर लिए। लगभग {minutes} मिनट बाद फिर कोशिश करें।",
                        "آپ نے اس گھنٹے کے {limit} {what} استعمال کر لیے۔ تقریباً {minutes} منٹ بعد دوبارہ کوشش کریں۔"),
    "what_ai": _t("AI answers", "AI जवाब", "AI جوابات"),
    "what_search": _t("paper searches", "पेपर खोज", "مقالوں کی تلاش"),
    "what_upload": _t("file reads", "फ़ाइल पढ़ना", "فائلیں پڑھنا"),
    "read_aloud": _t("Read aloud", "सुनें", "سنیں"),
    "stop": _t("Stop", "रोकें", "روکیں"),
    "no_voice": _t("No {lang} voice on this device", "इस डिवाइस पर {lang} आवाज़ नहीं", "اس ڈیوائس پر {lang} آواز نہیں"),
    "loading": _t("Working…", "काम चल रहा है…", "کام جاری ہے…"),
    "ai_thinking": _t("The AI is reading the papers…", "AI पेपर पढ़ रहा है…", "AI مقالے پڑھ رہا ہے…"),
    "ai_busy": _t("The free AI services are busy right now, so you get the built-in version. Try the AI again in a minute.",
                  "मुफ़्त AI सेवाएँ अभी व्यस्त हैं, इसलिए बिल्ट-इन संस्करण दिखाया गया। एक मिनट बाद AI फिर आज़माएँ।",
                  "مفت AI سروسز ابھی مصروف ہیں، اس لیے بلٹ اِن ورژن دکھایا گیا۔ ایک منٹ بعد AI دوبارہ آزمائیں۔"),
    "written_by": _t("Written by {who} from the papers shown. Check the cited papers.",
                     "दिखाए गए पेपरों से {who} ने लिखा। उद्धृत पेपर जाँचें।", "دکھائے گئے مقالوں سے {who} نے لکھا۔ حوالہ دیے گئے مقالے جانچیں۔"),
    "rules_note": _t("Made by PaperGalaxy's built-in rules from the papers' own sentences.",
                     "PaperGalaxy के बिल्ट-इन नियमों से, पेपरों के अपने वाक्यों से बना।",
                     "PaperGalaxy کے بلٹ اِن اصولوں سے، مقالوں کے اپنے جملوں سے بنا۔"),
    "dl_csv": _t("Download CSV", "CSV डाउनलोड करें", "CSV ڈاؤن لوڈ کریں"),
    "dl_pdf": _t("Download PDF", "PDF डाउनलोड करें", "PDF ڈاؤن لوڈ کریں"),
    "dl_docx": _t("Download Word", "Word डाउनलोड करें", "Word ڈاؤن لوڈ کریں"),
    "dl_md": _t("Download Markdown", "Markdown डाउनलोड करें", "Markdown ڈاؤن لوڈ کریں"),
    "need_galaxy": _t("Build a galaxy first: search a topic, upload your papers or try the sample on Explore.",
                      "पहले गैलेक्सी बनाएँ: 'खोजें' पर कोई विषय खोजें, अपने पेपर अपलोड करें या नमूना आज़माएँ।",
                      "پہلے کہکشاں بنائیں: 'تلاش' پر کوئی موضوع تلاش کریں، اپنے مقالے اپ لوڈ کریں یا نمونہ آزمائیں۔"),
    "go_explore": _t("Go to Explore", "खोजें पर जाएँ", "تلاش پر جائیں"),
    "open_paper": _t("Open paper", "पेपर खोलें", "مقالہ کھولیں"),
    "cites": _t("citations", "उद्धरण", "حوالے"),
    "lib_save": _t("Save to reading list", "पढ़ने की सूची में जोड़ें", "مطالعے کی فہرست میں شامل کریں"),
    "lib_saved": _t("In your reading list", "पढ़ने की सूची में है", "مطالعے کی فہرست میں ہے"),
    "lib_added": _t("Added {n} papers to your reading list.", "{n} पेपर पढ़ने की सूची में जुड़े।", "{n} مقالے مطالعے کی فہرست میں شامل ہوئے۔"),
    # ----------------------------------------------------------- explore
    "ex_title": _t("Explore a research field", "किसी शोध क्षेत्र को खोजें", "کسی تحقیقی میدان کو تلاش کریں"),
    "ex_text": _t("Type a topic. PaperGalaxy gathers papers from free scholarly sources, reads each abstract for its "
                  "meaning and draws them as a galaxy: papers about similar ideas sit together, and each colour is a theme.",
                  "कोई विषय लिखें। PaperGalaxy मुफ़्त स्रोतों से पेपर जुटाता है, हर सार का अर्थ पढ़ता है और उन्हें गैलेक्सी की "
                  "तरह दिखाता है: मिलते-जुलते विचार वाले पेपर पास रहते हैं, और हर रंग एक विषय है।",
                  "کوئی موضوع لکھیں۔ PaperGalaxy مفت ذرائع سے مقالے جمع کرتا ہے، ہر خلاصے کا معنی پڑھتا ہے اور انہیں کہکشاں کی "
                  "طرح دکھاتا ہے: ملتے جلتے خیالات والے مقالے پاس رہتے ہیں، اور ہر رنگ ایک موضوع ہے۔"),
    "ex_tab_search": _t("Search papers", "पेपर खोजें", "مقالے تلاش کریں"),
    "ex_tab_upload": _t("Upload my papers", "मेरे पेपर अपलोड करें", "میرے مقالے اپ لوڈ کریں"),
    "ex_tab_sample": _t("Try the sample", "नमूना आज़माएँ", "نمونہ آزمائیں"),
    "ex_topic": _t("Topic", "विषय", "موضوع"),
    "ex_topic_ph": _t("e.g. quantum machine learning, crop disease detection, mRNA vaccines",
                      "जैसे quantum machine learning, crop disease detection, mRNA vaccines",
                      "جیسے quantum machine learning، crop disease detection، mRNA vaccines"),
    "ex_sources": _t("Sources", "स्रोत", "ذرائع"),
    "ex_sources_help": _t("arXiv: CS, physics, maths. PubMed and Europe PMC: medicine. OpenAlex, Semantic Scholar, "
                          "Crossref: every field. DOAJ and CORE: open access.",
                          "arXiv: CS, भौतिकी, गणित। PubMed और Europe PMC: चिकित्सा। OpenAlex, Semantic Scholar, Crossref: हर "
                          "क्षेत्र। DOAJ और CORE: ओपन एक्सेस।", "arXiv: CS، طبیعیات، ریاضی۔ PubMed اور Europe PMC: طب۔ OpenAlex، "
                          "Semantic Scholar، Crossref: ہر میدان۔ DOAJ اور CORE: اوپن ایکسیس۔"),
    "ex_n": _t("Papers", "पेपर", "مقالے"),
    "ex_n_help": _t("More papers make a richer map but take longer.", "ज़्यादा पेपर से मैप बेहतर बनता है पर समय ज़्यादा लगता है।",
                    "زیادہ مقالوں سے نقشہ بہتر بنتا ہے مگر وقت زیادہ لگتا ہے۔"),
    "ex_years_on": _t("Limit years", "साल सीमित करें", "سال محدود کریں"),
    "ex_years": _t("Published between", "इनके बीच छपे", "ان کے درمیان شائع"),
    "ex_k": _t("Themes", "विषय", "موضوعات"),
    "k_auto": _t("Auto", "अपने आप", "خودکار"),
    "ex_go": _t("Build my galaxy", "मेरी गैलेक्सी बनाएँ", "میری کہکشاں بنائیں"),
    "ex_openalex_key": _t("OpenAlex needs a free key since February 2026 (see README); without it only a few searches a day "
                          "work.", "फ़रवरी 2026 से OpenAlex को मुफ़्त key चाहिए (README देखें); इसके बिना दिन में कुछ ही खोज चलेंगी।",
                          "فروری 2026 سے OpenAlex کو مفت key چاہیے (README دیکھیں)؛ اس کے بغیر دن میں چند ہی تلاشیں چلیں گی۔"),
    "ex_need_topic": _t("Type a topic of at least 3 letters.", "कम से कम 3 अक्षर का विषय लिखें।", "کم از کم 3 حروف کا موضوع لکھیں۔"),
    "ex_need_source": _t("Choose at least one source.", "कम से कम एक स्रोत चुनें।", "کم از کم ایک ذریعہ چنیں۔"),
    "ex_searching": _t("Searching the sources…", "स्रोतों में खोज रहे हैं…", "ذرائع میں تلاش جاری ہے…"),
    "ex_building": _t("Reading {n} abstracts and drawing the galaxy…", "{n} सार पढ़कर गैलेक्सी बना रहे हैं…",
                      "{n} خلاصے پڑھ کر کہکشاں بنا رہے ہیں…"),
    "ex_few_found": _t("Only {n} papers with abstracts were found. Try a broader topic or add sources.",
                       "सार वाले सिर्फ़ {n} पेपर मिले। बड़ा विषय आज़माएँ या स्रोत जोड़ें।",
                       "خلاصے والے صرف {n} مقالے ملے۔ وسیع موضوع آزمائیں یا ذرائع شامل کریں۔"),
    "ex_too_few": _t("At least 3 papers are needed to draw a map.", "मैप के लिए कम से कम 3 पेपर चाहिए।",
                     "نقشے کے لیے کم از کم 3 مقالے چاہییں۔"),
    "ex_upload_note": _t("PDFs (title and abstract are read from the first pages), or a list exported from Zotero, "
                         "Mendeley or Google Scholar as .bib, .ris or .csv. Files are read for this visit only.",
                         "PDF (पहले पेजों से शीर्षक और सार पढ़े जाते हैं), या Zotero, Mendeley या Google Scholar से निकाली गई "
                         ".bib, .ris या .csv सूची। फ़ाइलें सिर्फ़ इसी विज़िट के लिए पढ़ी जाती हैं।",
                         "PDF (پہلے صفحات سے عنوان اور خلاصہ پڑھے جاتے ہیں)، یا Zotero، Mendeley یا Google Scholar سے نکالی گئی "
                         ".bib، .ris یا .csv فہرست۔ فائلیں صرف اسی وزٹ کے لیے پڑھی جاتی ہیں۔"),
    "ex_upload": _t("Files", "फ़ाइलें", "فائلیں"),
    "ex_upload_name": _t("Name for this map (optional)", "इस मैप का नाम (वैकल्पिक)", "اس نقشے کا نام (اختیاری)"),
    "ex_upload_name_ph": _t("e.g. My thesis references", "जैसे मेरी थीसिस के संदर्भ", "جیسے میرے مقالے کے حوالے"),
    "ex_upload_go": _t("Map my papers", "मेरे पेपर मैप करें", "میرے مقالے نقشے پر لائیں"),
    "ex_too_many": _t("Only the first {n} files were read.", "सिर्फ़ पहली {n} फ़ाइलें पढ़ी गईं।", "صرف پہلی {n} فائلیں پڑھی گئیں۔"),
    "ex_bad_files": _t("Could not read: {files}", "पढ़ी नहीं जा सकीं: {files}", "پڑھی نہیں جا سکیں: {files}"),
    "ex_my_papers": _t("My papers", "मेरे पेपर", "میرے مقالے"),
    "ex_sample_note": _t("80 made-up papers on AI for agriculture, for trying the app without searching. None of them is "
                         "a real publication.", "AI for agriculture पर 80 काल्पनिक पेपर, बिना खोज ऐप आज़माने के लिए। इनमें से "
                         "कोई भी असली प्रकाशन नहीं है।", "AI for agriculture پر 80 فرضی مقالے، تلاش کے بغیر ایپ آزمانے کے لیے۔ ان میں "
                         "سے کوئی بھی اصل اشاعت نہیں ہے۔"),
    "ex_sample_go": _t("Open the sample galaxy", "नमूना गैलेक्सी खोलें", "نمونہ کہکشاں کھولیں"),
    "ex_sample_topic": _t("AI for agriculture (sample)", "AI for agriculture (नमूना)", "AI for agriculture (نمونہ)"),
    "m_papers": _t("Papers", "पेपर", "مقالے"),
    "m_themes": _t("Themes", "विषय", "موضوعات"),
    "m_years": _t("Years", "साल", "سال"),
    "m_method": _t("Method", "तरीका", "طریقہ"),
    "ex_fallback_note": _t("The meaning model could not load, so this map groups papers by shared words (TF-IDF). It still "
                           "works, but meaning-based grouping is better when the model is available.",
                           "अर्थ मॉडल लोड नहीं हो सका, इसलिए यह मैप साझा शब्दों (TF-IDF) से पेपर जोड़ता है। यह काम करता है, पर मॉडल "
                           "मिलने पर अर्थ से जोड़ना बेहतर होता है।", "معنی ماڈل لوڈ نہیں ہو سکا، اس لیے یہ نقشہ مشترک الفاظ (TF-IDF) "
                           "سے مقالے جوڑتا ہے۔ یہ کام کرتا ہے، مگر ماڈل ملنے پر معنی سے جوڑنا بہتر ہوتا ہے۔"),
    "ex_find": _t("Find in the map", "मैप में खोजें", "نقشے میں تلاش کریں"),
    "ex_find_ph": _t("Describe what you are looking for, e.g. 'models that run on phones'",
                     "जो ढूँढ रहे हैं उसे लिखें, जैसे 'फ़ोन पर चलने वाले मॉडल'", "جو ڈھونڈ رہے ہیں وہ لکھیں، جیسے 'فون پر چلنے والے ماڈل'"),
    "ex_view": _t("View", "दृश्य", "منظر"),
    "ex_view_3d": _t("3D (rotate)", "3D (घुमाएँ)", "3D (گھمائیں)"),
    "ex_view_2d": _t("2D (click a paper)", "2D (पेपर पर क्लिक करें)", "2D (مقالے پر کلک کریں)"),
    "ex_3d_note": _t("Drag to rotate, scroll to zoom, hover to see a title. Pick a paper below to read it, or switch to 2D "
                     "to click papers.", "घुमाने के लिए खींचें, ज़ूम के लिए स्क्रॉल करें, शीर्षक देखने के लिए माउस रखें। पढ़ने के "
                     "लिए नीचे पेपर चुनें, या क्लिक करने के लिए 2D पर जाएँ।", "گھمانے کے لیے کھینچیں، زوم کے لیے اسکرول کریں، عنوان "
                     "دیکھنے کے لیے ماؤس رکھیں۔ پڑھنے کے لیے نیچے مقالہ چنیں، یا کلک کرنے کے لیے 2D پر جائیں۔"),
    "ex_2d_note": _t("Click a dot to read that paper. Numbers mark each theme's centre.",
                     "पेपर पढ़ने के लिए बिंदु पर क्लिक करें। अंक हर विषय का केंद्र दिखाते हैं।",
                     "مقالہ پڑھنے کے لیے نقطے پر کلک کریں۔ نمبر ہر موضوع کا مرکز دکھاتے ہیں۔"),
    "ex_hits": _t("Closest papers to “{q}”", "“{q}” के सबसे करीबी पेपर", "“{q}” کے قریب ترین مقالے"),
    "ex_open": _t("Read", "पढ़ें", "پڑھیں"),
    "ex_read": _t("Read a paper", "पेपर पढ़ें", "مقالہ پڑھیں"),
    "ex_pick": _t("Paper", "पेपर", "مقالہ"),
    "ex_similar": _t("Similar papers", "मिलते-जुलते पेपर", "ملتے جلتے مقالے"),
    # ----------------------------------------------------------- themes, trends
    "th_title": _t("Themes in this field", "इस क्षेत्र के विषय", "اس میدان کے موضوعات"),
    "th_text": _t("Each theme is a group of papers that are close in meaning. Its key terms are the words used most in "
                  "it and least in the others.", "हर विषय अर्थ में करीबी पेपरों का समूह है। इसके मुख्य शब्द वे हैं जो इसमें सबसे "
                  "ज़्यादा और बाकी में सबसे कम आते हैं।", "ہر موضوع معنی میں قریب مقالوں کا گروہ ہے۔ اس کے اہم الفاظ وہ ہیں جو اس "
                  "میں سب سے زیادہ اور باقی میں سب سے کم آتے ہیں۔"),
    "th_rule": _t("{n} papers ({pct}%) on {terms}, published {span}; {recent}% are from the last three years.",
                  "{terms} पर {n} पेपर ({pct}%), {span} में छपे; {recent}% पिछले तीन साल के हैं।",
                  "{terms} پر {n} مقالے ({pct}%)، {span} میں شائع؛ {recent}% پچھلے تین سال کے ہیں۔"),
    "th_ai": _t("Name the themes with AI", "AI से विषयों के नाम रखें", "AI سے موضوعات کے نام رکھیں"),
    "th_ai_note": _t("The AI sees only each theme's key terms and example titles.", "AI सिर्फ़ हर विषय के मुख्य शब्द और उदाहरण "
                     "शीर्षक देखता है।", "AI صرف ہر موضوع کے اہم الفاظ اور مثالی عنوان دیکھتا ہے۔"),
    "th_papers": _t("{n} most central papers", "{n} सबसे केंद्रीय पेपर", "{n} سب سے مرکزی مقالے"),
    "th_save_all": _t("Save these to my reading list", "इन्हें पढ़ने की सूची में जोड़ें", "انہیں مطالعے کی فہرست میں شامل کریں"),
    "tr_title": _t("Trends over time", "समय के साथ रुझान", "وقت کے ساتھ رجحانات"),
    "tr_text": _t("How many papers each theme has per year, and which themes are growing.",
                  "हर साल हर विषय के कितने पेपर हैं, और कौन-से विषय बढ़ रहे हैं।", "ہر سال ہر موضوع کے کتنے مقالے ہیں، اور کون سے موضوعات بڑھ رہے ہیں۔"),
    "tr_no_years": _t("These papers have no years.", "इन पेपरों में साल नहीं हैं।", "ان مقالوں میں سال نہیں ہیں۔"),
    "tr_note": _t("Counts come from this sample of papers, not the whole literature; the latest year may be incomplete.",
                  "गिनती पेपरों के इस नमूने से है, पूरे साहित्य से नहीं; आख़िरी साल अधूरा हो सकता है।",
                  "گنتی مقالوں کے اس نمونے سے ہے، پورے ادب سے نہیں؛ آخری سال نامکمل ہو سکتا ہے۔"),
    "tr_growing": _t("Fastest growing themes", "सबसे तेज़ी से बढ़ते विषय", "سب سے تیزی سے بڑھتے موضوعات"),
    "tr_recent": _t("{pct}% of its {n} papers are from the last 3 years", "इसके {n} पेपरों में से {pct}% पिछले 3 साल के हैं",
                    "اس کے {n} مقالوں میں سے {pct}% پچھلے 3 سال کے ہیں"),
    "tr_table": _t("Table", "तालिका", "جدول"),
    # ----------------------------------------------------------- ask
    "ak_title": _t("Ask the papers", "पेपरों से पूछें", "مقالوں سے پوچھیں"),
    "ak_text": _t("Ask a question about this field. The answer is built only from the papers on your map, and every claim "
                  "cites a paper you can open.", "इस क्षेत्र के बारे में सवाल पूछें। जवाब सिर्फ़ आपके मैप के पेपरों से बनता है, "
                  "और हर बात एक पेपर का हवाला देती है जिसे आप खोल सकते हैं।", "اس میدان کے بارے میں سوال پوچھیں۔ جواب صرف آپ کے "
                  "نقشے کے مقالوں سے بنتا ہے، اور ہر بات ایک مقالے کا حوالہ دیتی ہے جسے آپ کھول سکتے ہیں۔"),
    "ak_examples": _t("Try one of these:", "इनमें से कोई आज़माएँ:", "ان میں سے کوئی آزمائیں:"),
    "ak_ex1": _t("What methods are used most?", "सबसे ज़्यादा कौन-से तरीके इस्तेमाल होते हैं?", "سب سے زیادہ کون سے طریقے استعمال ہوتے ہیں؟"),
    "ak_ex2": _t("What datasets do these papers use?", "ये पेपर कौन-से डेटासेट इस्तेमाल करते हैं?", "یہ مقالے کون سے ڈیٹاسیٹ استعمال کرتے ہیں؟"),
    "ak_ex3": _t("What are the open problems?", "कौन-सी समस्याएँ अभी खुली हैं?", "کون سے مسائل ابھی حل نہیں ہوئے؟"),
    "ak_input": _t("Ask a question about these papers", "इन पेपरों के बारे में सवाल पूछें", "ان مقالوں کے بارے میں سوال پوچھیں"),
    "ak_sources": _t("The {n} papers used", "इस्तेमाल हुए {n} पेपर", "استعمال ہوئے {n} مقالے"),
    "ak_cited": _t("cited in the answer", "जवाब में उद्धृत", "جواب میں حوالہ دیا گیا"),
    "ak_clear": _t("Clear the chat", "चैट साफ़ करें", "چیٹ صاف کریں"),
    # ----------------------------------------------------------- review
    "rv_title": _t("Literature review writer", "साहित्य समीक्षा लेखक", "ادبی جائزہ نگار"),
    "rv_text": _t("A first draft of a literature review from your map: an introduction, one section per theme, trends, gaps "
                  "and a reference list in APA 7 or IEEE.", "आपके मैप से साहित्य समीक्षा का पहला मसौदा: परिचय, हर विषय पर एक "
                  "हिस्सा, रुझान, कमियाँ और APA 7 या IEEE में संदर्भ सूची।", "آپ کے نقشے سے ادبی جائزے کا پہلا مسودہ: تعارف، ہر "
                  "موضوع پر ایک حصہ، رجحانات، خلا اور APA 7 یا IEEE میں حوالہ جاتی فہرست۔"),
    "rv_style": _t("Citation style", "उद्धरण शैली", "حوالے کا انداز"),
    "rv_ai": _t("Write with AI", "AI से लिखें", "AI سے لکھیں"),
    "rv_ai_help": _t("The AI connects and compares papers; without it, each section restates the papers' own first "
                     "sentences.", "AI पेपरों को जोड़ता और तुलना करता है; इसके बिना हर हिस्सा पेपरों के अपने पहले वाक्य दोहराता है।",
                     "AI مقالوں کو جوڑتا اور موازنہ کرتا ہے؛ اس کے بغیر ہر حصہ مقالوں کے اپنے پہلے جملے دہراتا ہے۔"),
    "rv_go": _t("Write the draft", "मसौदा लिखें", "مسودہ لکھیں"),
    "rv_hint": _t("Choose a style and write the draft.", "शैली चुनें और मसौदा लिखें।", "انداز چنیں اور مسودہ لکھیں۔"),
    "rv_check": _t("A draft from abstracts: read every cited paper, check each reference, and write it in your own words "
                   "before you submit.", "सार से बना मसौदा: हर उद्धृत पेपर पढ़ें, हर संदर्भ जाँचें, और जमा करने से पहले अपने "
                   "शब्दों में लिखें।", "خلاصوں سے بنا مسودہ: ہر حوالہ دیا گیا مقالہ پڑھیں، ہر حوالہ جانچیں، اور جمع کرنے سے پہلے "
                   "اپنے الفاظ میں لکھیں۔"),
    # ----------------------------------------------------------- gaps
    "gp_title": _t("Research gaps", "शोध की कमियाँ", "تحقیقی خلا"),
    "gp_text": _t("Pairs of themes that are close in meaning but joined by few papers: places where work combining "
                  "the two may be missing.", "ऐसे विषयों के जोड़े जो अर्थ में करीब हैं पर जिन्हें कम पेपर जोड़ते हैं: यहाँ दोनों को "
                  "मिलाने वाला काम कम हो सकता है।", "ایسے موضوعات کے جوڑے جو معنی میں قریب ہیں مگر جنہیں کم مقالے جوڑتے ہیں: یہاں دونوں "
                  "کو ملانے والا کام کم ہو سکتا ہے۔"),
    "gp_none": _t("No clear gaps in this map. Try more papers or a broader topic.", "इस मैप में कोई साफ़ कमी नहीं। ज़्यादा पेपर "
                  "या बड़ा विषय आज़माएँ।", "اس نقشے میں کوئی واضح خلا نہیں۔ زیادہ مقالے یا وسیع موضوع آزمائیں۔"),
    "gp_how": _t("Score = how close the two themes are × how few papers sit between them.",
                 "स्कोर = दोनों विषय कितने करीब हैं × उनके बीच कितने कम पेपर हैं।", "اسکور = دونوں موضوعات کتنے قریب ہیں × ان کے درمیان کتنے کم مقالے ہیں۔"),
    "gap_line": _t("{a} and {b} are {close}% alike in meaning, yet only {n} papers sit between them.",
                   "{a} और {b} अर्थ में {close}% मिलते हैं, फिर भी उनके बीच सिर्फ़ {n} पेपर हैं।",
                   "{a} اور {b} معنی میں {close}% ملتے ہیں، پھر بھی ان کے درمیان صرف {n} مقالے ہیں۔"),
    "gp_examples": _t("Example papers from both themes", "दोनों विषयों के उदाहरण पेपर", "دونوں موضوعات کے مثالی مقالے"),
    "gp_bridge": _t("Papers that already bridge them", "जो पेपर पहले से इन्हें जोड़ते हैं", "جو مقالے پہلے سے انہیں جوڑتے ہیں"),
    "gp_ai": _t("Suggest study ideas", "अध्ययन के विचार सुझाएँ", "مطالعے کے خیالات تجویز کریں"),
    "gp_caveat": _t("Few papers in this sample is a hint, not proof. Search more widely before you claim a gap.",
                    "इस नमूने में कम पेपर एक इशारा है, सबूत नहीं। कमी का दावा करने से पहले और खोजें।",
                    "اس نمونے میں کم مقالے ایک اشارہ ہے، ثبوت نہیں۔ خلا کا دعویٰ کرنے سے پہلے مزید تلاش کریں۔"),
    # ----------------------------------------------------------- authors
    "au_title": _t("Authors and citations", "लेखक और उद्धरण", "مصنفین اور حوالے"),
    "au_text": _t("Who writes most in this field, which papers are cited most, and who writes with whom.",
                  "इस क्षेत्र में सबसे ज़्यादा कौन लिखता है, किन पेपरों के सबसे ज़्यादा उद्धरण हैं, और कौन किसके साथ लिखता है।",
                  "اس میدان میں سب سے زیادہ کون لکھتا ہے، کن مقالوں کے سب سے زیادہ حوالے ہیں، اور کون کس کے ساتھ لکھتا ہے۔"),
    "au_tab_authors": _t("Top authors", "प्रमुख लेखक", "نمایاں مصنفین"),
    "au_tab_cited": _t("Most cited", "सबसे ज़्यादा उद्धृत", "سب سے زیادہ حوالہ دیے گئے"),
    "au_tab_network": _t("Co-authors", "सह-लेखक", "شریک مصنفین"),
    "au_c_author": _t("Author", "लेखक", "مصنف"),
    "au_c_papers": _t("Papers here", "यहाँ पेपर", "یہاں مقالے"),
    "au_c_cites": _t("Citations", "उद्धरण", "حوالے"),
    "au_c_theme": _t("Main theme", "मुख्य विषय", "اہم موضوع"),
    "au_note": _t("Counts cover only the papers on this map. Names are matched as written, so one person can appear twice.",
                  "गिनती सिर्फ़ इस मैप के पेपरों की है। नाम जैसे लिखे हैं वैसे मिलाए जाते हैं, इसलिए एक व्यक्ति दो बार दिख सकता है।",
                  "گنتی صرف اس نقشے کے مقالوں کی ہے۔ نام جیسے لکھے ہیں ویسے ملائے جاتے ہیں، اس لیے ایک شخص دو بار دکھ سکتا ہے۔"),
    "au_none": _t("These papers list no authors.", "इन पेपरों में लेखक नहीं दिए गए।", "ان مقالوں میں مصنفین درج نہیں۔"),
    "au_no_cites": _t("No citation counts for these papers. OpenAlex, Semantic Scholar, Europe PMC and Crossref give them.",
                      "इन पेपरों की उद्धरण गिनती नहीं है। OpenAlex, Semantic Scholar, Europe PMC और Crossref यह देते हैं।",
                      "ان مقالوں کی حوالوں کی گنتی نہیں۔ OpenAlex، Semantic Scholar، Europe PMC اور Crossref یہ دیتے ہیں۔"),
    "au_no_pairs": _t("Not enough shared papers among the top authors to draw a network.",
                      "प्रमुख लेखकों के बीच नेटवर्क बनाने लायक साझा पेपर नहीं।", "نمایاں مصنفین کے درمیان نیٹ ورک بنانے لائق مشترکہ مقالے نہیں۔"),
    "au_net_note": _t("Bigger dots: more papers here. Thicker lines: more papers written together. Colour: main theme.",
                      "बड़े बिंदु: यहाँ ज़्यादा पेपर। मोटी रेखा: साथ में ज़्यादा पेपर। रंग: मुख्य विषय।",
                      "بڑے نقطے: یہاں زیادہ مقالے۔ موٹی لکیر: ساتھ میں زیادہ مقالے۔ رنگ: اہم موضوع۔"),
    # ----------------------------------------------------------- compare
    "cp_title": _t("Compare two topics", "दो विषयों की तुलना", "دو موضوعات کا موازنہ"),
    "cp_text": _t("Put two topics on one map to see how much they overlap, which themes they share and which papers bridge "
                  "them.", "दो विषयों को एक मैप पर रखें और देखें वे कितना मिलते हैं, कौन-से विषय साझा हैं और कौन-से पेपर उन्हें जोड़ते हैं।",
                  "دو موضوعات کو ایک نقشے پر رکھیں اور دیکھیں وہ کتنا ملتے ہیں، کون سے موضوعات مشترک ہیں اور کون سے مقالے انہیں جوڑتے ہیں۔"),
    "cp_a": _t("Topic A", "विषय A", "موضوع A"),
    "cp_b": _t("Topic B", "विषय B", "موضوع B"),
    "cp_n": _t("Papers per topic", "हर विषय के पेपर", "ہر موضوع کے مقالے"),
    "cp_go": _t("Compare", "तुलना करें", "موازنہ کریں"),
    "cp_need": _t("Type both topics.", "दोनों विषय लिखें।", "دونوں موضوعات لکھیں۔"),
    "cp_few": _t("Too few papers found (A: {a}, B: {b}). Try broader topics.", "बहुत कम पेपर मिले (A: {a}, B: {b})। बड़े विषय आज़माएँ।",
                 "بہت کم مقالے ملے (A: {a}، B: {b})۔ وسیع موضوعات آزمائیں۔"),
    "cp_mix": _t("Mixing of {t}", "{t} का मेल", "{t} کا میل"),
    "cp_both": _t("Papers in both", "दोनों में पेपर", "دونوں میں مقالے"),
    "cp_shared": _t("Shared themes", "साझा विषय", "مشترک موضوعات"),
    "cp_mix_note": _t("Mixing: the share of a topic's papers whose closest paper belongs to the other topic.",
                      "मेल: किसी विषय के उन पेपरों का हिस्सा जिनका सबसे करीबी पेपर दूसरे विषय का है।",
                      "میل: کسی موضوع کے ان مقالوں کا حصہ جن کا قریب ترین مقالہ دوسرے موضوع کا ہے۔"),
    "cp_themes": _t("Themes on the joint map", "साझा मैप के विषय", "مشترکہ نقشے کے موضوعات"),
    "cp_tag_shared": _t("shared", "साझा", "مشترک"),
    "cp_bridge": _t("Closest pairs across the two topics", "दोनों विषयों के सबसे करीबी जोड़े", "دونوں موضوعات کے قریب ترین جوڑے"),
    "cp_sim": _t("Similarity {s}", "समानता {s}", "مماثلت {s}"),
    "cp_use": _t("Explore this joint map", "यह साझा मैप खोलें", "یہ مشترکہ نقشہ کھولیں"),
    # ----------------------------------------------------------- library
    "lb_title": _t("Reading list", "पढ़ने की सूची", "مطالعے کی فہرست"),
    "lb_text": _t("Papers you saved, ready for Zotero, Mendeley, EndNote, Word or LaTeX.",
                  "आपके सहेजे पेपर, Zotero, Mendeley, EndNote, Word या LaTeX के लिए तैयार।",
                  "آپ کے محفوظ مقالے، Zotero، Mendeley، EndNote، Word یا LaTeX کے لیے تیار۔"),
    "lb_empty": _t("Your reading list is empty. Save papers from Explore or Themes.", "पढ़ने की सूची खाली है। खोजें या विषय से पेपर सहेजें।",
                   "مطالعے کی فہرست خالی ہے۔ تلاش یا موضوعات سے مقالے محفوظ کریں۔"),
    "lb_keep": _t("Keep", "रखें", "رکھیں"),
    "lb_c_title": _t("Title", "शीर्षक", "عنوان"),
    "lb_c_year": _t("Year", "साल", "سال"),
    "lb_c_authors": _t("Authors", "लेखक", "مصنفین"),
    "lb_c_source": _t("Source", "स्रोत", "ذریعہ"),
    "lb_remove": _t("Remove {n} unticked papers", "बिना टिक वाले {n} पेपर हटाएँ", "بغیر نشان والے {n} مقالے ہٹائیں"),
    "lb_export": _t("Export", "निर्यात", "برآمد"),
    "lb_style": _t("Reference style", "संदर्भ शैली", "حوالے کا انداز"),
    "lb_refs": _t("References (text)", "संदर्भ (टेक्स्ट)", "حوالے (ٹیکسٹ)"),
    "lb_check": _t("Made from the sources' records: check names, years and venues before you submit.",
                   "स्रोतों के रिकॉर्ड से बना: जमा करने से पहले नाम, साल और पत्रिका जाँचें।",
                   "ذرائع کے ریکارڈ سے بنا: جمع کرنے سے پہلے نام، سال اور جریدہ جانچیں۔"),
    # ----------------------------------------------------------- report
    "rp_title": _t("Report & card", "रिपोर्ट और कार्ड", "رپورٹ اور کارڈ"),
    "rp_text": _t("A PDF of your map with its themes, trends, gaps and most cited papers, and a card to share.",
                  "आपके मैप की PDF, विषय, रुझान, कमियाँ और सबसे ज़्यादा उद्धृत पेपरों के साथ, और शेयर करने का कार्ड।",
                  "آپ کے نقشے کی PDF، موضوعات، رجحانات، خلا اور سب سے زیادہ حوالہ دیے گئے مقالوں کے ساتھ، اور شیئر کرنے کا کارڈ۔"),
    "rp_png": _t("Download share card", "शेयर कार्ड डाउनलोड करें", "شیئر کارڈ ڈاؤن لوڈ کریں"),
    "rp_share": _t("Share text", "शेयर टेक्स्ट", "شیئر ٹیکسٹ"),
    "rp_whatsapp": _t("Share on WhatsApp", "WhatsApp पर शेयर करें", "WhatsApp پر شیئر کریں"),
    "rp_map_note": _t("Each dot is a paper; close dots have similar abstracts. Colours are themes.",
                      "हर बिंदु एक पेपर है; पास के बिंदुओं के सार मिलते-जुलते हैं। रंग विषय हैं।",
                      "ہر نقطہ ایک مقالہ ہے؛ قریبی نقطوں کے خلاصے ملتے جلتے ہیں۔ رنگ موضوعات ہیں۔"),
    "rp_themes": _t("Themes", "विषय", "موضوعات"),
    "rp_trends": _t("Growing themes", "बढ़ते विषय", "بڑھتے موضوعات"),
    "rp_growth": _t("{name}: {pct}% of its papers are from the last three years.", "{name}: इसके {pct}% पेपर पिछले तीन साल के हैं।",
                    "{name}: اس کے {pct}% مقالے پچھلے تین سال کے ہیں۔"),
    "rp_gaps": _t("Possible gaps", "संभावित कमियाँ", "ممکنہ خلا"),
    "rp_cited": _t("Most cited papers", "सबसे ज़्यादा उद्धृत पेपर", "سب سے زیادہ حوالہ دیے گئے مقالے"),
    "card_papers": _t("{n} papers · {k} themes · {sources}", "{n} पेपर · {k} विषय · {sources}", "{n} مقالے · {k} موضوعات · {sources}"),
    "card_themes": _t("Themes", "विषय", "موضوعات"),
    "card_footer": _t("Papers grouped by the meaning of their abstracts", "सार के अर्थ से समूहित पेपर", "خلاصوں کے معنی سے گروہ بند مقالے"),
    "share_line": _t("I mapped {n} papers on \"{query}\" with PaperGalaxy: {k} themes. {themes}",
                     "मैंने PaperGalaxy से \"{query}\" पर {n} पेपर मैप किए: {k} विषय। {themes}",
                     "میں نے PaperGalaxy سے \"{query}\" پر {n} مقالے نقشے پر رکھے: {k} موضوعات۔ {themes}"),
    # ----------------------------------------------------------- mcp
    "mcp_title": _t("PaperGalaxy as an MCP server", "MCP सर्वर के रूप में PaperGalaxy", "MCP سرور کے طور پر PaperGalaxy"),
    "mcp_text": _t("The same search, map, ask and review tools are available to AI assistants (Claude Desktop, VS Code, "
                   "Cursor) through the Model Context Protocol. Try them here, then run your own copy with "
                   "`python mcp_server.py`.", "यही खोज, मैप, सवाल और समीक्षा टूल Model Context Protocol से AI सहायकों (Claude "
                   "Desktop, VS Code, Cursor) को मिलते हैं। यहाँ आज़माएँ, फिर `python mcp_server.py` से अपनी कॉपी चलाएँ।",
                   "یہی تلاش، نقشہ، سوال اور جائزے کے ٹولز Model Context Protocol سے AI اسسٹنٹس (Claude Desktop، VS Code، "
                   "Cursor) کو ملتے ہیں۔ یہاں آزمائیں، پھر `python mcp_server.py` سے اپنی کاپی چلائیں۔"),
    "mcp_tool": _t("Tool", "टूल", "ٹول"),
    "mcp_run": _t("Run tool", "टूल चलाएँ", "ٹول چلائیں"),
    "mcp_args": _t("Arguments", "आर्ग्युमेंट", "آرگیومنٹس"),
    "mcp_result": _t("Result", "नतीजा", "نتیجہ"),
    "mcp_connect": _t("Connect it to your AI app", "अपने AI ऐप से जोड़ें", "اپنی AI ایپ سے جوڑیں"),
    # ----------------------------------------------------------- about
    "ab_title": _t("About PaperGalaxy", "PaperGalaxy के बारे में", "PaperGalaxy کے بارے میں"),
    "ab_text": _t("PaperGalaxy helps students and researchers see a whole field at a glance: which themes it has, how they "
                  "grow, who works on them, and where gaps may be. It is free and uses only free, open data.",
                  "PaperGalaxy छात्रों और शोधकर्ताओं को एक नज़र में पूरा क्षेत्र दिखाता है: कौन-से विषय हैं, वे कैसे बढ़ते हैं, उन पर "
                  "कौन काम करता है, और कमियाँ कहाँ हो सकती हैं। यह मुफ़्त है और सिर्फ़ मुफ़्त, खुला डेटा इस्तेमाल करता है।",
                  "PaperGalaxy طلبہ اور محققین کو ایک نظر میں پورا میدان دکھاتا ہے: کون سے موضوعات ہیں، وہ کیسے بڑھتے ہیں، ان پر "
                  "کون کام کرتا ہے، اور خلا کہاں ہو سکتے ہیں۔ یہ مفت ہے اور صرف مفت، کھلا ڈیٹا استعمال کرتا ہے۔"),
    "ab_how": _t("How the map is made", "मैप कैसे बनता है", "نقشہ کیسے بنتا ہے"),
    "ab_how1": _t("Papers come from up to eight free sources; the same paper found twice is merged by DOI or title.",
                  "पेपर आठ मुफ़्त स्रोतों तक से आते हैं; दो बार मिला एक ही पेपर DOI या शीर्षक से जोड़ दिया जाता है।",
                  "مقالے آٹھ مفت ذرائع تک سے آتے ہیں؛ دو بار ملا ایک ہی مقالہ DOI یا عنوان سے جوڑ دیا جاتا ہے۔"),
    "ab_how2": _t("Each title and abstract becomes 384 numbers with the all-MiniLM-L6-v2 model, so papers with similar "
                  "meaning get similar numbers, even with different words.", "हर शीर्षक और सार all-MiniLM-L6-v2 मॉडल से 384 "
                  "संख्याएँ बनता है, ताकि मिलते-जुलते अर्थ वाले पेपरों की संख्याएँ मिलें, शब्द अलग हों तब भी।",
                  "ہر عنوان اور خلاصہ all-MiniLM-L6-v2 ماڈل سے 384 اعداد بنتا ہے، تاکہ ملتے جلتے معنی والے مقالوں کے اعداد ملیں، "
                  "الفاظ مختلف ہوں تب بھی۔"),
    "ab_how3": _t("UMAP squeezes those numbers into 3D and 2D positions; K-means finds the themes (the number is chosen by "
                  "silhouette score unless you set it).", "UMAP इन संख्याओं को 3D और 2D जगहों में बदलता है; K-means विषय ढूँढता है "
                  "(संख्या silhouette स्कोर से चुनी जाती है, जब तक आप खुद न तय करें)।", "UMAP ان اعداد کو 3D اور 2D مقامات میں "
                  "بدلتا ہے؛ K-means موضوعات ڈھونڈتا ہے (تعداد silhouette اسکور سے چنی جاتی ہے، جب تک آپ خود طے نہ کریں)۔"),
    "ab_how4": _t("Theme names come from words frequent in one theme and rare in the others (class-based TF-IDF); the AI "
                  "can turn them into short names.", "विषयों के नाम उन शब्दों से आते हैं जो एक विषय में ज़्यादा और बाकी में कम हों "
                  "(class-based TF-IDF); AI इन्हें छोटे नामों में बदल सकता है।", "موضوعات کے نام ان الفاظ سے آتے ہیں جو ایک موضوع میں "
                  "زیادہ اور باقی میں کم ہوں (class-based TF-IDF)؛ AI انہیں مختصر ناموں میں بدل سکتا ہے۔"),
    "ab_honest": _t("Honest by design", "शुरू से ईमानदार", "شروع سے ایماندار"),
    "ab_honest1": _t("Every answer and review cites the papers it used, and an AI reply that cites a paper it was not given "
                     "is thrown away.", "हर जवाब और समीक्षा इस्तेमाल किए पेपरों का हवाला देती है, और AI का जो जवाब बिना दिए गए पेपर "
                     "का हवाला दे, उसे हटा दिया जाता है।", "ہر جواب اور جائزہ استعمال کیے مقالوں کا حوالہ دیتا ہے، اور AI کا جو جواب "
                     "نہ دیے گئے مقالے کا حوالہ دے، اسے رد کر دیا جاتا ہے۔"),
    "ab_honest2": _t("If the meaning model cannot load, the app says so and falls back to word overlap.",
                     "अगर अर्थ मॉडल लोड न हो, तो ऐप यह बताता है और शब्दों के मेल पर चलता है।",
                     "اگر معنی ماڈل لوڈ نہ ہو، تو ایپ یہ بتاتی ہے اور الفاظ کے میل پر چلتی ہے۔"),
    "ab_honest3": _t("Counts, trends and gaps describe the papers found, not the whole literature.",
                     "गिनती, रुझान और कमियाँ मिले पेपरों के बारे में हैं, पूरे साहित्य के नहीं।",
                     "گنتی، رجحانات اور خلا ملے مقالوں کے بارے میں ہیں، پورے ادب کے نہیں۔"),
    "ab_sdg": _t("UN Sustainable Development Goals", "संयुक्त राष्ट्र सतत विकास लक्ष्य", "اقوام متحدہ کے پائیدار ترقی کے اہداف"),
    "sdg4": _t("Gives every student a free way to understand a research field and start a literature review.",
               "हर छात्र को शोध क्षेत्र समझने और साहित्य समीक्षा शुरू करने का मुफ़्त तरीका देता है।",
               "ہر طالب علم کو تحقیقی میدان سمجھنے اور ادبی جائزہ شروع کرنے کا مفت طریقہ دیتا ہے۔"),
    "sdg9": _t("Speeds up research and innovation by showing where a field is growing and where gaps may be.",
               "यह दिखाकर शोध और नवाचार तेज़ करता है कि कोई क्षेत्र कहाँ बढ़ रहा है और कमियाँ कहाँ हो सकती हैं।",
               "یہ دکھا کر تحقیق اور جدت تیز کرتا ہے کہ کوئی میدان کہاں بڑھ رہا ہے اور خلا کہاں ہو سکتے ہیں۔"),
    "sdg17": _t("Builds on open science partnerships (arXiv, OpenAlex, Europe PMC, DOAJ, CORE) and shares its own tools "
                "openly, including an MCP server.", "खुले विज्ञान की साझेदारियों (arXiv, OpenAlex, Europe PMC, DOAJ, CORE) पर "
                "बना है और अपने टूल, MCP सर्वर समेत, खुले में साझा करता है।", "کھلی سائنس کی شراکتوں (arXiv، OpenAlex، Europe "
                "PMC، DOAJ، CORE) پر بنا ہے اور اپنے ٹولز، MCP سرور سمیت، کھلے عام بانٹتا ہے۔"),
    "sdg10": _t("Works in Hindi and Urdu and on a phone, so researchers outside big institutions get the same view.",
                "हिंदी और उर्दू में और फ़ोन पर चलता है, ताकि बड़े संस्थानों के बाहर के शोधकर्ताओं को भी वही नज़र मिले।",
                "ہندی اور اردو میں اور فون پر چلتا ہے، تاکہ بڑے اداروں سے باہر کے محققین کو بھی وہی منظر ملے۔"),
    "ab_company": _t("Made by Ibtidaa Tech", "Ibtidaa Tech द्वारा बनाया गया", "Ibtidaa Tech کی تیار کردہ"),
    "ab_company_text": _t("Ibtidaa Tech builds free, useful tools for India: From Beginning to Impact.",
                          "Ibtidaa Tech भारत के लिए मुफ़्त, काम के टूल बनाता है: शुरुआत से असर तक।",
                          "Ibtidaa Tech بھارت کے لیے مفت، کارآمد ٹولز بناتا ہے: آغاز سے اثر تک۔"),
    "ab_credits": _t("Data credits", "डेटा का श्रेय", "ڈیٹا کا کریڈٹ"),
    "ab_source": _t("Source code", "सोर्स कोड", "سورس کوڈ"),
    "ab_previous": _t("Earlier version", "पुराना संस्करण", "پرانا ورژن"),
}


def translate(key: str, ui_lang: str = "en", /, **kwargs) -> str:
    entry = S.get(key)
    if entry is None:
        return key
    text = entry.get(ui_lang) or entry["en"]
    return text.format(**kwargs) if kwargs else text
