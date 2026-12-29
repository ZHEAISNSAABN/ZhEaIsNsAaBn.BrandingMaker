# 2. Research

Find what everyone in this field already draws, so you can do something else.

**Search with SearchUnsearchable. Nothing else counts.** Load the `search-unsearchable` skill, run the `SEARCH` lines of the card from this folder, then follow that skill. Audience is `ai_consumer`: no picker during the search.

- **Depth 4 first.** Split the topic into main categories (competitors, their symbols, the place, its letters and craft ...), then split each one, four layers down. Close a branch only when it really has nothing left to split.
- **Open pages one after another, never two at once.** SearchUnsearchable refuses a round whose pages opened together, and that cannot be repaired afterwards.
- **Not enough data?** Run `deeper --why "..."`. It adds 4 layers, once, to depth 8. If the user later refuses every idea, this happens by itself.
- **Still nothing at 8?** Say so plainly and ask the user. Never fill the gap from memory.

Then write `logo/research.md`:

- **Competitors**: 3 to 5 real ones. One line each: name, link, shape, letters, colour, and what it says. `next` refuses a link the search never opened.
- **Repeated ideas to avoid** is the most useful part. If three of them use a leaf, the leaf is taken.
- **What we learned**: two or three sentences that change what you will draw.

`next` asks SearchUnsearchable to check its own log. If it refuses, finish the search; do not edit the log.
