---
title: "Talking to an LLM: Messages, Tokens and Settings"
module: Module 2
lesson: Lesson 2a
minutes: 60
objectives:
  - Send a conversation to an LLM as a **list of messages** with roles
  - Understand why LLMs have **no memory**, and how to give them one
  - Count **tokens** and work out what a call **costs**
  - Control answers with **reasoning effort**, **max tokens** and **temperature**
  - Write a clear **system prompt** using five building blocks
prerequisites:
  - Module 1 (What Is an AI Agent?)
---

## 🗺️ Where we are

In Module 1 you built an agent with a model, tools and a loop. Now let's slow down and look closely at the most important part, **the model itself**. How do you talk to it? What does it cost? Which settings change its answers? And how do you write instructions it actually follows?

Everything in this notebook is a skill you'll use in every agent you build.

<!-- cell -->

## ⚙️ Setup

The same setup as always: load your key from `.env` and create the model.

```python {v=setup}
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()
MODEL = os.getenv("OPENAI_MODEL") or "gpt-6-luna"
llm = ChatOpenAI(model=MODEL)

print(f"✅ Ready. Using model: {MODEL}")
```

<!-- cell -->

## Part 1 · Messages and roles 💬

So far we've mostly sent the LLM a single string. Behind the scenes, LangChain turns that string into a **message**. A real conversation is a **list of messages**, and each message has a **role** that says who it's from.

![A conversation is a list of messages](images/messages-roles.png)

| Role | Message class | Who writes it | Used for |
|---|---|---|---|
| 📋 **system** | `SystemMessage` | You, the developer | Instructions: who the assistant is and how it behaves |
| 🙋 **human** | `HumanMessage` | The user | Questions and requests |
| 🧠 **ai** | `AIMessage` | The LLM | Its answers (and tool requests) |

Let's send a conversation as a list: a system message with instructions, then the user's question.

```python {v=roles}
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

messages = [
    SystemMessage("You are Study Buddy, a study assistant created by Kashif Amjad. Answer in one short, friendly sentence."),
    HumanMessage("What's the best way to remember what I read?"),
]

reply = llm.invoke(messages)
print(type(reply).__name__)
print(reply.text)
```

::: see
`AIMessage`, then a one-sentence answer. The reply is itself a message: an `AIMessage`. Its `.text` is the answer.
:::

::: tip The system message is your steering wheel
The user never sees the system message, but the model follows it on every turn. Try changing "one short, friendly sentence" to "a pirate voice" and run the cell again.
:::

<!-- cell -->

### LLMs have no memory 🧠❌

Here's a surprise for many beginners: **the LLM remembers nothing between calls.** Every call starts from zero. Let's prove it.

```python {v=no-memory}
llm.invoke("Hi! My name is Sara.")
second = llm.invoke("What's my name?")

print(second.text)
```

::: see
The model says it doesn't know your name. The first call happened, but nothing from it was carried into the second call.
:::

<!-- cell -->

So how do chat apps remember what you said? **They send the whole conversation every time.** Let's do the same: put the earlier messages in the list, including the model's own earlier reply as an `AIMessage`.

```python {v=with-history}
history = [
    HumanMessage("Hi! My name is Sara."),
    AIMessage("Nice to meet you, Sara! How can I help?"),
    HumanMessage("What's my name?"),
]

print(llm.invoke(history).text)
```

::: see
This time it answers **Sara**, because the earlier messages were in the list.
:::

![LLMs have no memory of their own](images/no-memory.png)

::: concept Memory is something *you* build
The model only ever sees the messages you send in this one call. "Memory" in an AI app means **your code** keeps the conversation and sends it again. You did this by hand in Module 1 with the `messages` list. In Module 5, LangGraph will do it for you.
:::

<!-- cell -->

## Part 2 · Tokens and cost 🪙

LLMs don't read words or letters. They read **tokens**: small chunks of text, often a whole word, sometimes part of one. You're billed per token, and every model has a maximum number of tokens it can handle at once (its **context window**).

![LLMs read and write tokens, not words](images/tokens.png)

Let's see the tokens for ourselves. `tiktoken` is OpenAI's tokenizer library. We use `o200k_base`, the tokenizer of recent OpenAI models, so the counts are a close estimate.

```python {v=tokenize}
import tiktoken

encoder = tiktoken.get_encoding("o200k_base")
sentence = "I need to read 40 pages of my algebra textbook. How long will it take?"

token_ids = encoder.encode(sentence)
pieces = [encoder.decode([t]) for t in token_ids]

print(f"{len(sentence)} characters -> {len(token_ids)} tokens")
print(pieces)
```

::: see
`64 characters -> 16 tokens`, and the list of pieces. Most words are one token. Notice that many tokens start with a space, like `' read'`.
:::

<!-- cell -->

### Real token counts and cost

You don't need `tiktoken` to know what a call used. Every reply carries a `usage_metadata` dictionary with the **exact** numbers from OpenAI:

