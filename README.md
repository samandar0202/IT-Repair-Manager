# IT-Repair Manager v2 — Multi-language Enterprise Edition

## Project Structure

```
IT-Repair-Manager-v2/
├── app.py
├── requirements.txt
├── repairs_v2.db          ← auto-created on first run
└── templates/
    ├── base.html          ← sidebar, language switcher, FontAwesome
    ├── index.html         ← dashboard with stats, search, full table
    ├── add_repair.html    ← create + edit form (shared template)
    └── view_repair.html   ← detail view
```

## Quick Start

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
# → open http://127.0.0.1:5000
```

---

## How the Translation System Works (Interview Answer)

**Pattern**: Dictionary-based i18n with Flask session + context_processor

### The three moving parts

**1. The Dictionary (`TRANSLATIONS`)**
All translated strings live in one Python nested dict:
```python
TRANSLATIONS["de"]["btn_save"] = "Änderungen speichern"
TRANSLATIONS["en"]["btn_save"] = "Save Changes"
TRANSLATIONS["ky"]["btn_save"] = "Сактоо"
```
No external files, no compilation step — easy to read, diff, and extend.

**2. Language Selection (`@app.before_request`)**
```python
@app.before_request
def set_language():
    lang = request.args.get("lang")          # e.g. ?lang=de
    if lang and lang in SUPPORTED_LANGS:
        session["lang"] = lang               # stored in signed cookie
```
Flask calls `before_request` hooks before *every* request.
The user clicks a language pill → `?lang=ky` appended to the URL →
the code stores `"ky"` in the session cookie → all future requests
use Kyrgyz without needing `?lang=ky` in the URL again.

**3. Template Injection (`@app.context_processor`)**
```python
@app.context_processor
def inject_translations():
    lang = session.get("lang", "de")
    return dict(t=TRANSLATIONS[lang], current_lang=lang, ...)
```
`context_processor` merges its return dict into the Jinja2 context
before every `render_template()` call — automatically, globally.
Templates just write `{{ t.btn_save }}` with no imports needed.

### Trade-offs vs Flask-Babel
| | This approach | Flask-Babel |
|---|---|---|
| Setup | Zero extra deps | pip + pybabel CLI |
| Plural forms | Manual | Built-in |
| Date/number formatting | Manual | Locale-aware |
| Best for | 2–4 languages, small teams | 5+ languages, production |

---

## New Fields (v2)

| Field | Type | Description |
|---|---|---|
| `device_type` | String | Smartphone / Laptop / Tablet / Other |
| `price` | Float | Repair price in € |

## Languages
- 🇩🇪 Deutsch (default)
- 🇬🇧 English
- 🇰🇬 Кыргызча
