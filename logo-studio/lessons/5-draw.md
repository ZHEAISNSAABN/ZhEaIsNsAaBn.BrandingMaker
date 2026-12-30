# 5. Draw

The logo of a room lives in its `mark.py`.

**The first four versions are only the shape**, in `#111111`: `LOGO = {"symbol": symbol()}`. No name, no layout, no colour. When the shape is good, the script grows into this (colours: `colour.md`):

```python
from logostudio import *
IDEA = "The Arabic noon, a bowl under a dot, as calm air settling"
UNIT = 60   # the main stroke; everything else is built from it

def symbol(heavy=0):
    bowl = stroke([toward(150, 400, 90), toward(500, 790, 0), toward(850, 400, 270)],
                  [(0, 120 + heavy), (.5, 190 + heavy), (1, 120 + heavy)])
    return Art().add(bowl, "#0f4c4a").add(circle(500, 385, 105 + heavy / 2), "#e2743b")

word = text("Naseem", "logo/fonts/Cairo-slnt-wght.ttf", 430, 600)
primary = beside(symbol(), word, "#0f4c4a", UNIT)   # above(...) puts the name under it
LOGO = {"primary": primary, "symbol": symbol(), "small": symbol(heavy=40)}   # "stacked" and "dark" are optional; "second" is needed when the brief has two scripts
```

## Drawing words

```python
from logostudio import *

circle(500, 500, 400) - circle(660, 420, 330)      # cut
rect(0, 0, 300, 300, radius=40) | circle(300, 0, 90)  # join; & keeps the overlap
curve([(500, 100), corner(900, 800), toward(300, 700, 180)])   # smooth, sharp, aimed
stroke([(100, 700), (400, 300), (900, 500)], [(0, 20), (.5, 140), (1, 20)], ends="round")
polygon([(0, 0), (400, 0), (200, 300)], radius=30)
repeat(shape, 6, around=(500, 500))
beside(symbol, word, "#111111", UNIT, gap=2, tall=1.6)   # a clean layout; above(...) the same, stacked
text("نسيم", "logo/fonts/X.ttf", size=400, weight=700, kashida={2: 1})
shape.move(dx, dy).scale(1.2).rotate(15).mirror().flip().at(x, y).fit(x, y, w, h)
Art().add(shape, "#0f4c4a").add(word, "#0f4c4a", lettering=True).put(other, dx, dy, scale=.5)
```

Plain points make a smooth curve. For a straight leg or a sharp turn write `corner(x, y)`.
`put` moves the top left corner of the other artwork to `dx, dy`; `add` leaves a shape where it was drawn.
y grows downward. `toward` angles: 0 right, 90 down, 180 left, 270 up. Work about 1000 units wide.

## Shape

- **Bones first, then flesh.** Find the pose with a few thin lines. Then give it weight. Then redraw the outline clean.
- **Few points.** Put them at the outer edges of a curve: top, bottom, left, right. Aim them with `toward`: 0, 90, 180 or 270 degrees; elsewhere use whole, simple angles.
- **A curve meets a straight line slowly.** A piece of a circle glued to a line shows a small bump, like a bone. Start the curve earlier and let it grow.
- **Build by joining and cutting**, not by tracing. Cut holes with `-`; never paint white on top.
- **Even weight, clear gaps.** Parts look equally bold, and no gap is thinner than about one twelfth of the width.
- **Round is friendlier, sharp is stricter.** Choose one; a single exception is where the eye goes.
- **Stable, not stiff.** Heavy at the foot, no lean without a reason, and a little asymmetry so it lives.

## Structure

**What it is made of, and how it sits.** The notes name both:

| Type | Fits | Careful |
|---|---|---|
| wordmark | a short, distinct name | a long name gets cluttered |
| initials, single letter | a long name; app icons | easily looks like another brand |
| symbol | a brand people already know | a new brand needs its name beside it |
| name + symbol | most new brands | must also work apart |
| emblem | clubs, tradition | breaks at small sizes |
| mascot | playful, families, sport | wrong for a formal brand |

`beside` and `above` do the arithmetic below. Change `gap` and `tall`, then trust your eye; a heavy symbol may need a smaller `tall`. Side by side fits wide places, stacked fits square ones. `built in` and `inside` are the hardest to keep readable.

**One size behind everything.** `UNIT` is usually the main stroke. Settle it when the shape is settled:

- **Thickness**: symbol lines and letter strokes belong to one family. Change the symbol's size, its stroke or the font weight, one at a time.
- **Lines**: beside each other, symbol and words share a top, a middle or a foot. Above each other, they share a left edge, a right edge or a middle.
- **Gaps**: whole or half units. Start with 1 to 1.5 small-letter heights between symbol and words.
- **Symbol height**: start near 1 to 1.2 capital heights beside the words, about 2 when stacked. Sources differ; your eye decides.
- A grid keeps a good idea tidy. It does not make a weak idea good, and neither does the golden ratio.

Broken on purpose? Say why in the script, and the user will read it: `MEANT = {"weight": "the heavy bowl is the idea itself"}`.

## The eye is not a ruler

Trust the picture over the numbers. These are starting values; experts disagree on the exact amounts:
- Round and pointed shapes look small next to flat ones. Let them go past the line by about 1 to 3 percent.
- Level strokes look heavier than upright ones. Make them slightly thinner.
- A shape in the exact middle looks low. Lift it a little.
- A circle beside a square needs to be a bit larger to look equal.
- White on dark looks fatter. Draw `dark` a little thinner instead of only changing its colour.

## Letters

- **A rich symbol wants plain letters.** One thing to remember, not two. Match the weight and the kind of corner.
- `studio.py font "Cairo"` fetches an open-licence family. Draw the name in three of them and look before you choose.
- **Space by eye**: straight beside straight needs most room, round beside round least. Use `kern={0: -20}`.
- **The white is half of the word.** The space between letters should look a little smaller than the space inside them, and even from left to right.
- **Heavy letters close up.** In a bold name check a, e and s: their holes must stay open at small size. Where two slanted strokes meet, thin them a little, or a dark spot appears.
- **Small needs more air, large needs less.** Open the spacing in the small version and close it a little on a sign.
- A short name may be unusual. Keep the part that makes each letter itself.
- No symbol? Then change one letter with purpose; do not decorate all of them.

## Look

`look A`, open the picture, and go through it in this order:
1. **Before and now**: is it better, or only different? Keep the better one.
2. **Black**: is the idea there without colour and without your words?
3. **Mirrored and upside down**: does another picture appear? Does one side pull?
4. **Points**: any crowd of red dots on a simple curve?
5. **Blurred**: what stays? That is all people remember.
6. **16 pixels**: still a clear shape? If not, redraw the small version heavier with fewer parts. Do not just shrink it.
7. **Structure**: the guide lines under the sheet. Which edges meet, and which only almost meet?

Write what you changed: `look A --fixed "..."`. One change at a time.
