---
title: Build an Agent Loop from Scratch
module: Module 1
lesson: Lesson 1b
minutes: 60
objectives:
  - Send a tool's result back to the LLM and get a **final answer**
  - Write the **agent loop** in plain Python, one step at a time
  - Add a **step limit** so your agent can never loop forever
  - Build **Study Buddy v0.1**, the first version of the course project
prerequisites:
  - Lesson 1a (What Is an AI Agent?)
---

## 🗺️ Where we are

In Lesson 1a the LLM **asked** for a tool, and then… nothing happened. Today you'll finish the job. You'll write the code that runs the tool, sends the result back, and keeps going until the LLM gives a final answer.

![How tool calling really works](images/tool-calling-sequence.png)

By the end of this notebook you'll have a working agent built from about 20 lines of plain Python. No agent framework, no magic. Once you've built it yourself, every agent framework you meet later will make sense.

<!-- cell -->

## ⚙️ Setup

Every notebook in this course works on its own, so we set everything up again here:

1. Load the API key and create the model (same as before).
2. Write Study Buddy's rules as Python functions (same as Lesson 1a).
3. Turn them into tools and give them to the LLM (same as Lesson 1a).

```python {v=setup}
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool

load_dotenv()
MODEL = os.getenv("OPENAI_MODEL") or "gpt-6-luna"
llm = ChatOpenAI(model=MODEL)

MINUTES_PER_PAGE = {"math": 6, "science": 5, "history": 4, "other": 3}
BADGES = [(1_000, "Champion"), (600, "Focused"), (300, "Steady"), (0, "Starter")]


def calculate_study_time(pages: int, subject: str) -> int:
    """Calculate how many minutes it takes to study a number of pages.

    subject must be one of: math, science, history, other.
    """
    return pages * MINUTES_PER_PAGE.get(subject, 3)


def get_badge(minutes: int) -> str:
    """Return the Study Buddy weekly badge (Starter, Steady, Focused or Champion) for the minutes studied this week."""
    for minimum, badge in BADGES:
        if minutes >= minimum:
            return badge


tools = [tool(calculate_study_time), tool(get_badge)]
tools_by_name = {t.name: t for t in tools}
llm_with_tools = llm.bind_tools(tools)

print(f"✅ Ready. Model: {MODEL}. Tools: {list(tools_by_name)}")
```

::: tip What is `tools_by_name`?
It's a **dictionary** that maps each tool's name to the tool itself: `{"calculate_study_time": <tool>, "get_badge": <tool>}`. When the LLM asks for a tool *by name*, we use this dictionary to find it.
:::

<!-- cell -->

## Step 1 · A conversation is a list of messages 💬

To talk to an LLM over several turns, we keep the whole conversation in a **list of messages**. Each message has a type that says who it's from:

| Message type | Who it's from | Example |
|---|---|---|
| 📋 `SystemMessage` | You, the developer: the agent's **instructions** | "You are Study Buddy…" |
| 🙋 `HumanMessage` | The user | "How long will 40 pages take?" |
| 🧠 `AIMessage` | The LLM (an answer, or a tool request) | "Please call calculate_study_time…" |
| 🔧 `ToolMessage` | Your code: a tool's result | "240" |

The `SystemMessage` is the agent's **instructions**, the second of the four parts from Lesson 1a. Ours tells the LLM to always use the tools for numbers, so it never guesses.

```python {v=messages}
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage

SYSTEM_PROMPT = (
    "You are Study Buddy, a friendly study assistant created by Kashif Amjad. "
    "Use the tools for every study-time or badge calculation. Never guess a number. "
    "Keep answers short and encouraging."
)

messages = [
    SystemMessage(SYSTEM_PROMPT),
    HumanMessage("I need to read 40 pages of my algebra textbook. How long will that take?"),
]

print(f"The conversation has {len(messages)} messages so far.")
```

<!-- cell -->

## Step 2 · 🧠 Think: ask the LLM

We send the whole list to the LLM. Then we **add its reply to the list**, so the conversation history stays complete.

```python {v=first-call}
ai_msg = llm_with_tools.invoke(messages)
messages.append(ai_msg)

print("Text answer: ", repr(ai_msg.text))
print("Tool request:", ai_msg.tool_calls)
```

