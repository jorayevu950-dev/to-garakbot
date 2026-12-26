FAN = "Ingliz tili kursi"
LEVEL = 4
LESSONS = [
 {"t": "1-dars: Alifbo va talaffuz qoidalari",
  "b": """Ingliz alifbosida 26 ta harf bor: 5 ta unli (A, E, I, O, U) va 21 ta undosh.

**Alifbo (o'qilishi):**
A [ey], B [bi], C [si], D [di], E [i], F [ef], G [ji], H [eych], I [ay], J [jey], K [key], L [el], M [em], N [en], O [ou], P [pi], Q [kyu], R [ar], S [es], T [ti], U [yu], V [vi], W [dabl-yu], X [eks], Y [vay], Z [zed/zi]

**Muhim qoidalar:**
1. Ingliz tilida yozilishi va o'qilishi ko'pincha farq qiladi. Masalan: **night** [nayt] — "gh" o'qilmaydi.
2. **th** harflari ikki xil: **think** [θink] (til tishlar orasida, "s"ga yaqin) va **this** [ðis] ("z"ga yaqin).
3. **sh** = "sh": **ship** [ship]. **ch** = "ch": **chair** [cher].
4. **ee** va **ea** ko'pincha cho'ziq "i": **see** [si:], **tea** [ti:].
5. Oxiridagi **e** o'qilmaydi, lekin oldingi unlini cho'zadi: **cap** [kæp] — **cape** [keyp].

**Ismni harflab aytish:** "My name is Ali. A-L-I." — Mening ismim Ali. A-L-I.

Maslahat: har kuni 5 ta yangi so'zni ovoz chiqarib o'qing, talaffuz tez yaxshilanadi.""",
  "q": [
   ("Ingliz alifbosida nechta harf bor?", "26", ["24", "28", "30"], "Ingliz alifbosida 26 ta harf: 5 unli va 21 undosh."),
   ("Qaysi harflar unli?", "A, E, I, O, U", ["B, C, D, F, G", "A, B, C, D, E", "E, F, G, H, I"], "Unlilar: A, E, I, O, U."),
   ("«night» so'zida qaysi harflar o'qilmaydi?", "gh", ["ni", "ht", "n"], "night [nayt]: gh o'qilmaydi."),
   ("«sh» harflari birikmasi qanday o'qiladi?", "sh", ["s", "ch", "z"], "ship [ship] — sh o'zbekcha «sh» kabi."),
   ("«tea» so'zining o'qilishi qaysi?", "[ti:]", ["[tea]", "[tey]", "[te]"], "ea ko'pincha cho'ziq «i» beradi."),
   ("Oxiridagi «e» («cape») nima qiladi?", "O'qilmaydi, oldingi unlini cho'zadi", ["«e» deb o'qiladi", "Undoshni o'zgartiradi", "Hech narsa"], "Cap — cape: oxiridagi e unlini cho'zadi."),
   ("«A» harfining ingliz tilidagi nomi qanday o'qiladi?", "[ey]", ["[a]", "[ay]", "[i]"], "A [ey]."),
   ("«I» harfining nomi qaysi?", "[ay]", ["[i]", "[ey]", "[ey-ay]"], "I [ay]."),
  ],
  "v": [
   ("«Y» harfining nomi qanday o'qiladi? (lotincha yozing, masalan: ey)", "vay", "Y harfi [vay] deb o'qiladi."),
   ("Ingliz alifbosida nechta undosh harf bor? (raqam)", "21", "26 harfdan 5 tasi unli, qolgan 21 tasi undosh."),
   ("«light» so'zida nechta harf o'qilmaydi? (raqam)", "2", "light [layt]: g va h o'qilmaydi."),
  ]},
 {"t": "2-dars: Salomlashish va tanishuv",
  "b": """Salomlashish — har bir suhbatning boshlanishi.

**Salomlashish:**
- **Hello** [helou] — Salom (har qanday vaqtda)
- **Hi** [hay] — Salom (do'stlarga, norasmiy)
- **Good morning** [gud morning] — Xayrli tong
- **Good afternoon** [gud afternun] — Xayrli kun
- **Good evening** [gud ivning] — Xayrli kech
- **Good night** [gud nayt] — Xayrli tun (xayrlashganda)

**Hol so'rash:**
- **How are you?** — Ishlaringiz qalay?
- **I'm fine, thank you. And you?** — Yaxshi, rahmat. O'zingiz-chi?
- **Not bad.** — Fikr yo'q, yomon emas.

**Tanishuv:**
- **What's your name?** — Ismingiz nima?
- **My name is Ali.** / **I'm Ali.** — Mening ismim Ali.
- **Nice to meet you.** — Tanishganimdan xursandman.
- **Where are you from?** — Qayerdansiz?
- **I'm from Uzbekistan.** — Men O'zbekistondanman.

**Xayrlashish:** Goodbye [gudbay], Bye, See you later (Ko'rishguncha), See you tomorrow (Ertagacha).

Eslatma: ingliz tilida «Sir/Madam» (janob/xonim) rasmiy holatlarda ishlatiladi.""",
  "q": [
   ("«Good morning» nima degani?", "Xayrli tong", ["Xayrli tun", "Xayrli kech", "Xayr"], "Good morning — ertalab aytiladi."),
   ("«How are you?» ga to'g'ri javob qaysi?", "I'm fine, thank you.", ["My name is Ali.", "I'm from Uzbekistan.", "See you later."], "How are you? — hol so'rash."),
   ("«What's your name?» nimani so'raydi?", "Ismingizni", ["Yoshingizni", "Manzilingizni", "Kasbingizni"], "Name — ism."),
   ("«Nice to meet you» qachon aytiladi?", "Tanishganda", ["Xayrlashganda", "Uzr so'raganda", "Rahmat aytganda"], "Tanishganda aytiladi."),
   ("«I'm from Uzbekistan» tarjimasi:", "Men O'zbekistondanman", ["Men O'zbekistonda yashayman", "Men O'zbekman emas", "Men O'zbekistonga ketdim"], "from — dan."),
   ("Kechqurun salomlashish qaysi?", "Good evening", ["Good morning", "Good afternoon", "Good night"], "Evening — kech."),
   ("«See you tomorrow» nima degani?", "Ertagacha", ["Kechirasiz", "Xush kelibsiz", "Xayrli tun"], "Tomorrow — ertaga."),
   ("«Where are you from?» ni tarjima qiling:", "Qayerdansiz?", ["Qayerga ketyapsiz?", "Qayerda ishlaysiz?", "Qachon kelasiz?"], "Where — qayer; from — dan."),
  ],
  "v": [
   ("«Rahmat» inglizcha nima? (bir so'z, lotincha)", "thank you", "Thank you — rahmat."),
   ("«Good night» qachon aytiladi: ertalabmi yoki tunda xayrlashganda? (bir so'z: ertalab / tunda)", "tunda", "Good night — kechasi xayrlashganda."),
   ("«Hi» so'zi rasmiymi yoki norasmiy? (bir so'z: rasmiy / norasmiy)", "norasmiy", "Hi — do'stlar orasida."),
  ]},
 {"t": "3-dars: Sonlar 1-100",
  "b": """Sonlarni bilish — narx so'rash, vaqt va telefon raqami uchun juda kerak.

**1-10:** one [uan], two [tu], three [θri], four [for], five [fayv], six [siks], seven [seven], eight [eyt], nine [nayn], ten [ten]

**11-19:** eleven, twelve, thirteen [θe:rtin], fourteen, fifteen, sixteen, seventeen, eighteen, nineteen. 13-19 oxiri **-teen** bilan tugaydi.

**O'nliklar:** twenty [tuenti] 20, thirty [θe:rti] 30, forty [forti] 40, fifty 50, sixty 60, seventy 70, eighty 80, ninety 90.
Diqqat: **fourteen** (14) va **forty** (40) — yozilishi farq qiladi: forty'da «u» yo'q!

**Qo'shma sonlar:** o'nlik + birlik, defis bilan: 21 — twenty-one, 35 — thirty-five, 99 — ninety-nine.

**100:** one hundred.

**Talaffuz farqi:** thirteen [θe:rtin] — urg'u oxirida; thirty [θe:rti] — urg'u boshida. Shunga e'tibor bering, aks holda 13 va 30 ni adashtirasiz.

**Yosh aytish:** I am twenty years old. — Men yigirma yoshdaman.""",
  "q": [
   ("«seven» necha?", "7", ["6", "8", "9"], "seven = 7."),
   ("«fifteen» necha?", "15", ["50", "14", "5"], "fifteen = 15, fifty = 50."),
   ("«forty» necha?", "40", ["14", "4", "44"], "forty = 40. Yozilishida «u» yo'q."),
   ("30 inglizcha qanday?", "thirty", ["thirteen", "three", "thirsty"], "thirty = 30, thirteen = 13."),
   ("«twenty-one» necha?", "21", ["12", "201", "20"], "21 = twenty-one."),
   ("«ninety» necha?", "90", ["19", "9", "99"], "ninety = 90."),
   ("100 inglizcha:", "one hundred", ["one thousand", "ten ten", "one million"], "hundred — yuz."),
   ("«I am twenty years old» nima degani?", "Men yigirma yoshdaman", ["Men o'n yoshdaman", "Men yigirma kishiman", "Men yigirmanchi sinfdaman"], "years old — yoshda."),
  ],
  "v": [
   ("«thirty-five» necha? (raqam)", "35", "thirty = 30, five = 5."),
   ("12 inglizcha qanday? (bir so'z)", "twelve", "12 = twelve."),
   ("«eight» + «two» necha bo'ladi? (raqam)", "10", "8 + 2 = 10 (ten)."),
  ]},
 {"t": "4-dars: Men va oilam (olmoshlar va 'bo'lmoq' fe'li)",
  "b": """**Shaxs olmoshlari:**
I — men; you — sen/siz; he — u (erkak); she — u (ayol); it — u (narsa/hayvon); we — biz; they — ular.

**To be (bo'lmoq) fe'li — hozirgi zamon:**
- I **am** a student. — Men talabaman.
- You **are** a teacher. — Siz o'qituvchisiz.
- He/She/It **is** at home. — U uyda.
- We/They **are** friends. — Biz/Ular do'stmiz.

**Qisqa shakllar:** I'm, you're, he's, she's, it's, we're, they're.

**Inkor:** to be + **not**: I am not (I'm not), He is not (isn't), They are not (aren't).
She **isn't** a doctor. — U shifokor emas.

**Savol:** to be gapning boshiga chiqadi: **Is** she a doctor? — U shifokormi? **Are** you ready? — Tayyormisiz?

**Oila a'zolari:** father (ota), mother (ona), brother (aka/uka), sister (opa/singil), grandfather (bobo), grandmother (buvi), son (o'g'il), daughter (qiz).
Egalik: **my** (mening), **your** (sizning), **his** (uning, erkak), **her** (uning, ayol), **our** (bizning), **their** (ularning).
This is **my** mother. **Her** name is Dilnoza.""",
  "q": [
   ("«I ___ a student.» bo'sh joyga qo'ying:", "am", ["is", "are", "be"], "I bilan faqat am."),
   ("«She ___ at home.»", "is", ["am", "are", "be"], "She bilan is."),
   ("«They ___ friends.»", "are", ["is", "am", "be"], "They bilan are."),
   ("«isn't» nimaning qisqartmasi?", "is not", ["am not", "are not", "is now"], "isn't = is not."),
   ("«Are you ready?» nimani bildiradi?", "Tayyormisiz?", ["Siz tayyorsiz", "Men tayyorman", "U tayyorlandi"], "Savolda to be oldinga chiqadi."),
   ("«my mother» tarjimasi:", "mening onam", ["sening onang", "uning onasi", "bizning onamiz"], "my — mening."),
   ("«brother» kim?", "Aka yoki uka", ["Opa yoki singil", "Ota", "Bobo"], "Brother — aka/uka."),
   ("«Her name is Dilnoza.» da «her» nima?", "uning (ayolning)", ["uning (erkakning)", "mening", "bizning"], "her — ayolning."),
  ],
  "v": [
   ("«We ___ students.» bo'sh joyga qanday so'z? (am/is/are)", "are", "We bilan are."),
   ("«He is a doctor» gapini inkor qiling: He ___ a doctor. (2 so'z yoki qisqa shakl: isn't)", "isn't", "He isn't a doctor."),
   ("«bobo» inglizcha qanday? (2 so'z)", "grandfather", "Grandfather — bobo."),
  ]},
 {"t": "5-dars: Hozirgi zamon fe'llari",
  "b": """**Present Simple** — odatiy, doimiy ishlar uchun: har kuni, odatda, hech qachon.

**Tuzilishi:** ega + fe'lning asosiy shakli.
I **work**. You **work**. We **work**. They **work**.
He/She/It **works** — fe'lga **-s** qo'shiladi!

**Ba'zi fe'llar:** go (bormoq), eat (yemoq), drink (ichmoq), read (o'qimoq), write (yozmoq), study (o'qimoq/o'rganmoq), play (o'ynamoq), live (yashamoq).
**Imlo:** go → goes, study → studies, watch → watches.

**Misollar:**
- I **go** to school every day. — Men har kuni maktabga boraman.
- She **reads** a book. — U kitob o'qiydi.
- They **play** football. — Ular futbol o'ynaydi.

**Inkor:** do not (don't) / does not (doesn't) + fe'l asosiy shaklda.
I **don't** like tea. — Men choyni yoqtirmayman.
He **doesn't** like tea. (likes emas! — **does** allaqachon -s ni olgan)

**Vaqt so'zlari:** always (doim), usually (odatda), often (tez-tez), sometimes (ba'zan), never (hech qachon), every day (har kuni).""",
  "q": [
   ("«She ___ English.» (study)", "studies", ["study", "studys", "studing"], "y → ies: studies."),
   ("«He ___ to school.» (go)", "goes", ["go", "gos", "going"], "go → goes."),
   ("«I ___ tea.» (inkor) tanlang:", "don't drink", ["doesn't drink", "don't drinks", "not drink"], "I + don't + asosiy fe'l."),
   ("«She doesn't ___ coffee.»", "like", ["likes", "liking", "liked"], "doesn't + asosiy shakl."),
   ("«always» nima degani?", "doim", ["hech qachon", "ba'zan", "kamdan-kam"], "Always — doim."),
   ("«never» nima degani?", "hech qachon", ["doim", "har kuni", "tez-tez"], "Never — hech qachon."),
   ("«They ___ football.»", "play", ["plays", "playing", "is play"], "They + asosiy shakl."),
   ("«I eat breakfast every day» da «every day» nima?", "har kuni", ["har yili", "har oy", "bugun"], "Every day — har kuni."),
  ],
  "v": [
   ("«My sister ___ a book.» (read) — to'g'ri shaklni yozing", "reads", "Sister = she → reads."),
   ("«watch» fe'li he/she bilan qanday bo'ladi?", "watches", "ch bilan tugasa -es qo'shiladi."),
   ("«He ___ like fish.» (inkor, bir so'z)", "doesn't", "He + doesn't + like."),
  ]},
 {"t": "6-dars: Savol berish va inkor",
  "b": """**Savol so'zlari:**
- **What** [uot] — nima? What is this? — Bu nima?
- **Who** [hu] — kim? Who is he? — U kim?
- **Where** [uer] — qayerda? Where do you live? — Qayerda yashaysiz?
- **When** [uen] — qachon? When do you study? — Qachon o'qiysiz?
- **Why** [uay] — nega? Why are you late? — Nega kechikdingiz?
- **How** [hau] — qanday? How are you? — Ishlaringiz qalay?
- **How much / How many** — qancha? How much is it? — Bu qancha turadi?

**Ha/yo'q savollar (Present Simple):** **Do/Does** + ega + asosiy fe'l?
**Do** you like coffee? — Yes, I do. / No, I don't.
**Does** she work here? — Yes, she does. / No, she doesn't.

**Savol so'zi + do/does:** **Where do** you work? **What does** he eat?

**To be bilan:** Is it big? — Yes, it is. / No, it isn't.

**Inkor qisqartmalari:** don't = do not, doesn't = does not, isn't = is not, aren't = are not.

**Eslatma:** savolda «does» dan keyin fe'lga -s qo'shilmaydi: Does he **work**? (works emas).""",
  "q": [
   ("«Where» nimani so'raydi?", "Qayerda", ["Qachon", "Nega", "Kim"], "Where — qayerda."),
   ("«Why» nimani so'raydi?", "Nega", ["Qanday", "Qancha", "Kim"], "Why — nega."),
   ("«___ do you live?» — «In Tashkent.»", "Where", ["Who", "When", "Why"], "Javob joy: Where."),
   ("«___ she like tea?»", "Does", ["Do", "Is", "Are"], "She bilan does."),
   ("«Does he work?» — to'g'ri qisqa javob:", "Yes, he does.", ["Yes, he works.", "Yes, he do.", "Yes, he is."], "Does ga does bilan javob beriladi."),
   ("«How much is it?» nimani so'raydi?", "Narxni", ["Vaqtni", "Joyni", "Yoshni"], "How much — qancha (pul)."),
   ("To'g'ri savolni tanlang:", "Does she work here?", ["Does she works here?", "Do she work here?", "She does work here?"], "Does + asosiy fe'l."),
   ("«Who is he?» nima degani?", "U kim?", ["U qayerda?", "U nima?", "U qachon keladi?"], "Who — kim."),
  ],
  "v": [
   ("«Qachon?» inglizcha nima? (bir so'z)", "when", "When — qachon."),
   ("«___ you speak English?» (do yoki does)", "do", "You bilan do."),
   ("«Does he play?» ga qisqa inkor javob (3 so'z, qisqartma bilan: No, he ...)", "no, he doesn't", "No, he doesn't."),
  ]},
 {"t": "7-dars: Kun, oy va vaqt",
  "b": """**Hafta kunlari:** Monday (dushanba), Tuesday (seshanba), Wednesday (chorshanba), Thursday (payshanba), Friday (juma), Saturday (shanba), Sunday (yakshanba).
Hafta kunlari doim **bosh harf** bilan yoziladi. Predlog: **on** — on Monday.

**Oylar:** January, February, March, April, May, June, July, August, September, October, November, December. Predlog: **in** — in May.

**Fasllar:** spring (bahor), summer (yoz), autumn (kuz), winter (qish).

**Soat nechchi?**
- What time is it? — Soat nechchi?
- It's **seven o'clock**. — Soat 7:00.
- It's **half past seven**. — 7:30 (yetti yarim).
- It's **quarter past seven**. — 7:15.
- It's **quarter to eight**. — 7:45 (8 ga chorak qoldi).
- It's **ten past three**. — 3:10.
- It's **twenty to five**. — 4:40.

**Predloglar:** at (soat bilan) — **at** 5 o'clock; on (kun bilan) — **on** Friday; in (oy, fasl, yil) — **in** summer, **in** 2026.

**Sana:** It's the fifth of May. / May 5th.""",
  "q": [
   ("«Friday» qaysi kun?", "Juma", ["Payshanba", "Shanba", "Dushanba"], "Friday — juma."),
   ("«Wednesday» qaysi kun?", "Chorshanba", ["Seshanba", "Payshanba", "Yakshanba"], "Wednesday — chorshanba."),
   ("«autumn» qaysi fasl?", "Kuz", ["Bahor", "Yoz", "Qish"], "Autumn — kuz."),
   ("«It's half past seven» necha?", "7:30", ["6:30", "7:15", "8:30"], "Half past — yarim."),
   ("«quarter to eight» necha?", "7:45", ["8:15", "7:15", "8:45"], "Quarter to eight — 8 ga chorak qoldi."),
   ("«___ Monday» bo'sh joyga:", "On", ["In", "At", "By"], "Kun bilan on."),
   ("«___ July» bo'sh joyga:", "In", ["On", "At", "To"], "Oy bilan in."),
   ("«___ 5 o'clock» bo'sh joyga:", "At", ["On", "In", "To"], "Soat bilan at."),
  ],
  "v": [
   ("«yakshanba» inglizcha nima? (bir so'z)", "sunday", "Sunday — yakshanba."),
   ("Haftada necha kun bor? (raqam)", "7", "Hafta 7 kundan iborat."),
   ("«It's ten past three» da soat necha? (masalan 3:05 shaklida)", "3:10", "Ten past three — 3:10."),
  ]},
 {"t": "8-dars: Yo'nalish so'rash va transport",
  "b": """Yangi shaharda yo'l so'rash juda kerak.

**Yo'l so'rash:**
- **Excuse me**, where is the station? — Kechirasiz, bekat qayerda?
- **How can I get to** the airport? — Aeroportga qanday borsam bo'ladi?
- **Is it far?** — Uzoqmi? / **Is it near?** — Yaqinmi?

**Yo'nalish so'zlari:**
- **Go straight** — to'g'riga boring
- **Turn left / Turn right** — chapga / o'ngga buring
- **On the left / on the right** — chap tomonda / o'ng tomonda
- **Next to** — yonida; **opposite** — qarshisida; **between** — orasida; **behind** — orqasida; **in front of** — oldida

**Transport:** bus (avtobus), taxi, train (poyezd), plane (samolyot), metro/subway, bicycle (velosiped), car (mashina), on foot (piyoda).
Predlog: **by** bus, **by** train, **by** taxi, lekin **on foot**.

**Misol dialog:**
- Excuse me, how can I get to the bank?
- Go straight, then turn left. It's next to the post office.
- Thank you very much!
- You're welcome!

Foydali: **It takes 10 minutes** — 10 daqiqa ketadi.""",
  "q": [
   ("«Turn left» nima degani?", "Chapga buring", ["O'ngga buring", "To'g'riga boring", "To'xtang"], "Left — chap."),
   ("«Go straight» nima degani?", "To'g'riga boring", ["Orqaga qayting", "Chapga buring", "To'xtang"], "Straight — to'g'ri."),
   ("«next to» nima degani?", "yonida", ["qarshisida", "orqasida", "orasida"], "Next to — yonida."),
   ("«opposite» nima degani?", "qarshisida", ["yonida", "ichida", "orasida"], "Opposite — qarshisida."),
   ("Avtobusda borish qanday aytiladi?", "by bus", ["on bus", "in bus", "with bus"], "By + transport."),
   ("Piyoda borish qanday aytiladi?", "on foot", ["by foot", "in foot", "with foot"], "On foot — piyoda."),
   ("«Is it far?» nima so'raydi?", "Uzoqmi?", ["Yaqinmi?", "Qayerda?", "Qancha?"], "Far — uzoq."),
   ("«You're welcome» qachon aytiladi?", "Rahmat deganga javoban", ["Salomlashganda", "Xayrlashganda", "Uzr so'raganda"], "Thank you ga javob."),
  ],
  "v": [
   ("«o'ng» inglizcha nima? (bir so'z)", "right", "Right — o'ng."),
   ("«Poyezdda» inglizcha: ___ train (by/on)", "by", "By train."),
   ("«behind» nima degani? (o'zbekcha bir so'z)", "orqasida", "Behind — orqasida."),
  ]},
 {"t": "Lug'at: Oila va qarindoshlar",
  "w": [
   ("family", "oila", "[femili]", "I love my family.", "Men oilamni sevaman."),
   ("father", "ota", "[fa:ðer]", "My father is a driver.", "Otam haydovchi."),
   ("mother", "ona", "[maðer]", "My mother cooks well.", "Onam yaxshi ovqat pishiradi."),
   ("brother", "aka/uka", "[braðer]", "I have one brother.", "Mening bir akam bor."),
   ("sister", "opa/singil", "[sister]", "My sister is a nurse.", "Opam hamshira."),
   ("grandfather", "bobo", "[grænfa:ðer]", "My grandfather is 70.", "Bobom 70 yoshda."),
   ("grandmother", "buvi", "[grænmaðer]", "She is my grandmother.", "U mening buvim."),
   ("son", "o'g'il", "[san]", "He has a son.", "Uning o'g'li bor."),
   ("daughter", "qiz (farzand)", "[do:ter]", "Their daughter is five.", "Ularning qizi besh yoshda."),
   ("husband", "er", "[hazbend]", "Her husband is a teacher.", "Uning eri o'qituvchi."),
   ("wife", "xotin", "[uayf]", "His wife works at school.", "Uning xotini maktabda ishlaydi."),
   ("uncle", "amaki/tog'a", "[ankl]", "My uncle lives in Samarkand.", "Amakim Samarqandda yashaydi."),
   ("aunt", "xola/amma", "[a:nt]", "My aunt is kind.", "Xolam mehribon."),
   ("cousin", "amakivachcha", "[kazn]", "I visit my cousin on Sundays.", "Yakshanba kuni amakivachchamnikiga boraman."),
  ], "tip": "Ingliz tilida «aka» va «uka» uchun alohida so'z yo'q: ikkalasi ham brother."},
 {"t": "Lug'at: Ovqat va ichimliklar",
  "w": [
   ("bread", "non", "[bred]", "I eat bread for breakfast.", "Men nonushtada non yeyman."),
   ("rice", "guruch/palov", "[rays]", "We eat rice for lunch.", "Biz tushlikda guruch yeymiz."),
   ("meat", "go'sht", "[mi:t]", "She doesn't eat meat.", "U go'sht yemaydi."),
   ("chicken", "tovuq", "[chiken]", "I like grilled chicken.", "Men panjada pishirilgan tovuqni yoqtiraman."),
   ("fish", "baliq", "[fish]", "Fish is healthy.", "Baliq foydali."),
   ("egg", "tuxum", "[eg]", "I eat two eggs.", "Men ikkita tuxum yeyman."),
   ("cheese", "pishloq", "[chi:z]", "Cheese and bread, please.", "Pishloq va non, iltimos."),
   ("apple", "olma", "[æpl]", "An apple a day is good.", "Kuniga bir olma foydali."),
   ("vegetables", "sabzavotlar", "[vechtebls]", "Eat more vegetables.", "Ko'proq sabzavot yeng."),
   ("water", "suv", "[uo:ter]", "I drink water every day.", "Men har kuni suv ichaman."),
   ("tea", "choy", "[ti:]", "Green tea, please.", "Ko'k choy, iltimos."),
   ("coffee", "qahva", "[kofi]", "I drink coffee in the morning.", "Men ertalab qahva ichaman."),
   ("milk", "sut", "[milk]", "Milk is white.", "Sut oq."),
   ("juice", "sharbat", "[ju:s]", "Orange juice, please.", "Apelsin sharbati, iltimos."),
  ], "tip": "Hisoblanmaydigan narsalar (water, bread, rice) bilan «a» ishlatilmaydi: a water emas, some water."},
 {"t": "Lug'at: Sonlar, vaqt va ranglar",
  "w": [
   ("red", "qizil", "[red]", "The apple is red.", "Olma qizil."),
   ("blue", "ko'k", "[blu:]", "The sky is blue.", "Osmon ko'k."),
   ("green", "yashil", "[gri:n]", "The grass is green.", "O't yashil."),
   ("yellow", "sariq", "[yelou]", "The sun is yellow.", "Quyosh sariq."),
   ("black", "qora", "[blæk]", "I have a black bag.", "Mening qora sumkam bor."),
   ("white", "oq", "[uayt]", "Snow is white.", "Qor oq."),
   ("today", "bugun", "[tudey]", "Today is Monday.", "Bugun dushanba."),
   ("tomorrow", "ertaga", "[tumorou]", "See you tomorrow.", "Ertagacha."),
   ("yesterday", "kecha", "[yesterdey]", "I was at home yesterday.", "Kecha uyda edim."),
   ("morning", "ertalab", "[morning]", "I run in the morning.", "Men ertalab yuguraman."),
   ("evening", "kechqurun", "[ivning]", "We watch TV in the evening.", "Kechqurun televizor ko'ramiz."),
   ("week", "hafta", "[uik]", "There are seven days in a week.", "Haftada yetti kun bor."),
   ("month", "oy (vaqt)", "[manθ]", "This month is cold.", "Bu oy sovuq."),
   ("year", "yil", "[yer]", "This year I study English.", "Bu yil men ingliz tilini o'rganyapman."),
  ], "tip": "Rang so'zi otdan oldin keladi: a red car (qizil mashina), o'zbekchadagi kabi."},
 {"t": "Lug'at: Eng ko'p ishlatiladigan 30 ta fe'l",
  "w": [
   ("be", "bo'lmoq", "[bi:]", "I want to be a doctor.", "Men shifokor bo'lishni xohlayman."),
   ("have", "ega bo'lmoq", "[hæv]", "I have a car.", "Mening mashinam bor."),
   ("do", "qilmoq", "[du:]", "What do you do?", "Nima ish qilasiz?"),
   ("go", "bormoq", "[gou]", "I go to work by bus.", "Ishga avtobusda boraman."),
   ("come", "kelmoq", "[kam]", "Come here, please.", "Bu yerga keling, iltimos."),
   ("see", "ko'rmoq", "[si:]", "I see a bird.", "Men qush ko'ryapman."),
   ("know", "bilmoq", "[nou]", "I know him.", "Men uni bilaman."),
   ("want", "xohlamoq", "[uont]", "I want some water.", "Men suv xohlayman."),
   ("like", "yoqtirmoq", "[layk]", "I like music.", "Men musiqani yoqtiraman."),
   ("love", "sevmoq", "[lav]", "I love my country.", "Men yurtimni sevaman."),
   ("eat", "yemoq", "[i:t]", "We eat at 1 o'clock.", "Biz soat birda ovqatlanamiz."),
   ("drink", "ichmoq", "[drink]", "I drink tea.", "Men choy ichaman."),
   ("read", "o'qimoq", "[ri:d]", "I read books.", "Men kitob o'qiyman."),
   ("write", "yozmoq", "[rayt]", "Write your name.", "Ismingizni yozing."),
   ("speak", "gapirmoq", "[spi:k]", "I speak Uzbek.", "Men o'zbekcha gapiraman."),
   ("say", "aytmoq", "[sey]", "Say it again.", "Yana bir bor ayting."),
   ("give", "bermoq", "[giv]", "Give me a pen.", "Menga qalam bering."),
   ("take", "olmoq", "[teyk]", "Take a seat.", "O'tiring."),
   ("make", "yasamoq", "[meyk]", "I make tea.", "Men choy tayyorlayman."),
   ("work", "ishlamoq", "[uo:rk]", "I work in a bank.", "Men bankda ishlayman."),
   ("study", "o'qimoq (o'rganmoq)", "[stadi]", "I study English.", "Men ingliz tilini o'rganyapman."),
   ("live", "yashamoq", "[liv]", "I live in Tashkent.", "Men Toshkentda yashayman."),
   ("play", "o'ynamoq", "[pley]", "Children play outside.", "Bolalar tashqarida o'ynaydi."),
   ("help", "yordam bermoq", "[help]", "Can you help me?", "Menga yordam bera olasizmi?"),
   ("buy", "sotib olmoq", "[bay]", "I buy bread.", "Men non sotib olaman."),
   ("sleep", "uxlamoq", "[sli:p]", "I sleep at 11.", "Men soat 11 da uxlayman."),
   ("open", "ochmoq", "[oupen]", "Open the door.", "Eshikni oching."),
   ("close", "yopmoq", "[klouz]", "Close the window.", "Derazani yoping."),
   ("walk", "yurmoq", "[uo:k]", "I walk to school.", "Men maktabga piyoda boraman."),
   ("think", "o'ylamoq", "[θink]", "I think so.", "Menimcha, shunday."),
  ], "tip": "Ingliz tilida fe'l o'zgarmaydi: I go, you go, we go. Faqat he/she/it bilan -s qo'shiladi."},
 {"t": "So'zlashgich: Salomlashish va tanishuv",
  "w": [
   ("Hello! How are you?", "Salom! Ishlaringiz qalay?", "[helou hau a: yu]", "Hello! How are you today?", "Salom! Bugun qalaysiz?"),
   ("I'm fine, thank you.", "Yaxshiman, rahmat.", "[aym fayn θenk yu]", "I'm fine, thank you. And you?", "Yaxshiman, rahmat. O'zingiz-chi?"),
   ("What's your name?", "Ismingiz nima?", "[uots yor neym]", "Hi! What's your name?", "Salom! Ismingiz nima?"),
   ("My name is...", "Mening ismim...", "[may neym iz]", "My name is Aziz.", "Mening ismim Aziz."),
   ("Nice to meet you.", "Tanishganimdan xursandman.", "[nays tu mi:t yu]", "Nice to meet you, Ali.", "Tanishganimdan xursandman, Ali."),
   ("Where are you from?", "Qayerdansiz?", "[uer a: yu from]", "Where are you from?", "Qayerdansiz?"),
   ("I'm from Uzbekistan.", "Men O'zbekistondanman.", "[aym from uzbekistan]", "I'm from Uzbekistan, from Tashkent.", "Men O'zbekistondanman, Toshkentdan."),
   ("How old are you?", "Necha yoshdasiz?", "[hau ould a: yu]", "How old are you?", "Necha yoshdasiz?"),
   ("I'm twenty years old.", "Men yigirma yoshdaman.", "[aym tuenti yirs ould]", "I'm twenty years old.", "Men yigirma yoshdaman."),
   ("Do you speak English?", "Inglizcha gapirasizmi?", "[du yu spi:k inglish]", "Do you speak English?", "Inglizcha gapirasizmi?"),
   ("A little.", "Ozgina.", "[e litl]", "I speak English a little.", "Men inglizcha ozgina gapiraman."),
   ("Please speak slowly.", "Iltimos, sekin gapiring.", "[pli:z spi:k slouli]", "Please speak slowly. I'm learning.", "Iltimos, sekin gapiring. Men o'rganyapman."),
   ("See you later!", "Ko'rishguncha!", "[si: yu leyter]", "Goodbye! See you later!", "Xayr! Ko'rishguncha!"),
  ], "tip": "Inglizlar tanishganda «How do you do?» ham deydi, bu juda rasmiy; oddiy hayotda «Nice to meet you» yetarli."},
 {"t": "So'zlashgich: Do'konda va narx so'rash",
  "w": [
   ("How much is this?", "Bu qancha turadi?", "[hau mach iz dis]", "How much is this bag?", "Bu sumka qancha turadi?"),
   ("It's ten dollars.", "U o'n dollar.", "[its ten dolars]", "It's ten dollars, sir.", "O'n dollar, janob."),
   ("Do you have a bigger size?", "Kattaroq o'lchami bormi?", "[du yu hæv e bigger sayz]", "Do you have a bigger size?", "Kattaroq o'lchami bormi?"),
   ("It's too expensive.", "U juda qimmat.", "[its tu: ikspensiv]", "Sorry, it's too expensive.", "Kechirasiz, juda qimmat."),
   ("Can I try it on?", "Kiyib ko'rsam bo'ladimi?", "[kæn ay tray it on]", "Can I try it on, please?", "Kiyib ko'rsam bo'ladimi?"),
   ("I'll take it.", "Men buni olaman.", "[ayl teyk it]", "I like it. I'll take it.", "Menga yoqdi. Olaman."),
   ("Can I pay by card?", "Karta bilan to'lasam bo'ladimi?", "[kæn ay pey bay ka:rd]", "Can I pay by card?", "Karta bilan to'lasam bo'ladimi?"),
   ("Cash, please.", "Naqd pul, iltimos.", "[kæsh pli:z]", "I'll pay cash, please.", "Naqd to'layman, iltimos."),
   ("Where is the cash desk?", "Kassa qayerda?", "[uer iz de kæsh desk]", "Excuse me, where is the cash desk?", "Kechirasiz, kassa qayerda?"),
   ("Do you have this in blue?", "Bu ko'k rangda bormi?", "[du yu hæv dis in blu:]", "Do you have this in blue?", "Bu ko'k rangda bormi?"),
   ("Can I have a bag?", "Paket bera olasizmi?", "[kæn ay hæv e bæg]", "Can I have a bag, please?", "Iltimos, paket bera olasizmi?"),
   ("Can I get a discount?", "Chegirma bo'ladimi?", "[kæn ay get e diskaunt]", "Can I get a discount?", "Chegirma bo'ladimi?"),
  ], "tip": "Ingliz tilida «Can I...?» — «... mumkinmi?» degan eng foydali muloyim so'rash qolipi."},
 {"t": "So'zlashgich: Restoran va kafe",
  "w": [
   ("A table for two, please.", "Ikki kishilik stol, iltimos.", "[e teybl for tu: pli:z]", "A table for two, please.", "Ikki kishilik stol, iltimos."),
   ("Can I see the menu?", "Menyuni ko'rsam bo'ladimi?", "[kæn ay si: de menyu]", "Can I see the menu, please?", "Menyuni ko'rsam bo'ladimi?"),
   ("I'd like a salad.", "Men salat olmoqchiman.", "[ayd layk e sælad]", "I'd like a salad and some water.", "Men salat va suv olmoqchiman."),
   ("What do you recommend?", "Nimani tavsiya qilasiz?", "[uot du yu rekomend]", "What do you recommend?", "Nimani tavsiya qilasiz?"),
   ("Is it spicy?", "U achchiqmi?", "[iz it spaysi]", "Is this soup spicy?", "Bu sho'rva achchiqmi?"),
   ("No sugar, please.", "Shakarsiz, iltimos.", "[nou shuger pli:z]", "Tea with no sugar, please.", "Shakarsiz choy, iltimos."),
   ("I'm vegetarian.", "Men vegetarianman.", "[aym vejiterian]", "I'm vegetarian. No meat, please.", "Men vegetarianman. Go'shtsiz, iltimos."),
   ("This is delicious!", "Bu juda mazali!", "[dis iz dilishes]", "Thank you, this is delicious!", "Rahmat, juda mazali!"),
   ("The bill, please.", "Hisobni olib keling, iltimos.", "[de bil pli:z]", "Excuse me, the bill, please.", "Kechirasiz, hisobni olib keling."),
   ("Is service included?", "Xizmat haqi kiritilganmi?", "[iz se:rvis inklu:did]", "Is service included in the bill?", "Xizmat haqi hisobga kiritilganmi?"),
   ("Keep the change.", "Qaytimi qolsin.", "[ki:p de cheynj]", "Thank you, keep the change.", "Rahmat, qaytimi qolsin."),
   ("Enjoy your meal!", "Yoqimli ishtaha!", "[injoy yor mi:l]", "Here is your soup. Enjoy your meal!", "Mana sho'rvangiz. Yoqimli ishtaha!"),
  ], "tip": "«I'd like...» — «I want...» dan muloyimroq; restoran va do'konda doim shuni ishlating."},
 {"t": "So'zlashgich: Sayohat va mehmonxona",
  "w": [
   ("I have a reservation.", "Mening bronim bor.", "[ay hæv e rezerveyshn]", "I have a reservation under Karimov.", "Karimov nomiga bronim bor."),
   ("A single room, please.", "Bir kishilik xona, iltimos.", "[e singl ru:m pli:z]", "A single room for two nights.", "Ikki kechaga bir kishilik xona."),
   ("How much per night?", "Bir kechasi qancha?", "[hau mach per nayt]", "How much per night?", "Bir kechasi qancha turadi?"),
   ("What time is check-out?", "Xonadan soat nechada chiqiladi?", "[uot taym iz chek aut]", "What time is check-out?", "Xonadan soat nechada chiqiladi?"),
   ("Is breakfast included?", "Nonushta kiritilganmi?", "[iz brekfest inklu:did]", "Is breakfast included?", "Nonushta narxga kiritilganmi?"),
   ("Is there Wi-Fi?", "Wi-Fi bormi?", "[iz der uay-fay]", "Is there Wi-Fi in the room?", "Xonada Wi-Fi bormi?"),
   ("Where is the airport?", "Aeroport qayerda?", "[uer iz di erport]", "Where is the airport?", "Aeroport qayerda?"),
   ("One ticket to London, please.", "Londonga bitta chipta, iltimos.", "[uan tikit tu landen]", "One ticket to London, please.", "Londonga bitta chipta, iltimos."),
   ("What time does the train leave?", "Poyezd soat nechada ketadi?", "[uot taym daz de treyn li:v]", "What time does the train leave?", "Poyezd soat nechada ketadi?"),
   ("Here is my passport.", "Mana pasportim.", "[hir iz may pæspo:rt]", "Here is my passport and ticket.", "Mana pasportim va chiptam."),
   ("I lost my bag.", "Sumkamni yo'qotdim.", "[ay lost may bæg]", "Help me, I lost my bag.", "Yordam bering, sumkamni yo'qotdim."),
   ("Can you call a taxi?", "Taksi chaqirib bera olasizmi?", "[kæn yu ko:l e tæksi]", "Can you call a taxi for me?", "Men uchun taksi chaqira olasizmi?"),
  ], "tip": "Aeroportda eng kerakli so'zlar: passport (pasport), ticket (chipta), gate (chiqish eshigi), luggage (yuk)."},
 {"t": "So'zlashgich: Shifokor va yordam so'rash",
  "w": [
   ("I don't feel well.", "O'zimni yomon his qilyapman.", "[ay dount fi:l uel]", "I don't feel well today.", "Bugun o'zimni yomon his qilyapman."),
   ("I have a headache.", "Boshim og'riyapti.", "[ay hæv e hedeyk]", "I have a headache and a fever.", "Boshim og'riyapti va isitmam bor."),
   ("My stomach hurts.", "Qornim og'riyapti.", "[may stamek ho:rts]", "My stomach hurts since morning.", "Ertalabdan beri qornim og'riyapti."),
   ("I have a fever.", "Isitmam bor.", "[ay hæv e fi:ver]", "I think I have a fever.", "Menimcha, isitmam bor."),
   ("I need a doctor.", "Menga shifokor kerak.", "[ay ni:d e dokter]", "Please, I need a doctor.", "Iltimos, menga shifokor kerak."),
   ("Call an ambulance!", "Tez yordam chaqiring!", "[ko:l en æmbyulens]", "Help! Call an ambulance!", "Yordam bering! Tez yordam chaqiring!"),
   ("Where is the pharmacy?", "Dorixona qayerda?", "[uer iz de fa:rmesi]", "Excuse me, where is the pharmacy?", "Kechirasiz, dorixona qayerda?"),
   ("I'm allergic to nuts.", "Menda yong'oqqa allergiya bor.", "[aym eler:jik tu nats]", "I'm allergic to nuts and milk.", "Menda yong'oq va sutga allergiya bor."),
   ("Take this medicine.", "Bu dorini iching.", "[teyk dis medisin]", "Take this medicine twice a day.", "Bu dorini kuniga ikki marta iching."),
   ("Help me, please!", "Menga yordam bering!", "[help mi: pli:z]", "Help me, please! I'm lost.", "Menga yordam bering! Adashib qoldim."),
   ("I'm lost.", "Men adashib qoldim.", "[aym lost]", "I'm lost. Where is the station?", "Adashib qoldim. Bekat qayerda?"),
   ("Call the police!", "Politsiyani chaqiring!", "[ko:l de polis]", "Call the police, please!", "Politsiyani chaqiring, iltimos!"),
  ], "tip": "Favqulodda raqamlar: AQSHda 911, Buyuk Britaniyada 999, Yevropada 112. O'zbekistonda 101, 102, 103."},
]
