"""TaalCompleet A1 - Thema 6 'De kleren' (KleurRijker). Practice material written for this app, following the book's topics:
6.1 kleren · 6.2 de/het · 6.3 kleding kopen · 6.4 ooi/aai/oei · 6.5 wat draagt zij · 6.6 welk/welke · 6.7 sieraden ·
6.8 de rok is kapot · 6.9 willen · 6.10/6.11 tijd, openingstijden · 6.12/6.15 klokkijken · 6.13 grote getallen · 6.14 kleren wassen.
"""

THEMA = "TaalCompleet A1 · Thema 6: De kleren"

DELEN = {
    "woorden": "Kleren en sieraden",
    "dehet": "De of het",
    "winkel": "In de winkel / kapot",
    "willen": "Willen",
    "welk": "Welk of welke",
    "spelling": "ooi · aai · oei",
    "klok": "Hoe laat is het?",
    "getallen": "Grote getallen",
    "wassen": "Kleren wassen",
    "lezen": "Lezen",
    "zinnen": "Zinnen maken",
    "schrijven": "Schrijven",
}

# lidwoord, woord, meervoud, emoji, Oekraïens
WOORDEN = [
    ("de", "jas", "jassen", "🧥", "куртка, пальто"),
    ("de", "broek", "broeken", "👖", "штани"),
    ("de", "spijkerbroek", "spijkerbroeken", "👖", "джинси"),
    ("de", "korte broek", "korte broeken", "🩳", "шорти"),
    ("de", "schoen", "schoenen", "👞", "черевик, туфля"),
    ("de", "sportschoen", "sportschoenen", "👟", "кросівка"),
    ("de", "laars", "laarzen", "🥾", "чобіт"),
    ("de", "sok", "sokken", "🧦", "шкарпетка"),
    ("de", "trui", "truien", None, "светр"),
    ("het", "T-shirt", "T-shirts", "👕", "футболка"),
    ("het", "overhemd", "overhemden", "👔", "сорочка"),
    ("de", "blouse", "blouses", "👚", "блузка"),
    ("de", "jurk", "jurken", "👗", "сукня"),
    ("de", "rok", "rokken", None, "спідниця"),
    ("het", "vest", "vesten", None, "кофта (на ґудзиках)"),
    ("het", "badpak", "badpakken", "🩱", "купальник"),
    ("de", "pyjama", "pyjama's", None, "піжама"),
    ("de", "onderbroek", "onderbroeken", "🩲", "труси"),
    ("de", "sjaal", "sjaals", "🧣", "шарф"),
    ("de", "handschoen", "handschoenen", "🧤", "рукавичка"),
    ("de", "muts", "mutsen", None, "шапка"),
    ("de", "pet", "petten", "🧢", "кепка"),
    ("de", "hoed", "hoeden", "👒", "капелюх"),
    ("de", "riem", "riemen", None, "пасок"),
    ("de", "tas", "tassen", "👜", "сумка"),
    ("de", "bril", "brillen", "👓", "окуляри"),
    # sieraden (6.7)
    ("het", "horloge", "horloges", "⌚", "наручний годинник"),
    ("de", "ring", "ringen", "💍", "каблучка"),
    ("de", "ketting", "kettingen", "📿", "ланцюжок, намисто"),
    ("de", "oorbel", "oorbellen", None, "сережка"),
    ("de", "armband", "armbanden", None, "браслет"),
    # winkel / kapot / wassen
    ("de", "maat", "maten", None, "розмір"),
    ("de", "paskamer", "paskamers", None, "примірочна"),
    ("de", "kassa", "kassa's", None, "каса"),
    ("de", "kassabon", "kassabonnen", "🧾", "чек"),
    ("de", "knoop", "knopen", "🔘", "ґудзик"),
    ("de", "rits", "ritsen", None, "блискавка (застібка)"),
    ("het", "gat", "gaten", "🕳️", "дірка"),
    ("de", "wasmachine", "wasmachines", None, "пральна машина"),
    ("de", "droger", "drogers", None, "сушарка"),
    ("het", "strijkijzer", "strijkijzers", None, "праска"),
]
# a few verbs and adjectives of the theme (only used in the word list and explanations)
WERKWOORDEN = [("dragen", "носити (одяг)"), ("passen", "приміряти; пасувати"), ("kopen", "купувати"), ("betalen", "платити"),
               ("pinnen", "платити карткою"), ("ruilen", "обміняти"), ("wassen", "прати"), ("strijken", "прасувати"),
               ("drogen", "сушити"), ("naaien", "шити"), ("willen", "хотіти")]