::: see
Just like Lesson 1a: no text answer, and a request to call `calculate_study_time` with `pages` 40 and `subject` `math`. Each request also has an `id`, a unique label such as `call_abc123`. We'll need it in Step 4.
:::

<!-- cell -->

## Step 3 · 🔧 Act: run the tool yourself

This is the part the LLM can't do. **We** run the tool:

1. Take the first tool request.
2. Look up the tool by its name in `tools_by_name`.
3. Call it with the inputs the LLM chose, using `.invoke(...)`.

```python {v=run-tool}
call = ai_msg.tool_calls[0]
chosen_tool = tools_by_name[call["name"]]
result = chosen_tool.invoke(call["args"])

print(f"Ran {call['name']} with {call['args']}")
print(f"Result: {result}")
```

::: see
`Result: 240`. That's 40 pages × 6 minutes per page for math, calculated by our Python code, so it's guaranteed to be right.
:::

<!-- cell -->

## Step 4 · 👀 Observe: send the result back

Now we tell the LLM what the tool returned, using a `ToolMessage`. The `tool_call_id` must match the `id` of the request. That's how the LLM knows which request this result answers, especially when it asked for several tools at once.

```python {v=tool-message}
messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))

print(f"The conversation now has {len(messages)} messages:")
for m in messages:
    print("  -", type(m).__name__)
```

::: see
Four messages: `SystemMessage`, `HumanMessage`, `AIMessage` (the tool request) and `ToolMessage` (the result).
:::

<!-- cell -->

## Step 5 · 🧠 Think again: get the final answer

We send the whole conversation back to the LLM. Now it has the number it needed.

```python {v=final-answer}
final = llm_with_tools.invoke(messages)
messages.append(final)

print("Text answer: ", final.text)
print("Tool request:", final.tool_calls)
```

::: see
A friendly final answer that says it will take **240 minutes**, and an **empty** tool request list (`[]`). An empty list means **the LLM is done**.
:::

<!-- cell -->

### Let's look at the whole conversation

Let's print every message in the list, with the same icons as the table in Step 1. This is exactly what the LLM saw, in order.

- `type(m).__name__` gives the message type, such as `HumanMessage`.
- `m.text` gives the message's text.
- If the message is a tool request, we show which tool and inputs it asked for instead.

```python {v=show-conversation}
icons = {"SystemMessage": "📋", "HumanMessage": "🙋", "AIMessage": "🧠", "ToolMessage": "🔧"}

for m in messages:
    kind = type(m).__name__
    if getattr(m, "tool_calls", None):
        call = m.tool_calls[0]
        print(f"{icons[kind]} {kind:<14} asks for: {call['name']}({call['args']})")
    else:
        print(f"{icons[kind]} {kind:<14} {m.text}")
```

::: see
Five lines, one per message: 📋 the instructions, 🙋 the question, 🧠 the tool request, 🔧 the result `240`, and 🧠 the final answer.
:::

::: tip Seeing the raw messages
Want to see everything inside a message, including ids and extra details? Run `m.pretty_print()` on any message. You'll meet a much nicer way to inspect agents in Module 11, with LangSmith tracing.
:::

::: concept You just ran the agent loop by hand
**Think** (the LLM asked for a tool) → **Act** (you ran it) → **Observe** (you sent the result back) → **Think** (the LLM answered). Every agent you'll ever build, including ones made with big frameworks, does exactly this. The only difference is that the framework writes the loop for you.
:::

![The agent loop](images/agent-loop.png)

<!-- cell -->

## Step 6 · 🔁 Turn it into a loop

Doing it by hand worked for one tool call. But a harder question might need several rounds of tools. So we put the steps inside a **loop** that keeps going until the LLM stops asking for tools.

Read the function slowly. Every line matches a step you just did by hand:

| Line in the code | Loop step |
|---|---|
| `messages = [SystemMessage(...), HumanMessage(...)]` | Start the conversation |
| `for step in range(1, max_steps + 1):` | Repeat, but at most `max_steps` times |
| `ai_msg = llm_with_tools.invoke(messages)` | 🧠 **Think** |
| `if not ai_msg.tool_calls: return ai_msg.text` | ✅ **Done**: no tool needed, so return the answer |
| `result = tools_by_name[...].invoke(...)` | 🔧 **Act** |
| `messages.append(ToolMessage(...))` | 👀 **Observe** |
| `return "Sorry, ..."` | 🛑 Step limit reached |

```python {v=agent-loop}
def run_agent(question: str, max_steps: int = 5, verbose: bool = True) -> str:
    """Run the agent loop until the LLM gives a final answer or we hit max_steps."""
    messages = [SystemMessage(SYSTEM_PROMPT), HumanMessage(question)]

    for step in range(1, max_steps + 1):
        ai_msg = llm_with_tools.invoke(messages)            # 🧠 Think
        messages.append(ai_msg)

        if not ai_msg.tool_calls:                            # ✅ No tool requested: done
            if verbose:
                print(f"✅ Step {step}: final answer")
            return ai_msg.text

        for call in ai_msg.tool_calls:                       # 🔧 Act (maybe several tools)
            result = tools_by_name[call["name"]].invoke(call["args"])
            if verbose:
                print(f"🔧 Step {step}: {call['name']}({call['args']}) -> {result}")
            messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))  # 👀 Observe

    return "Sorry, I couldn't finish within the step limit."   # 🛑 Safety stop
```

::: tip Why `for call in ai_msg.tool_calls`?
In Lesson 1a you saw the LLM ask for **two** tools at once (algebra and history). This inner loop runs every tool it asked for before going back to think.
:::

<!-- cell -->

## Step 7 · Test the agent 🧪

### Test 1: a simple question

```python {v=test-simple}
answer = run_agent("I need to read 40 pages of my algebra textbook. How long will that take?")
print("\n🎓", answer)
```

::: see
One 🔧 line (the tool call in step 1), then `✅ Step 2: final answer`, then the answer: **240 minutes**.
:::

<!-- cell -->

### Test 2: a question that needs several steps

This one needs **three** calculations: the time for the algebra, the time for the history, and then the badge for the new weekly total. The LLM must plan the order itself: it can't ask for the badge until it knows the total.

```python {v=test-multi}
answer = run_agent(
    "I need to read 40 pages of algebra and 80 pages of history. "
    "I've already studied 300 minutes this week. What will my weekly total be, and which badge will I have?"
)
print("\n🎓", answer)
```

::: see
- **Step 1:** two tool calls, for the algebra (240) and the history (320).
- **Step 2:** a `get_badge` call with the new total of **860** minutes, which gives **Focused**.
- **Step 3:** the final answer.

The exact steps can vary a little between runs. What matters is that the numbers come from the tools.
:::

::: concept This is what "the LLM decides the steps" means
We never wrote "first calculate both subjects, then add 300, then get the badge". The LLM worked out that plan from the question. A workflow would need you to code that plan by hand.
:::

<!-- cell -->

### Test 3: a question with no tools

```python {v=test-no-tool}
answer = run_agent("Hi! What can you help me with?")
print("\n🎓", answer)
```

::: see
`✅ Step 1: final answer` straight away. No tools were needed, so the loop ended after one turn.
:::

<!-- cell -->

## Step 8 · 🛑 Why the step limit matters

What if the LLM kept asking for tools forever? Each round costs money and time. That's why `run_agent` has `max_steps`. Let's force the limit to see it work: we give the multi-step question only **one** step.

```python {v=step-limit}
answer = run_agent(
    "I need to read 40 pages of algebra and 80 pages of history. "
    "I've already studied 300 minutes this week. What will my weekly total be, and which badge will I have?",
    max_steps=1,
)
print("\n🎓", answer)
```

::: see
One 🔧 round, then the safety message: `Sorry, I couldn't finish within the step limit.`
:::

::: watch Always put a limit on an agent loop
A loop without a limit is one of the classic agent bugs from Lesson 1a. Every agent framework you'll use has a setting like `max_steps`. In LangGraph it's called the **recursion limit**.
:::

<!-- cell -->

## 🎓 Project milestone · Study Buddy v0.1

Time to start the course project: **Study Buddy**, the AI study assistant created by Kashif Amjad. Version 0.1 is simply our agent loop with a friendly name. Each module from now on adds a new ability to it.

