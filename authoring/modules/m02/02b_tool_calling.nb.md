---
title: Tool Calling, Step by Step
module: Module 2
lesson: Lesson 2b
minutes: 55
objectives:
  - Create tools with the `@tool` decorator and test them on their own
  - See the **exact JSON** the LLM receives for each tool
  - Write tool names, descriptions and inputs the LLM uses **correctly**
  - Limit inputs to a fixed set of choices with `Literal`
  - Control tool use with `tool_choice`, and handle tools that **fail**
prerequisites:
  - Lesson 2a (Messages, Tokens and Settings)
---

## 🗺️ Where we are

In Module 1 the LLM picked the right tool almost by magic. It isn't magic: the LLM chooses tools by **reading their descriptions**. Today you'll see exactly what it reads, learn to write tools it uses correctly, and make your tools safe when something goes wrong.

<!-- cell -->

## ⚙️ Setup

```python {v=setup}
import os
from typing import Literal
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool

load_dotenv()
MODEL = os.getenv("OPENAI_MODEL") or "gpt-6-luna"
llm = ChatOpenAI(model=MODEL)

print(f"✅ Ready. Using model: {MODEL}")
```

::: tip What is `Literal`?
`Literal` comes from Python's `typing` module. `Literal["a", "b"]` means "only the value `a` or `b` is allowed". You'll see why it's so useful for tools in Part 3.
:::

<!-- cell -->

## Part 1 · The `@tool` decorator 🔧

In Module 1 we wrote `tool(calculate_study_time)`. The more common way is to put `@tool` on the line **above** the function. It does exactly the same thing; it just reads more neatly.

```python {v=decorator}
MINUTES_PER_PAGE = {"math": 6, "science": 5, "history": 4, "other": 3}


@tool
def calculate_study_time(pages: int, subject: str) -> int:
    """Calculate how many minutes it takes to study a number of pages.

    subject must be one of: math, science, history, other.
    """
    return pages * MINUTES_PER_PAGE.get(subject, 3)


print("Name:       ", calculate_study_time.name)
print("Description:", calculate_study_time.description)
print("Inputs:     ", calculate_study_time.args)
```

::: see
The name `calculate_study_time`, the docstring as the description, and the inputs `pages` (a whole number) and `subject` (a string).
:::

<!-- cell -->

### Test a tool without any LLM

A tool is still ordinary code, so **test it on its own first**. Call `.invoke()` with a dictionary of inputs, just like the agent loop does.

```python {v=invoke-tool}
print(calculate_study_time.invoke({"pages": 40, "subject": "math"}))
print(calculate_study_time.invoke({"pages": 80, "subject": "history"}))
```

::: tip Always test tools on their own
If a tool gives wrong answers, the agent will too, and it's much harder to spot inside a conversation. Two lines of testing save a lot of debugging.
:::

<!-- cell -->

## Part 2 · What the LLM actually sees 👀

The LLM never sees your Python code. LangChain converts each tool into a small **JSON description** and sends that with your message. Let's print it.

```python {v=schema}
import json
from langchain_core.utils.function_calling import convert_to_openai_tool

print(json.dumps(convert_to_openai_tool(calculate_study_time), indent=2))
```

::: see
A JSON object with the tool's `name`, its `description` (your docstring), and `parameters`: `pages` has type `integer` and `subject` has type `string`. Both are `required`.
:::

![What the LLM actually sees](images/tool-schema.png)

::: concept The description is the instruction manual
Name, description and parameters are **everything** the LLM knows about your tool. It uses them to decide **when** to call the tool and **what** to send. A clear description means correct calls. A vague one means guesses.
:::

<!-- cell -->

## Part 3 · Good tools vs bad tools ⚖️

Let's prove it. Here's the same calculation written **badly**: a vague name, vague inputs and a one-word description.

```python {v=bad-tool}
@tool
def calc(a: int, c: str) -> int:
    """Calculates."""
    return a * MINUTES_PER_PAGE.get(c, 3)


question = "I have 50 pages of chemistry notes to read. How long will that take?"

bad = llm.bind_tools([calc]).invoke(question)
print("Bad tool call: ", bad.tool_calls[0]["args"] if bad.tool_calls else "(no tool call)")
```

::: see
The LLM has to guess what `c` means. It might send `'chemistry'`, `'science'`, or not call the tool at all. If it sends anything other than an exact subject, `MINUTES_PER_PAGE.get(c, 3)` silently gives the wrong rate.
:::

