#!/usr/bin/env python3
"""
Deterministic Schema, German Morphosyntax & Corpus Oracle for A2.1 Finals Profiles.
Zero external dependencies — safe to distribute alongside PROBER-PROMPT.md & HTML app.

Usage:
  python3 verify_profile.py learner-profile.khoi.json
"""
import json, re, sys

REQUIRED_TOP = [
    "schema_version", "learner", "connector_matrix", "gefuehle_bank",
    "drills", "reading_sets", "email_prompts", "mock_items"
]
VALID_CATS = {"endings", "connectors", "vergleiche", "gefuehle", "hoeflich"}
VALID_TYPES = {"inline", "choice", "text", "dual", "bank"}

def expected_adj_ending(art, case, gen):
    if art == "def":
        return "e" if ((case == "nom" and gen != "p") or (case == "akk" and gen in ("f", "n"))) else "en"
    if art in ("indef", "poss"):
        if case == "nom" and gen == "m": return "er"
        if case in ("nom", "akk") and gen == "n": return "es"
        if case in ("nom", "akk") and gen == "f": return "e"
        return "en"
    if art == "zero" and gen == "p":
        return "e" if case in ("nom", "akk") else "en"
    raise ValueError(f"Unsupported grammar combo: {art}/{case}/{gen}")

def expected_art_ending(art, case, gen, pre):
    low = pre.lower()
    if art == "def" and low == "d":
        return {
            "nom": {"m": "er", "n": "as", "f": "ie", "p": "ie"},
            "akk": {"m": "en", "n": "as", "f": "ie", "p": "ie"},
            "dat": {"m": "em", "n": "em", "f": "er", "p": "en"},
        }[case][gen]
    if art in ("indef", "poss"):
        return {
            "nom": {"m": "-", "n": "-", "f": "e", "p": "e"},
            "akk": {"m": "en", "n": "-", "f": "e", "p": "e"},
            "dat": {"m": "em", "n": "em", "f": "er", "p": "en"},
        }[case][gen]
    return None

def verify_profile(path):
    errors = []
    data = json.load(open(path, encoding="utf-8"))

    # 1. Top-level schema check
    for k in REQUIRED_TOP:
        if k not in data:
            errors.append(f"Missing required top-level key: {k}")
    if errors:
        return errors

    if data["schema_version"] != "1.0":
        errors.append(f"Unsupported schema_version: {data['schema_version']} (expected 1.0)")

    learner = data["learner"]
    for k in ("name", "exam_label", "focus_summary", "priority_categories", "weakness_map"):
        if k not in learner or not learner[k]:
            errors.append(f"Missing learner.{k}")

    # 2. Wortkasten sanity
    bank = [w.lower() for w in data["gefuehle_bank"]]
    if len(set(bank)) != len(bank):
        errors.append("Duplicate words in gefuehle_bank")

    # 3. Drills schema + German Morphosyntax Oracle
    seen_ids = set()
    bank_used_count = 0
    for d in data["drills"]:
        did = d.get("id")
        if not did or did in seen_ids:
            errors.append(f"Missing or duplicate drill id: {did}")
            continue
        seen_ids.add(did)
        if d.get("cat") not in VALID_CATS:
            errors.append(f"{did}: invalid cat '{d.get('cat')}'")
        if d.get("type") not in VALID_TYPES:
            errors.append(f"{did}: invalid type '{d.get('type')}'")
        if not d.get("diag"):
            errors.append(f"{did}: missing diagnostic explanation 'diag'")

        # Morphosyntax check for inline adjective endings
        if d["type"] == "inline":
            g = d.get("grammar")
            if not g:
                errors.append(f"{did}: inline ending drill missing grammar metadata")
            else:
                exp_adj = expected_adj_ending(g["art"], g["case"], g["gen"])
                for part in d.get("parts", []):
                    if isinstance(part, dict):
                        role = part.get("role")
                        if role == "adj" and part["ans"] != exp_adj:
                            errors.append(f"{did}: adjective ending '{part['ans']}' != expected '{exp_adj}' for {g}")
                        elif role == "art":
                            exp_art = expected_art_ending(g["art"], g["case"], g["gen"], part["pre"])
                            if exp_art is not None and part["ans"] != exp_art:
                                errors.append(f"{did}: article ending '{part['ans']}' != expected '{exp_art}' for {g}")

        # Bank word membership check
        if d["type"] == "bank":
            bank_used_count += 1
            for ans in d.get("answers", []):
                if ans.lower() not in bank:
                    errors.append(f"{did}: bank answer '{ans}' not found in gefuehle_bank")

        # Clause syntax oracle (weil/dass/wenn vs denn)
        rule = d.get("syntax_rule")
        if rule and d["type"] == "text":
            for ans in d.get("answers", []):
                if rule in ("verb_end", "verb_comma_verb", "verb_2") and "," not in ans:
                    errors.append(f"{did}: missing comma in clause answer '{ans}'")
                if rule == "verb_comma_verb":
                    if not re.match(r"^Wenn\b.+,\s*(dann\s+)?[a-zäöüß]+", ans):
                        errors.append(f"{did}: verb_comma_verb answer must start with 'Wenn ..., <verb>': '{ans}'")
                if rule == "verb_2":
                    if not re.search(r",\s*denn\b", ans):
                        errors.append(f"{did}: verb_2 answer must contain ', denn': '{ans}'")

        if d["type"] == "choice":
            if d.get("correct") not in d.get("options", []):
                errors.append(f"{did}: correct option '{d.get('correct')}' not in options")

    if bank_used_count > 0 and len(bank) < bank_used_count + 2:
        errors.append(f"gefuehle_bank needs >=2 distractors (have {len(bank)} words for {bank_used_count} blanks)")

    # 4. Reading MC check
    for rs in data["reading_sets"]:
        for qi, q in enumerate(rs.get("questions", [])):
            if not (0 <= q["correct"] < len(q["opts"])):
                errors.append(f"reading {rs['id']} q{qi}: invalid correct index")

    # 5. Mock items reference integrity
    for m in data["mock_items"]:
        ref = m.get("drillRef")
        if ref is not None and ref not in seen_ids:
            errors.append(f"mock {m['id']}: drillRef '{ref}' not found in drills")
        if m["kind"] == "choice" and m["ans"] not in m["opts"]:
            errors.append(f"mock {m['id']}: ans '{m['ans']}' not in opts")

    # 6. Email model sanity check
    model = data["email_prompts"].get("model_upgraded", "")
    wc = len(model.split())
    if wc < 25:
        errors.append(f"email model_upgraded too short ({wc} words)")
    for bad in ("habst", "will komme", "Beste,"):
        if bad.lower() in model.lower():
            errors.append(f"email model_upgraded contains forbidden bug '{bad}'")

    return errors

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 verify_profile.py <profile.json>")
        sys.exit(2)
    errs = verify_profile(sys.argv[1])
    if errs:
        print(f"FAIL ({len(errs)} errors):")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    print(f"PASS: {sys.argv[1]} | learner={d['learner']['name']} | drills={len(d['drills'])} | mock={len(d['mock_items'])} | 0 schema/grammar errors")
