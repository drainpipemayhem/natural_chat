# natural_chat

## Rules
- Keep responses short.
- Write .md files in plain language.
- For each new request, write a recipe in `recipes/<CODE>.md` (code: 3 letters max) and add it to the table.
- Don't write a recipe for changes to the tooling itself (commands, CLAUDE.md, settings).
- Prefer the simplest solution that meets the requirements. Avoid unnecessary abstractions, dependencies, frameworks, and architectural complexity.
- Don't build for hypothetical future needs. Only add complexity when there is a clear, immediate benefit.
- Ask before making significant architectural changes.
- Never install software yourself. If something is missing, give me step-by-step instructions to install it.

## Commands
- `/create`: new recipe
- `/change <CODE>`: change a recipe and rebuild it into a new build folder
- `/essentials <CODE>`: trim a recipe to the essentials
- `/build <CODE>`: build a recipe into a new `builds/<CODE>/<NNN>_<date>/` folder

## Recipes
| Code | What it builds |
|------|----------------|
| [CHT](recipes/CHT.md) | Omegle-style stranger chat on OpenRouter, in the terminal or the browser, with a random human persona in any language who speaks first, texts like a real person and can disconnect |
