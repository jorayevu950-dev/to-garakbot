"""O'quv reja: fan -> daraja (1: Boshlang'ich 1-4, 2: O'rta maxsus 5-11, 3: Abituriyent) -> mavzular."""
REJA = {
 "Matematika": {
  1: ["100 ichida qo'shish va ayirish", "Ko'paytirish jadvali", "Bo'lish nima?", "Uzunlik o'lchovlari: sm, m, km", "Perimetr", "Yuza tushunchasi", "Kasr: yarim va chorak", "Geometrik shakllar", "Matnli masalalar yechish", "Vaqt va soat"],
  2: ["Oddiy kasrlar", "O'nli kasrlar", "Foizlar", "Proporsiya", "Musbat va manfiy sonlar", "Tenglamalar", "Chiziqli funksiya", "Uchburchaklar", "Aylana va doira", "Kvadrat tenglama", "Pifagor teoremasi", "Arifmetik progressiya", "Logarifm", "Ko'rsatkichli tenglamalar", "Trigonometrik formulalar", "Trigonometrik tenglamalar", "Hosila", "Hosilaning qo'llanishi", "Integral", "Geometrik progressiya", "Kombinatorika", "Ehtimollik", "Prizma va piramida", "Vektorlar", "Tengsizliklar", "Modulli tenglamalar"],
  3: ["Logarifmik tenglama va tengsizliklar", "Parametrli tenglamalar", "Murakkab trigonometrik tenglamalar", "Funksiyaning eng katta va eng kichik qiymati", "Planimetriya: aylana va burchaklar", "Stereometriya: ko'pyoqlar hajmi va sirti", "Harakat va ish masalalari", "Aralashma va foiz masalalari", "Integral yordamida yuza hisoblash", "Kombinatorika va ehtimollik (DTM)", "Modulli va irratsional tengsizliklar", "Progressiyalar: murakkab masalalar"],
 },
 "Ona tili": {
  1: ["Alifbo va harflar", "Unli va undosh tovushlar", "Bo'g'in va so'z ko'chirish", "Ot so'z turkumi", "Sifat so'z turkumi", "Fe'l so'z turkumi", "Gap va uning turlari", "Sinonim va antonim", "Bosh harflarning yozilishi", "Tinish belgilari"],
  2: ["Fonetika: tovush va harf", "So'z yasalishi", "Ot", "Sifat", "Son", "Olmosh", "Fe'l", "Ravish", "Bog'lovchi", "Sodda gap", "Qo'shma gap", "Ko'chirma gap", "Imlo qoidalari: tutuq belgisi va ng", "Qo'shma so'zlar imlosi", "So'z birikmasi", "Gap bo'laklari", "Ajratilgan bo'laklar", "Uyushiq bo'laklar", "Qo'shma gap turlari", "Ko'chma ma'no va uslubiyat", "Nutq uslublari", "Matn ustida ishlash", "Tinish belgilari (murakkab holatlar)", "Frazeologizmlar"],
  3: ["Imlo qoidalari (DTM savollari)", "Tinish belgilari (DTM)", "So'z turkumlari tahlili", "Gap bo'laklari tahlili", "Qo'shma gap tahlili", "So'z yasalishi va morfemika", "Sinonim, omonim, paronim", "Frazeologizm va maqollar", "Nutq uslublari va matn tahlili", "Uslubiy xatolarni topish"],
 },
 "Ingliz tili": {
  1: ["Alphabet: ingliz alifbosi", "Numbers 1-20: sonlar", "Colours: ranglar", "Family: oila", "Animals: hayvonlar", "Days of the week: hafta kunlari", "Greetings: salomlashish", "Fruits and vegetables: meva va sabzavotlar", "My body: tana a'zolari", "School things: maktab buyumlari"],
  2: ["Present Simple", "Past Simple", "Future: will va going to", "Present Continuous", "Present Perfect", "Comparative va superlative", "Modal verbs", "Articles: a, an, the", "Prepositions: predloglar", "Conditionals: 0 va 1-tur", "Passive Voice", "Reported speech", "Perfect tenses", "Passive Voice (murakkab)", "Conditionals: 2 va 3-tur", "Reported speech (murakkab)", "Relative clauses", "Gerund va Infinitive", "Modal verbs + perfect", "Articles va quantifiers", "Phrasal verbs", "Word formation", "Linking words", "IELTS Writing Task 2 asoslari"],
  3: ["Tenses (DTM)", "Conditionals va wish clauses", "Passive va causative", "Reported speech: murakkab holatlar", "Modal verbs: deduction", "Articles va determiners (DTM)", "Prepositions va phrasal verbs", "Reading comprehension strategiyalari", "Vocabulary: synonyms va collocations", "Writing: essay va letter", "Gerund va infinitive (DTM)", "Sentence transformation"],
 },
 "Rus tili": {
  1: ["Rus alifbosi", "Salomlashish", "Oila (Семья)", "Sonlar 1-10", "Ranglar (Цвета)", "Hayvonlar (Животные)", "Maktab buyumlari", "Fasllar", "Otlarning jinsi", "Mening kunim"],
  2: ["Существительное", "Прилагательное", "Глагол", "Падежи", "Числительное", "Местоимение", "Наречие", "Предлог", "Простое предложение", "Сложное предложение", "Времена глагола", "Спряжение глаголов", "Причастие", "Деепричастие", "Сложноподчинённые предложения", "Сложносочинённые предложения", "Бессоюзные предложения", "Прямая и косвенная речь", "Правописание корней", "Правописание приставок", "Знаки препинания при однородных членах", "Стили речи", "Сочинение-рассуждение", "Лексика и фразеология"],
  3: ["Орфография: корни и приставки (ДТМ)", "Пунктуация в сложных предложениях", "Причастный и деепричастный обороты", "Синтаксический разбор", "Морфологический разбор", "Лексические нормы", "Грамматические нормы", "Анализ текста", "Сочинение: аргументы"],
 },
 "Tarix": {
  1: ["Mening Vatanim - O'zbekiston", "Davlat ramzlari", "Poytaxtimiz Toshkent", "Mustaqillik bayrami", "Amir Temur", "Alisher Navoiy", "Abu Rayhon Beruniy", "Ibn Sino", "Mirzo Ulug'bek", "Navro'z bayrami"],
  2: ["Qadimgi Sharq davlatlari", "Qadimgi Yunoniston", "Qadimgi Rim", "O'rta asrlarda Markaziy Osiyo", "Amir Temur davlati", "Temuriylar davri", "Buxoro, Xiva va Qo'qon xonliklari", "Turkiston mustamlaka davrida", "Jadidchilik harakati", "O'zbekistonning mustaqillikka erishuvi", "Ikkinchi jahon urushi", "Mustaqil O'zbekiston", "Birinchi jahon urushi", "Rossiya imperiyasi va Turkiston", "1917-yil voqealari", "Sovet davri: kollektivlashtirish", "Ikkinchi jahon urushi va O'zbekiston", "1980-yillar: qayta qurish", "Mustaqillik e'loni", "O'zbekiston Konstitutsiyasi", "Taraqqiyot strategiyasi", "Xalqaro munosabatlar", "Yangi O'zbekiston", "Madaniyat tarixi"],
  3: ["Turon davlatlari (qadimgi davr)", "Arab xalifaligi va islom madaniyati", "Somoniylar, G'aznaviylar, Saljuqiylar", "Mo'g'ullar bosqini", "Amir Temur: harbiy va davlat boshqaruvi", "Temuriylar madaniyati", "Xonliklar davri siyosiy tarixi", "Chor Rossiyasi bosqini", "Jadidlar va milliy uyg'onish", "Sovet davri: asosiy voqealar va sanalar", "Mustaqillik yillari islohotlari", "Tarixiy sanalar va shaxslar (DTM test)"],
 },
 "Fizika": {
  1: ["Tabiatdagi jismlar", "Tovush", "Yorug'lik va soya", "Issiq va sovuq", "Suvning uch holati", "Magnit"],
  2: ["Mexanik harakat", "Tezlik", "Kuch va Nyuton qonunlari", "Bosim", "Arximed kuchi", "Ish va quvvat", "Energiya", "Issiqlik harakati", "Elektr toki", "Om qonuni", "Magnit maydon", "Yorug'likning sinishi", "Kinematika", "Dinamika", "Saqlanish qonunlari", "Molekulyar fizika", "Gaz qonunlari", "Termodinamika", "Elektrostatika", "O'zgarmas tok", "Elektromagnit induksiya", "Tebranishlar va to'lqinlar", "Optika", "Atom va yadro fizikasi"],
  3: ["Kinematika masalalari", "Nyuton qonunlari: murakkab masalalar", "Impuls va energiya saqlanishi", "Aylanma harakat va gravitatsiya", "Gaz qonunlari masalalari", "Termodinamikaning birinchi qonuni", "Elektrostatika: Kulon va potensial", "O'zgarmas tok: zanjirlar hisobi", "Magnit maydon va Lorens kuchi", "Elektromagnit induksiya masalalari", "Tebranish va to'lqin masalalari", "Geometrik optika masalalari", "Kvant va yadro fizikasi"],
 },
 "Kimyo": {
  1: ["Atrofimizdagi moddalar", "Suv - hayot manbai", "Havo nimadan iborat?", "Tuz va shakar", "Tuproq", "Yong'in xavfsizligi"],
  2: ["Modda va uning xossalari", "Atom tuzilishi", "Davriy jadval", "Kimyoviy bog'lanish", "Oksidlar", "Kislotalar", "Asoslar", "Tuzlar", "Eritmalar", "Kimyoviy reaksiya turlari", "Metallar", "Nometallar", "Atom tuzilishi va davriy qonun", "Kimyoviy bog'lanish turlari", "Reaksiya tezligi va muvozanat", "Elektrolitik dissotsiatsiya", "Eritmalar va pH", "Oksidlanish-qaytarilish reaksiyalari", "Elektroliz", "Metallar kimyosi", "Nometallar kimyosi", "Alkanlar", "Alkenlar va alkinlar", "Spirtlar va karbon kislotalar"],
  3: ["Mol, molyar massa va hisoblash masalalari", "Aralashma va eritma masalalari", "Redoks reaksiyalarni tenglashtirish", "Ion almashinish reaksiyalari", "Gidroliz", "Kimyoviy muvozanat masalalari", "Metallar xossalari va masalalar", "Azot, oltingugurt, uglerod birikmalari", "Organik kimyo: uglevodorodlar", "Organik kimyo: kislorodli birikmalar", "Organik kimyo: azotli birikmalar va polimerlar", "Genetik bog'lanish zanjirlari"],
 },
 "Biologiya": {
  1: ["O'simlik qismlari", "Hayvonlar olami", "Yil fasllari", "Odam tanasi", "Foydali ovqatlar", "Qushlar", "Hasharotlar", "Daraxtlar va o'rmon"],
  2: ["Hujayra tuzilishi", "Fotosintez", "O'simlik to'qimalari", "Hayvonlar sistematikasi", "Qon aylanish", "Nafas olish", "Ovqat hazm qilish", "Nerv tizimi", "Irsiyat asoslari", "Ekosistema", "Evolyutsiya", "Odam skeleti", "Hujayra biologiyasi", "Mitoz va meyoz", "DNK va oqsil sintezi", "Genetika qonunlari", "Genetik masalalar yechish", "Evolyutsiya nazariyasi", "Ekologiya", "Qon va qon guruhlari", "Immunitet", "Endokrin tizim", "Nerv tizimi (chuqur)", "Biotexnologiya"],
  3: ["Hujayra: tuzilish va funksiyalar (DTM)", "Hujayra bo'linishi", "Oqsil sintezi masalalari", "Genetik masalalar: monogibrid", "Genetik masalalar: digibrid va qon guruhlari", "Evolyutsiya dalillari", "Ekologiya: oziq zanjirlari", "Odam anatomiyasi: skelet va muskul", "Qon aylanish va nafas", "Hazm va ayirish tizimi", "Nerv va endokrin tizim", "O'simliklar fiziologiyasi", "Hayvonlar sistematikasi"],
 },
 "Geografiya": {
  1: ["Yer - bizning uyimiz", "Dunyo tomonlari", "Globus va xarita", "O'zbekiston tabiati", "Daryo va ko'llar", "Tog'lar va cho'llar", "Iqlim va fasllar"],
  2: ["Yer shari va globus", "Xarita va masshtab", "Litosfera", "Atmosfera", "Gidrosfera", "Iqlim mintaqalari", "Materiklar", "Okeanlar", "Aholi va migratsiya", "O'zbekiston relyefi", "O'zbekiston iqlimi", "O'zbekiston suv resurslari", "Dunyo siyosiy xaritasi", "Aholi geografiyasi", "Jahon xo'jaligi", "Energetika", "Qishloq xo'jaligi", "Sanoat geografiyasi", "Transport", "Xalqaro tashkilotlar", "Markaziy Osiyo mamlakatlari", "O'zbekiston iqtisodiy geografiyasi", "Ekologik muammolar", "Orol muammosi"],
  3: ["Karta va koordinatalar masalalari", "Litosfera va relyef (DTM)", "Atmosfera va iqlim masalalari", "Daryolar va ko'llar", "Aholi: statistik masalalar", "Dunyo mamlakatlari va poytaxtlari", "Materiklar tabiati", "Jahon xo'jaligi tarmoqlari", "O'zbekiston tabiiy resurslari", "O'zbekiston viloyatlari iqtisodiyoti", "Ekologik muammolar", "Vaqt mintaqalari masalalari"],
 },
 "Informatika": {
  1: ["Kompyuter qismlari", "Sichqoncha va klaviatura", "Fayl va papka", "Paint dasturi", "Internetda xavfsizlik", "Algoritm nima?", "Matn yozish"],
  2: ["Axborot va uning turlari", "Kompyuter qurilmalari", "Operatsion tizim", "Word'da ishlash", "Excel jadvallari", "PowerPoint taqdimotlari", "Algoritmlar", "Blok-sxemalar", "Python: o'zgaruvchilar", "Python: shartli operator", "Python: sikllar", "Internet va xavfsizlik", "Sanoq sistemalari", "Mantiq algebrasi", "Algoritmlash", "Python: funksiyalar", "Python: ro'yxatlar", "Python: satrlar", "Ma'lumotlar bazasi", "SQL asoslari", "Kompyuter tarmoqlari", "Axborot xavfsizligi", "HTML: veb-sahifa yaratish", "Dasturlash masalalari"],
  3: ["Sanoq sistemalarida hisoblash", "Mantiqiy ifodalar va jadvallar", "Axborot hajmi masalalari", "Python: shartlar va sikllar (masalalar)", "Python: ro'yxat va lug'at", "Python: funksiyalar va rekursiya", "Algoritmlar tahlili", "SQL so'rovlari", "Excel formulalari", "Tarmoq va xavfsizlik", "HTML va CSS asoslari", "DTM informatika test turlari"],
 },
}


