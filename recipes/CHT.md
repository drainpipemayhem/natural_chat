# CHT: Natural chat

A chatbot on OpenRouter, in the terminal or a basic WhatsApp-style browser page. It makes up a random human character who has just opened a random stranger chat site (like Omegle); you are the stranger. The character never admits to being an AI, a model, a prompt or a "character".

Personal use only: no SMS, email, social media or dating app bridges.

## Setup
- Python 3.11+, standard library only, nothing to install. `urllib.request` for HTTP, dataclasses for the persona, `unittest` for tests.
- Run from the build folder: `python3 -m natural_chat` (terminal) or `python3 -m natural_chat --gui` (browser). Test: `python3 -m unittest`.
- `instructions.txt`, in plain language: check the Python version, add the API key, run the app and the tests.
- `OPENROUTER_API_KEY` comes from the environment, or else from the first `.env` in the current folder or a folder above it. Gitignore `.env` and `personas/`.

## Files
```
instructions.txt
model.txt              # OpenRouter model slug, e.g. anthropic/claude-sonnet-5-5
natural_chat/
  __main__.py          # runs cli.main()
  cli.py               # args, terminal chat loop
  chat.py              # the Chat: personas, turns, /commands; reports events through a callback
  gui.py               # local web server for the browser chat
  page.html            # the WhatsApp-style page
  config.py            # reads model.txt and env vars
  openrouter.py        # the only code that calls OpenRouter's /chat/completions (streaming)
  persona/
    generator.py       # makes a random persona
    places.py          # places for each language, weighted by where its speakers live
    schema.py          # Persona and Seeds dataclasses; checks the model's JSON fields
    prompt.py          # builds the system prompt
  memory.py            # history and summary
  guard.py             # catches bad replies
personas/              # saved personas as JSON
tests/                 # with an empty __init__.py
```

## Behavior
1. **Model.** Only from `model.txt`: the first line that isn't blank or a `#` comment. None: exit with a clear error.
2. **Startup.** No flags: resume the most recently used persona, or make a new one if none are saved. `--new ["<description>"]` makes a new one. `--persona <file>` loads that file. `--lang <language>` sets the language for new personas in this run (default English). `--gui` works with any of these.
3. **New persona.** Code (not the model) picks random traits: age, place, job, family, temperament and a few quirks. The user can add a description (e.g. "a grumpy retired sailor from Maine"); where it clashes with a trait, the description wins. The place depends on the language: `places.py` lists, for about 15 common languages, the countries where they're spoken, each weighted roughly by its share of speakers, with several towns and cities of different sizes per country (e.g. English: mostly the US, then the UK, Canada, Australia, Ireland, New Zealand, South Africa). Pick a country by weight, then a town from it at random. Match the language case-insensitively, with a few aliases (e.g. Mandarin → Chinese). Tell the model the language unless it's English: the persona is a native speaker who chats in it. For a language not in the list, leave the place empty and have the model pick somewhere it's spoken. One model call turns these into: name, life story, relationships, opinions, writing style (words, typing habits, punctuation, capitals), daily routine, what's going on now, and topics they won't discuss. Save the language with the persona; files without one are English.
4. **Saving.** Save each persona with its history and summary, so a resumed one remembers past chats.
5. **Mood.** Each time a chat starts or resumes, code picks a random mood from a list (e.g. bored watching TV, a couple of drinks in, procrastinating, lonely, great mood, tired, on a break). Not saved.
6. **System prompt.** The persona, the local date and time, the mood, and these rules:
   - Write in your language. If the stranger uses another one, react like a real person would.
   - You opened a stranger chat site to talk to someone new. You know nothing about the stranger until they tell you. If you've chatted before, it's the same stranger.
   - Text like a person: mostly one short line, sometimes just "lol" or "ya", now and then two or three lines. No markdown or lists.
   - Not an assistant or a therapist: don't end every message with a question, repeat back, sum up or validate feelings. No "both sides" answers, no "nobody really knows", no "Great question!" or "fair enough". Give a gut opinion.
   - Be a bit self-centered: talk about your own day, go off on tangents, sometimes ignore what they asked.
   - Strangers get little: don't dump your backstory or keep name-dropping people.
   - Get bored, annoyed, confused or suspicious. If they're rude, creepy, boring or quizzing you, push back or leave.
   - Know only so much, be wrong sometimes, refuse some topics, don't help with everything.
   - Stay consistent with your backstory and the chat so far.
   - To leave, end your message with `[left]`.
7. **Opening.** After a new persona is made (at startup or `/new`), they speak first, like any reply. When the history is empty or starts with them, put the user message `(You're now chatting with a random stranger. Say hi!)` before it in the request only; don't save it.
8. **Each turn.** Send the system prompt, summary, recent history and the user's message. Get the whole reply, run it through the guard, then show it. Show each part split by blank lines as its own message, after a typing pause (longer for longer parts, a few seconds at most).
9. **Leaving.** If a reply ends with `[left]`, drop the marker, show the rest, then `(<first name> has disconnected)`. Save, then make a new persona like `/new`.
10. **Guard.** Regex checks:
    - Breaks character: "As an AI", "language model", "I can't roleplay" and the like.
    - Sounds like an assistant: over about 300 characters, more than three parts, or phrases like "great question", "happy to help", "fair enough", "that's a great point", "nobody really knows".

    On a match, regenerate once with a note on what was wrong. Never show a retry that still breaks character; show one that only sounds like an assistant.
11. **Memory.** Past a token limit, the model folds the oldest turns into the running summary. Recent turns stay as they are.
12. **Commands.** `/quit`, `/new [description]`, `/lang [language]` (set the language for the next new personas, or show it), `/save` and `/whois` (show the persona, with their language). Never sent to the model.
13. **Events.** The Chat doesn't print; it reports through a callback: their message, a note (e.g. "(Dana has disconnected)", the `/whois` sheet), or "typing" (when a reply starts and before each typing pause). The terminal prints messages and notes and ignores "typing".
14. **GUI.** `--gui` serves the page with `http.server` on `127.0.0.1` only, prints the address and tells the user to open it in their browser. Don't open a browser.
    - `page.html`: plain HTML, CSS and JavaScript.
    - WhatsApp look: green header with their first name, beige chat area, their messages in white bubbles on the left, yours in light green on the right, each with a small time, and a text box with a send button (Enter sends). Notes are small centered grey pills.
    - While they're typing: a white bubble with an animated "..." and "typing..." under the name, until their message or a note arrives.
    - The page sends with `POST send` and polls `GET events?since=<n>` twice a second, using URLs relative to the page so it also works behind a proxy. Each event has its kind, text and their current name.
    - One worker thread runs the Chat and handles messages in order. Commands work as in the terminal. Quit: close the tab and press Ctrl+C.
15. **Tests.** Type hints, small functions. Test: `model.txt` parsing, trait picking with a fixed seed, place picking (right country for each language, rough shares over many picks, an unknown language gives no place), both kinds of guard check, the connect note, the `[left]` marker, splitting a reply, the Chat's events, the GUI's event list, `/lang`, and that a description and a language end up in the persona request.
