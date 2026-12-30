# Contributing to BolChaal

**Apni wali line add karo.** BolChaal gets better every time a real
creator adds a stiff line they actually received and the human version
they actually sent. That pair is worth more than any rule invented in
the abstract.

## The easiest contribution: a before/after pair

Add one line to `data/pairs.jsonl`:

```json
{"mode": "caption", "before": "stiff AI-style text", "after": "how a person really typed it"}
```

Rules for a pair:

- `mode` is one of `whatsapp`, `caption`, `student`, `customer`.
- `before` should sound like a news anchor; `after` should sound like
  a phone. Keep the same facts, names, and numbers in both.
- Write `after` in your own spelling convention (`hai`/`hay`,
  `bohat`/`bht`) — your voice is the data, do not textbook it.
- A test enforces that every `after` scores lower than its `before`.
  If yours does not, that is useful too: open an issue with the pair
  and say why the score is wrong.

## Adding a tell or a replacement

Rules live in `bolchaal/data/tells.json` — phrases, formal vocabulary,
particles, and stiff-to-natural replacements. Add the phrase, then run
the tests: if a pair relied on the old behaviour, the suite will say so.

## Before you open a PR

```console
$ python3 -m unittest discover -s tests
```

All tests must pass. Zero dependencies is a hard rule: standard
library only, Python 3.8+.

## The ethics line

BolChaal is voice editing for your own writing. Contributions that
market it as detector evasion or add an academic mode will not be
merged — see the Ethics section in the README.
