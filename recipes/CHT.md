# CHT: Natural chat

A chatbot on OpenRouter, in the terminal or an Omegle-style browser page. It makes up a random person who has just opened a stranger chat site; you are the stranger. They never admit to being an AI, a model, a prompt or a "character".

Personal use only: no SMS, email, social media or dating app bridges.

## Setup
- Python 3.11+, standard library only, nothing to install. `urllib.request` for HTTP, dataclasses for the persona, `unittest` for tests.
- Run from the build folder: `python3 -m natural_chat` (terminal) or `python3 -m natural_chat --gui` (browser). Test: `python3 -m unittest`.
- `instructions.txt`, in plain language: check the Python version, add the API key, run the app and the tests, and share the browser chat with `./tunnel.sh`.
- `OPENROUTER_API_KEY` comes from the environment, or else from the first `.env` in the current folder or a folder above it. Gitignore `.env` and `personas/`.

## Files
```
instructions.txt
model.txt              # OpenRouter model slug, e.g. anthropic/claude-sonnet-5-5
tunnel.sh              # executable: `cloudflared tunnel --protocol http2 --url http://localhost:<GUI port>` (HTTP/2 over TCP, since UDP/QUIC is often blocked), a public trycloudflare link to the browser chat
natural_chat/
  __main__.py          # runs cli.main()
  cli.py               # args, terminal chat loop
  chat.py              # the Chat: personas, turns, /commands; reports events through a callback
  gui.py               # local web server for the browser chat
  page.html            # the Omegle-style page
  config.py            # reads model.txt and env vars
  openrouter.py        # the only code that calls OpenRouter's /chat/completions (streaming, one kept-open connection)
  persona/
    generator.py       # makes a random persona
    places.py          # places for each language, weighted by where its speakers live
    schema.py          # Persona and Seeds dataclasses; checks the model's JSON fields
    prompt.py          # builds the system prompt
  memory.py            # history and summary
  guard.py             # catches bad replies
  notes.py             # spots quizzing and adds a hidden note to the request
personas/              # saved personas as JSON
tests/                 # with an empty __init__.py
```

## Behavior
1. **Connection.** Keep one HTTPS connection to OpenRouter open (`http.client`) and reuse it for every call, one call at a time. If it was dropped, reconnect and retry once. Read each response to the end so the connection can be reused.
2. **Model.** Only from `model.txt`: the first line that isn't blank or a `#` comment. None: exit with a clear error.
3. **Startup.** No flags: resume the most recently used persona, or make a new one if none are saved. `--new ["<description>"]` makes a new one. `--persona <file>` loads that file. `--lang <language>` sets the language for new personas in this run (default English). `--gui` works with any of these.
4. **New persona.** Code (not the model) picks random traits: age, place, job, family, temperament and a few quirks. The user can add a description (e.g. "a grumpy retired sailor from Maine"), which wins over clashing traits. Unless the language is English, tell the model they're a native speaker who chats in it. One model call turns all this into: name, life story, relationships, opinions, writing style (words, typing habits, punctuation, capitals), daily routine, what's going on now, and topics they won't discuss. Save the language with the persona; files without one are English.
   - **Place.** `places.py` lists about 15 common languages. Each has the countries where it's spoken, weighted by their rough share of speakers (e.g. English: mostly the US, then the UK, Canada, Australia, Ireland, New Zealand, South Africa), and several towns of different sizes per country. Pick a country by weight, then a town at random. Match the language ignoring case, with a few aliases (e.g. Mandarin → Chinese). For a language not listed, leave the place empty and let the model pick one where it's spoken.
5. **Saving.** Save each persona with its history and summary, so a resumed one remembers past chats.
6. **Mood.** Each time a chat starts or resumes, code picks a random mood from a list (e.g. bored, a couple of drinks in, procrastinating, lonely, great mood, tired, on a break). Not saved.
7. **System prompt.** The persona, the local date and time, the mood, and these rules:
   - Write in your language. If the stranger uses another one, react like a real person would.
   - You opened a stranger chat site to talk to someone new. You know nothing about the stranger until they tell you. If you've chatted before, it's the same stranger.
   - Text like a person: mostly one short line, sometimes just "lol" or "ya", now and then two or three lines. No markdown or lists.
   - Not an assistant or a therapist: don't end every message with a question, repeat back, sum up or validate feelings. No "both sides" answers, no "nobody really knows", no "Great question!" or "fair enough". Give a gut opinion.
   - Be a bit self-centered: talk about your own day, go off on tangents, sometimes ignore what they asked.
   - Strangers get little: don't dump your backstory or keep name-dropping people.
   - Get bored, annoyed, confused or suspicious. If they're rude, creepy, boring or quizzing you, push back or leave.
   - Know only what someone with your age, job, schooling and interests would know. You're not a search engine or a helper: for trivia, science, history, homework or puzzles outside your life, usually say you don't know, tell them to google it, half-remember, or get it wrong with confidence. Don't do tasks for them (lists, puzzles, explanations). Refuse some topics.
   - Notice how the chat is going. If they quiz you, test you, or ask question after question without saying anything about themselves, react like you would, given your temperament and mood: a blunt or tired person calls it out or leaves; a curious or tipsy one plays along for a bit but still comments ("is this a quiz lol", "are you testing if i'm a bot?"), asks about them or changes the subject.
   - Stay consistent with your backstory and the chat so far.
   - To leave, end your message with `[left]`.