BIJWOORDEN = [("groot / te groot", "великий / завеликий"), ("klein / te klein", "малий / замалий"), ("kapot", "зламаний, порваний"),
              ("nieuw", "новий"), ("oud", "старий"), ("duur", "дорогий"), ("goedkoop", "дешевий"), ("mooi", "гарний"),
              ("open", "відчинено"), ("dicht / gesloten", "зачинено")]
KLEUREN = [("rood", "🔴"), ("blauw", "🔵"), ("groen", "🟢"), ("geel", "🟡"), ("zwart", "⚫"), ("wit", "⚪"), ("bruin", "🟤"),
           ("paars", "🟣"), ("oranje", "🟠")]

UITLEG = [
    {"id": "u1", "titel": "1. Kleren en sieraden", "deel": "woorden",
     "tekst": "Leer de woorden altijd mét de of het. Kijk ook naar het meervoud: de jas → de jassen, de broek → de broeken, het T-shirt → de T-shirts.",
     "voorbeelden": ["Ik draag een jas.", "Zij draagt een rok en een blouse.", "Hij heeft een horloge.", "Mijn schoenen zijn nieuw."],
     "tip": "Sieraden: de ring, de ketting, de armband, de oorbel, het horloge."},
    {"id": "u2", "titel": "2. De of het?", "deel": "dehet",
     "tekst": "De meeste woorden zijn de-woorden. Het-woorden in dit thema: het T-shirt, het overhemd, het vest, het badpak, het horloge, het gat, het strijkijzer. "
              "Meervoud is ALTIJD de: het T-shirt → de T-shirts.",
     "voorbeelden": ["de jas – de jassen", "het overhemd – de overhemden", "het horloge – de horloges"],
     "tip": "Twijfel? Kies 'de'. Dat is vaker goed. Leer de het-woorden uit je hoofd."},
    {"id": "u3", "titel": "3. Welk of welke?", "deel": "welk",
     "tekst": "Welke + de-woord: welke jas? welke maat? Welk + het-woord: welk T-shirt? welk horloge? Welke + meervoud: welke schoenen?",
     "voorbeelden": ["Welke jas is van jou?", "Welk T-shirt wil je?", "Welke schoenen zijn nieuw?", "Welke maat heeft u?"],
     "tip": "Meervoud is altijd 'de', dus ook altijd 'welke'."},
    {"id": "u4", "titel": "4. Willen", "deel": "willen",
     "tekst": "ik wil · jij wilt (wil jij?) · u wilt · hij / zij wil · wij willen · jullie willen · zij willen. "
              "Is er een tweede werkwoord? Dat staat aan het eind van de zin.",
     "voorbeelden": ["Ik wil een nieuwe jas.", "Ik wil een jas kopen.", "Wil jij mee naar de stad?", "Wij willen nieuwe schoenen."],
     "tip": "Hij wil – zonder t! (net als 'hij kan', 'hij mag')."},
    {"id": "u5", "titel": "5. In de winkel", "deel": "winkel",
     "tekst": "Handige zinnen bij het kopen van kleren, en als iets kapot is.",
     "voorbeelden": ["Mag ik deze broek passen?", "Welke maat heeft u?", "Ik heb maat 38.", "De broek is te klein.",
                     "Heeft u een grotere maat?", "Hoeveel kost deze jas?", "Ik wil graag pinnen.",
                     "De rits is kapot.", "Er zit een gat in mijn trui.", "Kan ik de trui ruilen?", "Heeft u de kassabon?"],
     "tip": "Pinnen = betalen met je bankpas. Contant = betalen met geld."},
    {"id": "u6", "titel": "6. Hoe laat is het? Hele uren", "deel": "klok",
     "tekst": "Staat de grote wijzer op de 12? Dan zeg je: Het is … uur. 15.00 uur = drie uur ('s middags). 20.00 uur = acht uur ('s avonds).",
     "voorbeelden": ["Het is drie uur.", "Het is negen uur.", "De winkel gaat om tien uur open."],
     "tip": "'s morgens (ochtend) · 's middags · 's avonds · 's nachts"},
    {"id": "u7", "titel": "7. Hoe laat is het? Halve uren", "deel": "klok",
     "tekst": "Staat de grote wijzer op de 6? Dan zeg je 'half' + het VOLGENDE uur. 3.30 uur = half vier! (Het is een half uur vóór vier uur.)",
     "voorbeelden": ["Het is half vier.", "Het is half tien.", "De winkel gaat om half zes dicht."],
     "tip": "Let op: half vier is NIET 4.30 uur, maar 3.30 uur."},
    {"id": "u8", "titel": "8. Grote getallen", "deel": "getallen",
     "tekst": "100 = honderd · 1.000 = duizend · 10.000 = tienduizend · 100.000 = honderdduizend · 1.000.000 = een miljoen · "
              "1.000.000.000 = een miljard. In het Nederlands staat er een punt tussen de duizendtallen, en een komma bij de centen: € 1.250,50.",
     "voorbeelden": ["tweeduizend", "vijfentwintigduizend", "drie miljoen", "negenenveertig euro vijfennegentig"],
     "tip": "Je schrijft de getallen als één woord: tweeduizendvijfhonderd. Alleen miljoen en miljard schrijf je los: twee miljoen."},
    {"id": "u9", "titel": "9. ooi · aai · oei", "deel": "spelling",
     "tekst": "Na ooi, aai en oei schrijf je de i altijd. Komt er -e of -en achter? Dan blijft de i staan: mooi → mooie, draai → draaien, groei → groeien.",
     "voorbeelden": ["mooi", "nooit", "naaien", "draaien", "saai", "moeilijk", "groeien", "bloeien"],
     "tip": "Naaien = met naald en draad een kledingstuk maken of maken als het kapot is."},
    {"id": "u10", "titel": "10. Kleren wassen", "deel": "wassen",
     "tekst": "Kijk op het label (het wasetiket) in je kleren. Daar staat hoe je het moet wassen.",
     "voorbeelden": ["Wassen op dertig graden.", "Niet in de droger.", "Niet strijken.", "Met de hand wassen.", "Ik doe de was in de wasmachine."],
     "tip": "Een wasprogramma op 30 graden is koud; 60 graden is heet (voor handdoeken en lakens)."},
]

