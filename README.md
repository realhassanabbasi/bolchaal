# BolChaal

**AI ki Roman Urdu ko insaan jaisa banao** — make AI-written Roman Urdu
sound like a real person typing on a phone.

Ask any chatbot for a Roman Urdu caption and you get a news anchor:

> *Aaj ke is khaas mauqay par, hum aap ko dil ki gehraiyon se mubarakbaad
> pesh karte hain. Umeed hai ke ye din aap ke liye khushiyon aur
> kamyabiyon se bharpoor hoga.*

Nobody in Pakistan or India types like that. BolChaal scores how
"AI-sounding" Roman Urdu/Hinglish text is — every point named and
inspectable — and rewrites the stiff phrases into chat register.
Zero dependencies, no API, deterministic rules you can read.

**Playground:** paste text, get the score, tells, and rewrite in your
browser — `docs/index.html` (single file, zero external requests).

## Hero example

```console
$ bolchaal score --mode caption "Aaj ke is khaas mauqay par, hum aap ko dil ki gehraiyon se mubarakbaad pesh karte hain. Umeed hai ke ye din aap ke liye khushiyon aur kamyabiyon se bharpoor hoga."
AI-tell: 87/100 — pakka AI jaisa — news anchor register (mode: caption)
  +36 news_anchor_register [pesh karte hain, dil ki gehraiyon se, khaas mauqay par, is khaas mauqay, bharpoor hoga, bharpoor ho]
      fix: News-anchor jumlay hatao; waisa likho jaisa phone par likhte ho.
  +24 textbook_vocabulary [bharpoor, mauqay, mubarakbaad, pesh]
      fix: Kitabi alfaaz roz-marra ke alfaaz se badlo (mubarakbaad -> mubarak).
  +15 missing_particles
      fix: Ek bhi particle nahi (yaar/bhai/toh/na/bas). Insaan ki typing mein ye khud aa jate hain.
  +8 zero_chat_markers
      fix: Poora text saaf-suthra kitab jaisa hai; ek bhi chat wali nishani nahi.
  +4 caption_no_emoji
      fix: Caption mode: itna lamba caption bina emoji ke ajeeb lagta hai.
```

```console
$ bolchaal fix --mode caption "Aaj ke is khaas mauqay par, hum aap ko dil ki gehraiyon se mubarakbaad pesh karte hain. Umeed hai ke ye din aap ke liye khushiyon aur kamyabiyon se bharpoor hoga."
Aaj ke din, hum aap ko bohat bohat mubarak ho. Allah kare ye saal aap ke liye khushiyon bhara ho.

AI-tell: 87 -> 19 (mode: caption)
Changes: umeed hai ke ye din aap ke liye khushiyon aur kamyabiyon se bharpoor hoga -> Allah kare ye saal aap ke liye khushiyon bhara ho; dil ki gehraiyon se mubarakbaad pesh karte hain -> bohat bohat mubarak ho; aaj ke is khaas mauqay par -> aaj ke din
Suggestion: Ek particle apne haath se jodo jahan natural lage: bas, sach mein, wallah, toh
```

## Install

```console
$ pip install git+https://github.com/realhassanabbasi/bolchaal
```

Or clone and run `python3 -m bolchaal ...` — Python 3.8+, nothing else.

## Usage

```console
$ bolchaal score --mode whatsapp "Mohtaram hazraat, ittila di jati hai ke kal program muqarrar kiya gaya hai."
$ bolchaal fix --mode customer "Janab, guzarish hai ke aap ka order faraham kiya jayega."
$ echo "stiff text yahan" | bolchaal score --json
```

## Publish gate (`check`, new in v0.2.0)

`score` informs; `check` decides. It exits `1` when the AI-tell score
is above the bar (default 35), so a stiff caption fails a script or CI
job instead of going out in news-anchor register:

```console
$ bolchaal check --mode caption "Aaj ke is khaas mauqay par, hum aap ko dil ki gehraiyon se mubarakbaad pesh karte hain. Umeed hai ke ye din aap ke liye khushiyon aur kamyabiyon se bharpoor hoga."
FAIL — AI-tell: 87/100, bar 35 (mode: caption) — pakka AI jaisa — news anchor register
  +36 news_anchor_register
  +24 textbook_vocabulary
  +15 missing_particles
  +8 zero_chat_markers
  +4 caption_no_emoji
  post karne se pehle `bolchaal fix` chala lo
$ echo $?
1
```

