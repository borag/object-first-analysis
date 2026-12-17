---
name: object-first-analysis
description: Use when turning what is known about an existing product or service (process descriptions, interviews, workshop notes, the running app, screens, API specs, tickets) into a model for redesigning it; when asked for an OOUX, ORCA or object model, an object lifecycle or state machine, or a product-by-product view; or when an analysis repeats the same names across products, menus, journeys, screens and backend calls and readers say it all looks the same.
---

# Object-first analysis

## Overview

Underneath every product people use for a long time (an account, a card, a policy, a subscription, a
membership, a case) there are a few **objects with lives**. Sources describe them sideways: as menus,
screens, process steps, service calls. An object-first analysis finds the objects, gives each a life,
names every move and who makes it, and only then hangs today's menus, screens and services on those
moves as evidence.

**Core principle: one model, many views.** Product pages, flows, diagrams, navigation and checklists are
views of one model. Never build them as separate catalogs: readers will see the same names six times and
say "it all looks the same".

Builds on OOUX and its ORCA process (Objects, Relationships, CTAs, Attributes; Sophia V. Prater), adding
the object's life, who makes each move, provenance for every fact, and checks a machine can run.

## The model's parts

| Part | What it is | Not this |
|---|---|---|
| **Object** | A noun people hold, track or handle over time | A menu, screen, channel, check or message |
| **Type** | A variant of the object; a product the organisation sells is a type | A separate object with a copy of the same life |
| **Part** | A child with a life of its own inside the object (a card's fines balance) | An attribute |
| **State** | Where the object or part is, in one phase: `discover` · `apply` · `use` · `end` | A reminder, an offer, a countdown |
| **Action** | A move: `from` → `to`, `by` whom, what the user is `told` | A view that changes nothing |
| **Today** | Where an action happens now: screen and menu path, form, counter, service call and its answers | The model's structure |
| **Rule** | A constraint in one sentence | |
| **Question** | What only the organisation can answer: open → answered → closed | A guess written as a fact |
| **Contradiction** | Two sources that disagree, both cited, until a question settles it | One side silently chosen |
| **Example** | A worked case of a move: given a state and the services' answers, who moves, where it ends | A restatement of the move |

Format: [references/model-format.md](references/model-format.md). One JSON file per object. A complete, checked
example: `examples/library/`.

**Mark whose material it is.** A model built from an organisation's sources is theirs: set
`confidentiality`, keep it in their project, and never copy it into another project or into this skill.

## Process

1. **List the sources** with an id and a kind (document, interview, workshop, observation, screen, api,
   data, ticket). Read each with whatever tools you have and number its parts as you read (or keep the
   numbering it has), so every fact can cite `A§3`, `P2` or `interview-2 12:40`. Where two sources disagree,
   write a contradiction citing both, and a question.
2. **Find the objects**: what people hold, look at, or what changes state. Turn everything else into
   something else: menus and screens into *today*, channels into *today*, messages into an action's
   *tells*, products into *types*, checks into *rules*.
3. **Write each object's guide**: one-sentence definition in the users' words, synonyms the sources use,
   real examples.
4. **Types**: each product or variant is a type. Mark which states and actions apply to which types; a
   product page is the object's model filtered to its types.
5. **Relationships and parts**, with cardinality. A child that has its own states is a part. Say when a
   part outlives the object (fines after a membership closes).
6. **The life**: states by phase, final states marked. **One owner holds one state at a time.** When two
   conditions can hold at once (frozen *and* blocked for fines), they belong to different owners: the
   second goes to a part.
7. **Actions**: every move with `from`, `to` and `by`. Include moves nobody in the app makes: time
   (expiry, deadlines), the system (automatic blocks), staff, partners (the post, a courier). Every move
   the user did not make says what the user is told (`tells`, with an id; `proposed` when no source says
   the message exists). Offers and reminders are moves by time or the system, not states. A move that only
   changes attributes keeps its state and lists them in `changes`.
   For each service a move calls today, mark every answer an **outcome or a refusal**, and say where each
   refusal ends: a screen or a message. A refusal with nowhere to go is the most common real gap.
   An action with no flow of its own often still has a place: a button on a screen of another flow (add to
   favourites on the search results). Search the screens' buttons and labels for the action's words; record the
   screen found as its `today` and show it to the organisation as a **proposed place to confirm**. Ask "where is
   it?" only when no screen has it.
8. **Write examples for every move, from the sources, not from the model**: given this state and these
   answers, this role moves and the object ends there (a refusal ends where it began). Checks of form catch
   a badly made model; only examples catch a wrong one, such as two cases swapped.
9. **Answer the checklist** below, one line each. `none` means you looked and found nothing; anything not
   known is a question, never `none`.
10. **Ask, don't guess.** Anything the sources do not say becomes a question to the organisation, kept apart
    from facts, saying which moves it `blocks`. Nothing downstream is built on a blocked move.
11. **Views**: where each object appears: a card in lists, its own page, hub sections (`for-you`,
    `in-progress`, `mine`, `discover`), notifications from others' moves.
12. **Close today with a sign-off.** What the organisation approves is not the model: it is one list per
    product of **its own product catalogue**, every action that exists today (`as-is` and `addition`) with where it
    happens. Each row is answered *right* or *wrong* (saying what is wrong); each list ends with *is anything
    missing?*, the only question that finds what no source mentioned. Today is closed when every row and every list
    is answered. The catalogue decides the list an action is on: when the model's type puts it under another
    product, the type is wrong. List it where the catalogue says and fix the type; never leave it off. Group the
    lists the way the organisation's own menus do, in its words, and fold the moves time and the system make into
    one line per list. States, services, rules and diagrams are the analysts' material: nobody signs them.
13. **Check until clean**: run `python3 scripts/check_model.py --json models/`. Each problem names a stable
    `rule` and the JSON `path` it is about: fix exactly there and run again until there are no errors. Read
    every warning: each is a missing move, a missing message, a refusal with nowhere to go, or a question.
    Then draw: `python3 scripts/diagrams.py states model.json [type] [--of part]`, `classes models/`,
    `cta model.json`.

## The checklist

Every object answers all nine. Each is a known way a simple life breaks.

| Key | Question |
|---|---|
| `parallel` | Can two states hold at once? (Then one of them belongs to a part.) |
| `children` | Does it hold children with their own lives? |
| `outlives` | Does any child or debt outlive it? |
| `cycles` | Does it renew, repeat or come back after ending? |
| `deadlines` | What happens by time alone: expiry, holds, grace periods? |
| `others-move` | Who else moves it: staff, the system, partners, time? What is the user told? |
| `terms-change` | Can its terms change while held (limits, prices, rules)? |
| `offer-first` | Is there an offer or pre-approval before anything is held? |
| `depends-on` | Does a move depend on another object (close only with no open loans)? |

## Presenting the model

Readers navigate **products and objects**, never the model's layers.

Use patterns readers already know, one per question (a story map per product, a service blueprint per move,
a profile per holder, a catalog page with a lineage graph for analysts), overview first and details on demand:
[references/presenting.md](references/presenting.md), with its sources.

- **By product**: product (a type) → its life (only its states and moves) → what can be done now.
- **One page per action** holds every layer as a tab: the screens to step through, the scenario, the flow
  in lanes (user · app · services · staff, BPMN-style), the state change highlighted on the object's state
  machine, the services and their answers, the rules, the sources, the open questions.
- **Today's navigation** separately, as the user sees it, linking into the same action pages.
- **An index for analysts**: objects (class diagram, CTA matrix, state machines), services, screens,
  rules, questions.
- **One word per concept** everywhere. Do not reuse today's menu labels for the model's parts; if the
  product calls its tab "Transactions", do not call actions "transactions" too.

Diagrams, all from the model (for presentation-quality figures, when the diagram-design skill is available,
redraw this Mermaid with its Mermaid import; use its lifecycle phase map for an object with parts and its
swimlane for a move's flow): state machine per object or per type (`diagrams.py states model.json
[type]`), class diagram of objects and parts (`diagrams.py classes models/`), who-may-do-what
(`diagrams.py cta model.json`).

## Common mistakes

| Mistake | Fix |
|---|---|
| Each product is its own object, each with a copy of the same life | One object, products as types |
| One flat state list for conditions that hold at once | The second condition is a part's state |
| Moves by time, the system or staff left silent | Add them, each with what the user is told |
| Offers, reminders, "expiring" modelled as states or objects | Moves by time or the system, in the `discover` phase or as `tells` |
| Menu paths and screens used as the model's structure | They go under the action's `today` |
| Navigation built as one catalog per layer (objects, actions, journeys, screens, services) | Product-first navigation and one page per action |
| Facts without a source; guesses in the model | Cite every fact; turn every guess into a question |
| The model only in prose | JSON beside the prose, checked by `check_model.py` |
| States with no way in, dead ends, no final state | Read the checker's warnings; each is a question or a missing move |
| A service's refusals with no screen or message to end on | Mark every answer; say where each refusal ends |
| Examples copied from the model, so they always agree with it | Write examples from the sources, then compare |
| `none` in the checklist for what nobody knows | A question; `none` only when you looked and found nothing |
| Ids made from names or numbers (`Card 4000 1234`) | Lowercase, digits, hyphens; never a number long enough to be personal |
| One source's word chosen where two disagree | A contradiction citing both, and a question |
| The organisation asked to approve the model (states, diagrams, every question) | One list per catalogue product of today's actions: right or wrong per row, *anything missing?* per list |
| An action left off every list because its type and the catalogue disagree | The catalogue decides the list; fix the type |
| An action with no flow of its own asked about, or left out | Search other flows' screens for its button; propose that place for the organisation to confirm |
