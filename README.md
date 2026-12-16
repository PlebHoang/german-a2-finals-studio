# Netzwerk neu A2.1 — Finals Prep Studio & Probing Kit

A self-contained, single-file German A2.1 study studio paired with a deterministic AI probing protocol (`PROBER-PROMPT.md`) and zero-dependency morphosyntax validator (`verify_profile.py`).

## Quick Start (For Friends & Classmates)

1. **Download / clone this repo** and open **`a2-finals-studio.html`** directly in any modern browser (works completely offline — no build step, no server, no account).
2. **Personalize it to your own weaknesses:**
   - Give **`PROBER-PROMPT.md`** to your AI assistant of choice.
   - Take the 12-item diagnostic probe without a dictionary.
   - Your AI will generate a personalized `learner-profile.<your-name>.json` (without ever editing HTML/JS).
   - Validate it locally:
     ```bash
     python3 verify_profile.py learner-profile.<your-name>.json
     ```
   - Open `a2-finals-studio.html`, click **Load Profile**, and paste or upload your JSON file.

## Included Files

- `a2-finals-studio.html` — Immutable interactive study app (`Learn`, `Drill`, `Read`, `Email`, `Mock`, `Review`) with built-in runtime profile validation.
- `PROBER-PROMPT.md` — Distributable 12-item diagnostic and JSON Schema `v1.0` engineering guide.
- `verify_profile.py` — Zero-dependency Python validator checking JSON schema, German adjective declension (`def`/`indef`/`poss`/`zero`), and `weil`/`dass`/`wenn` vs. `denn` clause syntax.
- `learner-profile.khoi.json` — Example Schema `v1.0` learner profile (`40` drills, `16` mock items).
- `A2-1-finals-complete-review.md` — End-to-end written exam review guide (`Schultypen`, `Vergleiche`, `weil/denn`, `wenn/dass`, `könnte`, 4-tier adjective tables, Reading MC traps, and Task 7 email rubric).
- `adjective_endings_3b1b.mp4` + `video_poster.jpg` — 2-minute visual explainer on German adjective endings (5-Box Rule + Signal Transfer).

If this study kit helped you prepare for your German A2.1 finals, feel free to star the repo and share it with your classmates!
