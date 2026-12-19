---
description: Build the project by following a recipe
argument-hint: <CODE>
---
Build the project from `recipes/$ARGUMENTS.md`:

1. Read the recipe.
2. Make a new build folder: `builds/<CODE>/<NNN>_<YYYY-MM-DD>/`. `<NNN>` is the next number after the highest existing build for this code, starting at `001`. The date is today's date.
3. Follow the recipe's steps in order, and put all the files it makes in that build folder. Don't touch anything outside it.
4. Don't change the recipe. If a step is unclear or can't be done, stop and ask.
5. When done, give the build folder, the files made and how to run the result.
