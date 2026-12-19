---
description: Change a recipe and rebuild it into a new build folder
argument-hint: <CODE> <what to change>
---
Change a recipe and rebuild it: $ARGUMENTS

1. Read `recipes/<CODE>.md` and its latest build in `builds/<CODE>/`, if there is one.
2. Edit the recipe to describe the change.
3. Rebuild into a new build folder, the same way `/build` does (`.claude/commands/build.md`): next number, today's date. Leave older builds as they are.
4. If what the recipe makes has changed, update its row in the Recipes table in CLAUDE.md.
5. When done, give the new build folder and what changed.
