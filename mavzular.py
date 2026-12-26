"""O'quv reja: fan -> daraja (1: 1-4-sinf, 2: 5-9-sinf, 3: 10-11-sinf va abituriyent) -> mavzular."""
REJA = {
"Matematika": {
 1: ["100 ichida qo'shish va ayirish", "Ko'paytirish jadvali", "Bo'lish nima?", "Uzunlik o'lchovlari: sm, m, km", "Perimetr", "Yuza tushunchasi",
     "Kasr: yarim va chorak", "Geometrik shakllar", "Matnli masalalar yechish", "Vaqt va soat"],
 2: ["Oddiy kasrlar", "O'nli kasrlar", "Foizlar", "Proporsiya", "Musbat va manfiy sonlar", "Tenglamalar", "Chiziqli funksiya",
     "Uchburchaklar", "Aylana va doira", "Kvadrat tenglama", "Pifagor teoremasi", "Arifmetik progressiya"],
 3: ["Logarifm", "Ko'rsatkichli tenglamalar", "Trigonometrik formulalar", "Trigonometrik tenglamalar", "Hosila", "Hosilaning qo'llanishi",
     "Integral", "Geometrik progressiya", "Kombinatorika", "Ehtimollik", "Prizma va piramida", "Vektorlar", "Tengsizliklar", "Modulli tenglamalar"]},
"Ona tili": {
 1: ["Alifbo va harflar", "Unli va undosh tovushlar", "Bo'g'in va so'z ko'chirish", "Ot so'z turkumi", "Sifat so'z turkumi", "Fe'l so'z turkumi",
     "Gap va uning turlari", "Sinonim va antonim", "Bosh harflarning yozilishi", "Tinish belgilari"],
 2: ["Fonetika: tovush va harf", "So'z yasalishi", "Ot", "Sifat", "Son", "Olmosh", "Fe'l", "Ravish", "Bog'lovchi", "Sodda gap", "Qo'shma gap", "Ko'chirma gap"],
 3: ["Imlo qoidalari: tutuq belgisi va ng", "Qo'shma so'zlar imlosi", "So'z birikmasi", "Gap bo'laklari", "Ajratilgan bo'laklar", "Uyushiq bo'laklar",
     "Qo'shma gap turlari", "Ko'chma ma'no va uslubiyat", "Nutq uslublari", "Matn ustida ishlash", "Tinish belgilari (murakkab holatlar)", "Frazeologizmlar"]},
"Ingliz tili": {
 1: ["Alphabet: ingliz alifbosi", "Numbers 1-20: sonlar", "Colours: ranglar", "Family: oila", "Animals: hayvonlar", "Days of the week: hafta kunlari",
     "Greetings: salomlashish", "Fruits and vegetables: meva va sabzavotlar", "My body: tana a'zolari", "School things: maktab buyumlari"],
 2: ["Present Simple", "Past Simple", "Future: will va going to", "Present Continuous", "Present Perfect", "Comparative va superlative",
     "Modal verbs", "Articles: a, an, the", "Prepositions: predloglar", "Conditionals: 0 va 1-tur", "Passive Voice", "Reported speech"],
 3: ["Perfect tenses", "Passive Voice (murakkab)", "Conditionals: 2 va 3-tur", "Reported speech (murakkab)", "Relative clauses", "Gerund va Infinitive",
     "Modal verbs + perfect", "Articles va quantifiers", "Phrasal verbs", "Word formation", "Linking words", "IELTS Writing Task 2 asoslari"]},
"Rus tili": {
 1: ["Rus alifbosi", "Salomlashish", "Oila (Семья)", "Sonlar 1-10", "Ranglar (Цвета)", "Hayvonlar (Животные)", "Maktab buyumlari", "Fasllar", "Otlarning jinsi", "Mening kunim"],
 2: ["Существительное", "Прилагательное", "Глагол", "Падежи", "Числительное", "Местоимение", "Наречие", "Предлог", "Простое предложение", "Сложное предложение",
     "Времена глагола", "Спряжение глаголов"],
 3: ["Причастие", "Деепричастие", "Сложноподчинённые предложения", "Сложносочинённые предложения", "Бессоюзные предложения", "Прямая и косвенная речь",
     "Правописание корней", "Правописание приставок", "Знаки препинания при однородных членах", "Стили речи", "Сочинение-рассуждение", "Лексика и фразеология"]},
"Tarix": {
 1: ["Mening Vatanim - O'zbekiston", "Davlat ramzlari", "Poytaxtimiz Toshkent", "Mustaqillik bayrami", "Amir Temur", "Alisher Navoiy",
     "Abu Rayhon Beruniy", "Ibn Sino", "Mirzo Ulug'bek", "Navro'z bayrami"],
 2: ["Qadimgi Sharq davlatlari", "Qadimgi Yunoniston", "Qadimgi Rim", "O'rta asrlarda Markaziy Osiyo", "Amir Temur davlati", "Temuriylar davri",
     "Buxoro, Xiva va Qo'qon xonliklari", "Turkiston mustamlaka davrida", "Jadidchilik harakati", "O'zbekistonning mustaqillikka erishuvi",
     "Ikkinchi jahon urushi", "Mustaqil O'zbekiston"],
 3: ["Birinchi jahon urushi", "Rossiya imperiyasi va Turkiston", "1917-yil voqealari", "Sovet davri: kollektivlashtirish", "Ikkinchi jahon urushi va O'zbekiston",
     "1980-yillar: qayta qurish", "Mustaqillik e'loni", "O'zbekiston Konstitutsiyasi", "Taraqqiyot strategiyasi", "Xalqaro munosabatlar", "Yangi O'zbekiston", "Madaniyat tarixi"]},
"Fizika": {
 1: ["Tabiatdagi jismlar", "Tovush", "Yorug'lik va soya", "Issiq va sovuq", "Suvning uch holati", "Magnit"],
 2: ["Mexanik harakat", "Tezlik", "Kuch va Nyuton qonunlari", "Bosim", "Arximed kuchi", "Ish va quvvat", "Energiya", "Issiqlik harakati",
     "Elektr toki", "Om qonuni", "Magnit maydon", "Yorug'likning sinishi"],
 3: ["Kinematika", "Dinamika", "Saqlanish qonunlari", "Molekulyar fizika", "Gaz qonunlari", "Termodinamika", "Elektrostatika", "O'zgarmas tok",
     "Elektromagnit induksiya", "Tebranishlar va to'lqinlar", "Optika", "Atom va yadro fizikasi"]},
"Kimyo": {
 1: ["Atrofimizdagi moddalar", "Suv - hayot manbai", "Havo nimadan iborat?", "Tuz va shakar", "Tuproq", "Yong'in xavfsizligi"],
 2: ["Modda va uning xossalari", "Atom tuzilishi", "Davriy jadval", "Kimyoviy bog'lanish", "Oksidlar", "Kislotalar", "Asoslar", "Tuzlar", "Eritmalar",
     "Kimyoviy reaksiya turlari", "Metallar", "Nometallar"],
 3: ["Atom tuzilishi va davriy qonun", "Kimyoviy bog'lanish turlari", "Reaksiya tezligi va muvozanat", "Elektrolitik dissotsiatsiya", "Eritmalar va pH",
     "Oksidlanish-qaytarilish reaksiyalari", "Elektroliz", "Metallar kimyosi", "Nometallar kimyosi", "Alkanlar", "Alkenlar va alkinlar", "Spirtlar va karbon kislotalar"]},
"Biologiya": {
 1: ["O'simlik qismlari", "Hayvonlar olami", "Yil fasllari", "Odam tanasi", "Foydali ovqatlar", "Qushlar", "Hasharotlar", "Daraxtlar va o'rmon"],
 2: ["Hujayra tuzilishi", "Fotosintez", "O'simlik to'qimalari", "Hayvonlar sistematikasi", "Qon aylanish", "Nafas olish", "Ovqat hazm qilish",
     "Nerv tizimi", "Irsiyat asoslari", "Ekosistema", "Evolyutsiya", "Odam skeleti"],
 3: ["Hujayra biologiyasi", "Mitoz va meyoz", "DNK va oqsil sintezi", "Genetika qonunlari", "Genetik masalalar yechish", "Evolyutsiya nazariyasi", "Ekologiya",
     "Qon va qon guruhlari", "Immunitet", "Endokrin tizim", "Nerv tizimi (chuqur)", "Biotexnologiya"]},
"Geografiya": {
 1: ["Yer - bizning uyimiz", "Dunyo tomonlari", "Globus va xarita", "O'zbekiston tabiati", "Daryo va ko'llar", "Tog'lar va cho'llar", "Iqlim va fasllar"],
 2: ["Yer shari va globus", "Xarita va masshtab", "Litosfera", "Atmosfera", "Gidrosfera", "Iqlim mintaqalari", "Materiklar", "Okeanlar",
     "Aholi va migratsiya", "O'zbekiston relyefi", "O'zbekiston iqlimi", "O'zbekiston suv resurslari"],
 3: ["Dunyo siyosiy xaritasi", "Aholi geografiyasi", "Jahon xo'jaligi", "Energetika", "Qishloq xo'jaligi", "Sanoat geografiyasi", "Transport",
     "Xalqaro tashkilotlar", "Markaziy Osiyo mamlakatlari", "O'zbekiston iqtisodiy geografiyasi", "Ekologik muammolar", "Orol muammosi"]},
"Informatika": {
 1: ["Kompyuter qismlari", "Sichqoncha va klaviatura", "Fayl va papka", "Paint dasturi", "Internetda xavfsizlik", "Algoritm nima?", "Matn yozish"],
 2: ["Axborot va uning turlari", "Kompyuter qurilmalari", "Operatsion tizim", "Word'da ishlash", "Excel jadvallari", "PowerPoint taqdimotlari",
     "Algoritmlar", "Blok-sxemalar", "Python: o'zgaruvchilar", "Python: shartli operator", "Python: sikllar", "Internet va xavfsizlik"],
 3: ["Sanoq sistemalari", "Mantiq algebrasi", "Algoritmlash", "Python: funksiyalar", "Python: ro'yxatlar", "Python: satrlar", "Ma'lumotlar bazasi",
     "SQL asoslari", "Kompyuter tarmoqlari", "Axborot xavfsizligi", "HTML: veb-sahifa yaratish", "Dasturlash masalalari"]},
}