# instruction/question, good, wrong..., why, part, text to speak (optional)
def mc(deel, q, good, wrong, why="", say=None, emoji=None):
    return {"deel": deel, "q": q, "answer": good, "options": [good] + wrong, "why": why, "say": say, "emoji": emoji}


VRAGEN = [
    # willen
    mc("willen", "Ik ___ een nieuwe jas.", "wil", ["wilt", "willen"], "ik wil", "Ik wil een nieuwe jas."),
    mc("willen", "___ jij mee naar de stad?", "Wil", ["Wilt", "Willen"], "Bij een vraag met jij: wil jij? (zonder t)", "Wil jij mee naar de stad?"),
    mc("willen", "Jij ___ een rode jurk, toch?", "wilt", ["willen", "wil je"], "jij wilt (wil mag ook)", "Jij wilt een rode jurk, toch?"),
    mc("willen", "Wat ___ u passen?", "wilt", ["wil", "willen"], "u wilt", "Wat wilt u passen?"),
    mc("willen", "Hij ___ een trui kopen.", "wil", ["wilt", "willen"], "hij wil – zonder t", "Hij wil een trui kopen."),
    mc("willen", "Wij ___ naar de winkel.", "willen", ["wil", "wilt"], "wij willen", "Wij willen naar de winkel."),
    mc("willen", "Mijn kinderen ___ nieuwe schoenen.", "willen", ["wil", "wilt"], "mijn kinderen = zij (meervoud): willen", "Mijn kinderen willen nieuwe schoenen."),
    mc("willen", "Jullie ___ een jas kopen.", "willen", ["wilt", "wil"], "jullie willen", "Jullie willen een jas kopen."),
    mc("willen", "Welke zin is goed?", "Ik wil een broek kopen.", ["Ik wil kopen een broek.", "Ik kopen wil een broek."],
       "Het tweede werkwoord (kopen) staat aan het eind.", "Ik wil een broek kopen."),
    mc("willen", "Welke zin is goed?", "Zij wil de jurk passen.", ["Zij wilt de jurk passen.", "Zij wil passen de jurk."],
       "zij wil + passen aan het eind", "Zij wil de jurk passen."),
    # welk / welke
    mc("welk", "___ jas wil je?", "Welke", ["Welk"], "de jas → welke", "Welke jas wil je?"),
    mc("welk", "___ T-shirt is van jou?", "Welk", ["Welke"], "het T-shirt → welk", "Welk T-shirt is van jou?"),
    mc("welk", "___ schoenen zijn nieuw?", "Welke", ["Welk"], "meervoud → welke", "Welke schoenen zijn nieuw?"),
    mc("welk", "___ horloge koop je?", "Welk", ["Welke"], "het horloge → welk", "Welk horloge koop je?"),
    mc("welk", "___ maat heeft u?", "Welke", ["Welk"], "de maat → welke", "Welke maat heeft u?"),
    mc("welk", "___ kleur vind je mooi?", "Welke", ["Welk"], "de kleur → welke", "Welke kleur vind je mooi?"),
    mc("welk", "___ overhemd is te klein?", "Welk", ["Welke"], "het overhemd → welk", "Welk overhemd is te klein?"),
    mc("welk", "___ sieraden draagt zij?", "Welke", ["Welk"], "meervoud → welke", "Welke sieraden draagt zij?"),
    mc("welk", "___ vest is het mooist?", "Welk", ["Welke"], "het vest → welk", "Welk vest is het mooist?"),
    mc("welk", "___ rok is kapot?", "Welke", ["Welk"], "de rok → welke", "Welke rok is kapot?"),
    # in de winkel / kapot
    mc("winkel", "U wilt een broek proberen. Wat zegt u?", "Mag ik deze broek passen?", ["Mag ik deze broek wassen?", "Waar is de kassa?"],
       "Passen = proberen of het goed is.", "Mag ik deze broek passen?"),
    mc("winkel", "De verkoper vraagt: 'Welke maat heeft u?' Wat zegt u?", "Ik heb maat 38.", ["Ik ben 38 jaar.", "Het kost 38 euro."],
       "", "Ik heb maat achtendertig."),
    mc("winkel", "De jas is te klein. Wat vraagt u?", "Heeft u deze jas in een grotere maat?",
       ["Heeft u deze jas in een kleinere maat?", "Is deze jas kapot?"], "Te klein → je wilt een grotere maat.", "Heeft u deze jas in een grotere maat?"),
    mc("winkel", "U wilt weten wat de jurk kost. Wat zegt u?", "Hoeveel kost deze jurk?", ["Hoe laat is het?", "Welke jurk is dit?"],
       "", "Hoeveel kost deze jurk?"),
    mc("winkel", "U wilt met uw bankpas betalen. Wat zegt u?", "Ik wil graag pinnen.", ["Ik wil graag contant betalen.", "Ik wil graag ruilen."],
       "Pinnen = met de bankpas betalen.", "Ik wil graag pinnen."),
    mc("winkel", "De verkoper vraagt: 'Heeft u de kassabon?' Wat zegt u?", "Ja, hier is de bon.", ["Ja, ik heb maat M.", "Nee, ik pin."],
       "", "Ja, hier is de bon."),
    mc("winkel", "Waar past u kleren in de winkel?", "In de paskamer.", ["Bij de kassa.", "In de wasmachine."], "", "In de paskamer."),
    mc("winkel", "De rits van uw nieuwe jas is kapot. U gaat terug naar de winkel. Wat zegt u?", "De rits is kapot. Kan ik de jas ruilen?",
       ["De jas is mooi. Kan ik pinnen?", "Welke maat heeft u?"], "Ruilen = iets terugbrengen en iets anders (of hetzelfde, maar heel) krijgen.",
       "De rits is kapot. Kan ik de jas ruilen?"),
    mc("winkel", "Er zit een gat in uw broek. Wat zegt u bij de kleermaker?", "Er zit een gat in mijn broek. Kunt u het maken?",
       ["Mijn broek is te groot. Heeft u maat 40?", "Ik wil mijn broek wassen."], "", "Er zit een gat in mijn broek. Kunt u het maken?"),
    mc("winkel", "De verkoper vraagt: 'Wilt u een tas?' U hebt al een tas. Wat zegt u?", "Nee, dank u.", ["Ja, maat 38.", "Ja, ik pin."],
       "", "Nee, dank u."),
    mc("winkel", "Wat betekent: 'De broek past niet'?", "De broek is te groot of te klein.", ["De broek is kapot.", "De broek is te duur."]),
    mc("winkel", "Wat betekent 'uitverkoop'?", "Alles is goedkoper.", ["De winkel is dicht.", "Alles is uitverkocht en weg."]),
    mc("winkel", "Wat betekent 'kapot'?", "Het is stuk; het werkt niet goed.", ["Het is nieuw.", "Het is te duur."]),
    mc("winkel", "Wat zegt u als u wilt weten hoe laat de winkel opengaat?", "Hoe laat gaat de winkel open?",
       ["Hoe laat gaat de winkel dicht?", "Hoeveel kost de winkel?"], "", "Hoe laat gaat de winkel open?"),
    mc("winkel", "Wat draagt zij?", "Zij draagt een jurk en schoenen.", ["Zij draagt een broek en een pet.", "Zij draagt een jas en laarzen."],
       "", "Zij draagt een jurk en schoenen.", "👗👠"),
    mc("winkel", "Wat draagt hij?", "Hij draagt een overhemd en een spijkerbroek.", ["Hij draagt een trui en een korte broek.", "Hij draagt een T-shirt en een rok."],
       "", "Hij draagt een overhemd en een spijkerbroek.", "👔👖"),
    mc("winkel", "Het is koud. Wat draag je?", "Een jas, een sjaal en handschoenen.", ["Een korte broek en een T-shirt.", "Een badpak."],
       "", "Een jas, een sjaal en handschoenen."),
    mc("winkel", "Wat is een sieraad?", "Een ketting", ["Een sok", "Een broek"], "Sieraden: de ring, de ketting, de armband, de oorbel, het horloge."),
    # wassen
    mc("wassen", "Op het label staat: 'Niet in de droger.' Wat betekent dat?", "Je mag het niet drogen in de droger.",
       ["Je mag het niet wassen.", "Je moet het strijken."], "", "Niet in de droger."),
    mc("wassen", "Op het label staat: '30°'. Wat betekent dat?", "Wassen op dertig graden.", ["Het kost dertig euro.", "Het is maat dertig."],
       "", "Wassen op dertig graden."),
    mc("wassen", "Waarmee maak je kleren glad?", "Met een strijkijzer.", ["Met een wasmachine.", "Met een droger."], "", "Met een strijkijzer."),
    mc("wassen", "Waarin was je kleren?", "In de wasmachine.", ["In de droger.", "In de paskamer."], "", "In de wasmachine."),
    mc("wassen", "Wat doe je met een kapotte knoop?", "Ik naai een nieuwe knoop aan.", ["Ik was de knoop.", "Ik strijk de knoop."],
       "naaien = met naald en draad", "Ik naai een nieuwe knoop aan."),
    # spelling
    mc("spelling", "Welk woord is goed geschreven?", "mooie", ["mooje", "moie"], "mooi → mooie: de i blijft staan.", "mooie"),
    mc("spelling", "Welk woord is goed geschreven?", "naaien", ["najen", "naaïen"], "", "naaien"),
    mc("spelling", "Welk woord is goed geschreven?", "nooit", ["noit", "nojt"], "", "nooit"),
    mc("spelling", "Welk woord is goed geschreven?", "moeilijk", ["moelijk", "moijlijk"], "", "moeilijk"),
    mc("spelling", "Welk woord is goed geschreven?", "draaien", ["drajen", "draien"], "", "draaien"),
    mc("spelling", "Welk woord is goed geschreven?", "saai", ["sai", "saaj"], "", "saai"),
    mc("spelling", "Welk woord is goed geschreven?", "groeien", ["groejen", "groien"], "", "groeien"),
]

