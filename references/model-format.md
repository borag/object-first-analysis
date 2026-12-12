# The model format

One JSON file per object, `models/<object>.json`, with the folder's shared sources in `sources.json`.
`scripts/check_model.py` checks a file or a folder; `scripts/diagrams.py` draws them. A complete, checked
example is in `examples/library/`. Names may be text or `{"<language>": "text", ...}` when the model is kept in
several languages.

An excerpt of `examples/library/card.json`:

```json
{
 "object": "card",
 "confidentiality": "public",
 "name": "Library card",
 "definition": "What lets a person borrow from the library; a member holds one at a time.",
 "synonyms": ["membership", "membership card"],
 "examples": ["A Student card posted to a dorm, not yet activated"],
 "types": [
  {"id": "standard", "name": "Standard", "product": "standard-card", "source": ["A§1"]},
  {"id": "digital", "name": "Digital-only", "product": "digital-card", "source": ["A§1"]}
 ],
 "roles": [
  {"id": "member", "name": "Member", "user": true},
  {"id": "library", "name": "Library"},
  {"id": "time", "name": "Time"},
  {"id": "system", "name": "System"}
 ],
 "attributes": [
  {"id": "expires", "name": "Expires on", "show": ["card", "detail"], "source": ["A§5"]}
 ],
 "parts": [{"id": "balance", "name": "Fines balance", "outlives": true, "source": ["A§6", "A§7"]}],
 "relationships": [{"to": "loan", "many": "n", "why": "A member borrows on the card.", "source": ["B§1"]}],
 "states": [
  {"id": "active", "of": "card", "phase": "use", "name": "Active", "source": ["A§3"]},
  {"id": "expired", "of": "card", "phase": "end", "name": "Expired", "final": true, "source": ["A§5"]},
  {"id": "owing", "of": "balance", "phase": "use", "name": "Owing", "source": ["B§4"]}
 ],
 "actions": [
  {"id": "expire", "of": "card", "name": "Expire", "from": ["active", "frozen"], "to": "expired", "by": ["time"],
   "tells": {"id": "card-expire", "text": "Your card has expired."}, "source": ["A§5"],
   "examples": [{"given": "active", "by": "time", "then": "expired"}]},
  {"id": "pay", "of": "balance", "name": "Pay fines", "from": ["owing", "blocking"], "to": "clear", "by": ["member"],
   "today": [{"kind": "screen", "where": "Account › Payments › Pay fines"},
             {"kind": "call", "service": "payments-service.charge",
              "answers": [{"id": "ok", "refusal": false},
                          {"id": "payment declined", "refusal": true, "ends": "the payment screen, saying the card was declined"}]}],
   "source": ["C§1"],
   "examples": [{"given": "owing", "by": "member", "answers": ["ok"], "then": "clear"},
                {"given": "owing", "by": "member", "answers": ["payment declined"], "then": "owing"}]}
 ],
 "rules": [{"id": "block-over-20", "name": "Unpaid fines over 20 € block the card until paid.", "about": ["block"], "source": ["A§7"]}],
 "views": [{"where": "hub", "section": "mine", "shows": ["number", "expires"]}],
 "checklist": {"parallel": "Frozen and blocked can hold at once: the block belongs to the fines balance, a part.", "...": "..."},
 "questions": [{"id": "frozen-reservations", "text": "What happens to a reservation while the card is frozen or blocked?",
                "to": "library", "status": "open", "answer": null, "blocks": ["freeze"], "source": ["A§4", "B§2"]}],
 "contradictions": [{"id": "student-is-standard", "text": "A§1 lists Student as its own card; A§2 makes it Standard with a check.",
                     "source": ["A§1", "A§2"], "about": ["join"]}]
}
```

## Fields

- `object`: the object's id. `confidentiality`: `public`, `internal` or `confidential`. A model made from an
  organisation's material is theirs: mark it, and never copy it into another project or into a skill.
- `name`, `definition` (one sentence in the users' words), `synonyms` (the words the sources and the users use
  for it), `examples` (real instances): the object guide.
- `sources`: where the facts come from, each with an `id`, a `kind` (`document`, `interview`, `workshop`,
  `observation`, `screen`, `api`, `data`, `ticket`, `other`) and a `title`. Sources shared by every object go
  once in the folder's `sources.json`. The model never depends on a file format: reading a source is the
  analyst's job; the model only needs to point back into it.
