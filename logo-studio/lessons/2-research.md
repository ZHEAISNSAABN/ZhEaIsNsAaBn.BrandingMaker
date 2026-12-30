# 2. Research

Find what everyone in this field already draws, so you can do something else.

**Search with SearchUnsearchable. Nothing else counts.** Load the `search-unsearchable` skill, run the `SEARCH` lines of the card from this folder, then follow that skill. Audience is `ai_consumer`: no picker during the search.

- **Depth 4 first.** Split the topic into main categories (competitors, their symbols, the place, its letters and craft ...), then split each one, four layers down. Close a branch only when it really has nothing left to split.
- **Open pages one after another, never two at once.** SearchUnsearchable refuses a round whose pages opened together, and that cannot be repaired afterwards.
- **Not enough data?** Run `deeper --why "..."`. It adds 4 layers, once, to depth 8. If the user later refuses every logo, this happens by itself.
- **Still nothing at 8?** Write what is missing under `## Limits`, say so plainly and ask the user. Never fill the gap from memory.

Then write `logo/research.md`:

- **Competitors**: 3 to 5 real ones. One line each: `- Name: link, shape, letters, colour, what it says [text]`.
  - The link is the brand's **own site or own social page**. An article about it may be added, but does not count as one of the three.
  - **See three of them.** Save their logos in `logo/seen/` and open the pictures. No way to get pictures here? Ask the user for screenshots. Still none? Write `Pictures: why not` under `## Limits`; the user will hear it.
  - End with how you know its look: `[text]` when you read about it, `[picture: logo/seen/name.png]` when you opened that picture. Reading a page is not seeing its logo.
- **Repeated ideas to avoid** is the most useful part. If three of them use a leaf, the leaf is taken. End it with one line for the code: `Never draw: leaf, hexagon, twin arc`. Rough ideas with these names do not count.
- **Any other fact**, such as a shop with the same name, goes under its own heading with its link. A search result you did not open is not a fact yet: open it, or leave it out.
- **What we learned**: two or three sentences that change what you will draw.

`next` asks SearchUnsearchable to check its own log. If it refuses, finish the search; do not edit the log.
