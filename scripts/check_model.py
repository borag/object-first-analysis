"""Checks object models written for an object-first analysis (see references/model-format.md).

Usage: python3 check_model.py <model.json or folder>          problems, one per line; exit 1 on errors
       python3 check_model.py --json <model.json or folder>   the same as a JSON list of
                                                               {level, rule, object, path, message}
       python3 check_model.py --selftest

Every problem has a stable rule name and the JSON path it is about, so a person reads the message and a
model drafting the file can correct it without guessing.
"""
import json
import os
import re
import sys

PHASES = ("discover", "apply", "use", "end")
CHECKLIST = ("parallel", "children", "outlives", "cycles", "deadlines", "others-move", "terms-change", "offer-first",
             "depends-on")
STATUS = ("open", "answered", "closed")
CONFIDENTIALITY = ("public", "internal", "confidential")
# what a source can be: anything that tells how the thing works today
SOURCE_KINDS = ("document", "interview", "workshop", "observation", "screen", "api", "data", "ticket", "other")
SOURCED = ("attributes", "relationships", "states", "actions", "rules")
LISTS = ("sources", "types", "roles", "attributes", "parts", "states", "actions", "rules", "questions",
         "contradictions")
# ids become names in code: a letter first, lowercase, digits, hyphens; never a number long enough to be personal
ID = re.compile(r"^[a-z][a-z0-9-]{0,63}$")
LONG_NUMBER = re.compile(r"\d{4,}")
SOURCE_ID = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]{0,63}$")
# when no role is marked as the user, these surely are not
NOT_THE_USER = {"time", "system"}
UNKNOWN = {"unknown", "?", "tbd", "not known", "n/a"}


class Problems:
    def __init__(self):
        self.items = []

    def add(self, level, rule, obj, path, message):
        self.items.append({"level": level, "rule": rule, "object": obj, "path": path, "message": message})

    def errors(self):
        return [p for p in self.items if p["level"] == "error"]

    def warnings(self):
        return [p for p in self.items if p["level"] == "warning"]


def cited(c, sources):
    """The listed source a citation names: "A§3", "A3", "A 12:40", "A" and {"source": "A", "at": "§3"} name A.
    The longest listed id the citation starts with wins; what follows must not continue the id's word."""
    if isinstance(c, dict):
        return c.get("source")
    c = str(c)
    for s in sorted((s for s in sources if s), key=len, reverse=True):
        if c == s or (c.startswith(s) and not c[len(s)].isalpha() and c[len(s)] not in "-_."):
            return s
    return c


def answers(action):
    """Every answer of the services an action calls today: (id, refusal or None if unmarked, where it ends)."""
    out = []
    for t in action.get("today", []):
        for a in t.get("answers", []):
            out.append((a, None, None) if isinstance(a, str) else (a.get("id"), a.get("refusal"), a.get("ends")))
    return out