- `types`: the kinds of the object. A product the organisation sells is a type, not an object (`product` names
  it). `parent` makes a sub-type. On any other row, `types` lists the types the row applies to; none means all.
- `roles`: everyone who makes a move, people and not: the user (`"user": true`), staff, partners, `time`,
  `system`.
- `attributes`: what is known about it; `show` says where it appears (`card` in lists, `detail` on its page).
- `parts`: children with a life of their own inside the object, beginning with it and ending with it unless
  they `outlive` it (only a part that outlives its object needs a final state of its own). States and actions say what they belong to with `of`.
- `relationships`: to other objects; `many` is `1` or `n` from this object's side. Declare each once.
- `states`: in one `phase`: `discover` (before anything is held: offers), `apply`, `use`, `end`. Final states
  are in `end`, and every state in `end` is final; a move out of a final state is a cycle the checklist names.
  One owner (the object or a part) holds one state at a time.
- `actions`: the moves.
  - `from` (empty: it creates the object), `to`, `by` (roles). A move that changes nothing is a view, not an
    action; a move that keeps the state but changes attributes lists them in `changes`.
  - `tells`: `{"id", "text"}`, what the user is told, for every move the user did not make. The id stays when
    the words change; mark `"proposed": true` when no source says the message exists today.
  - `today`: where it happens now, each with a `kind`: `screen` (and its menu path or journey), `form`,
    `counter`, `call` to a `service` with its `answers`, `manual`, `letter`… Each answer is an outcome
    (`"refusal": false`) or a refusal (`"refusal": true`) that says where it `ends`: a screen or a message.
  - `examples`: worked cases: `given` a state and `answers`, this role (`by`) makes the move, the object ends
    in `then`. A refused case ends where it was given; a refused create move ends nowhere (`"then": null`). One
    step that makes two moves (change a car: add the new,
    drop the old) is two actions with the same `today`.
  - `triggers`: moves this move sets off on other objects, as `"<object>/<action>"` (a ticket falling
    overdue triggers `permit/suspend`).
  - `kind`: `as-is`, `addition` to something that exists, or `new`.
- `rules`: constraints in one sentence each; `about` names the states, actions or parts they constrain.
- `views`: where the object appears: `hub` sections (`for-you`, `in-progress`, `mine`, `discover`), lists,
  its page, notifications.
- `checklist`: one answer per known break of a simple life. `"none"` means looked and found nothing; what is not
  known is a question, never an answer.
- `questions`: what only the organisation can answer, `to` whom, `status` `open` → `answered` → `closed`;
  `about` and `blocks` name what it touches and which actions must not be built while it is open; `settles`
  names the contradictions its answer will settle. Block a move when building it would mean choosing an answer.
- `contradictions`: where two sources disagree, citing both sides, until a question settles it.

Every attribute, relationship, state, action, rule and contradiction cites a `source`: a listed source and
where in it: `"A§3"` or `"A3"` (source `A`, part 3), `"loans-desk 12:40"`, or `{"source": "app", "at":
"card-detail"}`. Number the parts of a source when you first read it, so citations stay stable.

Ids: lowercase letters, digits and hyphens, a letter first, at most 64 characters, never four digits in a row
(an id must not carry an account, card or phone number). Source ids may use capitals (`A`, `P2`).

## Checks (`check_model.py`)

Each problem is `{level, rule, object, path, message}`; `--json` prints them as a list; the exit code is 1 on
errors. The rule names are stable.

| Level | Rules |
|---|---|
| error | `no-confidentiality`, `no-name`, `no-definition`, `no-id`, `bad-id`, `duplicate-id`, `unsourced-fact`, `unknown-source`, `bad-source-kind`, `unknown-type`, `bad-phase`, `unknown-owner`, `unknown-state`, `unknown-role`, `no-mover`, `unknown-attribute`, `unknown-object`, `bad-cardinality`, `unknown-reference`, `bad-status`, `answered-but-open`, `contradiction-one-side`, `checklist-unanswered`, `checklist-unknown`, `example-bad-given`, `example-bad-role`, `example-bad-answer`, `example-bad-then` |
| warning | `relationship-twice`, `silent-move`, `tells-without-id`, `answer-unmarked`, `refusal-goes-nowhere`, `no-examples`, `unreachable`, `dead-end`, `no-final`, `final-outside-end`, `end-not-final`, `type-never-ends`, `type-unreachable` |

Checks of form catch a badly made model. Only examples catch a wrong one, such as two cases swapped: write
them from the sources, not from the model.