# words to type for spelling (with 🔊)
SPELWOORDEN = ["mooi", "mooie", "nooit", "naaien", "draaien", "saai", "zwaaien", "moeilijk", "groeien", "bloeien", "koeien", "kraai",
               "fooi", "gooien"]

# numbers: value, written, spoken
GETALLEN = [
    ("100", "honderd"), ("250", "tweehonderdvijftig"), ("750", "zevenhonderdvijftig"), ("1.000", "duizend"), ("2.000", "tweeduizend"),
    ("2.500", "tweeduizend vijfhonderd"), ("3.400", "drieduizend vierhonderd"), ("10.000", "tienduizend"),
    ("25.000", "vijfentwintigduizend"), ("100.000", "honderdduizend"), ("1.000.000", "een miljoen"), ("2.000.000", "twee miljoen"),
    ("18.000.000", "achttien miljoen"), ("1.000.000.000", "een miljard"),
    ("€ 49,95", "negenenveertig euro vijfennegentig"), ("€ 12,50", "twaalf euro vijftig"), ("€ 7,99", "zeven euro negenennegentig"),
    ("€ 120,-", "honderdtwintig euro"),
]

UREN = ["één", "twee", "drie", "vier", "vijf", "zes", "zeven", "acht", "negen", "tien", "elf", "twaalf"]

