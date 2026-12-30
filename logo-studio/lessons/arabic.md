# Arabic letters

Read this when the brief has an Arabic name.

## How the script is measured

Arabic has its own ruler, about a thousand years old: **the dot of the pen**, a square standing on its corner. Every letter is counted in dots.

- **Make the dot your `UNIT`** when the Arabic leads. Its size is the thickness of the pen.
- **The alif sets the style.** About 5 dots tall is the everyday book hand (naskh), 7 is the grander thuluth, 9 is the tall muhaqqaq. Short looks friendly, tall looks formal.
- **Sister parts match.** The bowls of س ص ن are one family, and so are the eyes of ص and ط. If you change one, change them all.
- **It is not one line but layers.** Dots and marks live above and below the body. Give them their own room; they are not decoration you can move freely.
- The stroke swells and thins as a pen would. An Arabic word of one even thickness is a choice (modern, geometric), not the normal case.

## Beside Latin

- Never add spacing to Arabic; the letters join. To widen a word use `kashida={position: 1}` after a letter that connects.
- `heights(font, size)` gives real heights. Set them so both scripts look equally big; Arabic usually needs to be larger.
- Give both the same darkness. Look at the blurred view: one grey, not two.
- Watch the tails below the line (م ع ح ي). They hit whatever stands under them.
- Never turn or flip Latin letters into Arabic ones.
- Ask a native reader to read the finished word. You are not a substitute.