```python {v=study-buddy}
def ask_study_buddy(question: str) -> str:
    """Study Buddy v0.1: a hand-built agent loop with two tools."""
    return run_agent(question, max_steps=5, verbose=False)


questions = [
    "I have 30 pages of chemistry to read. How long will it take?",
    "I've studied 480 minutes this week. Which badge do I have?",
    "I need to read 50 pages of a novel and 20 pages of calculus. How long is that?",
]

for q in questions:
    print("🙋", q)
    print("🎓", ask_study_buddy(q))
    print()
```

::: see
Three correct answers: **150 minutes**; **Steady**; and **150 + 120 = 270 minutes**.
:::

::: watch A question Study Buddy can't answer yet
Ask *"How many more minutes do I need for Champion?"* and Study Buddy struggles. None of its tools can work that out, and its instructions say "never guess a number". So it keeps calling `get_badge` with different numbers, trying to find where Champion starts, until it hits the step limit. **When an agent goes round in circles, it usually means a tool is missing.** You'll add that tool in Exercise 1 below.
:::

::: project Save your Study Buddy
Follow the checklist in the Module 1 guide to save this code as `project/study_buddy.py`. You'll keep adding to that file in every module. A reference copy is in `project/milestones/m01_study_buddy.py`.
:::

<!-- cell -->

## 🧪 Your turn

::: turn Exercise 1 · Add a new tool
Students often think in hours, not minutes. The cell below adds a `minutes_to_hours` tool and rebuilds the agent with it.

1. Run the cell and check the answer.
2. **Now write your own tool:** `minutes_to_next_badge(minutes: int) -> str`, which says how many more minutes are needed to reach the next badge. Add it to the `tools` list the same way, and ask: *"I've studied 480 minutes. How far am I from the next badge?"*
:::

```python {v=your-turn}
def minutes_to_hours(minutes: int) -> float:
    """Convert study minutes to hours, rounded to one decimal place. 60 minutes = 1 hour."""
    return round(minutes / 60, 1)


# Add the new tool and rebuild everything that depends on the tool list
tools = [tool(calculate_study_time), tool(get_badge), tool(minutes_to_hours)]
tools_by_name = {t.name: t for t in tools}
llm_with_tools = llm.bind_tools(tools)

print(run_agent("I've studied 860 minutes this week. How many hours is that?"))
```

::: solution Show a solution for minutes_to_next_badge
```python-show
def minutes_to_next_badge(minutes: int) -> str:
    """Say how many more study minutes are needed this week to reach the next badge."""
    for minimum, badge in reversed(BADGES):   # Starter, Steady, Focused, Champion
        if minutes < minimum:
            return f"{minimum - minutes} more minutes to reach {badge}"
    return "Already at the top badge (Champion)"

tools = [tool(calculate_study_time), tool(get_badge), tool(minutes_to_hours), tool(minutes_to_next_badge)]
tools_by_name = {t.name: t for t in tools}
llm_with_tools = llm.bind_tools(tools)

print(run_agent("I've studied 480 minutes. How far am I from the next badge?"))
```
:::

::: turn Exercise 2 · Break it on purpose
1. Run Test 2 again with `max_steps=2`. Does it finish? Why or why not?
2. Change `SYSTEM_PROMPT` to `"Answer from memory. Do not use tools."`, re-run the setup and messages cells, then ask a study-time question. What changes? What does this teach you about **instructions**?
:::

<!-- cell -->

## ✅ Summary

::: check What you learned
- A conversation is a **list of messages**: `SystemMessage`, `HumanMessage`, `AIMessage` and `ToolMessage`.
- The agent loop is **Think → Act → Observe**, repeated until the LLM stops asking for tools.
- An **empty** `tool_calls` list means the LLM is done.
- `ToolMessage(..., tool_call_id=...)` links each result to the request it answers.
- Always give an agent loop a **step limit**.
- You built **Study Buddy v0.1**: a working agent in about 20 lines of plain Python.
:::

**Next:** in **Module 2** you'll look closer at how to talk to LLMs: messages, prompts, tool calling and getting clean, structured data back.
