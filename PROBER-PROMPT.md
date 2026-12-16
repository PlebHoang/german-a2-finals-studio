# Distributable A2.1 Learner Probing & Profile Engineering Protocol

> **Distribute this file alongside:**
> - `a2-finals-studio.html` (immutable self-contained study app engine)
> - `verify_profile.py` (zero-dependency schema & German morphosyntax validator)
> - `learner-profile.khoi.json` (reference Schema `1.0` example)

---

## 0. Hard Safety Invariant (Read First)

1. **NEVER edit HTML, CSS, or JavaScript in `a2-finals-studio.html`.**
2. Your ONLY output after probing a learner is a strict JSON file (`learner-profile.<name>.json`, `schema_version: "1.0"`).
3. The learner loads your JSON safely via the app's **Import Profile** button (which runs a built-in runtime validator before switching state) — or replaces the contents of `<script id="learner-profile" type="application/json">` verbatim.
4. Every generated profile MUST pass `python3 verify_profile.py learner-profile.<name>.json` with **`0 schema/grammar errors`** before delivery.

---

## 1. Phase 1 — Calibrated 12-Item Diagnostic Probe

Instruct the learner: *"No dictionary, no translator. Mark `[UNSURE]` next to any guess."* Ask all 12 items **without hinting or revealing answers**:

1. **Gefühle (Wortkasten — provide all 10 shuffled words on top, 2 distractors):**
   `[aufgeregt | begeistert | enttäuscht | genervt | glücklich | nervös | sauer | stolz | traurig | zufrieden]`
   - a) Lena hat morgen ihre Führerscheinprüfung. Sie ist sehr ___.
   - b) Max hat den Marathon gewonnen. Er ist sehr ___ auf seine Medaille.
   - c) Der Bus kommt jeden Tag 20 Minuten zu spät. Anna ist total ___.
2. **`weil` vs. `denn` (Word-Order Split):**
   - a) Combine with **`weil`**: *Er kommt nicht mit. Er muss arbeiten.*
   - b) Combine with **`denn`**: *Ich finde den Film super. Ich habe viel gelacht.*
3. **`wenn` at Start (Verb-Comma-Verb):**
   - Combine starting with **`Wenn`**: *Es regnet. Ich bleibe zu Hause.*
4. **`dass` Opinion Clause:**
   - Combine with **`dass`**: *Ich finde es gut: Man kann alle Abschlüsse machen.*
5. **`als` vs. `wie` & Schultypen:**
   - a) *Mathe ist ___ (schwer) ___ (als/wie?) Englisch.*
   - b) *Deutsch ist genauso ___ (interessant) ___ (als/wie?) Geschichte.*
   - c) Which German school type leads directly to the **Abitur**?
6. **Höflich vs. Unhöflich & `könnte`:**
   - Rewrite politely: *mir dein Handy kurz leihen / du / mal* → `Könntest …`
7. **Definite Articles + `mit`:**
   - *Ich kaufe d___ schwarz___ Rock (der) und trage ihn mit d___ weiß___ Bluse (die).*
8. **Definite Plural:**
   - *D___ bequem___ Schuhe (Pl.) stehen im Schrank.*
9. **Indefinite Articles (Nom / Akk / Dat):**
   - *Das ist ein___ groß___ Büro (das). Ich suche ein___ neu___ Job (der) mit ein___ nett___ Chef (der).*
10. **Possessives + `ohne` (Akk) vs. `mit`/`zu` (Dat):**
    - *Ich gehe ohne mein___ Ausweis (der), fahre mit mein___ neu___ Fahrrad (das) zu mein___ Freunden (Pl.).*
11. **Reading MC Negation/Paraphrase Trap:**
    - *„Café sucht Hilfe am Samstag und Sonntag (10–16 Uhr). Erfahrung ist nicht nötig. Bewerbung nur per E-Mail – bitte nicht anrufen!“*
    - Pick a/b/c: `a) Man muss Erfahrung haben.` / `b) Man arbeitet nur am Wochenende.` / `c) Man soll anrufen.`
12. **Invitation Reply Email (4–5 sentences, `du`):**
    - Invitation: *„Am Samstag feiere ich ab 19 Uhr meinen Geburtstag. Sag bis Donnerstag Bescheid!“*
    - Must cover 3 bullets: (1) thank + RSVP, (2) ask what to bring, (3) state arrival time.

---

## 2. Phase 2 — Deterministic Root-Cause Classification

