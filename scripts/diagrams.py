"""Draws object models (references/model-format.md) as Mermaid diagrams and tables, for pages people read.

Usage: python3 diagrams.py states <model.json> [type] [--of <part>]
                                                        the state machine by phase; with a type, only what it
                                                        has; with --of, a part's own life
       python3 diagrams.py classes <folder>             the objects, their parts and relationships, with cardinality
       python3 diagrams.py cta <model.json>             who may do what: roles across, actions down (markdown)
       python3 diagrams.py --selftest
"""
import json
import os
import sys


PHASES = ("discover", "apply", "use", "end")


def name(x):
    """A name given as text or as {language: text}: the first language given."""
    n = x.get("name", x.get("id", ""))
    return next(iter(n.values()), "") if isinstance(n, dict) else n


def mid(x):
    """An id Mermaid accepts: no hyphens."""
    return str(x).replace("-", "_")


def applies(x, kind):
    return kind is None or not x.get("types") or kind in x["types"]


def states(model, kind=None, of=None):
    """The state machine of the object, or of one of its parts (`of`), states grouped by phase; with a type, only
    what that type has."""
    o = of or model["object"]
    mine = [s for s in model.get("states", []) if s.get("of", model["object"]) == o and applies(s, kind)]
    ids = {s["id"] for s in mine}
    lines = ["stateDiagram-v2"]
    for phase in PHASES:
        here = [s for s in mine if s.get("phase") == phase]
        if here:
            lines.append(f'    state "{phase.capitalize()}" as {phase}_phase {{')
            lines += [f'        {mid(s["id"])} : {name(s)}' for s in here]
            lines.append("    }")
    for a in model.get("actions", []):
        if not applies(a, kind) or a.get("to") not in ids:
            continue
        sources = [f for f in a.get("from", []) if f in ids] or (["[*]"] if not a.get("from") else [])
        lines += [f'    {mid(f)} --> {mid(a["to"])} : {name(a)}' for f in sources]
    lines += [f'    {mid(s["id"])} --> [*]' for s in mine if s.get("final")]
    return "\n".join(lines)


def classes(models):
    """Every object and its parts as classes; parts by composition, relationships with their cardinality."""
    lines = ["classDiagram"]
    for m in models:
        lines.append(f'    class {mid(m["object"])}["{name(m)}"]')
        for p in m.get("parts", []):
            lines += [f'    class {mid(p["id"])}["{name(p)}"]', f'    {mid(m["object"])} *-- {mid(p["id"])}']
    drawn = set()
    for m in models:
        for r in m.get("relationships", []):
            pair = frozenset((m["object"], r["to"]))
            if pair in drawn:  # declared from both sides: the first side drawn says it
                continue
            drawn.add(pair)
            why = f' : {r["why"]}' if r.get("why") else ""
            lines.append(f'    {mid(m["object"])} "1" --> "{r.get("many", "n")}" {mid(r["to"])}{why}')
    return "\n".join(lines)


def cta(model):
    """Who may make each move: a markdown table, roles across, actions down."""
    roles = model.get("roles", [])
    rows = ["| Action | " + " | ".join(name(r) for r in roles) + " |", "|---|" + "---|" * len(roles)]
    for a in model.get("actions", []):
        rows.append(f"| {name(a)} | " + " | ".join("✓" if r["id"] in a.get("by", []) else "" for r in roles) + " |")
    return "\n".join(rows).replace("|  |", "| |")


def selftest():
    card = {
        "object": "card", "name": "Library card",
        "types": [{"id": "standard", "name": "Standard"}, {"id": "digital", "name": "Digital-only"}],
        "roles": [{"id": "member", "name": "Member"}, {"id": "time", "name": "Time"}],
        "parts": [{"id": "balance", "name": "Fines balance"}],
        "relationships": [{"to": "loan", "many": "n", "why": "A member borrows on the card."}],
        "states": [
            {"id": "posted", "of": "card", "phase": "apply", "name": "Posted", "types": ["standard"]},
            {"id": "active", "of": "card", "phase": "use", "name": "Active"},
            {"id": "expired", "of": "card", "phase": "end", "name": "Expired", "final": True},
            {"id": "owing", "of": "balance", "phase": "use", "name": "Owing"},
        ],
        "actions": [
            {"id": "join", "of": "card", "name": "Join", "from": [], "to": "posted", "by": ["member"], "types": ["standard"]},
            {"id": "join-digital", "of": "card", "name": "Join online", "from": [], "to": "active", "by": ["member"], "types": ["digital"]},
            {"id": "activate", "of": "card", "name": "Activate", "from": ["posted"], "to": "active", "by": ["member"]},
            {"id": "expire", "of": "card", "name": "Expire", "from": ["active"], "to": "expired", "by": ["time"]},
        ],
    }
    loan = {"object": "loan", "name": "Loan", "relationships": [{"to": "card", "many": "1"}], "parts": [], "states": [],
            "actions": [], "roles": [], "types": []}
    s = states(card)
    assert s.startswith("stateDiagram-v2"), s
    assert "[*] --> posted : Join" in s and "posted --> active : Activate" in s and "expired --> [*]" in s, s
    assert 'state "Use" as use_phase {' in s, "states grouped by phase"
    assert "owing" not in s, "a part's states are its own diagram"
    d = states(card, "digital")
    assert "posted" not in d and "[*] --> active : Join online" in d, d
    c = classes([card, loan])
    assert c.startswith("classDiagram") and 'class card["Library card"]' in c, c
    hy = dict(card, parts=[{"id": "fines-balance", "name": "Fines balance"}])
    assert "class fines_balance[" in classes([hy]) and "card *-- fines_balance" in classes([hy]), "Mermaid ids without hyphens"
    hs = dict(card, states=card["states"] + [{"id": "on-hold", "of": "card", "phase": "use", "name": "On hold"}])
    assert "on_hold : On hold" in states(hs), "state ids without hyphens"
    assert 'card "1" --> "n" loan : A member borrows on the card.' in c, c
    assert 'card *-- balance' in c, "a part is drawn as composition"
    assert c.count("card") and c.count("--> \"n\" loan") == 1 and "loan \"1\" --> \"1\" card" not in c, \
        "a relationship declared from both sides is drawn once: " + c
    p = states(card, of="balance")
    assert "owing : Owing" in p and "posted" not in p, p
    t = cta(card)
    assert t.splitlines()[0] == "| Action | Member | Time |", t
    assert "| Expire | | ✓ |" in t, t
    print("selftest ok")


def main(argv):
    load = lambda p: json.load(open(p, encoding="utf-8"))
    if argv[0] == "states":
        of = argv[argv.index("--of") + 1] if "--of" in argv else None
        rest = [a for a in argv[2:] if a != "--of" and a != of]
        print(states(load(argv[1]), rest[0] if rest else None, of))
    elif argv[0] == "classes":
        print(classes([load(os.path.join(argv[1], f)) for f in sorted(os.listdir(argv[1]))
                       if f.endswith(".json") and f != "sources.json"]))
    elif argv[0] == "cta":
        print(cta(load(argv[1])))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif len(sys.argv) >= 3:
        main(sys.argv[1:])
    else:
        sys.exit(__doc__)
