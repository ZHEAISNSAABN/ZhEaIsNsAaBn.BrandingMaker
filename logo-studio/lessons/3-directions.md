# 3. Directions

Agree on where to go before drawing. It is cheap to change now.

- Three directions, really different in **thinking**, not in style. For example: something the brand does, something from its place, something in its letters.
- For each: the idea, why it fits the brief, what shapes and weight it leads to, and its risk.
- Each one names its **structure**, with the reason:

```
Type: name + symbol, because nobody knows the name yet
Layout: side by side, because it lives in website headers and on vans
Avoid 1: no leaf anywhere, the green comes from the field lines
```

One `Avoid N:` line for each line of the brief's **Must avoid**, in the same order. Be honest: start it with `breaks it` when it does, then change the direction or ask the user to change the brief.

| Type | Fits | Careful |
|---|---|---|
| wordmark | a short, distinct name | a long name gets cluttered |
| initials | a long or hard name | new people may need the full name beside it |
| single letter | app icons, next to the name | easily looks like another brand |
| symbol | a brand people already know | a new brand is not recognised |
| name + symbol | most new brands | must also work apart when small |
| emblem | schools, clubs, tradition | breaks at small sizes; plan a second mark |
| mascot | playful, families, sport | wrong for a formal brand |

| Layout | Fits |
|---|---|
| side by side | wide, low places: headers, signs |
| stacked | square or narrow places: packs, profiles |
| built in | the symbol grows out of a letter; hardest, most memorable |
| inside | emblem |
| alone | words only, or symbol only |

- A symbol that shows what you sell helps a **new** brand, helps a known one less, and hurts when the product is unpleasant.
- A picture symbol works best when the name is a real thing. Do not lock the brand to one product.
- **Sketch each one.** Most people cannot see a logo in a sentence. Put a rough sketch of all three in `logo/directions.py`, with the same names as in `directions.md`:

```python
from logostudio import *
SKETCHES = {"Tower": {"logo": Art()..., "symbol": Art()...}, "Letter": {...}, "Edge": {...}}
```

- Two scripts in the brief? Add `"second": Art()...` to each: the same logo with the other name.
- Run `look directions`. Code shows each one on paper, on a phone, on a shop and on a bag. Open the picture and ask: does it say the idea **without** my text? Does the name still read right? If not, draw it again.
- Give the three the same finish. A nicer drawing wins for the wrong reason.
- **All refused?** Ask in one line what did not fit. Code keeps the refused sheet in `logo/shown/`, searches 4 layers deeper once, and does not accept the same directions again.
- When you ask, send the picture first. Then one plain sentence and one weakness for each.
- One honest favourite is fine. Say why, then let the user choose.
