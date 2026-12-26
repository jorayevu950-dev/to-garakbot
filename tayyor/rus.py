FAN = "Rus tili kursi"
LEVEL = 4
LESSONS = [
 {"t": "1-dars: Kirill alifbosi va o'qish qoidalari",
  "b": """Rus alifbosida 33 ta harf bor: 10 ta unli, 21 ta undosh va 2 ta belgi (ъ, ь).

**O'zbekchadagi kirill harflariga o'xshash (deyarli bir xil):** А а, О о, К к, М м, Т т, Э э, Е е (ye), И и.
**O'xshash, lekin boshqacha o'qiladigan harflar (ehtiyot bo'ling!):**
- **В в** = «v» (Vera — Vera)
- **Н н** = «n» (на — na)
- **Р р** = «r» (рот — rot)
- **С с** = «s» (сок — sok)
- **У у** = «u» (утро — utro)
- **Х х** = «x/h» (хлеб — xleb)

**Rus tiliga xos harflar:** Ы ы (qalin «i»), Я я (ya), Ю ю (yu), Ё ё (yo), Щ щ (shch), Ц ц (ts), Ч ч (ch), Ш ш (sh), Ж ж (j).

**Belgilar:** ь (yumshatish belgisi) va ъ (ajratish belgisi) alohida tovush bermaydi.

**Urg'u:** rus tilida urg'u erkin: молоко́ [malako] — urg'uli bo'g'inda unli aniq, urg'usizda zaif o'qiladi: «о» ko'pincha «a» eshitiladi.

**Misollar:** мама [mama] — ona, дом [dom] — uy, вода́ [vada] — suv, хлеб [xleb] — non.""",
  "q": [
   ("Rus alifbosida nechta harf bor?", "33", ["26", "29", "36"], "Rus alifbosida 33 harf bor."),
   ("«В» harfi qanday o'qiladi?", "v", ["b", "p", "n"], "В = v."),
   ("«Н» harfi qanday o'qiladi?", "n", ["h", "m", "r"], "Н = n."),
   ("«Р» harfi qanday o'qiladi?", "r", ["p", "d", "b"], "Р = r."),
   ("«С» harfi qanday o'qiladi?", "s", ["k", "ch", "z"], "С = s."),
   ("«дом» so'zi nima degani?", "uy", ["ona", "suv", "non"], "Дом — uy."),
  ],
  "v": [
   ("«вода» so'zi nima degani? (o'zbekcha)", "suv", "Вода — suv."),
   ("«хлеб» nima degani? (o'zbekcha)", "non", "Хлеб — non."),
   ("Rus alifbosida nechta unli harf bor? (raqam)", "10", "Unlilar: а, е, ё, и, о, у, ы, э, ю, я."),
  ]},
 {"t": "2-dars: Salomlashish va tanishuv",
  "b": """**Salomlashish:**
- **Привет!** [privet] — Salom! (do'stlarga)
- **Здравствуйте!** [zdrastvuyte] — Assalomu alaykum! (rasmiy)
- **Доброе утро!** [dobroye utra] — Xayrli tong!
- **Добрый день!** [dobriy den] — Xayrli kun!
- **Добрый вечер!** [dobriy vecher] — Xayrli kech!
- **Спокойной ночи!** [spakoynoy nochi] — Xayrli tun!

**Hol so'rash:**
- **Как дела?** [kak dela] — Ishlar qalay?
- **Хорошо, спасибо.** [xarasho, spasiba] — Yaxshi, rahmat.
- **Нормально.** [narmalno] — Yomon emas.

**Tanishuv:**
- **Как вас зовут?** [kak vas zovut] — Ismingiz nima?
- **Меня зовут Али.** [menya zovut Ali] — Mening ismim Ali.
- **Очень приятно.** [ochen priyatno] — Tanishganimdan xursandman.
- **Вы откуда?** [vi otkuda] — Qayerdansiz?
- **Я из Узбекистана.** [ya iz uzbekistana] — Men O'zbekistondanman.

**Xayrlashish:** До свидания [da svidaniya], Пока [paka] (norasmiy), До завтра [da zavtra] — ertagacha.

**«Ты» va «Вы»:** do'stga «ты», kattaga va begonaga «Вы» (hurmat shakli).""",
  "q": [
   ("«Здравствуйте» nima degani?", "Assalomu alaykum (rasmiy salom)", ["Xayr", "Rahmat", "Kechirasiz"], "Rasmiy salomlashish."),
   ("«Привет» kimga aytiladi?", "Do'stlarga", ["Rasmiy shaxsga", "Faqat ustozga", "Faqat kattalarga"], "Привет — norasmiy."),
   ("«Как дела?» nima degani?", "Ishlar qalay?", ["Ismingiz nima?", "Qayerdansiz?", "Necha yoshdasiz?"], "Hol so'rash."),
   ("«Меня зовут Али» nima degani?", "Mening ismim Ali", ["Men Alini bilaman", "Ali mening do'stim", "Ali keldi"], "Меня зовут — mening ismim."),
   ("«Спасибо» nima degani?", "Rahmat", ["Iltimos", "Kechirasiz", "Xayr"], "Спасибо — rahmat."),
   ("«До свидания» qachon aytiladi?", "Xayrlashganda", ["Tanishganda", "Rahmat aytganda", "Uzr so'raganda"], "Xayrlashish."),
  ],
  "v": [
   ("«Рахмат» ruscha nima? (lotincha, o'qilishi: spasiba)", "spasiba", "Спасибо [spasiba]."),
   ("«Ты» va «Вы»dan qaysi biri hurmat shakli? (ty / vy)", "vy", "Вы — hurmat."),
   ("«Очень приятно» qachon aytiladi? (bir so'z: tanishganda / xayrlashganda)", "tanishganda", "Очень приятно — tanishganda."),
  ]},
 {"t": "3-dars: Sonlar 1-100",
  "b": """**1-10:** 1 **один** [adin], 2 **два** [dva], 3 **три** [tri], 4 **четыре** [chetire], 5 **пять** [pyat], 6 **шесть** [shest], 7 **семь** [sem], 8 **восемь** [vosem], 9 **девять** [devyat], 10 **десять** [desyat].

**11-19:** одиннадцать [adinatsat], двенадцать [dvenatsat], тринадцать, четырнадцать, пятнадцать, шестнадцать, семнадцать, восемнадцать, девятнадцать. Oxiri **-надцать**.

**O'nliklar:** 20 **двадцать** [dvatsat], 30 **тридцать** [tritsat], 40 **сорок** [sorak], 50 **пятьдесят** [pidesyat], 60 **шестьдесят**, 70 **семьдесят**, 80 **восемьдесят**, 90 **девяносто** [devyanosta], 100 **сто** [sto].

**Qo'shma sonlar:** o'nlik + birlik: 21 — двадцать один, 35 — тридцать пять.

**Diqqat:** 1 ta — один (erkak), одна (ayol), одно (o'rta): один стол, одна книга.
2, 3, 4 dan keyin ot -а/-я bilan: два стола; 5 dan boshlab -ов/-ей: пять столов.

**Yosh:** Мне двадцать лет. — Men yigirma yoshdaman.""",
  "q": [
   ("«три» necha?", "3", ["2", "4", "5"], "три = 3."),
   ("«пять» necha?", "5", ["4", "6", "7"], "пять = 5."),
   ("«десять» necha?", "10", ["9", "11", "20"], "десять = 10."),
   ("«двадцать» necha?", "20", ["12", "22", "2"], "двадцать = 20."),
   ("«сто» necha?", "100", ["10", "1000", "50"], "сто = 100."),
   ("«сорок» necha?", "40", ["14", "4", "90"], "сорок = 40."),
  ],
  "v": [
   ("«семь» necha? (raqam)", "7", "семь = 7."),
   ("«восемь» necha? (raqam)", "8", "восемь = 8."),
   ("«тридцать пять» necha? (raqam)", "35", "тридцать = 30, пять = 5."),
  ]},
 {"t": "4-dars: Men va oilam (olmoshlar va 'bo'lmoq' fe'li)",
  "b": """**Shaxs olmoshlari:** я (men), ты (sen), он (u, erkak), она (u, ayol), оно (u, narsa), мы (biz), вы (siz/sizlar), они (ular).

**Muhim:** rus tilida hozirgi zamonda «быть» (bo'lmoq) fe'li tushib qoladi!
- Я студент. — Men talabaman. (Я есть студент deyilmaydi.)
- Она врач. — U shifokor.
- Мы дома. — Biz uydamiz.

**Egalik olmoshlari:** мой (mening, erkak ot uchun), моя (ayol ot uchun), моё (o'rta ot), наш/наша (bizning), твой (sening), ваш (sizning), его (uning, erkak), её (uning, ayol).
**Мой** отец. **Моя** мама. **Моё** имя.

**Oila:** семья (oila), отец/папа (ota), мать/мама (ona), брат (aka-uka), сестра (opa-singil), дедушка (bobo), бабушка (buvi), сын (o'g'il), дочь (qiz).

**Inkor:** «не» qo'shiladi: Я не студент. — Men talaba emasman.

**Joy:** Где ты? — Qayerdasan? Я дома. — Men uydaman.""",
  "q": [
   ("«я» nima degani?", "men", ["sen", "u", "biz"], "я — men."),
   ("«мы» nima degani?", "biz", ["siz", "ular", "men"], "мы — biz."),
   ("«Я студент» da «быть» fe'li bormi?", "Yo'q, tushib qoladi", ["Ha, doim keladi", "Faqat savolda", "Faqat inkorda"], "Hozirgi zamonda быть aytilmaydi."),
   ("«мама» kim?", "ona", ["ota", "opa", "buvi"], "мама — ona."),
   ("«брат» kim?", "aka yoki uka", ["opa", "ota", "bobo"], "брат — aka/uka."),
   ("Inkor qilish uchun qaysi so'z qo'shiladi?", "не", ["нет", "да", "без"], "не + so'z."),
  ],
  "v": [
   ("«бабушка» kim? (o'zbekcha bir so'z)", "buvi", "Бабушка — buvi."),
   ("«Я не студент» ni o'zbekchaga tarjima qiling: Men talaba ___ (bir so'z)", "emasman", "не — inkor."),
   ("«дедушка» kim? (o'zbekcha bir so'z)", "bobo", "Дедушка — bobo."),
  ]},
 {"t": "5-dars: Hozirgi zamon fe'llari",
  "b": """Rus fe'llari shaxs va songa qarab o'zgaradi (tuslanadi). Eng muhim ikki guruh:

**I tuslanish (-ать/-ять): читать (o'qimoq)**
я чита**ю**, ты чита**ешь**, он/она чита**ет**, мы чита**ем**, вы чита**ете**, они чита**ют**

**II tuslanish (-ить): говорить (gapirmoq)**
я говор**ю**, ты говор**ишь**, он говор**ит**, мы говор**им**, вы говор**ите**, они говор**ят**

**Foydali fe'llar:** работать (ishlamoq), жить (yashamoq), знать (bilmoq), любить (sevmoq), писать (yozmoq), пить (ichmoq), есть (yemoq).

**Misollar:**
- Я работаю в банке. — Men bankda ishlayman.
- Он живёт в Ташкенте. — U Toshkentda yashaydi.
- Мы говорим по-русски. — Biz ruscha gapiramiz.

**Inkor:** не + fe'l: Я не знаю. — Men bilmayman.""",
  "q": [
   ("«я работаю» nima degani?", "men ishlayman", ["men o'qiyman", "u ishlaydi", "biz ishlaymiz"], "работаю — ishlayman."),
   ("«он читает» nima degani?", "u o'qiydi", ["men o'qiyman", "biz o'qiymiz", "ular o'qiydi"], "читает — o'qiydi."),
   ("«мы говорим» nima degani?", "biz gapiramiz", ["men gapiraman", "siz gapirasiz", "ular gapirishadi"], "говорим — gapiramiz."),
   ("«жить» nima degani?", "yashamoq", ["ishlamoq", "yozmoq", "bilmoq"], "жить — yashamoq."),
   ("«Я не знаю» nima degani?", "Men bilmayman", ["Men bilaman", "U bilmaydi", "Biz bilamiz"], "не знаю — bilmayman."),
   ("«они пишут» nima degani?", "ular yozadi", ["men yozaman", "u yozadi", "biz yozamiz"], "пишут — yozadi (ular)."),
  ],
  "v": [
   ("«писать» nima degani? (o'zbekcha bir so'z)", "yozmoq", "писать — yozmoq."),
   ("«Я живу в Ташкенте»: Men Toshkentda ___ (o'zbekcha bir so'z)", "yashayman", "живу — yashayman."),
   ("«любить» nima degani? (o'zbekcha bir so'z)", "sevmoq", "любить — sevmoq."),
  ]},
 {"t": "6-dars: Savol berish va inkor",
  "b": """**Savol so'zlari:**
- **Что?** [shto] — nima? Что это? — Bu nima?
- **Кто?** [kto] — kim? Кто он? — U kim?
- **Где?** [gde] — qayerda? Где банк? — Bank qayerda?
- **Куда?** [kuda] — qayerga? Куда вы идёте? — Qayerga ketyapsiz?
- **Когда?** [kagda] — qachon?
- **Почему?** [pachemu] — nega?
- **Как?** [kak] — qanday?
- **Сколько?** [skolko] — qancha? Сколько стоит? — Qancha turadi?

**Ha/yo'q savol:** ohang bilan yoki «ли» yordamida. Ruscha savol gapda so'z tartibi o'zgarmaydi, faqat ohang ko'tariladi: Ты студент? — Sen talabamisan?

**Javoblar:** **Да** — ha, **Нет** — yo'q.

**Inkor:**
- **не** — fe'l oldida: Я не работаю.
- **нет** — «yo'q»: У меня нет времени. — Mening vaqtim yo'q.
- **ни...** — hech: Никого нет. — Hech kim yo'q.

**Muloyim iboralar:** Пожалуйста — iltimos / marhamat; Извините — kechirasiz; Повторите, пожалуйста — takrorlang, iltimos.""",
  "q": [
   ("«Где?» nimani so'raydi?", "Qayerda", ["Qachon", "Nega", "Kim"], "Где — qayerda."),
   ("«Кто?» nimani so'raydi?", "Kim", ["Nima", "Qayerda", "Qancha"], "Кто — kim."),
   ("«Сколько стоит?» nima degani?", "Qancha turadi?", ["Qayerda turadi?", "Kim turadi?", "Nega turadi?"], "Сколько — qancha."),
   ("«Да» nima degani?", "ha", ["yo'q", "iltimos", "rahmat"], "Да — ha."),
   ("«Нет» nima degani?", "yo'q", ["ha", "mayli", "iltimos"], "Нет — yo'q."),
   ("«Извините» nima degani?", "Kechirasiz", ["Rahmat", "Salom", "Xayr"], "Извините — kechirasiz."),
  ],
  "v": [
   ("«Qachon?» ruscha qanday? (lotincha o'qilishi: kagda)", "kagda", "Когда [kagda]."),
   ("«Iltimos» ruscha o'qilishi (lotincha, 1 so'z: pazhalusta)", "pazhalusta", "Пожалуйста [pazhalusta]."),
   ("«Почему?» nimani so'raydi? (o'zbekcha bir so'z)", "nega", "Почему — nega."),
  ]},
 {"t": "7-dars: Kun, oy va vaqt",
  "b": """**Hafta kunlari:** понедельник (dushanba), вторник (seshanba), среда (chorshanba), четверг (payshanba), пятница (juma), суббота (shanba), воскресенье (yakshanba).
Ruscha kunlar **kichik harf** bilan yoziladi. «Dushanba kuni» — **в понедельник**.

**Oylar:** январь, февраль, март, апрель, май, июнь, июль, август, сентябрь, октябрь, ноябрь, декабрь.

**Fasllar:** весна (bahor), лето (yoz), осень (kuz), зима (qish).

**Soat nechchi?** — **Который час?** / **Сколько времени?**
- Сейчас **семь часов**. — Soat 7:00.
- **Половина восьмого** — 7:30 (8 ning yarmi).
- **Без пятнадцати восемь** — 7:45.
- **Десять минут третьего** — 2:10.

**Vaqt so'zlari:** сегодня (bugun), завтра (ertaga), вчера (kecha), утром (ertalab), днём (kunduzi), вечером (kechqurun), ночью (tunda).

**Sana:** Сегодня пятое мая. — Bugun 5-may.""",
  "q": [
   ("«понедельник» qaysi kun?", "dushanba", ["seshanba", "juma", "yakshanba"], "понедельник — dushanba."),
   ("«пятница» qaysi kun?", "juma", ["payshanba", "shanba", "dushanba"], "пятница — juma."),
   ("«воскресенье» qaysi kun?", "yakshanba", ["shanba", "chorshanba", "juma"], "воскресенье — yakshanba."),
   ("«зима» qaysi fasl?", "qish", ["bahor", "yoz", "kuz"], "зима — qish."),
   ("«завтра» nima degani?", "ertaga", ["bugun", "kecha", "hozir"], "завтра — ertaga."),
   ("«половина восьмого» necha?", "7:30", ["8:30", "7:15", "6:30"], "Половина восьмого — 7:30."),
  ],
  "v": [
   ("«сегодня» nima degani? (o'zbekcha bir so'z)", "bugun", "сегодня — bugun."),
   ("«вчера» nima degani? (o'zbekcha bir so'z)", "kecha", "вчера — kecha."),
   ("«Dushanba kuni» ruscha qanday? (2 so'z, kirillda yoki lotinda o'qilishi: v ponedelnik)", "v ponedelnik", "в понедельник."),
  ]},
 {"t": "8-dars: Yo'nalish so'rash va transport",
  "b": """**Yo'l so'rash:**
- **Извините, где метро?** — Kechirasiz, metro qayerda?
- **Как пройти к вокзалу?** [kak prayti k vakzalu] — Vokzalga qanday borsam bo'ladi?
- **Это далеко?** — Bu uzoqmi? / **Это близко?** — Yaqinmi?

**Yo'nalish:**
- **прямо** [pryama] — to'g'riga
- **налево** [naleva] — chapga; **направо** [naprava] — o'ngga
- **слева / справа** — chap/o'ng tomonda
- **рядом с** — yonida; **напротив** — qarshisida; **за** — orqasida; **перед** — oldida

**Transport:** автобус, трамвай, троллейбус, метро, поезд (poyezd), самолёт (samolyot), такси, машина (mashina), велосипед.
«Avtobusda boraman» — **Я еду на автобусе**. «Piyoda» — **пешком** [peshkom].

**Misol dialog:**
— Извините, как пройти в банк?
— Идите прямо, потом налево. Он рядом с почтой.
— Спасибо большое!
— Пожалуйста!""",
  "q": [
   ("«прямо» nima degani?", "to'g'riga", ["chapga", "o'ngga", "orqaga"], "прямо — to'g'ri."),
   ("«налево» nima degani?", "chapga", ["o'ngga", "to'g'riga", "yaqin"], "налево — chapga."),
   ("«направо» nima degani?", "o'ngga", ["chapga", "orqaga", "uzoq"], "направо — o'ngga."),
   ("«далеко» nima degani?", "uzoq", ["yaqin", "yonida", "oldida"], "далеко — uzoq."),
   ("«пешком» nima degani?", "piyoda", ["avtobusda", "mashinada", "poyezdda"], "пешком — piyoda."),
   ("«поезд» nima?", "poyezd", ["samolyot", "avtobus", "taksi"], "поезд — poyezd."),
  ],
  "v": [
   ("«yaqin» ruscha qanday? (lotincha: blizka)", "blizka", "близко [blizka]."),
   ("«рядом с» nima degani? (o'zbekcha bir so'z)", "yonida", "рядом с — yonida."),
   ("«самолёт» nima? (o'zbekcha bir so'z)", "samolyot", "самолёт — samolyot."),
  ]},
 {"t": "Lug'at: Oila va qarindoshlar",
  "w": [
   ("семья", "oila", "[semya]", "У меня большая семья.", "Mening katta oilam bor."),
   ("отец", "ota", "[atets]", "Мой отец работает.", "Otam ishlaydi."),
   ("мать", "ona", "[mat]", "Моя мать врач.", "Onam shifokor."),
   ("брат", "aka/uka", "[brat]", "Это мой брат.", "Bu mening akam."),
   ("сестра", "opa/singil", "[sistra]", "Моя сестра студентка.", "Opam talaba."),
   ("дедушка", "bobo", "[dedushka]", "Дедушка живёт в деревне.", "Bobom qishloqda yashaydi."),
   ("бабушка", "buvi", "[babushka]", "Бабушка печёт пирог.", "Buvim pirog pishiryapti."),
   ("сын", "o'g'il", "[sin]", "Это мой сын.", "Bu mening o'g'lim."),
   ("дочь", "qiz farzand", "[doch]", "Её дочь учится в школе.", "Uning qizi maktabda o'qiydi."),
   ("муж", "er", "[mush]", "Мой муж инженер.", "Erim muhandis."),
   ("жена", "xotin", "[zhena]", "Его жена учитель.", "Uning xotini o'qituvchi."),
   ("дядя", "amaki/tog'a", "[dyadya]", "Мой дядя живёт в Самарканде.", "Amakim Samarqandda yashaydi."),
   ("тётя", "xola/amma", "[tyotya]", "Моя тётя добрая.", "Xolam mehribon."),
   ("друг", "do'st", "[druk]", "Он мой друг.", "U mening do'stim."),
  ], "tip": "«Aka» va «uka» uchun ham, «opa» va «singil» uchun ham alohida so'z yo'q: брат, сестра."},
 {"t": "Lug'at: Ovqat va ichimliklar",
  "w": [
   ("хлеб", "non", "[xleb]", "Я ем хлеб с маслом.", "Men sariyog'li non yeyman."),
   ("мясо", "go'sht", "[myasa]", "Я люблю мясо.", "Men go'shtni yoqtiraman."),
   ("рыба", "baliq", "[riba]", "Рыба полезна.", "Baliq foydali."),
   ("рис", "guruch", "[ris]", "Мы едим рис.", "Biz guruch yeymiz."),
   ("суп", "sho'rva", "[sup]", "Суп горячий.", "Sho'rva issiq."),
   ("яйцо", "tuxum", "[yaytso]", "Я ем яйцо.", "Men tuxum yeyman."),
   ("сыр", "pishloq", "[sir]", "Сыр и хлеб, пожалуйста.", "Pishloq va non, iltimos."),
   ("яблоко", "olma", "[yabloka]", "Это красное яблоко.", "Bu qizil olma."),
   ("овощи", "sabzavotlar", "[ovashi]", "Ешьте больше овощей.", "Ko'proq sabzavot yeng."),
   ("вода", "suv", "[vada]", "Я пью воду.", "Men suv ichaman."),
   ("чай", "choy", "[chay]", "Зелёный чай, пожалуйста.", "Ko'k choy, iltimos."),
   ("кофе", "qahva", "[kofe]", "Я пью кофе утром.", "Men ertalab qahva ichaman."),
   ("молоко", "sut", "[malako]", "Молоко белое.", "Sut oq."),
   ("сок", "sharbat", "[sok]", "Апельсиновый сок, пожалуйста.", "Apelsin sharbati, iltimos."),
  ], "tip": "«Кофе» ruscha erkak jinsida: чёрный кофе (qora qahva)."},
 {"t": "Lug'at: Sonlar, vaqt va ranglar",
  "w": [
   ("красный", "qizil", "[krasniy]", "Красное яблоко.", "Qizil olma."),
   ("синий", "to'q ko'k", "[siniy]", "Синее море.", "Ko'k dengiz."),
   ("голубой", "havorang", "[galuboy]", "Голубое небо.", "Havorang osmon."),
   ("зелёный", "yashil", "[zelyoniy]", "Зелёная трава.", "Yashil o't."),
   ("жёлтый", "sariq", "[zholtiy]", "Жёлтое солнце.", "Sariq quyosh."),
   ("чёрный", "qora", "[chorniy]", "Чёрная сумка.", "Qora sumka."),
   ("белый", "oq", "[beliy]", "Белый снег.", "Oq qor."),
   ("сегодня", "bugun", "[sevodnya]", "Сегодня понедельник.", "Bugun dushanba."),
   ("завтра", "ertaga", "[zavtra]", "До завтра!", "Ertagacha!"),
   ("вчера", "kecha", "[vchera]", "Вчера я был дома.", "Kecha uyda edim."),
   ("утро", "ertalab", "[utra]", "Доброе утро!", "Xayrli tong!"),
   ("вечер", "kechqurun", "[vecher]", "Добрый вечер!", "Xayrli kech!"),
   ("неделя", "hafta", "[nedelya]", "В неделе семь дней.", "Haftada yetti kun bor."),
   ("год", "yil", "[got]", "В этом году я учу русский.", "Bu yil rus tilini o'rganyapman."),
  ], "tip": "Ruscha sifatlar otga moslashadi: красный дом (erkak), красная книга (ayol), красное яблоко (o'rta)."},
 {"t": "Lug'at: Eng kerakli fe'llar",
  "w": [
   ("быть", "bo'lmoq", "[bit]", "Я хочу быть врачом.", "Men shifokor bo'lishni xohlayman."),
   ("иметь / у меня есть", "ega bo'lmoq", "[u menya yest]", "У меня есть машина.", "Mening mashinam bor."),
   ("идти", "bormoq (piyoda)", "[itti]", "Я иду домой.", "Men uyga ketyapman."),
   ("делать", "qilmoq", "[delat]", "Что ты делаешь?", "Nima qilyapsan?"),
   ("видеть", "ko'rmoq", "[videt]", "Я вижу птицу.", "Men qush ko'ryapman."),
   ("знать", "bilmoq", "[znat]", "Я знаю его.", "Men uni bilaman."),
   ("хотеть", "xohlamoq", "[xatet]", "Я хочу воды.", "Men suv xohlayman."),
   ("любить", "sevmoq", "[lyubit]", "Я люблю музыку.", "Men musiqani yaxshi ko'raman."),
   ("есть", "yemoq", "[yest]", "Мы едим в час.", "Biz soat birda ovqatlanamiz."),
   ("пить", "ichmoq", "[pit]", "Я пью чай.", "Men choy ichaman."),
   ("читать", "o'qimoq", "[chitat]", "Я читаю книгу.", "Men kitob o'qiyman."),
   ("писать", "yozmoq", "[pisat]", "Напишите имя.", "Ismingizni yozing."),
   ("говорить", "gapirmoq", "[gavarit]", "Я говорю по-узбекски.", "Men o'zbekcha gapiraman."),
   ("давать", "bermoq", "[davat]", "Дайте мне ручку.", "Menga qalam bering."),
   ("работать", "ishlamoq", "[rabotat]", "Я работаю в банке.", "Men bankda ishlayman."),
   ("учить", "o'rganmoq", "[uchit]", "Я учу русский язык.", "Men rus tilini o'rganyapman."),
   ("жить", "yashamoq", "[zhit]", "Я живу в Ташкенте.", "Men Toshkentda yashayman."),
   ("помогать", "yordam bermoq", "[pamagat]", "Вы можете мне помочь?", "Menga yordam bera olasizmi?"),
   ("покупать", "sotib olmoq", "[pakupat]", "Я покупаю хлеб.", "Men non sotib olaman."),
   ("спать", "uxlamoq", "[spat]", "Я сплю в одиннадцать.", "Men o'n birda uxlayman."),
  ], "tip": "Rus fe'llarida «идти» (piyoda) va «ехать» (transportda) alohida: Я иду пешком, я еду на автобусе."},
 {"t": "So'zlashgich: Salomlashish va tanishuv",
  "w": [
   ("Здравствуйте! Как дела?", "Assalomu alaykum! Ishlar qalay?", "[zdrastvuyte, kak dela]", "Здравствуйте! Как у вас дела?", "Assalomu alaykum! Ishlaringiz qalay?"),
   ("Хорошо, спасибо. А у вас?", "Yaxshi, rahmat. O'zingizda-chi?", "[xarasho spasiba a u vas]", "Хорошо, спасибо. А у вас?", "Yaxshi, rahmat. Sizda-chi?"),
   ("Как вас зовут?", "Ismingiz nima?", "[kak vas zovut]", "Скажите, как вас зовут?", "Ayting-chi, ismingiz nima?"),
   ("Меня зовут...", "Mening ismim...", "[menya zovut]", "Меня зовут Азиз.", "Mening ismim Aziz."),
   ("Очень приятно.", "Tanishganimdan xursandman.", "[ochen priyatno]", "Очень приятно, Али.", "Tanishganimdan xursandman, Ali."),
   ("Вы откуда?", "Qayerdansiz?", "[vi atkuda]", "Вы откуда родом?", "Asli qayerdansiz?"),
   ("Я из Узбекистана.", "Men O'zbekistondanman.", "[ya iz uzbekistana]", "Я из Ташкента.", "Men Toshkentdanman."),
   ("Сколько вам лет?", "Necha yoshdasiz?", "[skolka vam let]", "Мне двадцать лет.", "Men yigirma yoshdaman."),
   ("Вы говорите по-русски?", "Ruscha gapirasizmi?", "[vi gavarite pa russki]", "Да, немного.", "Ha, ozgina."),
   ("Я говорю немного.", "Men ozgina gapiraman.", "[ya gavaryu nemnoga]", "Я говорю немного по-русски.", "Men ruscha ozgina gapiraman."),
   ("Говорите медленно, пожалуйста.", "Sekinroq gapiring, iltimos.", "[gavarite medlenna pazhalusta]", "Говорите медленно, я учусь.", "Sekin gapiring, men o'rganyapman."),
   ("До встречи!", "Ko'rishguncha!", "[da vstrechi]", "До свидания! До встречи!", "Xayr! Ko'rishguncha!"),
  ], "tip": "Begona va kattalarga doim «Вы» deb murojaat qiling; do'st va tengdoshga «ты» mumkin."},
 {"t": "So'zlashgich: Do'konda va narx so'rash",
  "w": [
   ("Сколько это стоит?", "Bu qancha turadi?", "[skolka eta stoit]", "Сколько стоит эта сумка?", "Bu sumka qancha turadi?"),
   ("Это очень дорого.", "Bu juda qimmat.", "[eta ochen doraga]", "Извините, это дорого.", "Kechirasiz, bu qimmat."),
   ("Есть скидка?", "Chegirma bormi?", "[yest skidka]", "Скажите, есть скидка?", "Ayting-chi, chegirma bormi?"),
   ("Можно примерить?", "Kiyib ko'rsam bo'ladimi?", "[mozhna primerit]", "Можно примерить эту рубашку?", "Bu ko'ylakni kiyib ko'rsam bo'ladimi?"),
   ("У вас есть размер побольше?", "Kattaroq o'lchami bormi?", "[u vas yest razmer pabolshe]", "У вас есть размер побольше?", "Kattaroq o'lchami bormi?"),
   ("Я возьму это.", "Men buni olaman.", "[ya vazmu eta]", "Мне нравится, я возьму.", "Menga yoqdi, olaman."),
   ("Можно картой?", "Karta bilan to'lasam bo'ladimi?", "[mozhna kartoy]", "Можно оплатить картой?", "Karta bilan to'lasam bo'ladimi?"),
   ("Только наличными.", "Faqat naqd pul.", "[tolka nalichnimi]", "Только наличными, к сожалению.", "Afsuski, faqat naqd."),
   ("Где касса?", "Kassa qayerda?", "[gde kassa]", "Извините, где касса?", "Kechirasiz, kassa qayerda?"),
   ("Дайте, пожалуйста, пакет.", "Iltimos, paket bering.", "[dayte pazhalusta paket]", "Дайте пакет, пожалуйста.", "Paket bering, iltimos."),
   ("Это есть в синем цвете?", "Bu ko'k rangda bormi?", "[eta yest v sinem tsvete]", "А это есть в синем цвете?", "Bu ko'k rangda bormi?"),
   ("Спасибо, я просто смотрю.", "Rahmat, shunchaki qarayapman.", "[spasiba ya prosta smotryu]", "Спасибо, я просто смотрю.", "Rahmat, shunchaki qarayapman."),
  ], "tip": "Ruscha «Можно...?» — «... mumkinmi?» degani; do'kon va kafe uchun eng foydali qolip."},
 {"t": "So'zlashgich: Restoran va kafe",
  "w": [
   ("Столик на двоих, пожалуйста.", "Ikki kishilik stol, iltimos.", "[stolik na dvaih pazhalusta]", "Столик на двоих, пожалуйста.", "Ikki kishilik stol, iltimos."),
   ("Можно меню?", "Menyuni ko'rsam bo'ladimi?", "[mozhna menyu]", "Можно меню, пожалуйста?", "Menyuni bersangiz."),
   ("Я хочу салат.", "Men salat xohlayman.", "[ya xachu salat]", "Я хочу салат и воду.", "Men salat va suv xohlayman."),
   ("Что вы посоветуете?", "Nimani tavsiya qilasiz?", "[shto vi pasavetuete]", "Что вы посоветуете на обед?", "Tushlikka nimani tavsiya qilasiz?"),
   ("Это острое?", "U achchiqmi?", "[eta ostraye]", "Этот суп острый?", "Bu sho'rva achchiqmi?"),
   ("Без сахара, пожалуйста.", "Shakarsiz, iltimos.", "[bez sakhara pazhalusta]", "Чай без сахара, пожалуйста.", "Shakarsiz choy, iltimos."),
   ("Я вегетарианец.", "Men vegetarianman.", "[ya vegetarianets]", "Я вегетарианец, без мяса.", "Men vegetarianman, go'shtsiz."),
   ("Очень вкусно!", "Juda mazali!", "[ochen fkusna]", "Спасибо, очень вкусно!", "Rahmat, juda mazali!"),
   ("Счёт, пожалуйста.", "Hisobni olib keling, iltimos.", "[shot pazhalusta]", "Принесите счёт, пожалуйста.", "Hisobni olib keling, iltimos."),
   ("Сдачи не надо.", "Qaytimi kerak emas.", "[zdachi ne nada]", "Спасибо, сдачи не надо.", "Rahmat, qaytimi kerak emas."),
   ("Приятного аппетита!", "Yoqimli ishtaha!", "[priyatnava appetita]", "Вот ваш суп. Приятного аппетита!", "Mana sho'rvangiz. Yoqimli ishtaha!"),
  ], "tip": "«Приятного аппетита!» deyish ruslarda odatiy: ovqatdan oldin shu bilan tilak bildiriladi."},
 {"t": "So'zlashgich: Sayohat va mehmonxona",
  "w": [
   ("У меня бронь.", "Mening bronim bor.", "[u menya bron]", "У меня бронь на фамилию Каримов.", "Karimov nomiga bronim bor."),
   ("Мне нужен одноместный номер.", "Menga bir kishilik xona kerak.", "[mne nuzhen adnamestniy nomer]", "Мне нужен номер на две ночи.", "Menga ikki kechaga xona kerak."),
   ("Сколько стоит номер за ночь?", "Xona bir kechaga qancha?", "[skolka stoit nomer za noch]", "Сколько стоит номер за ночь?", "Xona bir kechaga qancha turadi?"),
   ("Завтрак включён?", "Nonushta kiritilganmi?", "[zavtrak vklyuchon]", "Скажите, завтрак включён?", "Ayting-chi, nonushta kiritilganmi?"),
   ("Есть Wi-Fi?", "Wi-Fi bormi?", "[yest vay-fay]", "В номере есть Wi-Fi?", "Xonada Wi-Fi bormi?"),
   ("Где аэропорт?", "Aeroport qayerda?", "[gde aeroport]", "Извините, где аэропорт?", "Kechirasiz, aeroport qayerda?"),
   ("Один билет до Москвы.", "Moskvagacha bitta chipta.", "[adin bilet da moskvi]", "Один билет до Москвы, пожалуйста.", "Moskvagacha bitta chipta, iltimos."),
   ("Когда отправляется поезд?", "Poyezd qachon jo'naydi?", "[kagda atpravlyaetsa poezd]", "Когда отправляется поезд?", "Poyezd qachon jo'naydi?"),
   ("Вот мой паспорт.", "Mana pasportim.", "[vot moy pasport]", "Вот мой паспорт и билет.", "Mana pasportim va chiptam."),
   ("Я потерял сумку.", "Men sumkamni yo'qotdim.", "[ya paterial sumku]", "Помогите, я потерял сумку.", "Yordam bering, sumkamni yo'qotdim."),
   ("Вызовите такси, пожалуйста.", "Taksi chaqiring, iltimos.", "[vizovite taksi pazhalusta]", "Вызовите такси, пожалуйста.", "Taksi chaqiring, iltimos."),
  ], "tip": "Ayol kishi «я потеряла» (yo'qotdim) deydi: fe'lning o'tgan zamoni jinsga qarab o'zgaradi."},
 {"t": "So'zlashgich: Shifokor va yordam so'rash",
  "w": [
   ("Мне плохо.", "Menga yomon.", "[mne plokha]", "Мне плохо, помогите.", "Menga yomon, yordam bering."),
   ("У меня болит голова.", "Boshim og'riyapti.", "[u menya bolit galava]", "У меня болит голова и температура.", "Boshim og'riyapti va isitmam bor."),
   ("У меня болит живот.", "Qornim og'riyapti.", "[u menya bolit zhivot]", "У меня болит живот с утра.", "Ertalabdan qornim og'riyapti."),
   ("У меня температура.", "Isitmam bor.", "[u menya temperatura]", "Кажется, у меня температура.", "Menimcha, isitmam bor."),
   ("Мне нужен врач.", "Menga shifokor kerak.", "[mne nuzhen vrach]", "Пожалуйста, мне нужен врач.", "Iltimos, menga shifokor kerak."),
   ("Вызовите скорую!", "Tez yordam chaqiring!", "[vizovite skoruyu]", "Помогите! Вызовите скорую!", "Yordam bering! Tez yordam chaqiring!"),
   ("Где аптека?", "Dorixona qayerda?", "[gde apteka]", "Извините, где ближайшая аптека?", "Kechirasiz, eng yaqin dorixona qayerda?"),
   ("У меня аллергия.", "Menda allergiya bor.", "[u menya allergiya]", "У меня аллергия на орехи.", "Menda yong'oqqa allergiya bor."),
   ("Принимайте это лекарство.", "Bu dorini iching.", "[prinimayte eta lekarstva]", "Принимайте два раза в день.", "Kuniga ikki marta iching."),
   ("Помогите!", "Yordam bering!", "[pamagite]", "Помогите, пожалуйста!", "Yordam bering, iltimos!"),
   ("Я заблудился.", "Men adashib qoldim.", "[ya zablidilsya]", "Я заблудился. Где вокзал?", "Adashib qoldim. Vokzal qayerda?"),
   ("Вызовите полицию!", "Politsiyani chaqiring!", "[vizovite palitsiyu]", "Вызовите полицию, пожалуйста!", "Politsiyani chaqiring, iltimos!"),
  ], "tip": "Rossiyada tez yordam: 103, politsiya: 102, yagona: 112."},
]