Natural text passes with exit `0`. Move the bar with `--max N`
(a score exactly at the bar passes), or take `--json` for pipelines.
In Python: `from bolchaal import check`.

Modes adjust register expectations — how much particle absence and
stacked `aap` count against you:

| Mode | For | Register |
|---|---|---|
| `whatsapp` | channel post / status | warm, particles expected |
| `caption` | Instagram/TikTok caption | personal, 1–2 emoji expected |
| `student` | message to a teacher | respectful but human |
| `customer` | shop/customer reply | polite, clear, fast |

## What it catches (named tells)

News-anchor phrases (`pesh karte hain`, `dil ki gehraiyon se`) ·
textbook vocabulary (`mubarakbaad`, `faraham`, `hazraat`) · Hindi-leaning
words (`kripya`, `dhanyavaad`) · missing particles (`yaar/bhai/toh/na/bas`) ·
stacked over-polite `aap` · over-long and uniform sentences · English
corporate filler (`furthermore`, `seamless`, `game-changer`) · scholarly
romanization diacritics (`ā`, `ṭ`) · formal punctuation · emoji spam.
Full catalog with fixes: [SKILL.md](SKILL.md). Rules live in
`bolchaal/data/tells.json` — read them, argue with them, PR them.

## Examples (new in v0.2.1)

Three runnable scripts in `examples/` — no install needed from a clone,
and a test runs each one so the output below can never go stale:

```console
$ python3 examples/score_caption.py   # every named tell, with fixes
$ python3 examples/fix_and_check.py   # 87/100 FAIL -> fixed -> 19/100 PASS
$ python3 examples/modes.py           # same text in whatsapp/caption/student/customer
```

`modes.py` shows why mode matters: one stiff announcement scores
21 (whatsapp), 25 (caption), 12 (student), 12 (customer) — chat
modes expect particles, respectful modes forgive more.

## Agent skill

[SKILL.md](SKILL.md) is a drop-in agent skill: tell catalog, per-mode
register rules, and voice matching from a 2–3 line sample of your own
writing (your spelling convention always wins). Inspired by
[blader/humanizer](https://github.com/blader/humanizer), which covers
English; BolChaal covers the Roman Urdu/Hinglish register it can't.

## Dataset

`data/pairs.jsonl` — 100 before/after pairs (stiff AI-style text → human
rewrite), tagged by mode, each with before/after scores. Honest
provenance: 10 handcrafted pairs + 90 template-expanded from scenario
frames (occasions, topics, customer problems). A test enforces that
every pair's rewrite scores lower than its original. Real creator pairs
welcome — *"apni wali line add karo"* is the contribution flywheel.
See [CONTRIBUTING.md](CONTRIBUTING.md) for how to add a pair or a tell.

## Development

```console
$ python3 -m unittest discover -s tests   # 27 tests, zero dependencies
```

## Honest limits (v0.2.1)

- `fix` is **rule-based phrase replacement**, not an LLM rewrite. It kills
  known stiff phrases; sentence restructuring and particle placement are
  suggested, not faked. For a full rewrite, use the SKILL.md with your
  agent.
- The score is an **AI-tell register score**, not an AI detector. It
  measures how stiff/bookish the text sounds, with every point explained.
- Tell lists are still small (~60 phrases, ~45 formal words). Roman Urdu
  has regional registers this doesn't know yet.
- Hinglish shares the same spoken register and works day one, but the
  catalog leans Pakistani Roman Urdu.

## Ethics

BolChaal is **voice editing** — making your own writing sound like you,
for creators, channels, students writing to teachers, and shops replying
to customers. It is not marketed as detector evasion and has no academic
mode. Don't use it to disguise work that isn't yours.

## Sister project

[LikhSaaf](https://github.com/realhassanabbasi/likhsaaf) guards the input
side (your messy typing → AI); BolChaal fixes the output side (AI → your
audience).

## License

MIT — see [LICENSE](LICENSE).
