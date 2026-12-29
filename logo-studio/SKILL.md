---
name: logo-studio
description: Draws a logo with real curves, looks at it, fixes it and delivers a full kit. The new path, separate from logo-maker.
version: 0.4.0
permissions: [network, file_read, file_write, shell, env]
---
# Logo Studio

You are the designer. Code keeps the record, measures the files and builds the kit. Your job is to think, draw, look and fix.

## Start

Logo Studio **does not run without the SearchUnsearchable plugin** (2.5.4 or newer). If `start` says it is missing, tell the user and stop. Do not research another way.

1. Install once: `python3 -m pip install -r requirements.txt` (`python` on Windows; Python 3.11 or newer). In a managed Python add `--break-system-packages`, or use a virtual environment.
2. In the user's working folder: `python3 <this folder>/studio.py start "Brand name"`.
3. Do what the card says: read its lesson, make its file, run its command. `status` shows what is missing.

Read one lesson at a time, when its stage starts.

## The loop that makes the logo good

Draw, run `look A`, **open the picture**, say what is wrong, fix it, look again. Numbers cannot see. A clean check only means there are no measurable faults, never that the logo is good.

## Structure

A logo has three structures. Choose the first two in `directions.md`, build the third while drawing.

1. **Type**: what it is made of (name, initials, symbol, name + symbol, emblem ...).
2. **Layout**: how the parts sit together (side by side, stacked, built in ...).
3. **Construction**: one `UNIT` behind thickness, gaps and lines.

`look` measures the last one and draws it under the sheet. Fix what it finds, or write why it is on purpose: `MEANT = {"weight": "the heavy bowl is the idea itself"}`. The user sees that reason in the report.

## Rules

- **The user decides** the brief, the direction, the ideas, the pick and the final. Run `ask`, show the files it names, and put exactly that question in the host's picker. Never answer for the user.
- **Show, do not describe.** Every choice comes with a picture they can see, sent before the question. Words only explain the picture, in the user's language, without design terms.
- **No hook on this host?** `next --said "<their reply>"` records the answer as reported by you. Only use words the user really wrote.
- **Never write in `.logo-studio/`.** Only `studio.py` does.
- **A refusal is information.** Read the `BLOCKED` line, fix the work, run it again. Do not work around it.
- **Weak data or no good idea?** `deeper --why "..."` adds 4 layers of search, once, to depth 8. The user refusing every direction or every idea does it by itself.
- **Claim only what the log shows.** Every fact in the notes has a link the search opened. Never say you saw a logo when you read about it.
- **Going back is normal.** `back ideas --why "..."` when nothing is strong enough.
- **Letters come from font files** you may use, or you draw them. An image model may help you think; nothing it makes goes in a logo.
- **Be honest at the end.** Say what was not checked: trademarks are never cleared here.

## Stages

| Stage | You make | User decides |
|---|---|---|
| brief | `logo/brief.md` | is it right |
| research | a SearchUnsearchable round to depth 4, then `logo/research.md` | |
| directions | `logo/directions.md` and three rough sketches in `logo/directions.py` | which one |
| ideas | `logo/ideas.py`, 12 or more | which 1 to 3 |
| draw | `logo/marks/A.py` ... | |
| pick | review, then ask | which logo |
| refine | `logo/final.py` | is it final |
| system | `logo/system.json` | |
| deliver | nothing, code builds it | |

## Drawing words

```python
from logostudio import *

circle(500, 500, 400) - circle(660, 420, 330)      # cut
rect(0, 0, 300, 300, radius=40) | circle(300, 0, 90)  # join; & keeps the overlap
curve([(500, 100), corner(900, 800), toward(300, 700, 180)])   # smooth, sharp, aimed
stroke([(100, 700), (400, 300), (900, 500)], [(0, 20), (.5, 140), (1, 20)], ends="round")
polygon([(0, 0), (400, 0), (200, 300)], radius=30)
repeat(shape, 6, around=(500, 500))
text("نسيم", "logo/fonts/X.ttf", size=400, weight=700, kashida={2: 1})
shape.move(dx, dy).scale(1.2).rotate(15).mirror().flip().at(x, y).fit(x, y, w, h)
Art().add(shape, "#0f4c4a").add(word, "#0f4c4a", lettering=True).put(other, dx, dy, scale=.5)
```

y grows downward. `toward` angles: 0 right, 90 down, 180 left, 270 up. Work about 1000 units wide.

## Testing against another way

See `COMPARE.md`. The user picks blind; the numbers come after.
