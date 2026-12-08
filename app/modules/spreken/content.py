"""Spreken A1 (TaalCompleet): speaking practice with the examiner's questions, personal example answers, shadowing and a mock test.
Example answers use the learner's own details ({naam}, {land}, ...). Dutch UI with Ukrainian help."""

TOETS_DATUM = "2026-12-17"

# profile fields: key, Dutch label, Ukrainian help, placeholder/example, type
VELDEN = [
    ("naam", "Je voornaam", "Твоє ім'я", "Olena", "text"),
    ("land", "Uit welk land kom je?", "З якої ти країни?", "Oekraïne", "text"),
    ("stad", "Uit welke stad kom je?", "З якого ти міста?", "Kyiv", "text"),
    ("woonplaats", "Waar woon je nu?", "Де ти живеш зараз?", "Utrecht", "text"),
    ("sinds", "Sinds wanneer woon je in Nederland? (jaar)", "З якого року ти живеш у Нідерландах?", "2023", "text"),
    ("getrouwd", "Ben je getrouwd?", "Ти заміжня?", "ja", "janee"),
    ("kinderen", "Hoeveel kinderen heb je?", "Скільки в тебе дітей?", "2", "num"),
    ("kindernamen", "Hoe heten je kinderen? (mag leeg)", "Як звати твоїх дітей? (можна залишити порожнім)", "Anna en Tim", "text"),
    ("talen", "Welke talen spreek je?", "Якими мовами ти розмовляєш?", "Oekraïens, Russisch, Engels en een beetje Nederlands", "text"),
    ("woning", "Woon je in een huis of een appartement?", "Ти живеш у будинку чи в квартирі?", "huis", "woning"),
    ("werk", "Wat is je werk? (leeg = ik werk nu niet)", "Ким ти працюєш? (порожньо = зараз не працюю)", "", "text"),
    ("leren", "Hoe lang leer je al Nederlands?", "Як довго ти вже вчиш нідерландську?", "een jaar", "text"),
    ("hobby", "Wat zijn je hobby's?", "Які в тебе хобі?", "koken en wandelen", "text"),
    ("eten", "Wat is je lievelingseten?", "Яка твоя улюблена страва?", "borsjt", "text"),
    ("kleur", "Wat is je lievelingskleur?", "Який твій улюблений колір?", "blauw", "text"),
]

TELWOORD = ["geen", "één", "twee", "drie", "vier", "vijf", "zes", "zeven"]

ONDERWERPEN = {
    "kennis": ("👋", "Kennismaken", "Знайомство"),
    "familie": ("👨‍👩‍👧‍👦", "Familie", "Сім'я"),
    "wonen": ("🏠", "Wonen", "Житло"),
    "dag": ("🕒", "De dag en de tijd", "День і час"),
    "werk": ("💼", "Werk en Nederlands leren", "Робота і навчання"),
    "eten": ("🍞", "Eten en boodschappen", "Їжа і покупки"),
    "kleren": ("👕", "Kleren", "Одяг"),
    "vrij": ("🎨", "Vrije tijd en het weer", "Вільний час і погода"),
    "situatie": ("🗣️", "Situaties (winkel, dokter, straat)", "Ситуації (магазин, лікар, вулиця)"),
}