<!-- cell -->

Now the **good** version. Two improvements:

1. A clear name, clear input names and a docstring that explains the inputs.
2. `subject` is a `Literal`, so the LLM **can only choose** one of the four allowed values.

```python {v=good-tool}
@tool
def calculate_study_time(pages: int, subject: Literal["math", "science", "history", "other"]) -> int:
    """Calculate how many minutes it takes to study a number of pages.

    pages: how many pages the student needs to read.
    subject: what the pages are about. Algebra, geometry and calculus are math;
    biology, chemistry and physics are science; anything about the past is history;
    anything else is other.
    """
    return pages * MINUTES_PER_PAGE[subject]


good = llm.bind_tools([calculate_study_time]).invoke(question)
print("Good tool call:", good.tool_calls[0]["args"])
print("Allowed subjects:", convert_to_openai_tool(calculate_study_time)["function"]["parameters"]["properties"]["subject"]["enum"])
```

::: see
`{'pages': 50, 'subject': 'science'}` and the list of allowed subjects, the `enum` in the JSON. The LLM read the description, matched "chemistry" to science, and could only choose from the four options.
:::

::: tip Five rules for tools LLMs use correctly
1. **Name it like a verb + noun:** `calculate_study_time`, `get_badge`, `search_notes`.
2. **Name inputs clearly:** `pages`, not `a`.
3. **Explain each input** in the docstring, including units ("minutes", "pages") and examples.
4. **Use `Literal`** whenever an input has a fixed set of valid values.
5. **Keep each tool to one job.** Two small tools beat one tool that does everything.
:::

<!-- cell -->

## Part 4 · Several tools, several calls 🧰

Let's build a small Study Buddy toolbox with three tools and ask a question that needs two of them.

```python {v=toolbox}
BADGES = [(1_000, "Champion"), (600, "Focused"), (300, "Steady"), (0, "Starter")]


@tool
def get_badge(minutes: int) -> str:
    """Return the Study Buddy weekly badge (Starter, Steady, Focused or Champion) for the minutes studied this week."""
    for minimum, badge in BADGES:
        if minutes >= minimum:
            return badge


@tool
def minutes_to_hours(minutes: int) -> float:
    """Convert study minutes to hours, rounded to one decimal place. 60 minutes = 1 hour."""
    return round(minutes / 60, 1)


toolbox = [calculate_study_time, get_badge, minutes_to_hours]
llm_with_tools = llm.bind_tools(toolbox)

reply = llm_with_tools.invoke("I studied 1,200 minutes this week. Which badge is that, and how many hours is it?")
for call in reply.tool_calls:
    print(f"🔧 {call['name']}({call['args']})")
```

::: see
Two tool requests in one reply: `get_badge` with 1,200 minutes and `minutes_to_hours` with 1,200 minutes. The LLM matched each part of the question to the right tool.
:::

<!-- cell -->

## Part 5 · Controlling tool use with `tool_choice` 🎚️

By default the LLM decides for itself whether to use a tool (`tool_choice="auto"`). You can also **force** a specific tool. Let's force `get_badge` and send a message that has nothing to do with badges.

```python {v=force-tool}
forced = llm.bind_tools([get_badge], tool_choice="get_badge")
reply = forced.invoke("Hello there!")

print(reply.tool_calls)
```

::: see
A `get_badge` call even though "Hello there!" mentions no minutes. The LLM was forced to call the tool, so it **made up** a value for `minutes` (often `0`).
:::

::: watch Force tools only when every input really needs them
Forcing a tool makes the LLM call it **no matter what**, inventing inputs if it has to. That's useful when every single input must go through one tool (for example, always classifying a message). For a normal assistant, leave `tool_choice` on `auto`.
:::

<!-- cell -->

## Part 6 · When a tool fails 💥

Real tools fail: a database is down, an input is invalid, a website times out. Let's add a validation rule: the number of pages must be positive.

```python {v=failing-tool}
@tool
def calculate_study_time(pages: int, subject: Literal["math", "science", "history", "other"]) -> int:
    """Calculate how many minutes it takes to study a number of pages."""
    if pages <= 0:
        raise ValueError("pages must be a positive whole number")
    return pages * MINUTES_PER_PAGE[subject]


try:
    calculate_study_time.invoke({"pages": -50, "subject": "math"})
except ValueError as error:
    print("💥 The tool raised an error:", error)
```

