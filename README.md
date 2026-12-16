# Oefenen

A small, self-hosted learning platform for the family: **one login, one start page, several subjects**.
It's pure Python with **no dependencies** and uses SQLite for storage, with natural speech through Piper (local) or Azure.

| Subject | For | What |
|---|---|---|
| 🇫🇷 French | Dutch-speaking pupils | être, avoir, -er verbs: quiz, spelling levels, listening/dictation, speed round |
| 🇳🇱 Dutch | beginners (A1–A2), all in Dutch | 📘 8 sentence-building lessons (explained in English, colour-coded), words with pictures (de/het), verbs in 3 tenses, word order, listening |
| 🗣️ Spreken A1 | Dutch learners | speaking-test practice: 36 examiner questions (je and u form) with personal example answers from 'Over mij', record in the browser, Gemini gives A1 feedback (transcript, score, tips, pronunciation, improved sentence, Ukrainian translation), shadowing with pronunciation score, 8-question mock test. Recordings are not stored. Settings: `GEMINI_FEEDBACK_LIMIT` (default 200/day), `GEMINI_FEEDBACK_MODEL` |
| 👗 TaalCompleet A1 · Thema 6 | Dutch learners, all in Dutch | practice for the test of theme 6 'De kleren': 10 explanation cards, word list (de/het, plural, 🔊, optional Ukrainian), words, de/het, spelling, listening, willen, welk/welke, in the shop, telling time, big numbers, reading, sentence building, writing with example and checklist, practice test with a grade |
| 🇺🇦 Ukrainian | the whole family, menus in English or Dutch | the 33 Cyrillic letters in 3 groups (with chart), 106 words with pictures, family phrases, listening, on-screen Cyrillic keyboard, Latin letters on/off |
| 🗺️ Topography Europe | groep 7/8, in Dutch | the 45 countries of the school worksheet *Landen in Europa [1]* with the same numbers: find on the map, name it, find the number, type it, practice test with a grade |
| 🏠 House SA admin | private: admins + `HUIS_USERS` | upload the City of Tshwane PDF → read automatically (pdftotext) → split Flat/House (waste 50/50, water and sanitation per person) → payments and outstanding per part → spreadsheet in the same layout as the family's Google Sheet → e-mail text for the agent → bank-statement upload finds the agent's payments → optional: watches the mailbox for Tshwane e-mails, imports the invoice, puts a ready draft (with PDF + spreadsheet) in Gmail and posts to Telegram via a Home Assistant webhook (`HUIS_IMAP_*`, `HUIS_DRAFT_*`, `HUIS_NOTIFY_URL`). Personal data only in the database |
| 🛠️ Projekte | children, Afrikaans with English | 5 quick questions (+ the Ontdek profile) → ranked list of 21 make/do projects (11 Arduino with wiring and starter code that compiles; 3D printing, wood, nature, film, games, mini business); each project is a challenge with guiding steps and hints, family roles, extra challenge, and a journal with photos; parents see progress under Leerlingen |
| 🧭 Ontdek jouself | children (junior 8–11 / senior 12+), Afrikaans with English | get to know yourself: 60 (junior 36) interest statements (RIASEC/Holland), indicative puzzles in 5 areas (language, numbers, logic, spatial, technical) with self-rating, values, work style; profile + 15 matching careers out of 47 with Dutch titles and NL school routes (vmbo/havo/vwo → mbo/hbo/wo); can be redone every year. Not a validated psychological test |
| 🌊 Geography: Oceans | year 2 (HMB), in Dutch | theme "Oceanen" WQ1–WQ6: 82 terms (choose/type), 146 test questions at RTTI level R/T1/T2/I, put processes in order, oceans/gyres/Europe on the map, practice test with a grade and countdown to the test. Content in `app/modules/aardrijkskunde/content.py`; maps built with `tools/build_ak_maps.py` |

The map is generated from [Natural Earth](https://www.naturalearthdata.com) (public domain) with `tools/build_map.py`.


## Roles
| Role | Can do |
|---|---|
| 🎒 Student | Practise and see their own scores |
| 👩‍🏫 Teacher / parent | See the progress of all students per subject, export CSV |
| 🔑 Administrator | Also add accounts, change roles, reset passwords |

Passwords need 10+ characters with a lowercase letter, a capital letter, a digit and a special character. New and reset
passwords are temporary and must be changed at the first login. Each user picks English or Dutch under **Settings**.

## Install

**Into an existing LXC** (e.g. container 108 that runs the old frans-/nederlands-oefenen apps). Run on the Proxmox host:
```bash
pct exec 108 -- bash -c "git clone -q https://github.com/attie707/oefenen /opt/oefenen && bash /opt/oefenen/deploy/setup.sh"
```
The first run imports all accounts and scores from the old apps, copies their sound files and switches the old
apps off. Their data stays untouched in `/var/lib/frans-oefenen` and `/var/lib/nederlands-oefenen`.

**New LXC from scratch** (Proxmox host shell):
```bash
bash -c "$(curl -fsSL https://raw.githubusercontent.com/attie707/oefenen/main/proxmox-lxc.sh)"
```

The platform runs on port **8080**. Point Nginx Proxy Manager or the Cloudflare Tunnel to `http://<container-ip>:8080`.

| Task | Command (Proxmox host) |
|---|---|
| Update | `pct exec 108 -- update` |
| Backup | `pct exec 108 -- backup` |
| Logs | `pct exec 108 -- journalctl -u oefenen -f` |

## Settings (`/etc/oefenen-tts.env` inside the container, then `update`)
- https is detected automatically (via the `X-Forwarded-Proto` header from Nginx Proxy Manager or Cloudflare)
- `GEMINI_API_KEY=...` for the most natural voices (Google Gemini TTS, all languages). Needs a project with billing
  linked (the free tier allows only a handful of requests a day); all sounds together cost about €1–2 once, since
  every sound is saved. Optional: `GEMINI_TTS_VOICE` (default Kore), `GEMINI_TTS_MODEL`, `GEMINI_DAILY_LIMIT` (max sounds per day, default 600),
  `GEMINI_PREWARM=0` (only make a sound when someone taps 🔊).
- `AZURE_TTS_KEY=...` and `AZURE_TTS_REGION=westeurope` as an alternative
- Order: Gemini → Azure → Piper (local) → the browser's own voice; if one fails, the next is used

## Log in with Google (Cloudflare Access)
Put Cloudflare Access (Zero Trust, free up to 50 users) with Google as login method in front of the public hostname,
then add to `/etc/oefenen-tts.env` and run `update`:
```
CF_ACCESS_TEAM=yourteam.cloudflareaccess.com
CF_ACCESS_AUD=<Application Audience (AUD) Tag>
```
Link each account to its Google address under **Admin → E-mail**. The app verifies Cloudflare's signed token
(RS256, audience, issuer, expiry) before it trusts the address. Password login keeps working on the local address.

## Adding a subject
Create `app/modules/<name>/__init__.py` (with `KEY`, `ICON`, `TITLE`, `DESC`, TTS voice, `MODE_NAMES`, `phrases()` and
`handle(action, ctx)`), add the page in `app/static/<name>/`, and list the module in `app/modules/__init__.py`.
