"""Gemini listens to a recording and gives A1-level feedback as JSON.
Settings (in /etc/oefenen-tts.env): GEMINI_API_KEY (already there), optional GEMINI_FEEDBACK_MODEL, GEMINI_FEEDBACK_LIMIT (per day, default 200)."""
import json
import os
import threading
import time
import urllib.error
import urllib.request

BASE = os.environ.get("GEMINI_BASE", "https://generativelanguage.googleapis.com/v1beta")
LIMIT = int(os.environ.get("GEMINI_FEEDBACK_LIMIT", "200") or 0)
MODELS = [m for m in [os.environ.get("GEMINI_FEEDBACK_MODEL", "").strip(), "gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.6-flash",
                      "gemini-3.5-flash", "gemini-2.5-flash"] if m]
_day = {"date": "", "n": 0}
_lock = threading.Lock()
_bad_models = set()


class FeedbackError(Exception):
    pass


def _count():
    today = time.strftime("%Y-%m-%d")
    with _lock:
        if _day["date"] != today:
            _day.update(date=today, n=0)
        if LIMIT and _day["n"] >= LIMIT:
            return False
        _day["n"] += 1
        return True


TIPS_SCHEMA = {"type": "ARRAY", "items": {"type": "STRING"}}
SCHEMA_ANSWER = {
    "type": "OBJECT",
    "properties": {
        "transcriptie": {"type": "STRING"},
        "verstaanbaar": {"type": "INTEGER"},
        "past_bij_vraag": {"type": "BOOLEAN"},
        "score": {"type": "INTEGER"},
        "goed": TIPS_SCHEMA,
        "verbeter": TIPS_SCHEMA,
        "uitspraak": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {"woord": {"type": "STRING"}, "tip": {"type": "STRING"}},
                                                  "required": ["woord", "tip"]}},
        "beter": {"type": "STRING"},
        "uk": {"type": "STRING"},
    },
    "required": ["transcriptie", "verstaanbaar", "past_bij_vraag", "score", "goed", "verbeter", "uitspraak", "beter", "uk"],
}
SCHEMA_SHADOW = {
    "type": "OBJECT",
    "properties": {
        "transcriptie": {"type": "STRING"},
        "score": {"type": "INTEGER"},
        "uitspraak": SCHEMA_ANSWER["properties"]["uitspraak"],
        "tip": {"type": "STRING"},
        "uk": {"type": "STRING"},
    },
    "required": ["transcriptie", "score", "uitspraak", "tip", "uk"],
}

STYLE = ("Je bent een vriendelijke, bemoedigende docent Nederlands. De leerling is een volwassen vrouw, moedertaal Oekraïens, niveau A1 "
         "(cursus TaalCompleet A1). Ze oefent voor een mondelinge toets. Schrijf al je feedback in heel eenvoudig Nederlands (A1-A2): korte zinnen, "
         "makkelijke woorden. Wees eerlijk maar positief. Een kleine fout die het begrip niet hindert is minder belangrijk dan woordvolgorde, "
         "het werkwoord en verstaanbaarheid. Typische moeilijke klanken voor Oekraïense sprekers: ui, eu, ij/ei, g/ch, h, lange klinkers (aa, ee, oo).")


def _ask(prompt, audio_b64, mime, schema):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise FeedbackError("Er is geen Gemini-sleutel ingesteld (GEMINI_API_KEY).")
    if not _count():
        raise FeedbackError(f"De limiet van {LIMIT} keer feedback per dag is bereikt. Morgen weer!")
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}, {"inline_data": {"mime_type": mime, "data": audio_b64}}]}],
            "generationConfig": {"responseMimeType": "application/json", "responseSchema": schema, "temperature": 0.3}}
    last = None
    for model in MODELS:
        if model in _bad_models:
            continue
        req = urllib.request.Request(f"{BASE}/models/{model}:generateContent", data=json.dumps(body).encode(), method="POST",
                                     headers={"x-goog-api-key": key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read())
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:300]
            if e.code == 404:
                _bad_models.add(model)
                last = f"{model}: niet beschikbaar"
                continue
            if e.code == 429:
                raise FeedbackError("Gemini is even te druk of de limiet is bereikt. Probeer het over een paar minuten opnieuw.")
            if e.code in (401, 403):
                raise FeedbackError("De Gemini-sleutel werkt niet (401/403).")
            last = f"{model}: HTTP {e.code} {msg}"
            continue
        except Exception as e:  # noqa
            last = f"{model}: {e}"
            continue
        try:
            text = "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])
            out = json.loads(text)
            out["_model"] = model
            return out
        except Exception:  # noqa
            last = f"{model}: onverwacht antwoord"
            continue
    print(f"Spreken feedback failed: {last}", flush=True)
    raise FeedbackError("Feedback lukt nu niet. Probeer het later opnieuw.")


def feedback_answer(question, example, audio_b64, mime, keywords):
    prompt = (f"{STYLE}\n\nDe docent stelde deze vraag (gesproken): \"{question}\"\n"
              f"Een voorbeeld van een goed antwoord: \"{example}\" (haar eigen antwoord mag anders zijn; dat is goed).\n"
              f"Belangrijke woorden: {', '.join(keywords) or '-'}.\n\n"
              "Luister naar haar opname en geef JSON:\n"
              "- transcriptie: precies wat ze zegt (ook fouten; leeg als je niets hoort)\n"
              "- verstaanbaar: 1-5 (5 = een Nederlander begrijpt alles meteen)\n"
              "- past_bij_vraag: geeft ze antwoord op de vraag?\n"
              "- score: 1-10 voor een A1-toets (inhoud, zinsbouw, uitspraak samen)\n"
              "- goed: 1-2 dingen die goed gingen\n"
              "- verbeter: maximaal 3 korte, concrete tips (grammatica of woordvolgorde), alleen als nodig\n"
              "- uitspraak: maximaal 3 woorden die ze beter kan uitspreken, met een korte tip per woord (leeg als het goed was)\n"
              "- beter: haar eigen antwoord, gecorrigeerd en natuurlijk, op A1-niveau (1-4 korte zinnen)\n"
              "- uk: een korte vertaling van de tips (goed, verbeter, uitspraak) in het Oekraïens")
    return _ask(prompt, audio_b64, mime, SCHEMA_ANSWER)


def feedback_shadow(sentence, audio_b64, mime):
    prompt = (f"{STYLE}\n\nZe zegt deze zin na: \"{sentence}\"\n\n"
              "Luister naar de uitspraak en geef JSON:\n"
              "- transcriptie: wat je hoort\n"
              "- score: 1-10 voor de uitspraak en het ritme (10 = als een Nederlander)\n"
              "- uitspraak: maximaal 3 woorden die beter kunnen, met een korte tip (leeg als het goed was)\n"
              "- tip: één korte algemene tip of een compliment\n"
              "- uk: vertaling van de tips in het Oekraïens")
    return _ask(prompt, audio_b64, mime, SCHEMA_SHADOW)
