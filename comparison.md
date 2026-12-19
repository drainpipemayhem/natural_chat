# Cheap models for natural chat

Tested on 2026-12-20 with build 014. Each model made the same person (a 34-year-old hairdresser in Richmond, Virginia) and answered the same three messages. One chat per model, so treat this as a rough first sort.

Prices are OpenRouter's, in dollars per million tokens. For comparison, `anthropic/claude-sonnet-5-5` costs $2 in and $10 out.

## Good picks

| Model | $ in / out | Making the person | Feel |
|---|---|---|---|
| `openai/gpt-6-luna` | 0.10 / 0.50 | 11s | Short, natural, low-key. First choice. |
| `deepseek/deepseek-v4.1-flash-1214` | 0.03 / 0.60 | 30s | Natural, some personality ("hi hon... kinda bored tonight"). Cheapest. |
| `minimax/minimax-m3.1-flash` | 0.07 / 0.30 | 28s | Chattier, small tangents. |
| `meta/muse-ember-1.1` | 0.07 / 0.35 | 39s | Very short and texty. Might get dull over a long chat. |

## Less suited

| Model | $ in / out | Making the person | Problem |
|---|---|---|---|
| `anthropic/claude-haiku-5.5` | 0.10 / 0.50 | 23s | Lively, but replies too long: the guard flagged 3 of 4, and each flag costs a second call. |
| `qwen/qwen4-35b-a3b` | 0.02 / 0.15 | 44s | Vivid but sloppy: put a whole sentence in the name field, used a nonsense word. |
| `mistralai/mistral-5-flash` | 0.08 / 0.24 | 41s | Fine, nothing special. |
| `ibm-granite/granite-4.2-8b` | 0.06 / 0.15 | 56s | Slowest to make a person; overuses "..." and "lol". |

## Speed

In build 014, every reply took about 8 seconds whatever the model. Most of that was not the model: on this machine, opening a secure connection to OpenRouter often takes about 6 seconds, and the app opened a new one for every call. Build 015 keeps one connection open, so only the first call pays that cost.

| Model | Average reply, build 014 | Average reply, build 015 |
|---|---|---|
| `openai/gpt-6-luna` | 8.5s | 1.4s |
| `anthropic/claude-haiku-5.5` | 8.5s | 1.5s |

In build 015, Haiku's replies were still too long: the guard flagged 2 of 4.
