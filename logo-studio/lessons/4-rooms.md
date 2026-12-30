# 4. Rooms

Four designers who cannot see each other find four different ideas. One designer finds one idea four times.

**If the host has helpers** (sub-agents), start one for each room, at the same time, and give it only the path of its `START.md`. Say nothing about the other rooms or your own ideas.
**No helpers?** Do the rooms one after another. Finish one before you open the next, and do not look back.

## The bar

- **One thing that is secretly two**, sharing the same line. People see the first at once and smile at the second. Both belong to this brand. If you must explain the second, it is not there.
- **It can be said over the phone** in 12 words or fewer, and the listener draws something close.
- **It works in black.** Calm, a strong outline, heavy at the foot, near a square.
- **It has a feeling.** A neat pattern of circles is not enough, and neither is a diagram or clip art.
- **If it feels familiar and is not yours, it belongs to someone else.** Change it.

A single image may win if it is clearly stronger. Say why in the notes.

## In your room, in this order

1. **Read `two-in-one.md`.** It shows eight ways to make two things meet.
2. **Fever.** About 40 rough drawings in `ideas.py`, black, fast, ugly allowed, very different from each other. Open the sheet: does each picture show what its name says? Blobs, near-repeats and things from the never-draw list are not counted. The first ten are the ones everybody has. `look A ideas`, open the sheet.

   ```python
   from logostudio import *
   IDEAS = {"01 kettle bird": Art().add(curve([...]) - circle(...)), ...}
   ```
3. **Rest, then choose.** Put the best six in `six.py` as `SIX = {...}`, a little cleaner. `look A six`. Compare two at a time, large and tiny. Keep two.
4. **Clean up the two** in `six.py`, leave the other four in it, look again, and choose one. Write in the notes why the other lost.
5. **Redraw that one** in `mark.py` (lesson 5), again and again, one change at a time. The sheet shows the new version beside the last one: keep the better, not the newer. Five really different shapes are the least. **The first four are the shape alone**, `LOGO = {"symbol": ...}`, in black. Moving, scaling or colouring is not a new shape.
6. **Turn it.** Look at it mirrored and upside down. A rude, sad or silly second picture ends the idea.
7. **Now colour** (`colour.md`), with a reason, then the name in a plain bold face, the small version, and a version for dark ground. `beside` and `above` place the name for you. What is joined in the idea stays joined in the small version.
8. **Would the owner wear it on a cap?** Clever is not enough; it must also be good to look at.
9. **Neat but no feeling? Go back to 2.** Drawing it better does not save a weak idea.

## Notes

`notes.md` in your room, honest and short:

```
Name: Kettle bird
Phone: a kettle whose spout is a singing bird
First: a kettle
Second: a small bird
Strangers: tea, morning, bird, warm, home
Wrong: could be a watering can
Nearest: a coffee chain with a bird in a circle
Weak: the beak is thin at 16 pixels
Type: name + symbol, because nobody knows the name yet
Layout: side by side, because the shop sign is wide
Avoid 1: no steam lines anywhere
```

- `Strangers`: five words someone would say who knows nothing about the brand.
- `Second: none, because ...` when one image is stronger alone. A line for the colour and one for the idea that lost are welcome.
- One `Avoid N:` line for each line of the brief's Must avoid. If it breaks one, start with `breaks it`, and change the logo.

Three finished rooms are enough. An empty room may stay empty; do not force a weak logo.
