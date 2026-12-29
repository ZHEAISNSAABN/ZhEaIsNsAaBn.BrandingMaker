# Side by side: old path, new path, plain Claude

The aim is to learn which way makes the better logo, not to prove one right.

1. **Write one brief** and use the same words every time.
2. **Three separate chats**, so no run sees another's ideas (and so the old path's hook does not block the new one):
   - old: the `branding-maker` skill
   - new: the `logo-studio` skill (it needs SearchUnsearchable installed)
   - plain: no skill, just the brief and "draw this logo as an SVG"
3. **Take one SVG from each**, the one that run would hand over. Main logo with main logo; never a symbol against a full logo.
4. `python3 studio.py compare start "old=old.svg" "new=new.svg" "plain=plain.svg"`
5. Show `compare/blind.png` and ask which number is best. Do not open `sealed.json` and do not hint.
   A logo with live text is shown with this computer's fonts. If its font is missing here, turn the text into outlines first, or the test is unfair to it.
6. `python3 studio.py compare reveal --pick 2`, then read `compare/result.md`.

One round is one opinion. Three or more different briefs start to mean something. If the person who made the runs also picks, say so: they may recognise their own work.