::: see
`💥 The tool raised an error: pages must be a positive whole number`.
:::

<!-- cell -->

If an error like that happened **inside** the agent loop from Module 1, the whole program would crash. The better approach: catch the error and send it back to the LLM **as the tool's result**. Then the LLM can apologise, ask the user, or try again.

```python {v=safe-invoke}
def safe_invoke(tool_to_run, args: dict) -> str:
    """Run a tool. If it fails, return the error as text instead of crashing."""
    try:
        return str(tool_to_run.invoke(args))
    except Exception as error:
        return f"Error: {error}"


print(safe_invoke(calculate_study_time, {"pages": 40, "subject": "math"}))
print(safe_invoke(calculate_study_time, {"pages": -50, "subject": "math"}))
```

::: see
`240` for the good call, and `Error: pages must be a positive whole number` for the bad one. No crash.
:::

<!-- cell -->

Let's see what the LLM does with an error. We fake one round of the loop: the user asks, the LLM calls the tool with a negative number of pages, and we send back the error.

```python {v=error-to-llm}
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

messages = [
    HumanMessage("My teacher took 50 pages of math off my reading list. How much time did I save?"),
    AIMessage("", tool_calls=[{"name": "calculate_study_time", "args": {"pages": -50, "subject": "math"},
                               "id": "call_1", "type": "tool_call"}]),
    ToolMessage(safe_invoke(calculate_study_time, {"pages": -50, "subject": "math"}), tool_call_id="call_1"),
]

reply = llm.bind_tools([calculate_study_time]).invoke(messages)

print("Text answer: ", reply.text or "(none)")
print("Tool request:", reply.tool_calls[0]["args"] if reply.tool_calls else "(none)")
```

::: see
No crash. The LLM **recovers** in one of two ways:
- it **tries again** with corrected inputs, such as `pages: 50` instead of `-50`, or
- it **explains** in text that the number of pages must be positive.

Either way, it read the error message and acted on it.
:::

::: concept Errors are information
When a tool fails, return a **clear error message** to the LLM. Good error messages say what went wrong and what's allowed ("pages must be a positive whole number"). The LLM can then recover gracefully, and your agent never crashes on bad input.
:::

<!-- cell -->

## 🧪 Your turn

::: turn Exercise · Design a booking tool
Study Buddy can book three kinds of study session: **solo** focus time, a **group** session, or time with a **tutor**. Write a tool `book_session(minutes: int, session: Literal[...])` that returns a short confirmation message.

1. Give it a clear docstring that explains both inputs.
2. Print its JSON schema and check that `session` has an `enum`.
3. Ask the LLM: *"Book me an hour with a tutor please"* and check the arguments it chooses.
:::

```python {v=your-turn}
@tool
def book_session(minutes: int, session: Literal["solo", "group", "tutor"]) -> str:
    """Book a study session.

    minutes: how long the session lasts, in minutes (must be at least 15).
    session: the kind of session the student wants: solo, group or tutor.
    """
    if minutes < 15:
        return "Error: the shortest session is 15 minutes"
    return f"Booked a {minutes}-minute {session} session"


print(json.dumps(convert_to_openai_tool(book_session)["function"]["parameters"], indent=2))

reply = llm.bind_tools([book_session]).invoke("Book me an hour with a tutor please")
print("\n🔧", reply.tool_calls[0]["name"], reply.tool_calls[0]["args"])
print("Result:", safe_invoke(book_session, reply.tool_calls[0]["args"]))
```

::: solution Try these too
- Ask *"Book a 10-minute group session"* and look at the result. Does the 15-minute rule work?
- Remove the `Literal` (use plain `str`) and ask for "a karaoke session". What does the LLM send now?
- Put `book_session` in the `toolbox` list from Part 4 and ask a question that needs two different tools.
:::

<!-- cell -->

## ✅ Summary

::: check What you learned
- `@tool` turns a function into a tool. Test tools on their own with `.invoke({...})`.
- The LLM only sees a **JSON description**: name, description and parameters.
- Clear names, explained inputs and `Literal` choices lead to **correct tool calls**.
- One reply can contain **several** tool calls.
- `tool_choice` can force a tool, but forced tools may get **made-up inputs**.
- Catch tool errors and send them back as text, so the LLM can **recover** instead of your program crashing.
:::

**Next:** in **Lesson 2c** you'll get clean, structured data back from the LLM with Pydantic, and build **Study Buddy v0.2**.