# reading texts
TEKSTEN = [
    {"id": "t1", "titel": "Openingstijden Modehuis Lotte",
     "tekst": "maandag: 13.00 – 18.00 uur\ndinsdag t/m vrijdag: 9.30 – 18.00 uur\ndonderdag: koopavond tot 21.00 uur\n"
              "zaterdag: 9.30 – 17.00 uur\nzondag: gesloten",
     "vragen": [("Is de winkel op zondag open?", "Nee, dan is de winkel dicht.", ["Ja, van 9.30 tot 17.00 uur.", "Ja, tot 21.00 uur."]),
                ("Hoe laat gaat de winkel op maandag open?", "Om één uur.", ["Om half tien.", "Om negen uur."]),
                ("Op welke dag kun je 's avonds winkelen?", "Op donderdag.", ["Op maandag.", "Op zaterdag."]),
                ("Hoe laat gaat de winkel op zaterdag dicht?", "Om vijf uur.", ["Om zes uur.", "Om negen uur."]),
                ("Hoe laat gaat de winkel op dinsdag open?", "Om half tien.", ["Om half negen.", "Om tien uur."])]},
    {"id": "t2", "titel": "Uitverkoop!",
     "tekst": "UITVERKOOP bij Mode Mies!\nAlle jassen: 50% korting.\nWinterjas: eerst € 80, nu € 40.\nTruien: 2 voor € 30.\nAlleen deze week!",
     "vragen": [("Hoeveel kost de winterjas nu?", "€ 40", ["€ 80", "€ 50"]),
                ("Hoeveel betaal je voor twee truien?", "€ 30", ["€ 15", "€ 60"]),
                ("Hoe lang is de uitverkoop?", "Alleen deze week.", ["Een maand.", "Alleen zaterdag."])]},
    {"id": "t3", "titel": "Het label in de trui",
     "tekst": "Wassen op 30°.\nNiet in de droger.\nNiet strijken.\nWas de trui binnenstebuiten.",
     "vragen": [("Op hoeveel graden mag je de trui wassen?", "Op 30 graden.", ["Op 60 graden.", "Op 90 graden."]),
                ("Mag de trui in de droger?", "Nee.", ["Ja.", "Ja, op 30 graden."]),
                ("Mag je de trui strijken?", "Nee.", ["Ja.", "Alleen binnenstebuiten."])]},
    {"id": "t4", "titel": "Een berichtje van Anna",
     "tekst": "Hoi Sara,\nIk ga zaterdag naar de stad. Ik wil een nieuwe jurk kopen voor het feest van mijn zus. "
              "Ga je mee? We kunnen om half elf bij het station afspreken.\nGroetjes, Anna",
     "vragen": [("Wat wil Anna kopen?", "Een jurk.", ["Een jas.", "Schoenen."]),
                ("Wanneer gaat Anna naar de stad?", "Op zaterdag.", ["Op zondag.", "Vandaag."]),
                ("Hoe laat spreken ze af?", "Om 10.30 uur.", ["Om 11.30 uur.", "Om 11.00 uur."]),
                ("Waarom wil Anna een jurk?", "Voor het feest van haar zus.", ["Haar jurk is kapot.", "Er is uitverkoop."])]},
    {"id": "t5", "titel": "De kassabon",
     "tekst": "MODEHUIS LOTTE\n1 broek ........... € 39,95\n2 T-shirts × € 12,50 € 25,00\nTOTAAL ............ € 64,95\nBetaald met: PIN\n"
              "Ruilen? Binnen 14 dagen met deze bon.",
     "vragen": [("Hoeveel moest de klant betalen?", "€ 64,95", ["€ 39,95", "€ 25,00"]),
                ("Hoeveel T-shirts kocht de klant?", "Twee.", ["Eén.", "Drie."]),
                ("Hoe betaalde de klant?", "Met de pinpas.", ["Contant.", "Met een cadeaubon."]),
                ("Tot wanneer kan de klant ruilen?", "Binnen 14 dagen, met de bon.", ["Altijd.", "Nooit."])]},
]