# id, topic, informal question, formal question (u) or None, Ukrainian, example answer (template), key words
VRAGEN = [
    ("k1", "kennis", "Hoe heet je?", "Hoe heet u?", "Як тебе звати?", "Ik heet {naam}.", ["heet"]),
    ("k2", "kennis", "Wat is je naam?", "Wat is uw naam?", "Як твоє ім'я?", "Mijn naam is {naam}.", ["naam"]),
    ("k3", "kennis", "Hoe spel je dat?", "Hoe spelt u dat?", "Як це пишеться по буквах?", "{spelling}", []),
    ("k4", "kennis", "Waar kom je vandaan?", "Waar komt u vandaan?", "Звідки ти?", "Ik kom uit {land}.", ["kom", "uit"]),
    ("k5", "kennis", "Uit welke stad kom je?", "Uit welke stad komt u?", "З якого ти міста?", "Ik kom uit {stad}. Dat is in {land}.", ["kom", "uit"]),
    ("k6", "kennis", "Waar woon je?", "Waar woont u?", "Де ти живеш?", "Ik woon in {woonplaats}.", ["woon"]),
    ("k7", "kennis", "Hoe lang woon je al in Nederland?", "Hoe lang woont u al in Nederland?", "Як довго ти вже живеш у Нідерландах?",
     "Ik woon sinds {sinds} in Nederland.", ["woon", "sinds"]),
    ("k8", "kennis", "Welke talen spreek je?", "Welke talen spreekt u?", "Якими мовами ти розмовляєш?", "Ik spreek {talen}.", ["spreek"]),
    ("k9", "kennis", "Kun je jezelf voorstellen?", "Kunt u zichzelf voorstellen?", "Чи можеш ти представитися (розповісти про себе)?",
     "Hallo, ik heet {naam}. Ik kom uit {land}. Ik woon in {woonplaats}. {getrouwd_zin} {kinderen_zin} Ik spreek {talen}. Ik leer Nederlands.",
     ["heet", "kom", "woon"]),
    ("k10", "kennis", "Hoe gaat het met je?", "Hoe gaat het met u?", "Як справи?", "Goed, dank je. En met jou?", ["goed"]),
    ("k11", "kennis", "Hoe oud ben je?", "Hoe oud bent u?", "Скільки тобі років?", "Ik ben … jaar.", ["ben", "jaar"]),
    ("f1", "familie", "Ben je getrouwd?", "Bent u getrouwd?", "Ти заміжня?", "{getrouwd_antw}", ["getrouwd"]),
    ("f2", "familie", "Heb je kinderen?", "Heeft u kinderen?", "У тебе є діти?", "{kinderen_antw}", []),
    ("f3", "familie", "Vertel iets over je familie.", "Vertelt u iets over uw familie.", "Розкажи щось про свою сім'ю.",
     "{getrouwd_zin} {kinderen_zin} {kindernamen_zin} We wonen samen in {woonplaats}.", []),
    ("w1", "wonen", "Woon je in een huis of in een appartement?", "Woont u in een huis of in een appartement?",
     "Ти живеш у будинку чи в квартирі?", "Ik woon in een {woning}.", ["woon"]),
    ("w2", "wonen", "Met wie woon je?", "Met wie woont u?", "З ким ти живеш?", "{metwie_zin}", ["woon"]),
    ("w3", "wonen", "Hoe ziet je huis eruit?", "Hoe ziet uw huis eruit?", "Який твій будинок?",
     "Mijn huis is niet groot. Er is een woonkamer, een keuken en drie slaapkamers.", []),
    ("d1", "dag", "Hoe laat sta je op?", "Hoe laat staat u op?", "О котрій ти встаєш?", "Ik sta om zeven uur op.", ["uur"]),
    ("d2", "dag", "Wat doe je 's morgens?", "Wat doet u 's morgens?", "Що ти робиш зранку?",
     "'s Morgens ontbijt ik. Daarna ga ik naar de les.", []),
    ("d3", "dag", "Wat doe je in het weekend?", "Wat doet u in het weekend?", "Що ти робиш у вихідні?",
     "In het weekend ga ik wandelen en ik kook voor mijn familie.", ["weekend"]),
    ("d4", "dag", "Welke dag is het vandaag?", "Welke dag is het vandaag?", "Який сьогодні день?", "Vandaag is het {vandaag}.", ["vandaag"]),
    ("r1", "werk", "Werk je?", "Werkt u?", "Ти працюєш?", "{werk_zin}", []),
    ("r2", "werk", "Waarom leer je Nederlands?", "Waarom leert u Nederlands?", "Чому ти вчиш нідерландську?",
     "Ik leer Nederlands, want ik woon in Nederland. Ik wil met mensen praten.", ["leer", "want"]),
    ("r3", "werk", "Hoe lang leer je al Nederlands?", "Hoe lang leert u al Nederlands?", "Як довго ти вже вчиш нідерландську?",
     "Ik leer al {leren} Nederlands.", ["leer"]),
    ("e1", "eten", "Wat eet je 's morgens?", "Wat eet u 's morgens?", "Що ти їси зранку?",
     "'s Morgens eet ik brood met kaas en ik drink koffie.", ["eet"]),
    ("e2", "eten", "Wat is je lievelingseten?", "Wat is uw lievelingseten?", "Яка твоя улюблена страва?", "Mijn lievelingseten is {eten}.", []),
    ("e3", "eten", "Waar doe je boodschappen?", "Waar doet u boodschappen?", "Де ти робиш покупки?",
     "Ik doe boodschappen bij de supermarkt.", ["boodschappen"]),
    ("c1", "kleren", "Wat draag je vandaag?", "Wat draagt u vandaag?", "Що на тобі сьогодні вдягнуте?",
     "Vandaag draag ik een broek en een trui.", ["draag"]),
    ("c2", "kleren", "Wat is je lievelingskleur?", "Wat is uw lievelingskleur?", "Який твій улюблений колір?", "Mijn lievelingskleur is {kleur}.", []),
    ("v1", "vrij", "Wat zijn je hobby's?", "Wat zijn uw hobby's?", "Які в тебе хобі?", "Mijn hobby's zijn {hobby}.", []),
    ("v2", "vrij", "Wat voor weer is het vandaag?", "Wat voor weer is het vandaag?", "Яка сьогодні погода?", "Het is koud en het regent.", ["het is"]),
    ("s1", "situatie", "Je bent in een winkel. Je wilt een jas kopen. Wat zeg je?", None, "Ти в магазині. Ти хочеш купити куртку. Що ти скажеш?",
     "Goedemiddag. Ik zoek een jas. Heeft u deze jas in maat 38?", ["jas"]),
    ("s2", "situatie", "Je wilt weten hoeveel iets kost. Wat vraag je?", None, "Ти хочеш дізнатися, скільки щось коштує. Що ти запитаєш?",
     "Hoeveel kost dit?", ["kost"]),
    ("s3", "situatie", "Je zoekt het station. Je vraagt het aan iemand op straat. Wat zeg je?", None,
     "Ти шукаєш вокзал. Ти питаєш когось на вулиці. Що ти скажеш?", "Pardon, waar is het station?", ["waar", "station"]),
    ("s4", "situatie", "Je bent ziek. Je belt de huisarts. Wat zeg je?", None, "Ти захворіла. Ти телефонуєш сімейному лікарю. Що ти скажеш?",
     "Goedemorgen, met {naam}. Ik ben ziek. Ik heb koorts en hoofdpijn. Kan ik een afspraak maken?", ["ziek", "afspraak"]),
    ("s5", "situatie", "Je verstaat de vraag niet. Wat zeg je?", None, "Ти не зрозуміла питання. Що ти скажеш?",
     "Sorry, ik begrijp het niet. Kunt u het herhalen?", ["herhalen"]),
]