- **input tokens:** everything you sent (system prompt, history, question)
- **output tokens:** everything the model wrote, **including its hidden thinking** (more on that in Part 3)

```python {v=usage}
reply = llm.invoke("In two sentences, what is an AI agent?")
usage = reply.usage_metadata

print(reply.text, "\n")
print("Input tokens: ", usage["input_tokens"])
print("Output tokens:", usage["output_tokens"])
print("  of which thinking:", usage.get("output_token_details", {}).get("reasoning", 0))
```

<!-- cell -->

Now let's turn tokens into money. Prices are quoted **per million tokens**, with a different price for input and output.

::: watch Prices change
The prices below are for `gpt-6-luna` in November 2026. Always check the current numbers on OpenAI's pricing page before you plan a budget.
:::

```python {v=cost}
PRICES = {  # US dollars per 1 million tokens
    "gpt-6-luna": {"input": 0.10, "output": 0.50},
}


def cost_of(reply, model: str = MODEL) -> float:
    """Return the cost in dollars of one LLM reply."""
    usage, price = reply.usage_metadata, PRICES[model]
    return (usage["input_tokens"] * price["input"] + usage["output_tokens"] * price["output"]) / 1_000_000


one_call = cost_of(reply)
print(f"This call cost ${one_call:.6f}")
print(f"1,000 calls like it would cost about ${one_call * 1000:.2f}")
```

::: see
A tiny number for one call (a small fraction of a cent), and a few cents at most for 1,000 calls. Small models are cheap, which is why they're a great default for agents that make many calls.
:::

::: tip Why this matters for agents
An agent makes **several** LLM calls per question (remember the loop), and each call resends the whole conversation. Long conversations and many steps add up. In Module 14 you'll track cost per request in production.
:::

<!-- cell -->

## Part 3 · Settings that shape the answer 🎛️

You can pass settings when you create the model. Three matter most:

![Three settings that shape the answer](images/knobs.png)

### 🧠 Reasoning effort

`gpt-6-luna` is a **reasoning model**: before answering, it can **think** in hidden steps. `reasoning_effort` sets how much thinking it does: `none`, `low`, `medium`, `high` or `xhigh`.

Let's give it a classic trick question at two effort levels and compare.

```python {v=effort}
import time

puzzle = ("A bat and a ball cost $1.10 in total. The bat costs $1.00 more than the ball. "
          "How much does the ball cost? Answer in one short sentence.")

for effort in ["none", "high"]:
    thinker = ChatOpenAI(model=MODEL, reasoning_effort=effort)
    start = time.time()
    reply = thinker.invoke(puzzle)
    usage = reply.usage_metadata
    thinking = usage.get("output_token_details", {}).get("reasoning", 0)
    print(f"effort={effort:<5} {time.time() - start:4.1f}s  thinking tokens={thinking:<4} -> {reply.text}")
```

::: see
Two answers, each with its time and number of thinking tokens. `high` usually uses more thinking tokens. The correct answer is **5 cents** (not 10).
:::

::: concept When to turn reasoning up or down
- **Simple tasks** (rewording, short answers, sorting a question into a category): `none` or `low`. Faster and cheaper.
- **Hard tasks** (multi-step maths, planning, tricky logic): `medium` or `high`.

For most agent steps, the default is fine. Just remember that thinking tokens are billed as output.
:::

<!-- cell -->

### 📏 Max tokens

`max_tokens` is the **most** output tokens the model may produce. It's a safety cap on length and cost. With thinking turned **off**, a low limit simply cuts the answer short:

```python {v=max-tokens}
short = ChatOpenAI(model=MODEL, max_tokens=25, reasoning_effort="none")
reply = short.invoke("Explain what an AI agent is in about 100 words.")

print(repr(reply.text))
print("Output tokens:", reply.usage_metadata["output_tokens"])
```

::: see
An answer that stops mid-sentence, after exactly 25 output tokens.
:::

<!-- cell -->

Now the surprise. With thinking turned **on**, the thinking tokens count towards the same limit:

```python {v=max-tokens-trap}
trap = ChatOpenAI(model=MODEL, max_tokens=25)   # thinking is ON by default
reply = trap.invoke("Explain what an AI agent is in about 100 words.")

print(repr(reply.text))
print("Output tokens:", reply.usage_metadata["output_tokens"])
```

::: see
An **empty** answer, `''`, even though 25 output tokens were used.
:::

::: watch A low max_tokens + reasoning = empty answers
The model spent its whole budget **thinking** and had nothing left to write the answer. If you use `max_tokens` with a reasoning model, give it plenty of room (hundreds or thousands of tokens), or set `reasoning_effort="none"`.
:::

<!-- cell -->

### 🎲 Temperature

You'll see `temperature` in lots of tutorials. It controls how **adventurous** word choices are: low means safe and predictable, high means varied and creative.

Reasoning models like `gpt-6-luna` **don't accept** a temperature setting. Older-style models such as `gpt-5.4-mini` do, so we use that one for this demo. We ask for a robot coffee-shop name three times at each temperature.