def check(models, shared_sources=()):
    """The problems of a list of model dicts, each checked alone and all against each other. Sources may be listed
    in each model or once for all (a folder's sources.json)."""
    p = Problems()
    known = {m.get("object") for m in models}
    for m in models:
        o = m.get("object", "?")
        err = lambda rule, path, msg: p.add("error", rule, o, path, msg)
        warn = lambda rule, path, msg: p.add("warning", rule, o, path, msg)

        if m.get("confidentiality") not in CONFIDENTIALITY:
            err("no-confidentiality", "confidentiality", f"say whose material this is: one of {', '.join(CONFIDENTIALITY)}")
        for key in ("name", "definition"):
            if not m.get(key):
                err("no-" + key, key, f"the object has no {key}")
        if not ID.match(str(o)) or LONG_NUMBER.search(str(o)):
            err("bad-id", "object", f"'{o}': lowercase letters, digits and hyphens, a letter first, at most 64")
        for k in LISTS:
            seen = set()
            for i, x in enumerate(m.get(k, [])):
                xid = x.get("id")
                if xid is None:
                    err("no-id", f"{k}[{i}]", "has no id")
                    continue
                pattern = SOURCE_ID if k == "sources" else ID
                if not pattern.match(xid) or LONG_NUMBER.search(xid):
                    err("bad-id", f"{k}[{i}].id", f"'{xid}': lowercase letters, digits and hyphens, a letter first, "
                                                   "at most 64, never four digits in a row")
                if xid in seen:
                    err("duplicate-id", f"{k}[{i}].id", f"'{xid}' is used twice in {k}")
                seen.add(xid)
        ids = lambda k: {x.get("id") for x in m.get(k, [])}
        types, roles, parts, attrs = ids("types"), ids("roles"), ids("parts"), ids("attributes")
        states = {s.get("id"): s for s in m.get("states", [])}
        index = {s.get("id"): i for i, s in enumerate(m.get("states", []))}
        actions = m.get("actions", [])
        users = {r["id"] for r in m.get("roles", []) if r.get("user")}
        others = roles - users if users else NOT_THE_USER
        owners = {o} | parts

        # sources and citations
        sources = {s.get("id") for s in list(m.get("sources", [])) + list(shared_sources)}
        for i, s in enumerate(m.get("sources", [])):
            if s.get("kind") not in SOURCE_KINDS:
                err("bad-source-kind", f"sources[{i}].kind", f"'{s.get('kind')}' is not one of {', '.join(SOURCE_KINDS)}")
        for k in SOURCED + ("questions", "parts", "types", "contradictions"):
            for i, x in enumerate(m.get(k, [])):
                if not x.get("source") and k in SOURCED + ("contradictions",):
                    err("unsourced-fact", f"{k}[{i}]", "cites no source: cite where it is said, or ask a question")
                for j, c in enumerate(x.get("source") or []):
                    if cited(c, sources) not in sources:
                        err("unknown-source", f"{k}[{i}].source[{j}]", f"cites {c!r}, but no listed source is named that")

        # types on rows
        for k in ("attributes", "states", "actions", "rules", "parts", "questions"):
            for i, x in enumerate(m.get(k, [])):
                for j, t in enumerate(x.get("types", [])):
                    if t not in types:
                        err("unknown-type", f"{k}[{i}].types[{j}]", f"'{t}' is no type")
        for i, t in enumerate(m.get("types", [])):
            if t.get("parent") and t["parent"] not in types:
                err("unknown-type", f"types[{i}].parent", f"'{t['parent']}' is no type")

        # states
        for sid, s in states.items():
            i = index[sid]
            if s.get("phase") not in PHASES:
                err("bad-phase", f"states[{i}].phase", f"'{s.get('phase')}' is not one of {', '.join(PHASES)}")
            if s.get("of", o) not in owners:
                err("unknown-owner", f"states[{i}].of", f"'{s.get('of')}' is neither the object nor one of its parts")
            if s.get("final") and s.get("phase") != "end":
                warn("final-outside-end", f"states[{i}]", f"'{sid}' is final but in phase '{s.get('phase')}'")
            if s.get("phase") == "end" and not s.get("final"):
                warn("end-not-final", f"states[{i}]", f"'{sid}' is in phase end but not final")

        # actions
        for i, a in enumerate(actions):
            path = f"actions[{i}]"
            for j, st in enumerate(a.get("from", [])):
                if st not in states:
                    err("unknown-state", f"{path}.from[{j}]", f"'{st}' is no state")
            if a.get("to") not in states:
                err("unknown-state", f"{path}.to", f"'{a.get('to')}' is no state")
            if a.get("of", o) not in owners:
                err("unknown-owner", f"{path}.of", f"'{a.get('of')}' is neither the object nor one of its parts")
            if not a.get("by"):
                err("no-mover", f"{path}.by", "no one makes this move: name who")
            for j, r in enumerate(a.get("by", [])):
                if r not in roles:
                    err("unknown-role", f"{path}.by[{j}]", f"'{r}' is no role")
            tells = a.get("tells")
            if a.get("by") and set(a["by"]) <= others and not tells:
                warn("silent-move", path, f"'{a.get('id')}' is made by {' and '.join(a['by'])}, but tells the user nothing")
            if isinstance(tells, str):
                warn("tells-without-id", f"{path}.tells", "give the message an id beside its words: {\"id\", \"text\"}")
            elif isinstance(tells, dict) and (not tells.get("id") or not ID.match(tells["id"])):
                err("bad-id", f"{path}.tells.id", "the message needs an id: lowercase letters, digits and hyphens")
            for j, c in enumerate(a.get("changes", [])):
                if c not in attrs:
                    err("unknown-attribute", f"{path}.changes[{j}]", f"'{c}' is no attribute")
            marked = answers(a)
            known_answers = {aid for aid, _, _ in marked}
            for aid, refusal, ends in marked:
                if refusal is None:
                    warn("answer-unmarked", f"{path}.today", f"answer '{aid}': mark it an outcome or a refusal")
                elif refusal and not ends:
                    warn("refusal-goes-nowhere", f"{path}.today", f"refusal '{aid}' does not say where it ends: a screen or a message")
            examples = a.get("examples", [])
            if not examples:
                warn("no-examples", path, f"'{a.get('id')}' has no example: given a state and answers, who does it, where it ends")
            for k, ex in enumerate(examples):
                ep = f"{path}.examples[{k}]"
                given = ex.get("given")
                if a.get("from") and given not in a["from"]:
                    err("example-bad-given", f"{ep}.given", f"'{given}' is not a state this move starts from")
                if ex.get("by") and ex["by"] not in a.get("by", []):
                    err("example-bad-role", f"{ep}.by", f"'{ex['by']}' does not make this move")
                for ans in ex.get("answers", []):
                    if ans not in known_answers:
                        err("example-bad-answer", f"{ep}.answers", f"'{ans}' is no answer of this move's services")
                refused = any(r for aid, r, _ in marked if aid in ex.get("answers", []))
                expected = (given if a.get("from") else None) if refused else a.get("to")
                if ex.get("then") != expected:
                    err("example-bad-then", f"{ep}.then", f"ends in '{ex.get('then')}', but the move leads to '{expected}'"
                                                          + (" (refused, so it stays)" if refused else ""))

        # reachability and endings, per owner and per type
        def reachable(kind):
            fits = lambda x: kind is None or not x.get("types") or kind in x["types"]
            got = {a["to"] for a in actions if not a.get("from") and fits(a) and a.get("to") in states}
            for owner in parts:  # a part begins with its object: its first state counts as reached
                first = [s for s in states.values() if s.get("of") == owner and fits(s)]
                if first:
                    got.add(first[0]["id"])
            while True:
                more = {a["to"] for a in actions if fits(a) and set(a.get("from", [])) & got and a.get("to") in states} - got
                if not more:
                    return got
                got |= more

        reached = reachable(None)
        for sid, s in states.items():
            leave = [a for a in actions if sid in a.get("from", []) and a.get("to") != sid]
            if sid not in reached:
                warn("unreachable", f"states[{index[sid]}]", f"'{sid}': no move leads here from where the object begins")
            if not leave and not s.get("final"):
                warn("dead-end", f"states[{index[sid]}]", f"'{sid}': no move leaves it and it is not final")
        outliving = {x["id"] for x in m.get("parts", []) if x.get("outlives")}
        for owner in sorted(owners):
            if owner != o and owner not in outliving:
                continue  # a part that ends with its object needs no final state of its own
            mine = [s for s in states.values() if s.get("of", o) == owner]
            if mine and not any(s.get("final") for s in mine):
                warn("no-final", "states", f"'{owner}' has no final state")
        for i, t in enumerate(m.get("types", [])):
            got = reachable(t["id"])
            mine = {sid for sid, s in states.items() if s.get("of", o) == o and (not s.get("types") or t["id"] in s["types"])}
            if mine and not any(states[s].get("final") for s in got & mine):
                warn("type-never-ends", f"types[{i}]", f"type '{t['id']}' has no way from its beginning to a final state")
            for sid in sorted((mine - got) & reached):
                warn("type-unreachable", f"types[{i}]", f"type '{t['id']}' never reaches '{sid}'")

        # relationships, rules, questions, contradictions
        for i, a in enumerate(actions):
            for j, ref in enumerate(a.get("triggers", [])):
                target_obj, _, target_move = str(ref).partition("/")
                target = next((x for x in models if x.get("object") == target_obj), None)
                if not target or target_move not in {y.get("id") for y in target.get("actions", [])}:
                    err("unknown-reference", f"actions[{i}].triggers[{j}]", f"'{ref}' is no <object>/<action> here")
        for i, r in enumerate(m.get("relationships", [])):
            other = next((x for x in models if x.get("object") == r.get("to")), None)
            if other and any(y.get("to") == o for y in other.get("relationships", [])) and o > r.get("to", ""):
                warn("relationship-twice", f"relationships[{i}]", f"'{o}' and '{r.get('to')}' both declare it: declare it once")
            if r.get("to") not in known and r.get("to") not in parts:
                err("unknown-object", f"relationships[{i}].to", f"'{r.get('to')}' is no object here")
            if r.get("many") not in ("1", "n"):
                err("bad-cardinality", f"relationships[{i}].many", "must be '1' or 'n'")
        moves = {a.get("id") for a in actions}
        for k in ("rules", "questions", "contradictions"):
            for i, x in enumerate(m.get(k, [])):
                for j, ref in enumerate(x.get("about", [])):
                    if ref not in moves and ref not in states and ref not in parts:
                        err("unknown-reference", f"{k}[{i}].about[{j}]", f"'{ref}' is no state, action or part")
        for i, q in enumerate(m.get("questions", [])):
            if q.get("status") not in STATUS:
                err("bad-status", f"questions[{i}].status", f"'{q.get('status')}' is not one of {', '.join(STATUS)}")
            if q.get("status") == "open" and q.get("answer"):
                err("answered-but-open", f"questions[{i}]", "has an answer but is still open")
            for j, s in enumerate(q.get("settles", [])):
                if s not in {c.get("id") for c in m.get("contradictions", [])}:
                    err("unknown-reference", f"questions[{i}].settles[{j}]", f"'{s}' is no contradiction")
            for j, b in enumerate(q.get("blocks", [])):
                if b not in moves:
                    err("unknown-reference", f"questions[{i}].blocks[{j}]", f"'{b}' is no action")
        for i, c in enumerate(m.get("contradictions", [])):
            if len(c.get("source") or []) < 2:
                err("contradiction-one-side", f"contradictions[{i}].source", "a contradiction cites both sides")

        # the checklist: looked and found nothing is "none"; not known is a question, never an answer
        for k in CHECKLIST:
            v = (m.get("checklist") or {}).get(k)
            if not v:
                err("checklist-unanswered", f"checklist.{k}", "answer it, or write 'none' when you looked and found nothing")
            elif str(v).strip().lower() in UNKNOWN:
                err("checklist-unknown", f"checklist.{k}", "not known is not an answer: ask a question instead")
    return p