# handy sentences for shadowing (no personal data)
NAZEGGEN = [
    "Kunt u dat herhalen?", "Kunt u langzamer praten?", "Ik begrijp het niet.", "Wat betekent dat?", "Hoe zeg je dat in het Nederlands?",
    "Goedemorgen.", "Goedemiddag.", "Tot ziens.", "Dank u wel.", "Graag gedaan.", "Ik leer Nederlands.", "Ik spreek een beetje Nederlands.",
    "Ik woon in Nederland.", "Ik ben getrouwd.", "Ik heb een zoon en een dochter.", "Ik woon in een huis.",
    "Ik sta om zeven uur op.", "In het weekend ga ik wandelen.", "Ik doe boodschappen bij de supermarkt.", "Hoeveel kost dit?",
    "Ik wil graag een afspraak maken.", "Het is koud en het regent.", "Ik vind Nederland mooi.", "Mijn lievelingseten is soep.",
    "Uit welk land komt u?", "De ui, de uil, het huis, de tuin.", "Ik heb een neus en twee ogen.", "Mijn kleine zus is lief.", "Ik heb een huis met een tuin.",
    "Goedemorgen, hoe gaat het met u?", "Het gaat goed, dank u. En met u?",
]
# sounds that are hard for Ukrainian speakers (for the tips/explanation)
KLANKEN = "Moeilijke klanken voor Oekraïense sprekers: ui (huis), eu (neus), ij/ei (mijn, klein), g/ch (goed, acht), h (hallo), lange aa/ee/oo (straat, twee, groot)."

DAGEN = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
