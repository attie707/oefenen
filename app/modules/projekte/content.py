"""Projekte: make/do something real with family help. Afrikaans + English.
Each project is a problem to solve (not a recipe): steps are guiding questions with a hint.
Arduino projects come with wiring and starter code; the challenge is to change and improve it.
"""

def t(af, en):
    return {"af": af, "en": en}


# ---------- questionnaire ----------
VRAE = [
    {"id": "doen", "multi": True, "q": t("Wat sal jy die liefste wil doen?", "What would you most like to do?"),
     "opts": [("bou", "🔨", t("Iets bou of maak met my hande", "Build or make something with my hands")),
              ("elektronika", "💡", t("Met elektronika en kode speel", "Play with electronics and code")),
              ("ontwerp", "🎨", t("Iets ontwerp, teken of verfilm", "Design, draw or film something")),
              ("help", "🤝", t("Iets vir iemand anders doen", "Do something for someone else")),
              ("verkoop", "🚀", t("Iets verkoop of 'n geleentheid reël", "Sell something or organise an event")),
              ("orden", "📋", t("Iets beplan, meet en orden", "Plan, measure and organise something"))]},
    {"id": "met", "multi": True, "q": t("Waarmee wil jy werk?", "What do you want to work with?"),
     "opts": [("arduino", "🔌", t("Arduino, LED's en sensors", "Arduino, LEDs and sensors")),
              ("3d", "🖨️", t("Die 3D-drukker", "The 3D printer")),
              ("hout", "🪚", t("Hout en gereedskap", "Wood and tools")),
              ("papier", "✂️", t("Papier, karton, klei en lym", "Paper, cardboard, clay and glue")),
              ("kode", "💻", t("Die rekenaar (kode of speletjies)", "The computer (code or games)")),
              ("natuur", "🌱", t("Plante, tuin en natuur", "Plants, garden and nature"))]},
    {"id": "vir", "multi": True, "q": t("Vir wie of wat maak jy dit?", "Who or what is it for?"),
     "opts": [("myself", "🙋", t("Vir myself", "For myself")), ("katte", "🐈", t("Vir die katte", "For the cats")),
              ("huis", "🏠", t("Vir die gesin of die huis", "For the family or the house")), ("tuin", "🌻", t("Vir die tuin", "For the garden")),
              ("geld", "💶", t("Om te verkoop", "To sell")), ("pret", "🏆", t("Net vir die pret of 'n kompetisie", "Just for fun or a competition"))]},
    {"id": "tyd", "multi": False, "q": t("Hoeveel tyd het jy?", "How much time do you have?"),
     "opts": [("middag", "⏱️", t("Een middag", "One afternoon")), ("naweek", "📅", t("'n Naweek", "A weekend")),
              ("weke", "🗓️", t("'n Paar weke", "A few weeks"))]},
    {"id": "moeilik", "multi": False, "q": t("Hoe moeilik mag dit wees?", "How hard may it be?"),
     "opts": [("1", "🙂", t("Maklik om mee te begin", "Easy to start with")), ("2", "💪", t("'n Lekker uitdaging", "A nice challenge")),
              ("3", "🔥", t("Baie moeilik! Ek wil iets nuuts leer", "Very hard! I want to learn something new"))]},
]

TYD = {"middag": t("een middag", "one afternoon"), "naweek": t("'n naweek", "a weekend"), "weke": t("'n paar weke", "a few weeks")}
KOSTE = {0: t("gratis (wat ons het)", "free (what we have)"), 10: t("minder as €10", "under €10"), 30: t("minder as €30", "under €30")}

ARDUINO_BASICS = t(
    "Nuut met Arduino? Installeer die gratis Arduino IDE op die rekenaar, koppel die Arduino met 'n USB-kabel, kies jou bord onder "
    "'Tools → Board' en die poort onder 'Tools → Port'. Plak die kode, druk op ➡️ (Upload) en kyk in die 'Serial Monitor' (vergrootglas regs bo). "
    "Werk altyd met die USB-krag van die rekenaar of 'n batterypak van 5–9 V: nooit met 230 V uit die muur nie!",
    "New to Arduino? Install the free Arduino IDE on the computer, connect the Arduino with a USB cable, pick your board under "
    "'Tools → Board' and the port under 'Tools → Port'. Paste the code, press ➡️ (Upload) and look in the 'Serial Monitor' (magnifier top right). "
    "Always use USB power from the computer or a 5–9 V battery pack: never 230 V from the wall!")


def P(pid, emoji, titel, kort, tipes, tags, vir, ouderdom, tyd, koste, moeilik, uitdaging, leer, materiaal, stappe, hulp, ekstra,
      bedrading=None, kode=None, veilig=None):
    return {"id": pid, "emoji": emoji, "titel": titel, "kort": kort, "tipes": tipes, "tags": tags, "vir": vir, "ouderdom": ouderdom,
            "tyd": tyd, "koste": koste, "moeilik": moeilik, "uitdaging": uitdaging, "leer": leer, "materiaal": materiaal, "stappe": stappe,
            "hulp": hulp, "ekstra": ekstra, "bedrading": bedrading, "kode": kode, "veilig": veilig}


def S(af_q, en_q, af_h, en_h):
    return {"q": t(af_q, en_q), "hint": t(af_h, en_h)}