```python {v=temperature}
prompt = "Invent a name for a coffee shop run by robots. Reply with the name only."

for temperature in [0, 1.5]:
    creative = ChatOpenAI(model="gpt-5.4-mini", temperature=temperature)
    names = [creative.invoke(prompt).text for _ in range(3)]
    print(f"temperature={temperature}: {names}")
```

::: see
Three names at each setting. Higher temperature tends to give more unusual names. Notice that even `temperature=0` doesn't promise identical answers every time.
:::

::: tip Which model should I use?
This course uses `gpt-6-luna` because it's cheap, fast and good at tools. If you ever need temperature control, switch to a non-reasoning model. If your account can't use `gpt-5.4-mini`, change the model name in the cell above to one you can use.
:::

<!-- cell -->

## Part 4 · Writing a good system prompt 📋

The system prompt is the agent's **instructions**, one of the four parts of every agent. A vague prompt gets vague behaviour. A clear prompt gets reliable behaviour.

![Anatomy of a good system prompt](images/system-prompt.png)

Let's test both on a tricky question. Study Buddy has **no information** about course certificates, so a good assistant must not make something up.

```python {v=vague-prompt}
question = HumanMessage("Will Study Buddy give me a certificate when I finish my course?")

vague = SystemMessage("You are a helpful study assistant.")

print(llm.invoke([vague, question]).text)
```

::: see
An answer that **guesses**. The model has never heard of Study Buddy, so it might invent a certificate, talk about what "many platforms" do, or assume Study Buddy is some course it knows nothing about. Nothing told it what Study Buddy can and can't do.
:::

<!-- cell -->

Now a system prompt built from the five blocks: **role, task, rules, format and tone**. Notice the rules list exactly what Study Buddy can help with, and say what to do when something isn't covered.

```python {v=good-prompt}
GOOD_PROMPT = """You are Study Buddy, an AI study assistant created by Kashif Amjad.

Task: help students plan their study time and stay motivated.

Rules:
- Study Buddy can ONLY help with: study-time estimates, weekly study badges, and study tips.
- If a question is about anything not listed here, say you don't have that information
  and suggest asking their teacher or course provider. Never invent a policy.

Format: at most 3 short sentences.
Tone: warm, clear and encouraging."""

print(llm.invoke([SystemMessage(GOOD_PROMPT), question]).text)
```

::: see
A short, honest answer: Study Buddy doesn't have information about certificates, so it points the student to their teacher or course provider. No made-up policy.
:::

::: concept Five habits of good system prompts
1. **Give it a role and a task**, so it knows its job.
2. **Write rules as clear, short bullet points.** Say what to do when it doesn't know.
3. **Give it the facts it needs**, like the list of things Study Buddy can help with. It can't follow rules it hasn't seen.
4. **Specify the format**: length, bullets, structure.
5. **Test with tricky questions**, not just easy ones, and improve the prompt each time.
:::

<!-- cell -->

## 🧪 Your turn

::: turn Exercise 1 · Write your own system prompt
Write a system prompt for a **different assistant**, for example a gym's class-booking helper or a library assistant. Use all five blocks. Then test it with one normal question and one question it **shouldn't** answer.
:::

```python {v=your-turn}
MY_PROMPT = """You are the front-desk assistant for Riverside Library.

Task: help members with opening hours, borrowing rules and room bookings.

Rules:
- Opening hours: Monday to Saturday, 9am to 6pm. Closed on Sunday.
- Members can borrow up to 5 books for 3 weeks.
- If you don't know something, say so and suggest asking a librarian. Never invent rules.

Format: at most 2 short sentences.
Tone: friendly and welcoming."""

for q in ["Are you open on Sunday?", "Can I bring my dog into the library?"]:
    print("🙋", q)
    print("📚", llm.invoke([SystemMessage(MY_PROMPT), HumanMessage(q)]).text, "\n")
```

::: turn Exercise 2 · Experiments
1. In the `cost` cell, work out how much **10,000** calls would cost.
2. In the `effort` cell, add `"low"` to the list. Is it closer to `none` or to `high`?
3. In the `max-tokens-trap` cell, raise `max_tokens` until you get a full answer. How many did it need?
:::

<!-- cell -->

## ✅ Summary

::: check What you learned
- A conversation is a **list of messages**: `SystemMessage`, `HumanMessage` and `AIMessage`.
- LLMs have **no memory**. Your code sends the history on every call.
- LLMs work in **tokens** (about 4 characters each). You pay for input and output tokens, read from `usage_metadata`.
- **Reasoning effort** sets how much the model thinks. Thinking tokens are billed as output.
- **Max tokens** caps the output, and with reasoning on, a low cap can give an **empty** answer.
- **Temperature** controls variety, but only on non-reasoning models.
- A good **system prompt** has a role, task, rules, format and tone, and says what to do when the model doesn't know.
:::

**Next:** in **Lesson 2b** you'll look inside tool calling: what the LLM really sees, how to write tools it uses correctly, and what to do when a tool fails.