# ---- Til o'rganish: lug'at, so'zlashgich va Rus tilini noldan o'rganish
_COMMON_L2 = ["Kundalik buyumlar", "Ovqat va ichimliklar", "Kiyim-kechak", "Shahar va transport", "Salomatlik va tana a'zolari",
              "Ish va kasblar", "Sayohat va mehmonxona", "Uy va mebel"]
_PHR_L2 = ["Restoranda", "Do'konda va bozorda", "Yo'l so'rash", "Mehmonxonada", "Shifokorda", "Telefon suhbati", "Tanishuv va suhbat"]
LANG_EXTRA = {
 "Ingliz tili": {
  1: ["Lug'at: Ranglar va shakllar", "Lug'at: Hayvonlar", "Lug'at: Oila a'zolari", "So'zlashgich: Tanishuv va salomlashish"],
  2: [f"Lug'at: {t}" for t in _COMMON_L2 + ["Texnologiya va internet", "His-tuyg'ular", "Ob-havo", "Eng ko'p ishlatiladigan 30 ta fe'l"]]
     + [f"So'zlashgich: {t}" for t in _PHR_L2 + ["Aeroportda", "Ish suhbati (intervyu)"]],
  3: ["Lug'at: IELTS - Education", "Lug'at: IELTS - Environment", "Lug'at: IELTS - Technology", "Lug'at: IELTS - Health",
      "Lug'at: Academic words - 1-to'plam", "Lug'at: Academic words - 2-to'plam", "Lug'at: Phrasal verbs - 1-to'plam",
      "Lug'at: Idioms - 1-to'plam", "Lug'at: Idioms - 2-to'plam", "So'zlashgich: IELTS Speaking Part 1", "So'zlashgich: Fikr bildirish iboralari"]},
 "Rus tili": {
  1: ["Lug'at: Ranglar", "Lug'at: Hayvonlar", "Lug'at: Oila", "So'zlashgich: Salomlashish va tanishuv"],
  2: [f"Lug'at: {t}" for t in _COMMON_L2 + ["Eng ko'p ishlatiladigan 30 ta fe'l", "Eng ko'p ishlatiladigan sifatlar", "Sonlar, vaqt va narx"]]
     + [f"So'zlashgich: {t}" for t in _PHR_L2 + ["Taksi va transport", "Narx va pul", "Ish va ofis"]]
     + ["Rus tilini noldan: alifbo va o'qish qoidalari", "Rus tilini noldan: tovushlar, urg'u va talaffuz", "Rus tilini noldan: o'zim haqimda (Я...)",
        "Rus tilini noldan: hozirgi zamon fe'llari", "Rus tilini noldan: predloglar в, на, из", "Rus tilini noldan: savol so'zlari",
        "Rus tilini noldan: sonlar va narxlar", "Rus tilini noldan: yo'nalish so'rash"],
  3: ["Lug'at: Ilmiy uslub so'zlari", "Lug'at: Rasmiy ish yuritish so'zlari", "Lug'at: Frazeologizmlar va iboralar", "Lug'at: Sinonim va antonimlar",
      "So'zlashgich: Rasmiy muloqot", "So'zlashgich: Ish suhbati"]},
}
for _f, _d in LANG_EXTRA.items():
    for _lv, _t in _d.items():
        REJA[_f][_lv] = REJA[_f][_lv] + _t


