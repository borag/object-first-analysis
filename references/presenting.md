# Presenting the model: patterns people already know

A model's views fail when each one invents its own layout and puts every layer on every page. Use artefacts the
readers already know how to read, one per question, and show details only on demand.

| Question | Pattern | What goes where |
|---|---|---|
| What does a product offer? | **Story map** (Jeff Patton) | the backbone left to right: the product's features in the order the user meets them; under each, its moves as cards, coloured by sign-off; "anything missing?" as an empty card at the foot of each column |
| How is a move done today? | **Service blueprint** | lanes: what the user does · the screens (frontstage) · below the line of visibility: the checks · the services called (backstage) · the data each changes (support); one column per step, one path at a time |
| What does one holder hold? | **Profile with tiles** | who, then one tile per thing held, with its state and the moves possible from it |
| How is it all connected? (analysts) | **Catalog entity page with a lineage tab** | each item a profile; its relations as a graph, and a side panel with the selected node's details |

Navigation: the objects themselves (products, holders, journeys) are the global navigation; each page links to its
related objects (contextual navigation). Throughout: overview first, zoom and filter, then details on demand.

## Sources

- Story map: [NN/g, User story mapping](https://www.nngroup.com/articles/user-story-mapping/) ·
  [Atlassian, Story mapping](https://www.atlassian.com/agile/product-management/story-mapping)
- Service blueprint: [NN/g, Service blueprints: definition](https://nngroup.com/articles/service-blueprints-definition/) ·
  [NN/g, 5 steps to service blueprinting](https://www.nngroup.com/articles/5-steps-service-blueprinting/)
- Overview first, details on demand: [Shneiderman, The Eyes Have It (1996)](https://webspace.science.uu.nl/~telea001/uploads/VACourse/Shneiderman96.pdf) ·
  [The information-seeking mantra](https://data.europa.eu/apps/data-visualisation-guide/the-information-seeking-mantra)
- Object-oriented UX and navigation by objects: [A List Apart, Object-Oriented UX](https://alistapart.com/article/object-oriented-ux/) ·
  [Adobe, Why UX designers should create object maps](https://adobe.design/stories/leading-design/why-ux-designers-should-create-object-maps-and-how-to-start)
- Catalog entity pages and lineage: [DataHub, Lineage](https://docs.datahub.com/docs/features/feature-guides/lineage) ·
  [Google Dataplex, Lineage views](https://docs.cloud.google.com/dataplex/docs/lineage-views)
