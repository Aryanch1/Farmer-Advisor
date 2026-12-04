# Farmer Advisor

A small, fully offline tool that answers everyday farming questions in plain
words. A farmer types a question the way he would ask it, and gets short,
practical steps from a curated knowledge base: crop care by season, pest and
disease symptoms with first response steps, fertilizer basics per crop, water
and irrigation guidance, soil health, seed selection, harvest storage, and how
government support (crop insurance PMFBY, Kisan Credit Card, drip subsidy)
fits the situation.

Every answer ends with the local next step, because serious problems should be
seen by a person nearby: the Krishi Vigyan Kendra (KVK), the agriculture
office, or the soil testing centre.

## Who it helps

- Small and marginal farmers who need a quick, sensible first answer before
  spending money on seed, fertilizer or sprays.
- Farmers in areas with weak internet: the whole tool runs offline, from one
  JSON file. No account, no network, no cost.
- Extension workers and family members who help farmers and want consistent,
  careful guidance to start a conversation.

## Coverage

- **33 topics** across **6 crops plus general farming**: paddy (rice), wheat,
  cotton, tomato, onion, maize, and general topics (soil health and soil
  testing, monsoon planning, drip irrigation, compost, stored grain pests,
  crop insurance PMFBY, Kisan Credit Card, seed selection, weed management).
- A **season helper**: give a crop and a month, and it returns the season
  stage and the 3 most useful topics for that stage, from sowing calendars
  stored in the knowledge base.

## Install

Needs Python 3. The command line tool uses only the standard library. The web
API needs Flask:

```bash
pip install flask
```

## How to use

### Command line: ask a question

```bash
python advise.py "stem borer is damaging my paddy"
```

Real output:

```
Paddy pests: stem borer and leaf folder

1. Walk the field every 3 to 4 days and look closely: dead central shoots (dead hearts) point to stem borer; leaves folded lengthwise with a green caterpillar inside point to leaf folder.
2. Remove and bury or burn badly damaged tillers and egg masses you can see; do not throw them on the bund where moths can still emerge.
3. Keep the field clean of weeds on the bunds, because many pests hide there between attacks.
4. Set up light traps or pheromone traps (about 4 to 5 per acre) in the evening to catch moths early and know when the attack is building.
5. Spray only when damage crosses the local limit (roughly 5 percent dead hearts or 10 percent folded leaves); choose a spray recommended for paddy stem borer or leaf folder in your state and follow the label dose exactly.

Caution: never mix two insecticides together and never exceed the label dose. Wear gloves and a mask, spray in calm weather, and keep children and cattle away from the field for the period written on the label.

Next step near you: take a photo and a damaged tiller to your nearest Krishi Vigyan Kendra (KVK) or agriculture office so the pest is identified correctly before you spend money on sprays.
```

```bash
python advise.py "how much fertilizer dose for my wheat"
```

Real output (shortened): the answer is the "Wheat fertilizer basics" topic,
with the general dose (about 45 to 50 kg nitrogen, 25 kg phosphorus and 15 kg
potash per acre), how to split it across irrigations, the zinc note, and the
caution to get a soil test at the soil testing centre before the season.

### Command line: season helper

```bash
python advise.py season tomato 6
```

Real output:

```
Tomato in month 6: Transplanting and early growth

Most useful topics for this stage:
- Tomato fertilizer and calcium care
- Drip irrigation basics
- Tomato nursery and transplanting
```

Crop names and common aliases both work: `rice` and `paddy`, `corn` and
`maize` give the same answers.

### Web API

```bash
python app.py
```

```bash
curl -X POST localhost:5000/ask -H 'Content-Type: application/json' \
  -d '{"question": "whitefly is troubling my cotton"}'

curl -X POST localhost:5000/season -H 'Content-Type: application/json' \
  -d '{"crop": "tomato", "month": 6}'
```

`POST /ask` returns JSON with `matched`, the `topic`, the `crop`, and the full
`answer` text. `POST /season` returns the crop, month, `stage`, and the list
of topic titles. `GET /health` returns the status and topic count.

### When the base has no answer

The tool never invents advice. For a question outside the base (for example,
"how do I repair my tractor engine gearbox") it says so plainly, lists the
crops and topics it does cover, and points the farmer to the KVK or
agriculture office.

## How it works

1. **Knowledge base** (`knowledge.json`): 33 hand-written topics. Each topic
   has a crop, a title, question keywords, the answer as numbered practical
   steps, a caution line wherever chemicals or money are involved, and an
   escalation line naming the local next step. The same file holds each
   crop's sowing calendar used by the season helper.
2. **Matching** (`advisor.py`): the question is broken into words. Each topic
   scores points for every keyword found (full phrases score more than single
   words). If the question names a crop, topics for that crop get a strong
   boost and topics for other crops are pushed down, so a paddy question
   never receives a wheat answer. The best topic must cross a minimum score,
   otherwise the honest fallback is returned instead of a guess.
3. **Answer format**: title, numbered steps, the caution line, and the
   escalation line. Short, practical, in simple words.
4. **Season helper**: the crop's calendar in the JSON maps months to a stage
   (nursery, transplanting, pest watch, harvest, off-season) and to the 3
   topic ids most relevant at that stage.
5. **Interfaces**: `advise.py` (command line) and `app.py` (Flask API) are
   thin wrappers over the same engine, so both always agree.

## Safety note

This tool gives **general guidance only**. Doses are common general doses,
not a prescription for your field. Soil differs from plot to plot, pest and
disease identification needs eyes on the crop, and scheme rules change by
state and season. Before spending serious money on chemicals, fertilizer or
equipment, confirm with a soil test and with your local agriculture office or
KVK. For anything serious or fast-spreading, go there first, not last.

## Adding a crop or topic

1. Add topics to `knowledge.json` under `topics`: give each a unique `id`,
   the `crop`, a `title`, `keywords` in the words a farmer would type,
   `steps` as numbered practical actions, a `caution` where chemicals or
   money are involved (otherwise `null`), and an `escalation` line.
2. For a new crop, add it under `crops` with its `aliases` and a `calendar`:
   month ranges mapped to a stage name and the 3 most useful topic ids.
3. Run the tests to confirm the base still loads and matches correctly.

## Tests

```bash
python -m unittest discover -s tests -v
```

13 tests, all passing: knowledge base size and completeness, the paddy pest
question matching with steps and caution, the wheat fertilizer match, crop
alias handling, the honest fallback, the tomato June season result, and the
three API endpoints.

## Project structure

```
farmer-advisor/
├── knowledge.json   the offline knowledge base (33 topics, 6 crop calendars)
├── advisor.py       matching engine, answer formatting, season helper
├── advise.py        command line interface
├── app.py           Flask web API (POST /ask, POST /season, GET /health)
├── tests/
│   └── test_advisor.py
├── LICENSE          MIT, Copyright (c) 2026 Aryanmouli Cherupalli
└── README.md
```

## License

MIT. Copyright (c) 2026 Aryanmouli Cherupalli.