# ---- Til kurslari (alohida bo'lim: 🌍 Til o'rganish). Daraja 4.
TIL_LANGS = {"Ingliz tili kursi": "ingliz", "Rus tili kursi": "rus", "Turk tili kursi": "turk", "Turkman tili kursi": "turkman",
             "Tojik tili kursi": "tojik", "Qozoq tili kursi": "qozoq", "Koreys tili kursi": "koreys", "Xitoy tili kursi": "xitoy",
             "Arab tili kursi": "arab"}
_SCRIPT = {"ingliz": "Alifbo va talaffuz qoidalari", "rus": "Kirill alifbosi va o'qish qoidalari", "turk": "Turk alifbosi va talaffuz",
           "turkman": "Turkman alifbosi va talaffuz", "tojik": "Tojik (kirill) alifbosi va talaffuz", "qozoq": "Qozoq alifbosi va talaffuz",
           "koreys": "Hangul: koreys alifbosi", "xitoy": "Pinyin va to'rt ohang", "arab": "Arab alifbosi va yozuv qoidalari"}
TIL_REJA = {}
for _name, _l in TIL_LANGS.items():
    TIL_REJA[_name] = {4: [
        f"1-dars: {_SCRIPT[_l]}", "2-dars: Salomlashish va tanishuv", "3-dars: Sonlar 1-100", "4-dars: Men va oilam (olmoshlar va 'bo'lmoq' fe'li)",
        "5-dars: Hozirgi zamon fe'llari", "6-dars: Savol berish va inkor", "7-dars: Kun, oy va vaqt", "8-dars: Yo'nalish so'rash va transport",
        "Lug'at: Oila va qarindoshlar", "Lug'at: Ovqat va ichimliklar", "Lug'at: Sonlar, vaqt va ranglar", "Lug'at: Eng ko'p ishlatiladigan 30 ta fe'l",
        "So'zlashgich: Salomlashish va tanishuv", "So'zlashgich: Do'konda va narx so'rash", "So'zlashgich: Restoran va kafe",
        "So'zlashgich: Sayohat va mehmonxona", "So'zlashgich: Shifokor va yordam so'rash"]}