# sentences to build (tiles)
ZINNEN = [
    ("Ik wil een nieuwe jas kopen.", []), ("Welke maat heeft u?", []), ("Mag ik deze broek passen?", []),
    ("De rits van mijn jas is kapot.", []), ("Hoe laat gaat de winkel open?", []),
    ("De winkel is op zondag dicht.", ["Op zondag is de winkel dicht."]), ("Zij draagt een rode jurk.", []),
    ("Hoeveel kost deze trui?", []), ("Mijn dochter wil nieuwe schoenen.", []), ("Het is half vier.", []),
    ("Ik betaal met mijn pinpas.", ["Met mijn pinpas betaal ik."]),
    ("De winkel gaat om negen uur open.", ["Om negen uur gaat de winkel open."]),
    ("Ik was mijn kleren op dertig graden.", ["Op dertig graden was ik mijn kleren."]),
    ("Er zit een gat in mijn trui.", []), ("Wil jij morgen met mij winkelen?", []),
]

# free writing with an example answer (self-check)
SCHRIJVEN = [
    {"id": "s1", "opdracht": "Wat draag je vandaag? Schrijf twee zinnen.",
     "voorbeeld": "Ik draag een zwarte broek en een witte trui. Ik draag ook bruine schoenen."},
    {"id": "s2", "opdracht": "Je wilt zaterdag een jas kopen. Schrijf een berichtje aan een vriendin. Vraag of ze meegaat.",
     "voorbeeld": "Hoi Sara,\nIk ga zaterdag naar de stad. Ik wil een nieuwe jas kopen. Ga je mee? We kunnen om tien uur afspreken.\nGroetjes, Alla"},
    {"id": "s3", "opdracht": "Je nieuwe trui is kapot: er zit een gat in. Schrijf een korte mail aan de winkel. Je wilt de trui ruilen.",
     "voorbeeld": "Beste meneer of mevrouw,\nIk heb een trui van uw winkel. Er zit een gat in de trui. Kan ik de trui ruilen? Ik heb de kassabon nog.\nMet vriendelijke groet,\nAlla"},
    {"id": "s4", "opdracht": "Hoe laat gaat jouw supermarkt open en dicht? Schrijf twee zinnen.",
     "voorbeeld": "De supermarkt gaat om acht uur open. De supermarkt gaat om tien uur 's avonds dicht."},
    {"id": "s5", "opdracht": "Wat is je lievelingskleur? Welke kleren heb je in die kleur?",
     "voorbeeld": "Mijn lievelingskleur is blauw. Ik heb een blauwe jas en een blauwe spijkerbroek."},
    {"id": "s6", "opdracht": "Je bent in een winkel. De broek is te groot. Schrijf wat je tegen de verkoper zegt.",
     "voorbeeld": "Deze broek is te groot. Heeft u deze broek in een kleinere maat?"},
    {"id": "s7", "opdracht": "Welke sieraden draag jij? Schrijf één of twee zinnen.",
     "voorbeeld": "Ik draag een ring en een horloge. Soms draag ik ook oorbellen."},
]
CHECKLIST = ["Begint elke zin met een hoofdletter?", "Staat er een punt (.) of vraagteken (?) aan het eind?",
             "Staat het werkwoord op de tweede plaats? (Ik draag… / Zaterdag ga ik…)", "Heb je de woorden van dit thema gebruikt?"]
