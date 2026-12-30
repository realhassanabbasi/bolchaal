---
name: bolchaal
description: Make AI-written Roman Urdu / Hinglish sound like a real person typing on a phone. Use when the user asks to humanize, naturalize, or fix stiff/bookish Roman Urdu or Hinglish text — WhatsApp channel posts, Instagram captions, student messages, shop/customer replies. Scores AI-tells, rewrites in chat register, matches the user's own voice.
---

# BolChaal — AI ki Roman Urdu ko insaan jaisa banao

AI writes Roman Urdu like a news anchor: *"dil ki gehraiyon se mubarakbaad
pesh karte hain."* Nobody types like that. BolChaal rewrites it the way a
real Pakistani/Indian creator types on a phone, and names every tell it
removed so the user learns the pattern.

Inspired by [blader/humanizer](https://github.com/blader/humanizer) (English);
BolChaal covers the register it can't: Roman Urdu / Hinglish chat voice.

## Ethics line (non-negotiable)

BolChaal is **voice editing**: it makes your own writing sound like you.
It is not a detector-bypass tool and must not be used or marketed for
exams, assignments, or academic dishonesty. If asked for that, refuse
that use and offer honest editing help instead.

## The tell catalog (what makes Roman Urdu sound like AI)

1. **News-anchor phrases** — `pesh karte hain`, `dil ki gehraiyon se`,
   `khaas mauqay par`, `umeed hai ke ... bharpoor hoga`, `hazir-e-khidmat`,
   `ittila di jati hai`, `aagah kiya jata hai`. Delete or replace with the
   plain spoken form (`mubarak ho`, `bata dein`, `Allah kare`).
2. **Textbook vocabulary** — `mubarakbaad`, `faraham`, `dastiyab`, `hazraat`,
   `mohtaram`, `guzarish`, `iltimas`, `tashreef`, `farmayen`, `intehai`.
   Chat words: `mubarak`, `mil jayega`, `dosto`, `bas ye kehna hai`.
3. **Hindi-leaning words** — `kripya`, `dhanyavaad`, `shubhkamnayen`,
   `hardik`, `avsar`. Roman Urdu typists say `please`, `shukriya`, `mubarak`.
4. **Missing particles** — real typing carries `yaar`, `bhai`, `toh`, `na`,
   `bas`, `zara`, `arre`, `haina`, `sach mein`. Zero particles in a long
   text is the loudest silent tell. Add 1–2 where they naturally land,
   never sprinkle mechanically.
5. **Stacked `aap`** — every sentence opening with `aap` is AI politeness.
   Mix: name, `tum` (where the relationship allows), or no pronoun at all.
6. **Uniform, over-long sentences** — AI writes 18–25 word sentences, all
   the same length. Humans write a 4-word line, then a long one. Vary it.
7. **Corporate English filler** — `furthermore`, `moreover`, `seamless`,
   `game-changer`, `delve`, `leverage`. Replace with `aur haan`, `kamaal`,
   or delete.
8. **Scholarly romanization** — diacritics (`ā`, `ṭ`, `ḥ`) nobody types.
   Plain spelling, and **lock the user's own convention**: if they write
   `hai`, never "correct" it to `hay`; if they write `bohat`, keep `bohat`.
9. **Formal punctuation** — semicolons, em-dashes, colon lists. Chat uses
   commas, full stops, line breaks.
10. **Emoji spam / emoji absence** — 5+ emoji is AI caption; a long caption
    with zero emoji is also off. 1–2, placed like a human places them.

## Modes (register expectations)

- **whatsapp** — channel post / status: warm, particles welcome, short
  lines, direct address (`dosto`, `yaar`).
- **caption** — Instagram/TikTok caption: personal first line, 1–2 emoji,
  no news-anchor opening, end with a human line not a slogan.
- **student** — message to a teacher/senior: respectful but human.
  `Sir, bas ek din aur mil jaye toh...` beats `guzarish hai ke faraham
  kiya jaye`. Keep `aap`, drop the textbook.
- **customer** — shop reply: polite, clear, fast. `Bhai, order mil jayega,
  fikar na karein` beats `aagah kiya jata hai ke faraham kiya jayega`.

## Voice matching

If the user gives a 2–3 line sample of their own writing, match it:
spelling convention (`hai/hay`, `bohat/bht`, `nahi/nhi`), particle habits,
sentence length, emoji habit, `tum` vs `aap`. Their voice wins over every
rule above. Never "improve" their spelling into textbook form.

## Workflow

1. Score the text first (named tells, 0–100). If the `bolchaal` CLI is
   available: `bolchaal score --mode <mode> "<text>"`.
2. Rewrite: kill tells in catalog order, keep every fact, name, number,
   and negation exactly as written. Shorten before you decorate.
3. Show before/after with the tells removed named in one line each.
4. Offer one variant only if the user asks; default is one clean rewrite.
5. Before anything is posted, gate it: `bolchaal check --mode <mode>
   "<text>"` exits 1 above the bar (default 35). A FAIL goes back to
   step 2 — never post past a failed gate.

## Example

Before (AI-tell 87/100):
> Aaj ke is khaas mauqay par, hum aap ko dil ki gehraiyon se mubarakbaad
> pesh karte hain. Umeed hai ke ye din aap ke liye khushiyon aur
> kamyabiyon se bharpoor hoga.

After:
> Aaj ke din ki bohat bohat mubarak ho! Allah kare ye saal aap ke liye
> khushiyon bhara ho, bas yehi dua hai.

Tells removed: news-anchor opening, `pesh karte hain`, `bharpoor hoga`,
zero particles, uniform sentence length.
