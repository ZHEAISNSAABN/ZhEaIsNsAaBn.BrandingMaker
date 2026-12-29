# 4. Ideas

The first ideas are the ones everybody has. Go past them.

Write at least 12 in `logo/ideas.py`, black only, rough, quick:

```python
from logostudio import *
IDEAS = {"01 rising sail": Art().add(curve([...]), "#111111"), ...}
```

Ways to find them:
- **Word map**: branch out from the name and the direction; draw the nouns.
- **Join two things** in one shape: a letter that is also an object.
- **Empty space**: what can the hole be?
- **Letters**: every letter of the name, in each script. In Arabic, dots and bowls are gifts.
- **Take one idea to the extreme**: fewer parts, then fewer again.

Most of the 12 should follow the chosen direction; let two or three disobey.

Run `look ideas`, open it, and judge **only the idea**. Finish does not matter yet. For each ask:
1. Can I say it in one short sentence?
2. Would I remember it tomorrow and draw it from memory?
3. Is it one of the repeated ideas from research? Drop it.

Then `ask --keep "03,07,11"` with your strongest one to three. Nothing strong? Draw more; do not send weak ones. Still nothing? `deeper --why "..."` searches 4 layers further.

If the user taps "None, try again", `next` goes back to research at depth 8. Use what it finds to draw **new** ideas; the refused ones are not accepted again.