Map every miss (and `[UNSURE]` flag) to its root cause. Set `learner.priority_categories` to **all 5 drill category IDs** sorted from **most points lost** to **least points lost**, and include unique `weakness_map[].id` entries (which may also include `"reading"` and `"email"`):

| Category / Weakness ID | Trigger Evidence | Required Emphasis |
|---|---|---|
| `endings` *(drill cat)* | Wrong gender/case before ending, `-er` after `mit`, missing `-es` on neuter `ein`, wrong `ohne`+Akk | Weight first in `drills`; include `def`, `indef`, `poss`, `zero` `inline` items with exact `grammar` metadata |
| `connectors` *(drill cat)* | Verb-2 after `weil`, Verb-End after `denn`, `wenn` after *finden/hoffen*, missing Verb-Comma-Verb | Include `weil` vs. `denn` AND `wenn` vs. `dass` minimal pairs with `syntax_rule` |
| `vergleiche` *(drill cat)* | `als`/`wie` swapped, `-er` inside `genauso … wie`, wrong *Schultyp* | Include `dual` blanks (`als`/`wie`) + *Schultypen* choices |
| `gefuehle` *(drill cat)* | Wrong/blank emotion adjective | Include `bank` items using `gefuehle_bank` (always `>= 2` distractors) |
| `hoeflich` *(drill cat)* | Particle after infinitive (`leihen mal?`) or blunt imperative | Include `könnte` rewrites with `syntax_rule: "infinitive_last"` |
| `reading` *(weakness_map only)* | Missed `nicht nötig` / `kein` / `bitte nicht` or paraphrase mismatch | Include 3 targeted `reading_sets` with negation/paraphrase traps |
| `email` *(weakness_map only)* | Skipped 1 of 3 bullets, wrong register, `< 25` words, `habst` / `will komme` / `Beste,` | Tailor `email_prompts.model_upgraded` (35–65 words) to fix their exact mistakes |

---

## 3. Phase 3 — Strict `learner-profile.json` Schema (`v1.0`)

Emit **ONLY valid JSON** conforming strictly to these rules:

