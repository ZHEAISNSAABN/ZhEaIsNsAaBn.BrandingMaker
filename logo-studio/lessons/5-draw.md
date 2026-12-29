# 5. Draw

One script per logo: `logo/marks/A.py`, `B.py`, `C.py`.

```python
from logostudio import *
IDEA = "The Arabic noon, a bowl under a dot, as calm air settling"
UNIT = 60   # the main stroke; everything else is built from it

def symbol(heavy=0):
    bowl = stroke([toward(150, 400, 90), toward(500, 790, 0), toward(850, 400, 270)],
                  [(0, 120 + heavy), (.5, 190 + heavy), (1, 120 + heavy)])
    return Art().add(bowl, "#0f4c4a").add(circle(500, 385, 105 + heavy / 2), "#e2743b")

word = text("Naseem", "logo/fonts/Cairo-slnt-wght.ttf", 430, 600)
primary = Art().put(symbol()).add(word.move(1000, 300), "#0f4c4a", lettering=True)
LOGO = {"primary": primary, "symbol": symbol(), "small": symbol(heavy=40)}   # "stacked" is optional; "second" is needed when the brief has two scripts
```

## Shape

- **Few points.** Put them at the outer edges of a curve: top, bottom, left, right. Aim them with `toward`: 0, 90, 180 or 270 degrees.
- **Build by joining and cutting**, not by tracing. Cut holes with `-`; never paint white on top.
- **One idea, few sizes.** Repeat the same thickness, the same radius, the same angle. Relations make a mark look meant.

## Structure

Decide `UNIT` first, before the first curve. Added afterwards, a grid only decorates.

- **Thickness**: symbol lines and letter strokes belong to one family. Change the symbol's size, its stroke or the font weight, one at a time.
- **Lines**: beside each other, symbol and words share a top, a middle or a foot. Above each other, they share a left edge, a right edge or a middle.
- **Gaps**: whole or half units. Start with 1 to 1.5 small-letter heights between symbol and words.
- **Symbol height**: start near 1 to 1.2 capital heights beside the words, about 2 when stacked. Sources differ; your eye decides.
- **Build order**: words first, then the symbol to match them, then the layouts.
- A grid keeps a good idea tidy. It does not make a weak idea good, and neither does the golden ratio.

## The eye is not a ruler

Trust the picture over the numbers. These are starting values; experts disagree on the exact amounts:
- Round and pointed shapes look small next to flat ones. Let them go past the line by about 1 to 3 percent.
- Level strokes look heavier than upright ones. Make them slightly thinner.
- A shape in the exact middle looks low. Lift it a little.
- A circle beside a square needs to be a bit larger to look equal.

## Letters

- `studio.py font "Cairo"` fetches an open-licence family. Try three fonts before you choose.
- Match the letters to the mark: same thickness, same kind of corner.
- **Space by eye**: straight beside straight needs most room, round beside round least. Use `kern={0: -20}`.
- Changing one letter with purpose beats decorating all of them.

## Arabic and Latin together

- Never add spacing to Arabic; the letters join. To widen a word use `kashida={position: 1}` after a letter that connects.
- `heights(font, size)` gives real heights. Set them so both scripts look equally big; Arabic usually needs to be larger.
- Give both the same darkness. Look at the blurred view: one grey, not two.
- Watch the tails below the line (م ع ح ي). They hit whatever stands under them.
- Never turn or flip Latin letters into Arabic ones.
- Ask a native reader to read the finished word. You are not a substitute.

## Look

`look A`, open the picture, and go through it in this order:
1. **Full size**: does it say the idea without the words?
2. **Black**: still the same logo?
3. **Blurred**: what stays? That is all people remember.
4. **Upside down**: does one side pull? Are gaps even?
5. **16 pixels**: still a clear shape? If not, redraw the small version heavier with fewer parts. Do not just shrink it.
6. **Points**: any crowd of red dots on a simple curve?
7. **Structure**: the guide lines under the sheet. Which edges meet, and which only almost meet?

Write what you changed: `look A --fixed "..."`. Two looks are the least; good marks take five or more.