def selftest():
    good = {
        "object": "card", "name": "Library card", "definition": "What lets a member borrow.", "confidentiality": "public",
        "sources": [{"id": "A", "kind": "document", "title": "Membership card process"},
                    {"id": "B", "kind": "interview", "title": "Talk with the loans desk"}],
        "types": [{"id": "standard", "name": "Standard"}, {"id": "digital", "name": "Digital-only"}],
        "roles": [{"id": "member", "name": "Member", "user": True}, {"id": "time", "name": "Time"},
                  {"id": "staff", "name": "Staff"}],
        "attributes": [{"id": "number", "name": "Card number", "show": ["card", "detail"], "source": ["A§3"]},
                       {"id": "ends", "name": "Ends on", "show": ["detail"], "source": ["A§5"]}],
        "parts": [],
        "relationships": [],
        "states": [
            {"id": "posted", "of": "card", "phase": "apply", "name": "Posted", "types": ["standard"], "source": ["A§3"]},
            {"id": "active", "of": "card", "phase": "use", "name": "Active", "source": ["A§3"]},
            {"id": "expired", "of": "card", "phase": "end", "name": "Expired", "final": True, "source": ["A§5"]},
        ],
        "actions": [
            {"id": "join", "of": "card", "name": "Join", "from": [], "to": "posted", "by": ["member"], "types": ["standard"],
             "source": ["A§2"], "examples": [{"by": "member", "then": "posted"}]},
            {"id": "join-digital", "of": "card", "name": "Join online", "from": [], "to": "active", "by": ["member"],
             "types": ["digital"], "source": ["A§2"], "examples": [{"by": "member", "then": "active"}]},
            {"id": "activate", "of": "card", "name": "Activate", "from": ["posted"], "to": "active", "by": ["member"],
             "today": [{"kind": "call", "service": "cards.activate",
                        "answers": [{"id": "ok", "refusal": False},
                                    {"id": "wrong-barcode", "refusal": True, "ends": "the scan screen, asking again"}]}],
             "source": ["A§3"],
             "examples": [{"given": "posted", "by": "member", "answers": ["ok"], "then": "active"},
                          {"given": "posted", "by": "member", "answers": ["wrong-barcode"], "then": "posted"}]},
            {"id": "expire", "of": "card", "name": "Expire", "from": ["active"], "to": "expired", "by": ["time"],
             "tells": {"id": "card-expired", "text": "Your card has expired."}, "source": ["A§5"],
             "examples": [{"given": "active", "by": "time", "then": "expired"}]},
        ],
        "rules": [],
        "checklist": {k: "none" for k in CHECKLIST},
        "questions": [],
    }
    found = check([good]).items
    assert found == [], found

    def broken(change):
        m = json.loads(json.dumps(good))
        change(m)
        return check([m]).items

    def has(found, rule, path=None):
        return any(f["rule"] == rule and (path is None or f["path"] == path) for f in found)

    errors = [
        (lambda m: m["actions"][2].update({"to": "gone"}), "unknown-state", "actions[2].to"),
        (lambda m: m["actions"][2].update({"from": ["gone"]}), "unknown-state", "actions[2].from[0]"),
        (lambda m: m["actions"][2].update({"by": ["clerk"]}), "unknown-role", "actions[2].by[0]"),
        (lambda m: m["states"][1].update({"phase": "later"}), "bad-phase", "states[1].phase"),
        (lambda m: m["states"][1].pop("source"), "unsourced-fact", "states[1]"),
        (lambda m: m["states"][1].update({"source": ["C§2"]}), "unknown-source", "states[1].source[0]"),
        (lambda m: m["sources"].append({"id": "D", "kind": "rumour"}), "bad-source-kind", "sources[2].kind"),
        (lambda m: m["checklist"].pop("outlives"), "checklist-unanswered", "checklist.outlives"),
        (lambda m: m["checklist"].update({"outlives": "unknown"}), "checklist-unknown", "checklist.outlives"),
        (lambda m: m["actions"].append(dict(m["actions"][0])), "duplicate-id", "actions[4].id"),
        (lambda m: m["actions"][0].update({"types": ["gold"]}), "unknown-type", "actions[0].types[0]"),
        (lambda m: m["actions"][3].update({"id": "Expire Now"}), "bad-id", "actions[3].id"),
        (lambda m: m["actions"][3].update({"id": "card-40001234"}), "bad-id", "actions[3].id"),
        (lambda m: m["actions"][3]["tells"].pop("id"), "bad-id", "actions[3].tells.id"),
        (lambda m: m.pop("confidentiality"), "no-confidentiality", "confidentiality"),
        (lambda m: m["relationships"].append({"to": "shelf", "many": "n", "source": ["B 12:40"]}), "unknown-object", "relationships[0].to"),
        (lambda m: m["questions"].append({"id": "q", "text": "Why?", "to": "library", "status": "maybe"}), "bad-status", "questions[0].status"),
        (lambda m: m["questions"].append({"id": "q", "text": "Why?", "to": "library", "status": "open", "blocks": ["fly"]}), "unknown-reference", "questions[0].blocks[0]"),
        (lambda m: m["rules"].append({"id": "r", "name": "x", "about": ["fly"], "source": ["A§1"]}), "unknown-reference", "rules[0].about[0]"),
        (lambda m: m.update({"contradictions": [{"id": "c", "text": "x", "source": ["A§1"]}]}), "contradiction-one-side", "contradictions[0].source"),
        (lambda m: m["actions"][3].update({"changes": ["colour"]}), "unknown-attribute", "actions[3].changes[0]"),
        (lambda m: m["actions"][2]["examples"][0].update({"then": "expired"}), "example-bad-then", "actions[2].examples[0].then"),
        (lambda m: m["actions"][2]["examples"][1].update({"then": "active"}), "example-bad-then", "actions[2].examples[1].then"),
        (lambda m: m["actions"][2]["examples"][0].update({"given": "expired"}), "example-bad-given", "actions[2].examples[0].given"),
        (lambda m: m["actions"][2]["examples"][0].update({"answers": ["maybe"]}), "example-bad-answer", "actions[2].examples[0].answers"),
        (lambda m: m["actions"][2]["examples"][0].update({"by": "time"}), "example-bad-role", "actions[2].examples[0].by"),
    ]
    for change, rule, path in errors:
        found = broken(change)
        assert has(found, rule, path) and any(f["level"] == "error" for f in found), (rule, path, found)
    warnings = [
        (lambda m: m["actions"][3].pop("tells"), "silent-move", "actions[3]"),
        (lambda m: m["actions"][2].update({"by": ["staff"]}), "silent-move", "actions[2]"),
        (lambda m: m["actions"][3].update({"tells": "Expired."}), "tells-without-id", "actions[3].tells"),
        (lambda m: m["actions"][2]["today"][0]["answers"].append("maybe"), "answer-unmarked", "actions[2].today"),
        (lambda m: m["actions"][2]["today"][0]["answers"][1].pop("ends"), "refusal-goes-nowhere", "actions[2].today"),
        (lambda m: m["actions"][3].pop("examples"), "no-examples", "actions[3]"),
        (lambda m: [m["actions"].pop(2), m["actions"].pop(1)], "unreachable", "states[1]"),
        (lambda m: m["actions"].pop(3), "dead-end", "states[1]"),
        (lambda m: m["states"][2].pop("final"), "end-not-final", "states[2]"),
        (lambda m: m["states"][2].pop("final"), "no-final", "states"),
        (lambda m: m["states"][1].update({"final": True}), "final-outside-end", "states[1]"),
        (lambda m: m["actions"][3].update({"types": ["digital"]}), "type-never-ends", "types[0]"),
    ]
    for change, rule, path in warnings:
        found = broken(change)
        assert has(found, rule, path), (rule, path, found)
    # a part that ends with its object needs no final state of its own; one that outlives it does
    def with_part(m, outlives):
        m["parts"] = [{"id": "check", "name": "Check", "outlives": outlives}]
        m["states"].append({"id": "checking", "of": "check", "phase": "use", "name": "Checking", "source": ["A§1"]})
    assert not has(broken(lambda m: with_part(m, False)), "no-final")
    assert has(broken(lambda m: with_part(m, True)), "no-final")
    # a refused create move ends nowhere: its example says so with then null
    def refused_create(m):
        a = m["actions"][0]
        a["today"] = [{"kind": "call", "service": "cards.join", "answers": [{"id": "ok", "refusal": False},
                       {"id": "no-id", "refusal": True, "ends": "the form, asking for an ID"}]}]
        a["examples"] = [{"by": "member", "answers": ["ok"], "then": "posted"},
                         {"by": "member", "answers": ["no-id"], "then": None}]
    assert not broken(refused_create), broken(refused_create)
    # moves on other objects, contradictions settled, relationships declared twice
    loan = {"object": "loan", "name": "Loan", "definition": "A borrowed book.", "confidentiality": "public",
            "sources": good["sources"], "relationships": [{"to": "card", "many": "1", "source": ["A§1"]}],
            "roles": [{"id": "time", "name": "Time"}], "states": [], "actions": [], "checklist": good["checklist"]}
    def triggers(target):
        m = json.loads(json.dumps(good))
        m["actions"][3]["triggers"] = [target]
        m["relationships"] = [{"to": "loan", "many": "n", "source": ["A§1"]}]
        return check([m, loan]).items
    assert has(triggers("loan/close"), "unknown-reference", "actions[3].triggers[0]")
    assert not has(triggers("card/activate"), "unknown-reference")
    assert has(triggers("card/activate"), "relationship-twice"), "card→loan and loan→card are one relationship"
    assert has(broken(lambda m: m["questions"].append({"id": "q", "text": "?", "to": "library", "status": "open",
                                                       "settles": ["nope"]})), "unknown-reference", "questions[0].settles[0]")
    # a source's own numbering may follow its id; a move from elsewhere or from itself still leads in
    assert not broken(lambda m: m["states"][1].update({"source": ["A3", "B 12:40", "A", {"source": "B", "at": "3"}]}))
    assert not has(broken(lambda m: m["actions"][2].update({"from": ["posted", "active"]})), "unreachable")
    assert not broken(lambda m: m["actions"][3].update({"tells": {"id": "card-expired", "text": "Expired.", "proposed": True}}))
    print("selftest ok")


def main(args):
    as_json = args[0] == "--json"
    path = args[-1]
    files = [os.path.join(path, f) for f in sorted(os.listdir(path)) if f.endswith(".json")] if os.path.isdir(path) else [path]
    shared = os.path.join(path if os.path.isdir(path) else os.path.dirname(path), "sources.json")
    files = [f for f in files if os.path.basename(f) != "sources.json"]
    shared_sources = json.load(open(shared, encoding="utf-8")) if os.path.exists(shared) else []
    p = check([json.load(open(f, encoding="utf-8")) for f in files], shared_sources)
    if as_json:
        print(json.dumps(p.items, ensure_ascii=False, indent=1))
    else:
        for x in p.warnings() + p.errors():
            print(f"{x['level']} {x['rule']} {x['object']} {x['path']}: {x['message']}")
        print(f"{len(files)} model(s): {len(p.errors())} error(s), {len(p.warnings())} warning(s)")
    sys.exit(1 if p.errors() else 0)


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif len(sys.argv) == 2 or (len(sys.argv) == 3 and sys.argv[1] == "--json"):
        main(sys.argv[1:])
    else:
        sys.exit(__doc__)