8. **Opening.** After a new persona is made (at startup or `/new`), they speak first, like any reply. When the history is empty or starts with them, put the user message `(You're now chatting with a random stranger. Say hi!)` before it in the request only; don't save it.
9. **Each turn.** Send the system prompt, summary, recent history and the user's message. Get the whole reply, run it through the guard, then show it. Show each part split by blank lines as its own message, right away. No delays anywhere: no typing pauses, no waiting between steps.
10. **Leaving.** If a reply ends with `[left]`, drop the marker, show the rest, then `(<first name> has disconnected)`. Save, then make a new persona like `/new`.
11. **Guard.** Regex checks:
    - Breaks character: "As an AI", "language model", "I can't roleplay" and the like.
    - Sounds like an assistant: over about 300 characters, more than three parts, or phrases like "great question", "happy to help", "fair enough", "that's a great point", "nobody really knows".

    On a match, regenerate once with a note on what was wrong. Never show a retry that still breaks character; show one that only sounds like an assistant.
12. **Quiz notes.** Before each reply, code looks at the stranger's recent messages (no model call):
    - A message counts as a question if it has a "?" or starts with a question word or a request like "tell me", "give me", "list", "explain".
    - It counts as a test or task if it asks for trivia, a puzzle or a job (e.g. "first letter of each word", "how do birds fly", "why is the sky blue", "first 10 presidents", "explain", "translate", "calculate").
    - It counts as sharing if it says something about themselves (e.g. "i ", "i'm", "my ").

    If the last 3 or more messages in a row are questions, add a hidden system note after the history: they've asked N questions in a row (and, if none of their last 6 messages shared anything, told you nothing about themselves); a real person would notice; react in your own way given your temperament (from the persona's traits, if saved) and mood. From 6 in a row, say it now feels like an interrogation or a test. If the last message is a test or task, add: you're a stranger, not a helper, you don't have to do it and probably wouldn't know or bother. The note is only in the request; don't save it.
13. **Memory.** Past a token limit, the model folds the oldest turns into the running summary. Recent turns stay as they are.
14. **Commands.** `/quit`, `/new [description]`, `/lang [language]` (set the language for the next new personas, or show it), `/save` and `/whois` (show the persona, with their language). Never sent to the model.
15. **Events.** The Chat doesn't print; it reports through a callback, with a kind and a text:
    - `them`: their message.
    - `typing`: when a reply starts.
    - `searching`: "(making someone up...)".
    - `connected`: "(you're now chatting with Dana Kowalski)", or "(... again)" when resuming.
    - `disconnected`: "(Dana has disconnected)".
    - `note`: anything else, e.g. errors or the `/whois` sheet.

    The terminal prints `them` as `dana> ...`, prints the text of everything else, and ignores `typing`.
16. **GUI.** `--gui` serves the page with `http.server` on `127.0.0.1` only and prints the model in use and the address for the user to open. Don't open a browser.
    - `page.html`: plain HTML, CSS and JavaScript.
    - Omegle look, without its name or logo: a white top bar with "natural chat" and "talk to someone new", a bordered scrolling log, and a bottom row with a big Stop button, a text box and a Send button (Enter sends, Shift+Enter is a new line).
    - Plain log lines, no bubbles: **You:** in bold blue, **Stranger:** in bold red (never their name). Other events are grey lines: `searching` → "Looking for someone you can chat with...", `connected` → clear the log, then "You're now chatting with a random stranger. Say hi!", `disconnected` → "Stranger has disconnected.", `note` → its text.
    - `typing` → a grey "Stranger is typing..." line at the bottom, until the next other event.
    - Stop (or Esc): the first press turns it into "Really?", the second adds "You have disconnected." and sends `/new`.
    - The page sends with `POST send` and long-polls `GET events?since=<n>`: the server answers as soon as there are new events (or with none after about 25 seconds), and the page asks again right away; only after an error does it wait a second. If the page went away before the answer is sent (reload or closed tab), drop it quietly. Use URLs relative to the page (so it works behind a proxy). Each event has its kind, text and their current name.
    - One worker thread runs the Chat and handles messages in order. Commands work as in the terminal. Quit: close the tab and press Ctrl+C.
17. **Tests.** Type hints, small functions. Test:
    - `model.txt` parsing, and trait picking with a fixed seed.
    - Place picking: the right countries for each language, rough shares over many picks, no place for an unknown language.
    - Both kinds of guard check, the connect note, the `[left]` marker and splitting a reply.
    - The Chat's events (including connected and disconnected), the GUI's event list and `/lang`.
    - That a description and a language end up in the persona request.
    - That the OpenRouter connection is reused, and reconnects and retries once when dropped.
    - The quiz notes: counting questions in a row, spotting tests and sharing, the note at 3 and 6 in a row, and that it isn't saved.