```json
{
  "schema_version": "1.0",
  "learner": {
    "name": "<First Name>",
    "exam_label": "Netzwerk neu A2.1 — Finals",
    "focus_summary": "<1-sentence summary of top 3 root-cause fixes>",
    "priority_categories": ["<top_weak_cat>", "..."],
    "weakness_map": [
      { "rank": 1, "id": "endings", "bug": "...", "evidence": "<exact learner typo>", "fix": "<concrete 1-line rule>" }
    ]
  },
  "connector_matrix": [
    {
      "pair": "weil vs. denn (Reason)",
      "left": { "word": "weil", "syntax": "Nebensatz (Verb at END)", "example": "...", "source_page": "A2.1 p.12" },
      "right": { "word": "denn", "syntax": "Hauptsatz (Position 0 → Verb in Pos 2)", "example": "...", "source_page": "A2.1 p.35" },
      "failure_mode": "..."
    }
  ],
  "gefuehle_bank": ["aufgeregt", "begeistert", "enttäuscht", "genervt", "glücklich", "nervös", "sauer", "stolz", "traurig", "zufrieden"],
  "drills": [
    {
      "id": "e1",
      "cat": "endings",
      "type": "inline",
      "label": "Ch. 5 · Akkusativ m. (der Rock)",
      "grammar": { "art": "def", "case": "akk", "gen": "m" },
      "parts": ["Ich kaufe ", { "pre": "d", "ans": "en", "role": "art" }, " ", { "pre": "schwarz", "ans": "en", "role": "adj" }, " Rock."],
      "diag": "<Root-cause explanation shown immediately on mistake>"
    },
    {
      "id": "e5",
      "cat": "endings",
      "type": "inline",
      "label": "Ch. 6 · Nominativ n. (das Büro — zero-ending article uses '-')",
      "grammar": { "art": "indef", "case": "nom", "gen": "n" },
      "parts": ["Das ist ", { "pre": "ein", "ans": "-", "role": "art" }, " ", { "pre": "groß", "ans": "es", "role": "adj" }, " Büro."],
      "diag": "Zero-ending article uses '-' in ans; neuter adjective steals -es."
    },
    {
      "id": "c1",
      "cat": "connectors",
      "type": "choice",
      "label": "Ch. 1 · weil vs. denn",
      "prompt": "Lea kann nicht kommen, ___ sie ihren Vater besucht.",
      "options": ["weil", "denn"],
      "correct": "weil",
      "syntax_rule": "verb_end",
      "source_page": "p.12",
      "diag": "..."
    },
    {
      "id": "c3",
      "cat": "connectors",
      "type": "text",
      "label": "Ch. 1 · weil Rewrite",
      "prompt": "Verbinden Sie mit <strong>weil</strong>: <em>Er kommt nicht mit. Er muss arbeiten.</em>",
      "placeholder": "Er kommt nicht mit, weil …",
      "answers": ["Er kommt nicht mit, weil er arbeiten muss."],
      "syntax_rule": "verb_end",
      "diag": "..."
    },
    {
      "id": "v1",
      "cat": "vergleiche",
      "type": "dual",
      "label": "Ch. 3 · Komparativ + als/wie",
      "prompt": "Mathe ist ___ (schwer) ___ Englisch.",
      "blanks": [["schwerer", "Komparativ"], ["als", "als / wie"]],
      "diag": "Each entry in blanks is [expected_answer, placeholder_hint]."
    },
    {
      "id": "g1",
      "cat": "gefuehle",
      "type": "bank",
      "label": "Ch. 4 · Gefühle",
      "prompt": "Lena hat morgen ihre Führerscheinprüfung. Sie ist sehr ___.",
      "answers": ["nervös", "aufgeregt"],
      "diag": "bank items use an answers array; every entry must exist in gefuehle_bank."
    }
  ],
  "reading_sets": [
    {
      "id": "r1",
      "title": "...",
      "passage": "...",
      "questions": [{ "q": "...", "opts": ["a) ...", "b) ...", "c) ..."], "correct": 1, "why": "correct is a 0-based integer index into opts" }]
    }
  ],
  "email_prompts": {
    "party": { "label": "Informal (du)", "passage": "...", "points": ["...", "...", "..."], "formal": false },
    "formal": { "label": "Formal (Sie)", "passage": "...", "points": ["...", "...", "..."], "formal": true },
    "model_upgraded": "<Mandatory >=25 words (target 35-65 words) German model fixing the learner's exact email bugs>"
  },
  "mock_items": [
    { "id": "m1", "label": "...", "q": "...", "kind": "choice", "opts": ["..."], "ans": "...", "drillRef": "e1" },
    { "id": "m2", "label": "...", "q": "...", "kind": "text", "answers": ["Accepted variant 1.", "Accepted variant 2."], "ans": "Primary canonical answer.", "drillRef": "c3" }
  ]
}
```

### Mandatory Morphosyntax Invariants Checked Automatically
- `cat` MUST be in `{"endings", "connectors", "vergleiche", "gefuehle", "hoeflich"}`.
- `type` MUST be in `{"inline", "choice", "text", "dual", "bank"}`.
- Every `inline` item MUST include `grammar: { "art": "def"|"indef"|"poss"|"zero", "case": "nom"|"akk"|"dat", "gen": "m"|"n"|"f"|"p" }` and label each blank with `"role": "art"` or `"role": "adj"`. Use `"ans": "-"` for zero-ending articles (`ein`/`mein` in Nom m/n & Akk n).
  - Definite `der/die/das`: `Nom m/n/f` & `Akk n/f` → adj `-e`; all others → `-en`.
  - Indefinite/Possessive `ein/kein/mein`: `Nom m` → `-er`, `Nom/Akk n` → `-es`, `Nom/Akk f` → `-e`, all Dativ/Plural/Akk m → `-en`.
  - Zero-article Plural: `Nom/Akk` → `-e`, `Dat` → `-en`.
- Every `bank` answer MUST exist in `gefuehle_bank`, and `len(gefuehle_bank) >= count(bank drills) + 2`.
- Every `mock_items[i].drillRef` MUST either be `null` or match an existing `drills[j].id`.
- For `type: "text"` drills:
  - `syntax_rule: "verb_comma_verb"` answers MUST start with `Wenn ..., (dann )?<verb>`.
  - `syntax_rule: "verb_2"` answers MUST contain `, denn `.
- `email_prompts` MUST include `party`, `formal`, and `model_upgraded` (`>= 25` words, zero forbidden typos like `habst`, `will komme`, `Beste,`).

---

## 4. Phase 4 — Mandatory Verification Before Hand-Off

Run:
```bash
python3 verify_profile.py learner-profile.<name>.json
```
Do NOT hand the file to the learner until it outputs:
```text
PASS: learner-profile.<name>.json | learner=... | drills=... | mock=... | 0 schema/grammar errors
```