PROJEKTE = [
    # ================= ARDUINO =================
    P("reaksie", "⚡", t("Reaksietyd-speletjie", "Reaction-time game"), t("Wie in die gesin is die vinnigste?", "Who in the family is the fastest?"),
      "IRE", ["arduino", "kode", "elektronika"], ["pret", "huis"], "beide", "middag", 0, 1,
      t("Bou 'n speletjie wat meet hoe vinnig iemand op 'n knoppie druk nadat 'n lig aangaan. Hou 'n gesinstoernooi en kry 'n wenner!",
        "Build a game that measures how fast someone presses a button after a light turns on. Hold a family tournament and find a winner!"),
      t("LED's en knoppies aansluit, tyd meet met millis(), toevallige getalle, en hoe om 'kullery' te ontdek.",
        "Connecting LEDs and buttons, measuring time with millis(), random numbers, and detecting cheating."),
      [t("Arduino Uno + USB-kabel", "Arduino Uno + USB cable"), t("1 LED + weerstand van 220 Ω", "1 LED + 220 Ω resistor"),
       t("1 drukknoppie", "1 push button"), t("1 zoemer (buzzer)", "1 buzzer"), t("broodbord (breadboard) en draadjies", "breadboard and jumper wires")],
      [S("Bou die stroombaan en laai die begin-kode op. Werk dit?", "Build the circuit and upload the starter code. Does it work?",
         "Kyk na die bedrading hieronder. Die lang pootjie van die LED gaan na die pen.", "Check the wiring below. The long leg of the LED goes to the pin."),
       S("Speel 'n paar keer. Wat is jou tyd? Wat is 'n goeie tyd?", "Play a few times. What's your time? What's a good time?",
         "Die meeste mense sit tussen 200 en 300 millisekondes.", "Most people are between 200 and 300 milliseconds."),
       S("Probleem: as jy te vroeg druk, kul jy! Hoe kan die Arduino dit agterkom?", "Problem: pressing too early is cheating! How can the Arduino detect it?",
         "Kyk of die knoppie al ingedruk is vóórdat die LED aangaan.", "Check whether the button is already pressed before the LED turns on."),
       S("Hou die beste tyd by en speel 'n vrolike deuntjie as iemand 'n nuwe rekord opstel.", "Keep the best time and play a happy tune when someone sets a new record.",
         "Gebruik 'n veranderlike 'beste' en vergelyk elke nuwe tyd daarmee.", "Use a variable 'best' and compare each new time with it."),
       S("Hou 'n toernooi met die gesin. Skryf die uitslae in jou joernaal.", "Hold a family tournament. Write the results in your journal.",
         "Wie wen: die jongste of die oudste? Hoekom dink jy so?", "Who wins: the youngest or the oldest? Why do you think so?")],
      t("Pa/Ma: help met die eerste keer oplaai. Broer/suster: wees die toetsspelers!", "Dad/Mom: help with the first upload. Brother/sister: be the test players!"),
      t("Maak 'n weergawe vir twee spelers met twee knoppies: wie druk eerste?", "Make a two-player version with two buttons: who presses first?"),
      t("LED: pen 8 → 220 Ω → lang poot; kort poot → GND\nKnoppie: pen 2 en GND (geen weerstand nodig nie: INPUT_PULLUP)\nZoemer: + na pen 9, − na GND",
        "LED: pin 8 → 220 Ω → long leg; short leg → GND\nButton: pin 2 and GND (no resistor needed: INPUT_PULLUP)\nBuzzer: + to pin 9, − to GND"),
      """const int LED = 8, KNOP = 2, ZOEMER = 9;

void setup() {
  pinMode(LED, OUTPUT);
  pinMode(KNOP, INPUT_PULLUP);   // ingedruk = LOW
  pinMode(ZOEMER, OUTPUT);
  Serial.begin(9600);
  randomSeed(analogRead(A0));
}

void loop() {
  Serial.println("Maak gereed...");
  delay(random(2000, 6000));      // wag 2 tot 6 sekondes
  digitalWrite(LED, HIGH);
  unsigned long begin = millis();
  while (digitalRead(KNOP) == HIGH) { }   // wag vir die knoppie
  unsigned long tyd = millis() - begin;
  digitalWrite(LED, LOW);
  tone(ZOEMER, 880, 150);
  Serial.print("Jou reaksietyd: ");
  Serial.print(tyd);
  Serial.println(" ms");
  delay(3000);
}"""),
    P("verkeerslig", "🚦", t("Verkeerslig met voetgangerknoppie", "Traffic light with pedestrian button"),
      t("Maak 'n regte verkeerslig na.", "Recreate a real traffic light."), "RIC", ["arduino", "kode", "elektronika"], ["pret", "myself"], "beide", "middag", 0, 1,
      t("Programmeer 'n verkeerslig (groen, geel, rooi) wat net vir voetgangers rooi word as iemand op die knoppie druk. Is dit veilig genoeg?",
        "Program a traffic light (green, yellow, red) that only turns red for cars when someone presses the button. Is it safe enough?"),
      t("Volgordes programmeer, funksies, en dink soos 'n verkeersingenieur.", "Programming sequences, functions, and thinking like a traffic engineer."),
      [t("Arduino Uno", "Arduino Uno"), t("3 LED's (rooi, geel, groen) + 3 × 220 Ω", "3 LEDs (red, yellow, green) + 3 × 220 Ω"),
       t("1 drukknoppie", "1 push button"), t("broodbord en draadjies", "breadboard and wires")],
      [S("Bou dit en laai die kode op.", "Build it and upload the code.", "Rooi op pen 10, geel op 11, groen op 12.", "Red on pin 10, yellow on 11, green on 12."),
       S("Kyk na 'n regte verkeerslig buite. Watter volgorde en hoe lank?", "Watch a real traffic light outside. Which order and how long?",
         "In Nederland gaan dit groen → geel → rooi → groen.", "In the Netherlands it goes green → yellow → red → green."),
       S("Voeg 'n tweede stel ligte by vir die voetgangers (rooi en groen mannetjie).", "Add a second set of lights for pedestrians (red and green man).",
         "Wanneer die motors rooi het, kry die voetgangers groen.", "When the cars have red, the pedestrians get green."),
       S("Laat die groen mannetjie flikker voordat dit rooi word.", "Make the green man blink before it turns red.",
         "Gebruik 'n for-lus wat aan/af skakel.", "Use a for loop that turns it on/off."),
       S("Toets met die gesin: is dit veilig en nie te stadig nie?", "Test with the family: is it safe and not too slow?",
         "Wat gebeur as iemand die knoppie 10 keer druk?", "What happens if someone presses the button 10 times?")],
      t("Pa/Ma: help met die bedrading. Gaan saam kyk na 'n regte kruising!", "Dad/Mom: help with the wiring. Go and look at a real crossing together!"),
      t("Voeg 'n zoemer by wat tik vir blinde voetgangers, soos by regte oorgange.", "Add a buzzer that ticks for blind pedestrians, like at real crossings."),
      t("Rooi LED: pen 10 → 220 Ω → LED → GND\nGeel LED: pen 11 → 220 Ω → LED → GND\nGroen LED: pen 12 → 220 Ω → LED → GND\nKnoppie: pen 2 en GND",
        "Red LED: pin 10 → 220 Ω → LED → GND\nYellow LED: pin 11 → 220 Ω → LED → GND\nGreen LED: pin 12 → 220 Ω → LED → GND\nButton: pin 2 and GND"),
      """const int ROOI = 10, GEEL = 11, GROEN = 12, KNOP = 2;

void lig(int r, int g, int gr) {
  digitalWrite(ROOI, r);
  digitalWrite(GEEL, g);
  digitalWrite(GROEN, gr);
}

void setup() {
  pinMode(ROOI, OUTPUT);
  pinMode(GEEL, OUTPUT);
  pinMode(GROEN, OUTPUT);
  pinMode(KNOP, INPUT_PULLUP);
}

void loop() {
  lig(LOW, LOW, HIGH);                 // groen vir die motors
  if (digitalRead(KNOP) == LOW) {      // 'n voetganger druk
    delay(1000);
    lig(LOW, HIGH, LOW);               // geel
    delay(2000);
    lig(HIGH, LOW, LOW);               // rooi: voetgangers mag loop
    delay(5000);
  }
}"""),
    P("nagliggie", "🌙", t("Outomatiese nagliggie", "Automatic night light"), t("'n Liggie wat self aangaan as dit donker word.", "A light that switches on by itself when it gets dark."),
      "RIA", ["arduino", "kode", "elektronika", "3d"], ["huis", "myself"], "beide", "naweek", 0, 1,
      t("Maak 'n nagliggie vir jou kamer of die gang wat self aangaan as dit donker word, en wat nie flikker as dit amper donker is nie. Ontwerp 'n mooi omhulsel.",
        "Make a night light for your room or the hallway that switches on when it gets dark, and doesn't flicker at dusk. Design a nice housing."),
      t("Sensors lees (analoog), drempelwaardes, en die Serial Monitor gebruik om te meet.", "Reading sensors (analogue), thresholds, and using the Serial Monitor to measure."),
      [t("Arduino", "Arduino"), t("LDR (ligsensor) + weerstand van 10 kΩ", "LDR (light sensor) + 10 kΩ resistor"),
       t("1 of meer LED's + 220 Ω", "1 or more LEDs + 220 Ω"), t("Filament of karton vir die omhulsel", "Filament or cardboard for the housing")],
      [S("Bou die stroombaan en kyk in die Serial Monitor na die getalle.", "Build the circuit and watch the numbers in the Serial Monitor.",
         "Hou jou hand oor die LDR. Word die getal groter of kleiner?", "Cover the LDR with your hand. Does the number go up or down?"),
       S("Meet: watter getal is 'donker genoeg'? Pas die 'drempel' in die kode aan.", "Measure: which number is 'dark enough'? Adjust the 'threshold' in the code.",
         "Meet in die dag, in die skemer en in die nag.", "Measure in daylight, at dusk and at night."),
       S("Probleem: in die skemer flikker die lig aan en af. Hoe los jy dit op?", "Problem: at dusk the light flickers on and off. How do you solve it?",
         "Gebruik twee drempels: een om aan te skakel en 'n ander om af te skakel (histerese).", "Use two thresholds: one to switch on and another to switch off (hysteresis)."),
       S("Maak die lig sag aan- en afgaan in plaas van skielik.", "Make the light fade in and out instead of switching suddenly.",
         "analogWrite(LED, 0 tot 255) op 'n PWM-pen (~) soos pen 9.", "analogWrite(LED, 0 to 255) on a PWM pin (~) like pin 9."),
       S("Ontwerp en druk (of bou) 'n omhulsel: 'n maan, 'n huisie, 'n kat…", "Design and print (or build) a housing: a moon, a little house, a cat…",
         "Wit of deursigtige filament laat die lig mooi deurskyn.", "White or transparent filament lets the light shine through nicely.")],
      t("Pa: help met die 3D-ontwerp. Ma/suster: kies saam die vorm.", "Dad: help with the 3D design. Mom/sister: choose the shape together."),
      t("Gebruik 'n bewegingsensor (PIR) sodat die lig net aangaan as iemand verbystap.", "Use a motion sensor (PIR) so the light only turns on when someone walks past."),
      t("LDR: een poot na 5V, ander poot na A0\n10 kΩ: van A0 na GND\nLED: pen 9 → 220 Ω → LED → GND",
        "LDR: one leg to 5V, other leg to A0\n10 kΩ: from A0 to GND\nLED: pin 9 → 220 Ω → LED → GND"),
      """const int LDR = A0, LED = 9;
int drempel = 400;     // pas aan na jou metings!

void setup() {
  pinMode(LED, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int lig = analogRead(LDR);    // 0 (donker) tot 1023 (helder)
  Serial.println(lig);
  if (lig < drempel) {
    digitalWrite(LED, HIGH);
  } else {
    digitalWrite(LED, LOW);
  }
  delay(200);
}"""),
    P("plant", "🪴", t("Plant-alarm", "Plant alarm"), t("Die plant sê self wanneer hy dors is.", "The plant tells you itself when it's thirsty."),
      "RIC", ["arduino", "kode", "natuur", "elektronika"], ["tuin", "huis"], "beide", "naweek", 10, 2,
      t("Bou 'n sensor wat meet hoe nat die grond is en 'n waarskuwing gee as die plant water nodig het. Hoe weet jy wat 'droog' is?",
        "Build a sensor that measures how wet the soil is and warns when the plant needs water. How do you know what 'dry' is?"),
      t("Meet en kalibreer, data versamel, biologie (wat plante nodig het).", "Measuring and calibrating, collecting data, biology (what plants need)."),
      [t("Arduino", "Arduino"), t("Grondvogsensor (± €3)", "Soil moisture sensor (± €3)"), t("Rooi en groen LED + 2 × 220 Ω", "Red and green LED + 2 × 220 Ω"),
       t("'n Plant in 'n pot", "A plant in a pot")],
      [S("Kalibreer: meet die getal in droë grond, in nat grond en in 'n glas water.", "Calibrate: measure the number in dry soil, wet soil and a glass of water.",
         "Skryf die drie getalle in jou joernaal.", "Write the three numbers in your journal."),
       S("Stel die 'droog'-grens in die kode op grond van jou metings.", "Set the 'dry' limit in the code based on your measurements.",
         "Kies 'n getal tussen nat en droog.", "Pick a number between wet and dry."),
       S("Hou een week lank elke dag die waarde by. Hoe vinnig droog die grond uit?", "Record the value every day for a week. How fast does the soil dry out?",
         "Maak 'n grafiek op papier of in 'n sigblad.", "Make a graph on paper or in a spreadsheet."),
       S("Laat die alarm 'n geluid maak, maar nie in die nag nie!", "Make the alarm beep, but not at night!",
         "Gebruik 'n LDR om te weet of dit dag of nag is.", "Use an LDR to know whether it's day or night.")],
      t("Ma: watter plante het baie of min water nodig? Pa: help met die sensor.", "Mom: which plants need a lot or little water? Dad: help with the sensor."),
      t("Voeg 'n klein waterpompie (5 V) en 'n transistor by sodat die plant homself natmaak. (Doen dit saam met Pa.)",
        "Add a small 5 V water pump and a transistor so the plant waters itself. (Do this together with Dad.)"),
      t("Sensor: VCC na 5V, GND na GND, AO (analoog) na A0\nRooi LED: pen 8 → 220 Ω → GND\nGroen LED: pen 7 → 220 Ω → GND",
        "Sensor: VCC to 5V, GND to GND, AO (analogue) to A0\nRed LED: pin 8 → 220 Ω → GND\nGreen LED: pin 7 → 220 Ω → GND"),
      """const int SENSOR = A0, ROOI = 8, GROEN = 7;
int droog = 600;    // pas aan: by die meeste sensors beteken 'n hoë getal droog

void setup() {
  pinMode(ROOI, OUTPUT);
  pinMode(GROEN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int waarde = analogRead(SENSOR);
  Serial.println(waarde);
  if (waarde > droog) {            // droog: gee water!
    digitalWrite(ROOI, HIGH);
    digitalWrite(GROEN, LOW);
  } else {                         // nat genoeg
    digitalWrite(ROOI, LOW);
    digitalWrite(GROEN, HIGH);
  }
  delay(1000);
}"""),
    P("parkeer", "🚗", t("Parkeersensor", "Parking sensor"), t("Biep al vinniger hoe nader jy kom, net soos in 'n motor.", "Beeps faster the closer you get, just like in a car."),
      "RIC", ["arduino", "kode", "elektronika", "3d"], ["huis", "pret"], "senior", "naweek", 10, 2,
      t("Bou 'n parkeersensor met 'n ultrasoniese sensor wat al vinniger biep as iets nader kom. Kan jy dit in die garage vir Pa se motor gebruik?",
        "Build a parking sensor with an ultrasonic sensor that beeps faster as something gets closer. Can you use it in the garage for Dad's car?"),
      t("Hoe ultraklank afstand meet, die spoed van klank, 'n getal omskakel na 'n geluid.", "How ultrasound measures distance, the speed of sound, turning a number into a sound."),
      [t("Arduino", "Arduino"), t("HC-SR04 ultrasoniese sensor (± €3)", "HC-SR04 ultrasonic sensor (± €3)"), t("Zoemer", "Buzzer"),
       t("Draadjies (lang draadjies vir die garage)", "Wires (long wires for the garage)")],
      [S("Bou dit en meet met 'n maatband: klop die afstand?", "Build it and measure with a tape measure: is the distance right?",
         "Die sensor stuur klank uit en meet hoe lank die eggo neem.", "The sensor sends out sound and measures how long the echo takes."),
       S("Waarom deel ons die tyd deur 58 om sentimeters te kry?", "Why do we divide the time by 58 to get centimetres?",
         "Klank beweeg ongeveer 343 meter per sekonde, en dit moet heen en terug.", "Sound travels about 343 metres per second, and it has to go there and back."),
       S("Maak 'n aaneenlopende toon as jy nader as 10 cm is: STOP!", "Make a continuous tone when you're closer than 10 cm: STOP!",
         "Gebruik 'n if … else if … else.", "Use an if … else if … else."),
       S("Voeg 3 LED's by (groen, geel, rooi) vir ver, naby en stop.", "Add 3 LEDs (green, yellow, red) for far, close and stop.",
         "Kies self die afstande.", "Choose the distances yourself."),
       S("Druk 'n omhulsel en toets dit met Pa se motor in die garage.", "Print a housing and test it with Dad's car in the garage.",
         "Watter hoogte moet die sensor wees om die bumper te 'sien'?", "What height should the sensor be to 'see' the bumper?")],
      t("Pa: ry stadig met die motor terwyl jy toets!", "Dad: drive the car slowly while you test!"),
      t("Wys die afstand op 'n LCD-skermpie.", "Show the distance on a small LCD screen."),
      t("HC-SR04: VCC → 5V, GND → GND, Trig → pen 9, Echo → pen 10\nZoemer: + → pen 8, − → GND",
        "HC-SR04: VCC → 5V, GND → GND, Trig → pin 9, Echo → pin 10\nBuzzer: + → pin 8, − → GND"),
      """const int TRIG = 9, ECHO = 10, ZOEMER = 8;

void setup() {
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
  pinMode(ZOEMER, OUTPUT);
  Serial.begin(9600);
}

long afstandCm() {
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  long duur = pulseIn(ECHO, HIGH, 30000);   // mikrosekondes
  return duur / 58;                         // na sentimeter
}

void loop() {
  long cm = afstandCm();
  Serial.println(cm);
  if (cm > 0 && cm < 100) {
    tone(ZOEMER, 1000, 50);
    delay(cm * 5);        // hoe nader, hoe vinniger
  } else {
    delay(200);
  }
}"""),
    P("katspeel", "🐈", t("Outomatiese katspeelding", "Automatic cat toy"), t("'n Veer wat begin dans as die kat naby kom.", "A feather that starts dancing when the cat comes near."),
      "RIA", ["arduino", "kode", "3d", "elektronika"], ["katte"], "beide", "naweek", 10, 2,
      t("Ontwerp 'n speelding wat 'n veer of tou op 'n servo-arm laat beweeg as die kat verbystap. Hoe hou jy die kat lank geïnteresseerd?",
        "Design a toy that moves a feather or string on a servo arm when the cat walks past. How do you keep the cat interested for long?"),
      t("Servo-motors, bewegingsensors, toevalligheid, en eksperimenteer met diere se gedrag.", "Servo motors, motion sensors, randomness, and experimenting with animal behaviour."),
      [t("Arduino", "Arduino"), t("SG90 servo (± €3)", "SG90 servo (± €3)"), t("PIR-bewegingsensor (± €3)", "PIR motion sensor (± €3)"),
       t("'n Veer of tou, 'n stokkie", "A feather or string, a stick"), t("Filament vir 'n stewige voet", "Filament for a sturdy base")],
      [S("Bou die stroombaan en toets die servo eers sonder die kat.", "Build the circuit and test the servo first without the cat.",
         "Die servo draai tussen 0 en 180 grade.", "The servo turns between 0 and 180 degrees."),
       S("Hou die kat dop: watter bewegings vind hy die lekkerste? Vinnig, stadig, onverwags?", "Watch the cat: which movements does it like most? Fast, slow, unexpected?",
         "Skryf jou waarnemings in die joernaal.", "Write your observations in the journal."),
       S("Pas die kode aan sodat die beweging soos 'n muis of voël lyk.", "Change the code so the movement looks like a mouse or bird.",
         "Probeer kort rukkies en dan stilstaan.", "Try short jerks and then standing still."),
       S("Ontwerp 'n voet wat nie omval as die kat daarteen spring nie.", "Design a base that doesn't fall over when the cat jumps at it.",
         "'n Wye, swaar voet: sit dalk 'n paar skroewe of klippies binne-in.", "A wide, heavy base: perhaps put some screws or stones inside."),
       S("Probleem: die kat raak verveeld. Hoe sorg jy dat dit nie altyd dieselfde is nie?", "Problem: the cat gets bored. How do you make it not always the same?",
         "random() en verskillende 'programme' wat afwissel.", "random() and different 'programs' that alternate.")],
      t("Pa: help met die 3D-ontwerp van die voet. Die hele gesin: hou die katte dop!", "Dad: help design the base. The whole family: watch the cats!"),
      t("Hou by hoeveel keer die kat per dag kom speel en wys dit op die Serial Monitor.", "Count how many times a day the cat comes to play and show it on the Serial Monitor."),
      t("Servo: bruin → GND, rooi → 5V, oranje → pen 9\nPIR: VCC → 5V, GND → GND, OUT → pen 2",
        "Servo: brown → GND, red → 5V, orange → pin 9\nPIR: VCC → 5V, GND → GND, OUT → pin 2"),
      """#include <Servo.h>

Servo arm;
const int PIR = 2;

void setup() {
  arm.attach(9);
  pinMode(PIR, INPUT);
  randomSeed(analogRead(A0));
}

void loop() {
  if (digitalRead(PIR) == HIGH) {          // die kat is hier!
    for (int i = 0; i < 15; i++) {
      arm.write(random(20, 160));          // spring na 'n toevallige hoek
      delay(random(150, 600));
    }
  }
  arm.write(90);                           // rus in die middel
  delay(500);
}""",
      t("Gebruik nooit 'n laser vir katte nie: dit is sleg vir hul oë en hulle raak gefrustreerd.",
        "Never use a laser for cats: it's bad for their eyes and they get frustrated.")),
    P("weer", "🌡️", t("Weerstasie", "Weather station"), t("Meet temperatuur en vogtigheid in en om die huis.", "Measure temperature and humidity in and around the house."),
      "ICR", ["arduino", "kode", "natuur", "elektronika"], ["huis", "tuin"], "senior", "weke", 10, 2,
      t("Bou 'n weerstasie en ondersoek: waar in die huis is dit die warmste en die vogtigste? Is dit in jou kamer gesond?",
        "Build a weather station and investigate: where in the house is it warmest and most humid? Is your room healthy?"),
      t("Biblioteke gebruik, data versamel, grafieke lees en 'n navorsingsvraag beantwoord.", "Using libraries, collecting data, reading graphs and answering a research question."),
      [t("Arduino", "Arduino"), t("DHT11- of DHT22-sensor (± €3)", "DHT11 or DHT22 sensor (± €3)"),
       t("Ekstra: 16×2 LCD-skerm met I2C (± €5)", "Extra: 16×2 LCD screen with I2C (± €5)")],
      [S("Installeer die biblioteek 'DHT sensor library' (Tools → Manage Libraries) en laai die kode op.",
         "Install the 'DHT sensor library' (Tools → Manage Libraries) and upload the code.",
         "Die biblioteek vra dalk ook vir 'Adafruit Unified Sensor': installeer dit ook.", "The library may also ask for 'Adafruit Unified Sensor': install that too."),
       S("Kyk in die 'Serial Plotter' (Tools). Asem op die sensor: wat gebeur?", "Open the 'Serial Plotter' (Tools). Breathe on the sensor: what happens?",
         "Jou asem is warm en vogtig.", "Your breath is warm and humid."),
       S("Navorsingsvraag: meet in 4 kamers en buite, elke keer 10 minute. Waar is dit die vogtigste?",
         "Research question: measure in 4 rooms and outside, 10 minutes each. Where is it most humid?",
         "'n Gesonde kamer is ongeveer 40–60% vogtigheid.", "A healthy room is about 40–60% humidity."),
       S("Wat gebeur in die badkamer ná 'n stort? Hoe lank neem dit om weer normaal te word?",
         "What happens in the bathroom after a shower? How long does it take to get back to normal?",
         "Skryf elke 5 minute die waarde neer.", "Write down the value every 5 minutes."),
       S("Gee 'n advies aan die gesin: wanneer moet ons die vensters oopmaak?", "Give the family advice: when should we open the windows?",
         "Wys jou grafiek tydens 'n 'aanbieding' by die tafel.", "Show your graph in a 'presentation' at the table.")],
      t("Pa: help met die biblioteek installeer. Ma: wanneer voel die huis vir jou bedompig?", "Dad: help install the library. Mom: when does the house feel stuffy to you?"),
      t("Stuur die metings na Pa se tuisbediener (Raspberry Pi of ESP32 met WiFi) en maak 'n grafiek op 'n webblad.",
        "Send the readings to Dad's home server (Raspberry Pi or an ESP32 with WiFi) and make a graph on a web page."),
      t("DHT11: + / VCC → 5V, − / GND → GND, OUT / DATA → pen 2", "DHT11: + / VCC → 5V, − / GND → GND, OUT / DATA → pin 2"),
      """#include <DHT.h>

DHT dht(2, DHT11);     // DHT22? Verander DHT11 na DHT22

void setup() {
  Serial.begin(9600);
  dht.begin();
}

void loop() {
  float temp = dht.readTemperature();
  float vog = dht.readHumidity();
  Serial.print("Temp:");
  Serial.print(temp);
  Serial.print(" Vog:");
  Serial.println(vog);
  delay(2000);
}"""),
    P("alarm", "🚨", t("Kamerdeur-alarm", "Bedroom door alarm"), t("'Bly uit!' Weet wie jou kamer binnegaan.", "'Keep out!' Know who enters your room."),
      "RIE", ["arduino", "kode", "elektronika"], ["myself", "pret"], "beide", "middag", 0, 1,
      t("Bou 'n alarm wat afgaan as jou kamerdeur oopgaan. Dan: maak dit slimmer, sodat jy dit self kan uitskakel met 'n geheime kode.",
        "Build an alarm that goes off when your bedroom door opens. Then make it smarter, so you can switch it off with a secret code."),
      t("Skakelaars en sensors, toestande (aan/uit), en 'n geheime kode programmeer.", "Switches and sensors, states (armed/disarmed), and programming a secret code."),
      [t("Arduino", "Arduino"), t("Magneetskakelaar (reed switch, ± €2) of 'n PIR-sensor", "Magnetic reed switch (± €2) or a PIR sensor"),
       t("Zoemer + rooi LED", "Buzzer + red LED"), t("2 knoppies vir die geheime kode", "2 buttons for the secret code")],
      [S("Bou die alarm met die magneetskakelaar op die deur en laai die kode op.", "Build the alarm with the reed switch on the door and upload the code.",
         "Die magneet sit op die deur, die skakelaar op die kosyn.", "The magnet goes on the door, the switch on the frame."),
       S("Probleem: die alarm gaan ook af as JY inkom. Hoe los jy dit op?", "Problem: the alarm also goes off when YOU come in. How do you solve it?",
         "'n Knoppie om die alarm aan en af te skakel.", "A button to arm and disarm the alarm."),
       S("Maak 'n geheime kode met twee knoppies, bv. links-links-regs.", "Make a secret code with two buttons, e.g. left-left-right.",
         "Hou die gedrukte knoppies in 'n lys by en vergelyk.", "Keep the pressed buttons in a list and compare."),
       S("Gee die indringer 10 sekondes om die kode in te voer voordat die alarm afgaan.", "Give the intruder 10 seconds to enter the code before the alarm sounds.",
         "Gebruik millis() om die tyd te meet.", "Use millis() to measure the time."),
       S("Toets dit op die gesin. Wie kan jou kode kraak?", "Test it on the family. Who can crack your code?",
         "Hoeveel moontlike kodes is daar met 3 drukke?", "How many possible codes are there with 3 presses?")],
      t("Broer/suster: probeer die alarm verbysteek! Pa: help met die deur.", "Brother/sister: try to sneak past the alarm! Dad: help mount it on the door."),
      t("Hou in die geheue by hoeveel keer die deur oopgemaak is terwyl jy weg was.", "Keep count in memory of how many times the door was opened while you were away."),
      t("Magneetskakelaar: een draad na pen 2, ander na GND\nZoemer: + → pen 8, − → GND\nLED: pen 13 (ingeboude LED werk ook)",
        "Reed switch: one wire to pin 2, the other to GND\nBuzzer: + → pin 8, − → GND\nLED: pin 13 (the built-in LED works too)"),
      """const int SKAKELAAR = 2, ZOEMER = 8, LED = 13;

void setup() {
  pinMode(SKAKELAAR, INPUT_PULLUP);   // deur toe (magneet naby) = LOW
  pinMode(ZOEMER, OUTPUT);
  pinMode(LED, OUTPUT);
}

void loop() {
  if (digitalRead(SKAKELAAR) == HIGH) {   // deur oop!
    digitalWrite(LED, HIGH);
    tone(ZOEMER, 1500);
    delay(200);
    tone(ZOEMER, 1000);
    delay(200);
  } else {
    noTone(ZOEMER);
    digitalWrite(LED, LOW);
  }
}"""),
    P("simon", "🎵", t("Simon sê (geheue-speletjie)", "Simon says (memory game)"), t("Onthou die volgorde van ligte en klanke.", "Remember the order of lights and sounds."),
      "IAR", ["arduino", "kode", "elektronika", "3d"], ["pret", "huis"], "senior", "weke", 10, 3,
      t("Bou die klassieke Simon-speletjie: die Arduino wys 'n al hoe langer reeks ligte, jy moet dit naspeel. Ontwerp 'n kas met groot knoppies.",
        "Build the classic Simon game: the Arduino shows an ever longer sequence of lights, you have to repeat it. Design a case with big buttons."),
      t("Lyste (arrays), lusse, funksies, en 'n hele produk ontwerp (elektronika + kas).", "Arrays, loops, functions, and designing a whole product (electronics + case)."),
      [t("Arduino", "Arduino"), t("4 LED's in verskillende kleure + 4 × 220 Ω", "4 LEDs in different colours + 4 × 220 Ω"), t("4 drukknoppies", "4 push buttons"),
       t("Zoemer", "Buzzer"), t("Filament vir 'n kas", "Filament for a case")],
      [S("Bou die stroombaan stap vir stap: eers 1 LED en 1 knoppie, dan al 4.", "Build the circuit step by step: first 1 LED and 1 button, then all 4.",
         "Toets elke LED en knoppie apart voordat jy verder gaan.", "Test each LED and button separately before continuing."),
       S("Laai die kode op en speel. Verstaan jy hoe die lys 'reeks' werk?", "Upload the code and play. Do you understand how the array 'reeks' works?",
         "Elke beurt kom daar een nuwe toevallige kleur by.", "Each turn one new random colour is added."),
       S("Wys die telling (hoeveel reg) op die Serial Monitor en onthou die hoogste telling.", "Show the score (how many right) on the Serial Monitor and keep the high score.",
         "Die lengte van die reeks ná 'n fout is jou telling.", "The length of the sequence after a mistake is your score."),
       S("Maak dit al vinniger hoe langer die reeks word.", "Make it go faster as the sequence gets longer.",
         "Maak die delay korter as 'lengte' groter word.", "Make the delay shorter as 'lengte' grows."),
       S("Ontwerp en druk 'n kas met groot, gekleurde knoppies.", "Design and print a case with big, coloured buttons.",
         "Meet jou knoppies en broodbord voordat jy ontwerp.", "Measure your buttons and breadboard before you design.")],
      t("Pa: help met soldeer as alles in die kas moet. Die gesin: wie kry die hoogste telling?", "Dad: help with soldering when it all goes in the case. The family: who gets the high score?"),
      t("Voeg 'n twee-speler-modus by waar spelers om die beurt 'n kleur byvoeg.", "Add a two-player mode where players take turns adding a colour."),
      t("LED's: pen 8, 9, 10, 11 → elk 220 Ω → LED → GND\nKnoppies: pen 2, 3, 4, 5 → knoppie → GND\nZoemer: + → pen 12, − → GND",
        "LEDs: pin 8, 9, 10, 11 → each 220 Ω → LED → GND\nButtons: pin 2, 3, 4, 5 → button → GND\nBuzzer: + → pin 12, − → GND"),
      """const int LEDS[4] = {8, 9, 10, 11};
const int KNOPPE[4] = {2, 3, 4, 5};
const int TONE[4] = {262, 330, 392, 523};
const int ZOEMER = 12;
int reeks[50];
int lengte = 0;

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(LEDS[i], OUTPUT);
    pinMode(KNOPPE[i], INPUT_PULLUP);
  }
  randomSeed(analogRead(A0));
}

void wys(int i) {
  digitalWrite(LEDS[i], HIGH);
  tone(ZOEMER, TONE[i], 300);
  delay(400);
  digitalWrite(LEDS[i], LOW);
  delay(150);
}

int wagVirKnoppie() {
  while (true) {
    for (int i = 0; i < 4; i++) {
      if (digitalRead(KNOPPE[i]) == LOW) {
        wys(i);
        while (digitalRead(KNOPPE[i]) == LOW) { }   // wag tot losgelaat
        return i;
      }
    }
  }
}

void loop() {
  reeks[lengte] = random(4);
  lengte++;
  delay(600);
  for (int i = 0; i < lengte; i++) wys(reeks[i]);
  for (int i = 0; i < lengte; i++) {
    if (wagVirKnoppie() != reeks[i]) {      // fout!
      tone(ZOEMER, 150, 1000);
      delay(1500);
      lengte = 0;
      return;
    }
  }
  if (lengte >= 50) lengte = 0;
}"""),
    P("musiek", "🎶", t("Lig-instrument (theremin)", "Light instrument (theremin)"), t("Maak musiek deur jou hand oor 'n sensor te beweeg.", "Make music by moving your hand over a sensor."),
      "AIR", ["arduino", "kode", "elektronika"], ["pret", "myself"], "beide", "middag", 0, 1,
      t("Bou 'n musiekinstrument sonder knoppies: hoe nader jou hand aan die ligsensor, hoe hoër of laer die toon. Kan jy 'n bekende liedjie speel?",
        "Build an instrument without buttons: the closer your hand to the light sensor, the higher or lower the note. Can you play a known song?"),
      t("Sensorwaardes omskakel (map), klank en frekwensie, en kreatief speel met kode.", "Converting sensor values (map), sound and frequency, and playing creatively with code."),
      [t("Arduino", "Arduino"), t("LDR + 10 kΩ", "LDR + 10 kΩ"), t("Zoemer of klein luidsprekertjie", "Buzzer or small speaker")],
      [S("Bou dit en speel! Wat gebeur as jy jou hand stadig nader beweeg?", "Build it and play! What happens when you move your hand closer slowly?",
         "Doen dit in 'n kamer met 'n lamp bo die sensor.", "Do it in a room with a lamp above the sensor."),
       S("Probleem: die klank 'gly' tussen note. Hoe maak jy regte note (do-re-mi)?", "Problem: the sound 'slides' between notes. How do you make real notes (do-re-mi)?",
         "Maak 'n lys met frekwensies van note en kies die naaste een.", "Make a list of note frequencies and pick the nearest one."),
       S("Voeg 'n knoppie by om die klank stil te maak (net speel as jy druk).", "Add a button to mute the sound (only play while pressing).",
         "noTone(ZOEMER) maak dit stil.", "noTone(ZOEMER) makes it silent."),
       S("Oefen 'n liedjie en neem 'n video op vir die joernaal.", "Practise a song and record a video for the journal.",
         "Vader Jakob of Twinkle Twinkle is 'n goeie begin.", "Frère Jacques or Twinkle Twinkle is a good start.")],
      t("Ma/suster: help om 'n liedjie te kies en sing saam!", "Mom/sister: help choose a song and sing along!"),
      t("Gebruik die ultrasoniese sensor (HC-SR04) in plaas van die LDR: dan werk dit ook in die donker.", "Use the ultrasonic sensor (HC-SR04) instead of the LDR: then it works in the dark too."),
      t("LDR: 5V → LDR → A0; 10 kΩ van A0 na GND\nZoemer: + → pen 8, − → GND", "LDR: 5V → LDR → A0; 10 kΩ from A0 to GND\nBuzzer: + → pin 8, − → GND"),
      """const int LDR = A0, ZOEMER = 8;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int lig = analogRead(LDR);
  int toon = map(lig, 0, 1023, 200, 2000);   // lig na 'n toonhoogte
  tone(ZOEMER, toon);
  Serial.println(toon);
  delay(10);
}"""),
    P("robotarm", "🦾", t("3D-gedrukte robotarm", "3D-printed robot arm"), t("Beheer 'n arm met draaiknoppe, en tel 'n lekkertjie op.", "Control an arm with knobs, and pick up a sweet."),
      "RIA", ["arduino", "kode", "3d", "elektronika"], ["pret", "myself"], "senior", "weke", 30, 3,
      t("Ontwerp en druk 'n eenvoudige robotarm met 2 of 3 servo's en beheer dit met draaiknoppe (potensiometers). Uitdaging: skuif 'n lekkertjie van een bakkie na 'n ander.",
        "Design and print a simple robot arm with 2 or 3 servos and control it with knobs (potentiometers). Challenge: move a sweet from one bowl to another."),
      t("Meganika (hefbome, gewig), 3D-ontwerp, servo's en analoog-insette: regte ingenieurswerk.", "Mechanics (levers, weight), 3D design, servos and analogue inputs: real engineering."),
      [t("Arduino", "Arduino"), t("2–3 SG90- of MG90S-servo's", "2–3 SG90 or MG90S servos"), t("2–3 potensiometers (10 kΩ)", "2–3 potentiometers (10 kΩ)"),
       t("Ekstra 5 V-kragbron (bv. 4 × AA-batterye) vir die servo's", "Extra 5 V power supply (e.g. 4 × AA batteries) for the servos"),
       t("Filament, klein skroefies, dalk laers (bearings)", "Filament, small screws, maybe bearings")],
      [S("Toets eers een servo met een draaiknop met die begin-kode.", "First test one servo with one knob using the starter code.",
         "As die Arduino herbegin of die servo bewe: die servo's het ekstra krag nodig.", "If the Arduino restarts or the servo jitters: the servos need extra power."),
       S("Teken jou arm op papier: hoe lank is elke deel? Hoeveel gewig kan 'n klein servo dra?", "Sketch your arm on paper: how long is each part? How much weight can a small servo carry?",
         "Hoe langer die arm, hoe swaarder vir die servo (hefboom!).", "The longer the arm, the harder for the servo (lever!)."),
       S("Ontwerp die dele in Tinkercad of Fusion en druk dit.", "Design the parts in Tinkercad or Fusion and print them.",
         "Begin met 'n draaibare voet en een arm. Voeg later 'n tweede gewrig by.", "Start with a rotating base and one arm. Add a second joint later."),
       S("Maak 'n grypertjie (klou) of 'n lepeltjie aan die punt.", "Make a little gripper (claw) or a spoon at the end.",
         "'n Lepeltjie is baie makliker as 'n klou: begin daarmee!", "A spoon is much easier than a claw: start with that!"),
       S("Die uitdaging: skuif 3 lekkertjies binne 1 minuut. Hou 'n kompetisie!", "The challenge: move 3 sweets within 1 minute. Hold a competition!",
         "Film dit vir die joernaal.", "Film it for the journal.")],
      t("Pa: help met die 3D-ontwerp, laers en die kragbron. Dit is 'n saamwerk-projek!", "Dad: help with the 3D design, bearings and power supply. This is a team project!"),
      t("Laat die Arduino 'n beweging onthou en self herhaal (opneem en terugspeel).", "Make the Arduino remember a movement and repeat it (record and play back)."),
      t("Servo 1: sein → pen 9; servo 2: sein → pen 10\nServo's se rooi (+) en bruin (−) na die EKSTRA 5 V-kragbron\nVerbind die GND van die kragbron met die Arduino se GND!\n"
        "Potensiometers: buitenste pootjies na 5V en GND, middelste na A0 en A1",
        "Servo 1: signal → pin 9; servo 2: signal → pin 10\nServos' red (+) and brown (−) to the EXTRA 5 V supply\nConnect the supply's GND to the Arduino's GND!\n"
        "Potentiometers: outer legs to 5V and GND, middle leg to A0 and A1"),
      """#include <Servo.h>

Servo voet, arm;

void setup() {
  voet.attach(9);
  arm.attach(10);
}

void loop() {
  voet.write(map(analogRead(A0), 0, 1023, 0, 180));
  arm.write(map(analogRead(A1), 0, 1023, 0, 180));
  delay(15);
}"""),
    # ================= OTHER =================
    P("3doplossing", "🖨️", t("Los 'n probleem in die huis op met die 3D-drukker", "Solve a problem at home with the 3D printer"),
      t("Soek iets wat irriteer en ontwerp 'n oplossing.", "Find something annoying and design a solution."), "RIA", ["3d", "kode"], ["huis", "myself"], "beide", "naweek", 0, 2,
      t("Soek in die huis na 'n klein probleem (iets val om, 'n kabel lê rond, iets het nie 'n plek nie). Ontwerp, druk en verbeter 'n oplossing totdat dit perfek werk.",
        "Look around the house for a small problem (something falls over, a cable lies around, something has no place). Design, print and improve a solution until it works perfectly."),
      t("Meet, ontwerp in 3D, prototipes maak en verbeter: die ingenieursiklus.", "Measuring, 3D design, making and improving prototypes: the engineering cycle."),
      [t("Skuifpasser of liniaal", "Calipers or ruler"), t("Tinkercad (gratis, in die blaaier)", "Tinkercad (free, in the browser)"), t("Filament", "Filament")],
      [S("Vra elke gesinslid: wat irriteer jou in die huis? Kies een probleem.", "Ask each family member: what annoys you at home? Pick one problem.",
         "Hou dit klein: 'n haak, houer, klem of voetjie.", "Keep it small: a hook, holder, clip or foot."),
       S("Meet alles presies en teken 'n skets met maatlyne.", "Measure everything precisely and draw a sketch with dimensions.",
         "Meet twee keer, druk een keer!", "Measure twice, print once!"),
       S("Ontwerp in Tinkercad en druk 'n eerste weergawe (prototipe).", "Design in Tinkercad and print a first version (prototype).",
         "Druk eers 'n klein toetsstukkie om die pasvorm te kontroleer.", "First print a small test piece to check the fit."),
       S("Toets: wat werk nie? Verbeter en druk weer. Hoeveel weergawes het jy nodig?", "Test: what doesn't work? Improve and print again. How many versions do you need?",
         "Bewaar alle weergawes en neem 'n foto: v1, v2, v3…", "Keep all versions and take a photo: v1, v2, v3…"),
       S("Gee dit vir die persoon met die probleem. Is hy/sy tevrede?", "Give it to the person with the problem. Are they happy?",
         "Vra vir terugvoer, net soos 'n regte ontwerper.", "Ask for feedback, just like a real designer.")],
      t("Pa: verduidelik die drukker en instellings. Die gesin: wees die 'kliënte'.", "Dad: explain the printer and settings. The family: be the 'customers'."),
      t("Laai jou ontwerp op Printables of Thingiverse op sodat ander dit ook kan gebruik.", "Upload your design to Printables or Thingiverse so others can use it too.")),
    P("voelhuis", "🐦", t("Voëlhuisie of insektehotel", "Birdhouse or insect hotel"), t("Bou 'n huis vir diere in die tuin en kyk wie intrek.", "Build a home for animals in the garden and see who moves in."),
      "RIS", ["hout", "natuur"], ["tuin"], "beide", "naweek", 10, 1,
      t("Bou van ou hout 'n voëlhuisie of insektehotel. Ondersoek eers: watter voëls of insekte woon hier, en wat het hulle nodig (grootte van die gat, plek, son)?",
        "Build a birdhouse or insect hotel from scrap wood. First investigate: which birds or insects live here, and what do they need (hole size, location, sun)?"),
      t("Meet en saag, met gereedskap werk, en biologie in jou eie tuin.", "Measuring and sawing, working with tools, and biology in your own garden."),
      [t("Ou planke of 'n kissie", "Old planks or a crate"), t("Skroewe of spykers, saag, boor", "Screws or nails, saw, drill"),
       t("Vir insekte: bamboes, dennebolle, stukkies hout met gaatjies", "For insects: bamboo, pine cones, pieces of wood with holes")],
      [S("Soek uit: watter voëls kom in ons tuin? Hoe groot moet die gat vir hulle wees?", "Find out: which birds visit our garden? How big should the hole be for them?",
         "Vir koolmees (great tit) is 'n gat van ongeveer 32 mm reg.", "For a great tit, a hole of about 32 mm is right."),
       S("Teken 'n plan met al die mates.", "Draw a plan with all the measurements.", "Dink aan 'n skuins dak sodat die reën afloop.", "Think of a sloping roof so the rain runs off."),
       S("Saag en bou dit saam met Pa of Ma.", "Saw and build it together with Dad or Mom.", "Boor eers klein gaatjies voor die skroewe, dan bars die hout nie.", "Pre-drill small holes for the screws so the wood doesn't split."),
       S("Kies die beste plek: hoe hoog, watter kant (nie in die volle middagson nie)?", "Choose the best spot: how high, which side (not in full midday sun)?",
         "'n Oos-kant is dikwels goed.", "An east-facing side is often good."),
       S("Hou in jou joernaal by wie besoek of intrek. Neem foto's!", "Keep track in your journal of who visits or moves in. Take photos!",
         "Dit kan 'n paar weke neem: geduld!", "It can take a few weeks: patience!")],
      t("Pa: help met saag en boor. Jessica: versier dit (met verf wat veilig is vir diere).", "Dad: help with sawing and drilling. Jessica: decorate it (with animal-safe paint)."),
      t("Sit 'n klein kamera (bv. 'n ou foon of 'n Raspberry Pi-kamera) by die huisie.", "Put a small camera (e.g. an old phone or a Raspberry Pi camera) by the house.")),
    P("stopmotion", "🎬", t("Stop-motion-film", "Stop-motion film"), t("Laat LEGO, klei of speelgoed 'lewe' in 'n eie fliek.", "Make LEGO, clay or toys 'come alive' in your own film."),
      "AES", ["papier", "kode"], ["pret", "huis"], "beide", "weke", 0, 2,
      t("Maak 'n kort stop-motion-film van 30–60 sekondes met 'n storie, karakters en klank. Wys dit op 'n gesins-fliekaand.",
        "Make a short 30–60 second stop-motion film with a story, characters and sound. Show it at a family movie night."),
      t("'n Storie beplan (storiebord), geduld, foto- en videoredigering.", "Planning a story (storyboard), patience, photo and video editing."),
      [t("'n Foon of tablet + gratis app (bv. Stop Motion Studio)", "A phone or tablet + free app (e.g. Stop Motion Studio)"),
       t("LEGO, klei of speelgoed", "LEGO, clay or toys"), t("'n Statief of 'n stapel boeke", "A tripod or a pile of books")],
      [S("Skryf 'n kort storie: begin, probleem, oplossing.", "Write a short story: beginning, problem, solution.", "Hou dit kort: een idee is genoeg.", "Keep it short: one idea is enough."),
       S("Teken 'n storiebord: 6 tot 10 tekeninge van die belangrikste oomblikke.", "Draw a storyboard: 6 to 10 drawings of the key moments.",
         "Elke blokkie is een toneel.", "Each box is one scene."),
       S("Bou die stel en karakters. Hoe verhoed jy dat die kamera beweeg?", "Build the set and characters. How do you stop the camera from moving?",
         "Plak die statief of foon vas met kleefband.", "Tape the tripod or phone down."),
       S("Fotografeer: klein bewegings, baie foto's (12 foto's = 1 sekonde).", "Shoot: tiny movements, lots of photos (12 photos = 1 second).",
         "'n Film van 30 sekondes is ongeveer 360 foto's!", "A 30-second film is about 360 photos!"),
       S("Voeg klank, musiek en titels by en hou 'n première!", "Add sound, music and titles and hold a premiere!",
         "Gebruik jou eie stem vir die karakters.", "Use your own voice for the characters.")],
      t("Broer en suster saam: een is die regisseur, die ander die kameraman. Ruil dan om!", "Brother and sister together: one directs, the other is the camera person. Then swap!"),
      t("Maak 'n tweede film in 'n ander styl: klei, papier-uitknipsels of jou eie tekeninge.", "Make a second film in a different style: clay, paper cut-outs or your own drawings.")),
    P("bordspel", "🎲", t("Ontwerp 'n bordspel", "Design a board game"), t("Jou eie spel, reëls en speelstukke.", "Your own game, rules and pieces."),
      "AEI", ["papier", "3d"], ["pret", "huis"], "beide", "weke", 0, 2,
      t("Ontwerp 'n bordspel wat die hele gesin lekker vind. Die moeilikheid: dit moet regverdig wees en nie te maklik of te lank nie.",
        "Design a board game the whole family enjoys. The hard part: it must be fair and not too easy or too long."),
      t("Reëls ontwerp, toets met spelers, kans en strategie, en verbeter op grond van terugvoer.", "Designing rules, testing with players, chance and strategy, and improving based on feedback."),
      [t("Karton, papier, kleurpotlode", "Cardboard, paper, colour pencils"), t("Dobbelstene of 'n spinner", "Dice or a spinner"), t("Speelstukke (gedruk of klei)", "Pieces (printed or clay)")],
      [S("Kies 'n tema en 'n doel: hoe wen jy?", "Choose a theme and a goal: how do you win?", "Bv. 'n kat wat by die huis moet kom, of 'n reis deur Europa.", "E.g. a cat getting home, or a trip through Europe."),
       S("Skryf die reëls op een bladsy.", "Write the rules on one page.", "As die reëls langer as een bladsy is, is dit te ingewikkeld.", "If the rules are longer than one page, it's too complicated."),
       S("Maak 'n vinnige proefweergawe van papier en speel dit 3 keer.", "Make a quick paper test version and play it 3 times.",
         "Hou by: hoe lank duur dit? Wen altyd dieselfde persoon?", "Note: how long does it take? Does the same person always win?"),
       S("Verbeter die reëls. Voeg kanskaarte of 'n slim reël by.", "Improve the rules. Add chance cards or a clever rule.",
         "Elke speler moet tot die einde 'n kans hê om te wen.", "Every player should have a chance to win until the end."),
       S("Maak die finale weergawe mooi: bord, kaarte en 3D-gedrukte stukke.", "Make the final version beautiful: board, cards and 3D-printed pieces.",
         "Gee jou spel 'n naam en 'n boks!", "Give your game a name and a box!")],
      t("Die hele gesin: wees die toetsspelers en gee eerlike terugvoer.", "The whole family: be the test players and give honest feedback."),
      t("Maak 'n weergawe wat Ma help om Nederlands of Afrikaans te oefen.", "Make a version that helps Mom practise Dutch or Afrikaans.")),
    P("besigheid", "💶", t("Mini-besigheid", "Mini business"), t("Maak iets, bereken die prys, verkoop dit en tel jou wins.", "Make something, set the price, sell it and count your profit."),
      "EAC", ["3d", "papier", "hout"], ["geld"], "beide", "weke", 10, 2,
      t("Begin 'n klein besigheid: maak iets (sleutelhangers, geverfde klippe, plantpotte, koekies) en verkoop dit aan familie, bure of op 'n mark. Maak jy wins?",
        "Start a small business: make something (keyrings, painted stones, plant pots, cookies) and sell it to family, neighbours or at a market. Do you make a profit?"),
      t("Kosprys en verkoopprys bereken, bemarking, met mense praat, en geld bybly.", "Calculating cost and selling price, marketing, talking to people, and keeping track of money."),
      [t("Materiaal vir jou produk", "Materials for your product"), t("'n Notaboek of sigblad vir die geld", "A notebook or spreadsheet for the money")],
      [S("Wat kan jy maak wat mense wil hê? Vra 5 mense.", "What can you make that people want? Ask 5 people.", "Kyk wat jy al goed kan doen.", "Look at what you're already good at."),
       S("Bereken die koste van een produk (materiaal, filament, verf).", "Calculate the cost of one product (materials, filament, paint).",
         "Filament kos ongeveer €20 per kilogram: weeg jou produk!", "Filament costs about €20 per kilogram: weigh your product!"),
       S("Kies 'n verkoopprys. Hoeveel wins maak jy per stuk?", "Choose a selling price. How much profit per item?", "Wins = verkoopprys − koste.", "Profit = selling price − cost."),
       S("Maak 'n plakkaat of 'n boodskap om dit te adverteer.", "Make a poster or message to advertise it.", "Wat maak jou produk spesiaal?", "What makes your product special?"),
       S("Verkoop! Hou alles by en bereken aan die einde jou totale wins.", "Sell! Keep track of everything and calculate your total profit at the end.",
         "Wat sou jy volgende keer anders doen?", "What would you do differently next time?")],
      t("Pa/Ma: help met die eerste aankope (soos 'n bank wat 'n lening gee 😉).", "Dad/Mom: help with the first purchases (like a bank giving a loan 😉)."),
      t("Skenk 'n deel van die wins aan 'n goeie doel, bv. die diereasiel.", "Donate part of the profit to a good cause, e.g. the animal shelter.")),
    P("groente", "🥕", t("Groentetuin-plan", "Vegetable garden plan"), t("Beplan, plant en oes jou eie groente.", "Plan, plant and harvest your own vegetables."),
      "RCI", ["natuur"], ["tuin", "huis"], "beide", "weke", 10, 1,
      t("Beplan 'n groentetuin (of 'n bak op die balkon): wat kan wanneer geplant word, hoeveel plek het elke plant nodig, en hoeveel kan ons oes?",
        "Plan a vegetable garden (or a tub on the balcony): what can be planted when, how much space does each plant need, and how much can we harvest?"),
      t("Beplan op 'n kalender, meet en skaal, biologie, en data bybly.", "Planning on a calendar, measuring and scale, biology, and keeping data."),
      [t("Saad (± €2 per pakkie)", "Seeds (± €2 per packet)"), t("'n Stukkie tuin of potte", "A bit of garden or pots"), t("Potgrond", "Potting soil")],
      [S("Kies 4 tot 6 groente wat die gesin graag eet en wat hier goed groei.", "Choose 4 to 6 vegetables the family likes that grow well here.",
         "Maklik vir beginners: radyse, slaai, boontjies, tamaties, courgette.", "Easy for beginners: radishes, lettuce, beans, tomatoes, courgette."),
       S("Maak 'n saaikalender: wanneer saai, wanneer oes?", "Make a sowing calendar: when to sow, when to harvest?", "Die agterkant van die saadpakkie sê dit.", "The back of the seed packet tells you."),
       S("Teken die tuin op skaal op ruitjiespapier.", "Draw the garden to scale on squared paper.", "1 ruitjie = 10 cm. Hoeveel plek het elke plant nodig?", "1 square = 10 cm. How much space does each plant need?"),
       S("Plant en hou 'n logboek: water, groei (meet in cm), probleme.", "Plant and keep a log: water, growth (measure in cm), problems.", "Neem elke week 'n foto van dieselfde plek.", "Take a photo of the same spot every week."),
       S("Oes en kook iets saam met jou groente!", "Harvest and cook something together with your vegetables!", "Hoeveel gram het jy geoes?", "How many grams did you harvest?")],
      t("Ma: kook saam met die oes. Pa: help om die bedding te maak.", "Mom: cook with the harvest. Dad: help make the bed."),
      t("Kombineer met die Arduino-plant-alarm!", "Combine with the Arduino plant alarm!")),
    P("uitdaging", "🥚", t("Ingenieurs-uitdagings (eierval, spaghettitoring, brug)", "Engineering challenges (egg drop, spaghetti tower, bridge)"),
      t("Kort uitdagings vir een middag, saam met die gesin.", "Short challenges for one afternoon, with the family."), "RIE", ["papier"], ["pret"], "beide", "middag", 0, 1,
      t("Kies 'n uitdaging en kompeteer teen die gesin: (1) 'n Eier val van 2 meter sonder om te breek. (2) Die hoogste toring van 20 stukkies spaghetti en 1 malvalekker. "
        "(3) 'n Papierbrug tussen twee stoele wat die meeste muntstukke dra.",
        "Pick a challenge and compete against the family: (1) An egg falls 2 metres without breaking. (2) The tallest tower from 20 sticks of spaghetti and 1 marshmallow. "
        "(3) A paper bridge between two chairs that holds the most coins."),
      t("Sterk vorms (driehoeke!), skokdemping, en die ingenieursiklus: probeer, faal, verbeter.", "Strong shapes (triangles!), shock absorption, and the engineering cycle: try, fail, improve."),
      [t("Eiers, papier, kleefband, strooitjies", "Eggs, paper, tape, straws"), t("Spaghetti en malvalekkers", "Spaghetti and marshmallows"), t("Papier en muntstukke", "Paper and coins")],
      [S("Spreek die reëls af: hoeveel materiaal, hoeveel tyd (bv. 20 minute)?", "Agree the rules: how much material, how much time (e.g. 20 minutes)?",
         "Almal kry presies dieselfde materiaal.", "Everyone gets exactly the same materials."),
       S("Dink eers 5 minute en teken 'n plan voordat jy begin bou.", "Think for 5 minutes and sketch a plan before you start building.", "Driehoeke is baie sterker as vierkante.", "Triangles are much stronger than squares."),
       S("Bou en toets. Wat het gebreek of omgeval? Hoekom?", "Build and test. What broke or fell over? Why?", "Elke mislukking is inligting!", "Every failure is information!"),
       S("Rondte 2: verbeter jou ontwerp met wat jy geleer het.", "Round 2: improve your design with what you learned.", "Kyk ook na die ander s'n: wat het hulle slim gedoen?", "Look at the others too: what did they do cleverly?")],
      t("Die hele gesin doen mee: Pa en Ma teen JP en Jessica!", "The whole family joins in: Dad and Mom against JP and Jessica!"),
      t("Volgende keer: 'n ballonmotor of 'n knikkerbaan teen die muur.", "Next time: a balloon car or a marble run on the wall.")),
    P("onderwys", "👩‍🏫", t("Leer iemand iets", "Teach someone something"), t("Word vir 'n paar weke die onderwyser.", "Become the teacher for a few weeks."),
      "SAE", ["papier", "kode"], ["huis"], "beide", "weke", 0, 2,
      t("Kies iets wat jy goed kan doen en leer dit aan iemand in die gesin: bv. JP leer Jessica programmeer in Scratch, of Jessica leer Ma Afrikaanse woorde. Hoe weet jy of hulle dit regtig geleer het?",
        "Pick something you're good at and teach it to someone in the family: e.g. JP teaches Jessica to code in Scratch, or Jessica teaches Mom Afrikaans words. How do you know they really learned it?"),
      t("Verduidelik, beplan, geduld en toets of iemand iets verstaan.", "Explaining, planning, patience and checking whether someone understands."),
      [t("Wat jy nodig het vir jou onderwerp", "Whatever your topic needs"), t("Papier of 'n skyfiepakket", "Paper or a slide deck")],
      [S("Kies jou 'leerling' en wat jy gaan leer. Wat kan hulle aan die einde doen?", "Choose your 'student' and what you'll teach. What can they do at the end?",
         "Maak 'n duidelike doel: 'Aan die einde kan Jessica self 'n speletjie in Scratch maak.'", "Make a clear goal: 'At the end Jessica can make her own game in Scratch.'"),
       S("Beplan 3 kort lesse van 20 minute.", "Plan 3 short lessons of 20 minutes.", "Elke les: verduidelik, wys, laat hulle self doen.", "Each lesson: explain, show, let them do it themselves."),
       S("Gee die lesse. Wat was moeilik vir jou leerling?", "Give the lessons. What was hard for your student?", "Moenie dit self vir hulle doen nie!", "Don't do it for them!"),
       S("Maak 'n klein toets of uitdaging om te sien of hulle dit kan.", "Make a small test or challenge to see if they can do it.", "Kan hulle dit sonder jou hulp doen?", "Can they do it without your help?"),
       S("Vra vir terugvoer: wat het jy goed gedoen as onderwyser?", "Ask for feedback: what did you do well as a teacher?", "Skryf dit in jou joernaal.", "Write it in your journal.")],
      t("Die leerling: wees eerlik as iets nie duidelik is nie!", "The student: be honest when something isn't clear!"),
      t("Maak 'n video-les sodat ander dit ook kan leer.", "Make a video lesson so others can learn it too.")),
    P("katpuzzel", "🧩", t("Kos-puzzel vir die katte", "Food puzzle for the cats"), t("Laat die katte vir hul kossies werk, sonder elektronika.", "Make the cats work for their treats, without electronics."),
      "RIA", ["papier", "3d", "hout"], ["katte"], "beide", "middag", 0, 1,
      t("Bou 'n speelding waarin die katte hul kossies moet 'uitwerk' (bv. van wc-rolletjies, 'n eierdoos of 3D-gedruk). Watter ontwerp vind hulle die lekkerste, en hoe lank neem dit?",
        "Build a toy where the cats have to 'work out' their treats (e.g. from toilet rolls, an egg box or 3D-printed). Which design do they like best, and how long does it take?"),
      t("Ontwerp vir 'n 'gebruiker' (die kat!), eksperimenteer en meet.", "Designing for a 'user' (the cat!), experimenting and measuring."),
      [t("Wc-rolletjies, 'n eierdoos of skoenboks", "Toilet rolls, an egg box or shoebox"), t("Katkossies (treats)", "Cat treats")],
      [S("Kyk hoe jou katte speel: met pote, neus, of slaan hulle dinge om?", "Watch how your cats play: with paws, nose, or do they knock things over?", "Skryf dit neer.", "Write it down."),
       S("Bou 2 verskillende ontwerpe.", "Build 2 different designs.", "Bv. gaatjies in 'n boks, of rolletjies in 'n piramide.", "E.g. holes in a box, or rolls in a pyramid."),
       S("Toets: hoe lank neem dit elke kat om die kossies uit te kry?", "Test: how long does each cat take to get the treats out?", "Gebruik 'n stophorlosie.", "Use a stopwatch."),
       S("Maak die beste ontwerp moeiliker of lekkerder.", "Make the best design harder or more fun.", "Moenie te moeilik nie, anders gee die kat op!", "Not too hard, or the cat gives up!")],
      t("Jessica en JP: wie se ontwerp wen by die katte?", "Jessica and JP: whose design wins with the cats?"),
      t("Ontwerp 'n 3D-gedrukte weergawe wat in die vaatwasser kan.", "Design a 3D-printed version that is dishwasher-safe.")),
    P("scratch", "🕹️", t("Maak jou eie speletjie", "Make your own game"), t("In Scratch (Jessica) of Python (JP).", "In Scratch (Jessica) or Python (JP)."),
      "IAR", ["kode"], ["pret", "myself"], "beide", "weke", 0, 2,
      t("Maak 'n speletjie wat iemand anders kan speel en lekker vind: met 'n doel, punte en minstens 2 vlakke.",
        "Make a game that someone else can play and enjoy: with a goal, points and at least 2 levels."),
      t("Programmeer (lusse, as-dan, veranderlikes), ontwerp en toets met spelers.", "Programming (loops, if-then, variables), design and testing with players."),
      [t("'n Rekenaar", "A computer"), t("Scratch (scratch.mit.edu, gratis) of Python", "Scratch (scratch.mit.edu, free) or Python")],
      [S("Teken jou speletjie eers op papier: wat is die doel? Wat is die hindernisse?", "Draw your game on paper first: what's the goal? What are the obstacles?",
         "Hou dit eenvoudig: 'n kat wat visse vang en honde ontwyk.", "Keep it simple: a cat that catches fish and avoids dogs."),
       S("Laat die karakter met die pyltjies beweeg.", "Make the character move with the arrow keys.", "In Scratch: 'wanneer pyltjie regs gedruk word'.", "In Scratch: 'when right arrow key pressed'."),
       S("Voeg punte en 'n einde (wen of verloor) by.", "Add points and an ending (win or lose).", "Gebruik 'n veranderlike 'punte'.", "Use a variable 'score'."),
       S("Laat iemand anders speel sonder om te help. Waar sukkel hulle?", "Let someone else play without helping. Where do they struggle?",
         "Kyk net, moenie praat nie!", "Just watch, don't talk!"),
       S("Verbeter en voeg 'n tweede vlak by.", "Improve it and add a second level.", "Maak vlak 2 net 'n bietjie moeiliker.", "Make level 2 just a bit harder.")],
      t("JP kan Jessica help, of andersom: wie het die beste idee?", "JP can help Jessica, or the other way around: who has the best idea?"),
      t("Koppel jou speletjie aan 'n Arduino-knoppie as beheerder (Arduino Leonardo kan soos 'n sleutelbord werk).",
        "Connect your game to an Arduino button as a controller (an Arduino Leonardo can act as a keyboard).")),
]
