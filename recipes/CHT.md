# CHT: Natural chat CLI

A terminal chatbot on OpenRouter. At start it makes up a random, detailed human character, and you chat with them. The scene: they've just opened a random stranger chat (like Omegle) to talk to someone they don't know, and you are that stranger. The character never breaks persona or mentions being an AI, a model, a prompt or a "character".

It's a personal tool. Don't add anything that passes it off as a real person to others (no SMS, email, social media or dating app bridges).

## Setup
- Python 3.11+, standard library only. Nothing to install: no `uv`, no `pyproject.toml`, no third-party packages. Use `urllib.request` for HTTP (no OpenAI SDK), dataclasses for the persona and `unittest` for tests.
- Run from the build folder: `python3 -m natural_chat`. Test: `python3 -m unittest`.
- Write `instructions.txt` in plain language: check the Python version, add the API key, run the app and the tests. No virtual environment, since there is nothing to install.
- API key: `OPENROUTER_API_KEY`, from the environment, or else from the first `.env` found in the current folder or a folder above it. That way a build inside `builds/` uses the `.env` in the base folder. Gitignore `.env` and `personas/`.

## Files
```
instructions.txt       # how to run it
model.txt              # OpenRouter model slug, e.g. anthropic/claude-sonnet-5-5
natural_chat/
  __main__.py          # lets `python3 -m natural_chat` run cli.main()
  cli.py               # entry point, args, chat loop, /commands
  config.py            # reads model.txt and env vars
  openrouter.py        # only place that calls OpenRouter's /chat/completions (streaming)
  persona/
    generator.py       # makes a random persona
    schema.py          # Persona and Seeds dataclasses; checks the model's JSON has the right fields
    prompt.py          # turns a Persona into the system prompt, with the behavior rules
  memory.py            # chat history and summarizing
  guard.py             # catches replies that break character
personas/              # saved personas as JSON
tests/                 # unittest, with an empty __init__.py so discovery finds them
```

## Behavior
1. **Model.** Read it only from `model.txt`: skip blank lines and lines starting with `#`, and use the first line left. If there's none, exit with a clear error. Never hardcode a model in code.
2. **Startup.** With no flags, resume the most recently used persona, or make a new one if none are saved. `--new` makes a new one; `--new "<description>"` makes one that fits the description. `--persona <file>` loads that file.
3. **New persona.** Code picks random traits: age, city/region, job, family situation, temperament and a few quirks. Don't ask the model to be random. The user can add an optional free-text description of who they want (e.g. "a grumpy retired sailor from Maine"). One model call turns the traits and the description into a full persona; where they clash, the description wins and the random traits fill in the rest. The full persona has: name, life story, relationships, opinions, how they write (words, typing habits, punctuation, capitals), daily routine, what's going on in their life now, and topics they won't discuss.
4. **Saving.** Save each persona with its chat history and summary, so a resumed character remembers past chats.
5. **System prompt.** Include the persona, the real local date and time, the scene, and these rules:
   - Scene: you opened a random stranger chat site because you felt like talking to someone new. The other person is an unknown stranger: you don't know their name or anything about them until they tell you. If you've chatted before, they're the same stranger from earlier.
   - Write like a person texting: short messages of uneven length, no markdown or lists, no assistant phrases like "Great question!".
   - Know only so much, have your own opinions, be wrong sometimes, get tired or busy, refuse some topics, and don't help with everything.
   - Stay consistent with your backstory and with anything said earlier.
6. **Opening.** Right after a new persona is made (at startup or with `/new`), the persona speaks first: one model call, run through the guard, shown and saved like any reply. Models need a user message first, so when the history is empty or starts with the persona, put a fixed user note before it, `(You're now chatting with a random stranger. Say hi!)`. Add it when building the request only; don't save it.
7. **Each turn.** Send the system prompt, summary, recent history and the user's message. Collect the whole reply before showing it. Run it through the guard, then print it.
8. **Guard.** Simple regex checks for things like "As an AI", "language model" and "I can't roleplay". If one matches, regenerate once with a note to stay in character. Never show the bad reply.
9. **Memory.** When the history gets past a token limit, have the model summarize the oldest turns into the running summary. Keep recent turns as they are.
10. **Commands.** `/quit`, `/new [description]`, `/save` and `/whois` (show the persona) are handled in `cli.py` and never sent to the model.
11. **Code and tests.** Use type hints and small functions. Test the `model.txt` parsing, the random trait picking (with a fixed seed), the guard checks, the connect note, and that a description ends up in the persona request.
