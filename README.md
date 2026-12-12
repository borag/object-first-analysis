# object-first-analysis

An agent skill for turning what is known about an existing product or service into an **object model with
lives**: the few things people hold over time (an account, a card, a policy, a membership, a permit), the
states each goes through, every move and who makes it, and what people are told. Today's menus, screens,
forms, counters and service calls hang on those moves as evidence; product pages, flows, diagrams and
navigation become views of one model instead of separate catalogs.

![One model, many views: sources are read into objects, their lives and every move; today's screens and calls hang on the moves as evidence; a checker loops fixes back; everything readers see is drawn from the model](assets/method.svg)

It works from any source: process descriptions, interviews, workshop notes, walking through the running
product, API descriptions, tickets. It does not read any file format itself; it asks that every fact point
back to a source.

Built on Object-Oriented UX and its ORCA process (Objects, Relationships, CTAs, Attributes) by Sophia V.
Prater, adding the object's life, who makes each move, provenance for every fact, and checks a machine can
run.

![A library card's life by phase, with the fines balance as a part that can block the card in any state and outlives it](assets/library-card-life.svg)

*The worked example's card, drawn by phase. The fines balance is a part, not a card state: it can block the
card while the card is frozen, and it outlives the card. The full, checked model is in `examples/library/`.*

## What is in it

| File | What |
|---|---|
| `SKILL.md` | The method: the model's parts, the process, the nine-question checklist, how to present the model, common mistakes |
| `references/model-format.md` | The JSON format, one file per object |
| `scripts/check_model.py` | Checks a model or a folder of models: sources, states, moves, roles, types, checklist, questions |
| `scripts/diagrams.py` | Mermaid diagrams from the models: state machines (per type too), class diagram, who-may-do-what |
| `examples/library/` | A worked example: a library's card and loans, from three process descriptions |
| `assets/` | The figures above, as SVG and as the HTML they were drawn in |

Both scripts use only the Python standard library (3.9+) and test themselves:

```sh
python3 scripts/check_model.py --selftest
python3 scripts/diagrams.py --selftest
python3 scripts/check_model.py examples/library
python3 scripts/diagrams.py states examples/library/card.json digital
```

## Drawings

`scripts/diagrams.py` writes Mermaid, which GitHub, GitLab and most editors draw as they are. For figures
people present, the MIT-licensed [diagram-design](https://github.com/cathrynlavery/diagram-design) skill
redraws that Mermaid as editorial diagrams (its Mermaid import), and draws what Mermaid cannot: lifecycle
phase maps with parts in their own lane, swimlanes for a move's flow across the user, the app, services and
staff. The two figures above were made with it; their sources are in `assets/`.

## Install

Claude Code: put the folder in `~/.claude/skills/` (for you) or `.claude/skills/` (for one project):

```sh
git clone https://github.com/borag/object-first-analysis ~/.claude/skills/object-first-analysis
```

Other agents that read `SKILL.md` skills can use the same folder.

## License

MIT
