---
title: "Structured Output: Clean Data from an LLM"
module: Module 2
lesson: Lesson 2c
minutes: 60
objectives:
  - Explain why **free text** is hard for code to use
  - Describe data with **Pydantic** models, and see validation in action
  - Get **typed Python objects** back from an LLM with `with_structured_output`
  - Make schemas precise with **descriptions, `Literal` and limits**
  - Build **Study Buddy v0.2**, which sorts every question before answering it
prerequisites:
  - Lesson 2b (Tool Calling, Step by Step)
---

## 🗺️ Where we are

LLMs write text for **people**. But your **code** needs data: a number it can add, a category it can check with `if`. Today you'll learn to get clean, reliable data out of an LLM, and use it to make Study Buddy smarter.

<!-- cell -->

## ⚙️ Setup

```python {v=setup}
import os
from typing import Literal
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()
MODEL = os.getenv("OPENAI_MODEL") or "gpt-6-luna"
llm = ChatOpenAI(model=MODEL)

print(f"✅ Ready. Using model: {MODEL}")
```

<!-- cell -->

## Part 1 · The problem with free text 📝

Say we want Study Buddy to sort each question into **study**, **account** or **general**, so our code can decide what to do next. Let's just ask the LLM.

```python {v=free-text}
questions = [
    "How long will 30 pages of physics take me?",
    "I forgot my password. How do I log in?",
    "Who created Study Buddy?",
]

for q in questions:
    answer = llm.invoke(f"Is this question about study, account, or general? Question: {q}").text
    print(f"{q!r:50} -> {answer!r}")
```

::: see
Sensible answers, but in **different shapes**: sometimes one word, sometimes a sentence, sometimes with a capital letter or a full stop.
:::

<!-- cell -->

Now imagine our code checks the answer with `==`:

```python {v=fragile-check}
answer = llm.invoke("Is this question about study, account, or general? "
                    "Question: How long will 30 pages of physics take me?").text

if answer == "study":
    print("✅ Route to the study agent")
else:
    print(f"❌ No match. The code got {answer!r}")
```

::: see
Very likely `❌ No match`, because the reply is `"Study"`, `"study."` or a whole sentence, not exactly `"study"`.
:::

::: concept Text is for people. Data is for code.
You *could* write rules to clean up every possible answer, but they would break on the next surprise. Instead, we tell the LLM **exactly what shape** of data we want, and let it fill that shape in. That's called **structured output**.
:::

![Structured output: from messy text to clean data](images/structured-output.png)

<!-- cell -->

## Part 2 · Pydantic in two minutes 📐

**Pydantic** is a Python library for describing the shape of data. You write a class that inherits from `BaseModel`, and list each field with its type. No LLM is needed yet.

```python {v=pydantic-basics}
from pydantic import BaseModel


class StudyTask(BaseModel):
    pages: int
    subject: str


t = StudyTask(pages=40, subject="math")
print(t)
print("pages:", t.pages, "| subject:", t.subject)
print("minutes at 6 per page:", t.pages * 6)
```

::: see
`pages=40 subject='math'`, then each field on its own, then a calculation. A Pydantic object works like any Python object: `t.pages` is a real number you can do maths with.
:::

<!-- cell -->

Pydantic also **checks** the data. It converts values when it sensibly can, and refuses when it can't:

```python {v=validation}
from pydantic import ValidationError

print(StudyTask(pages="25", subject="history"))   # the text "25" becomes the number 25

try:
    StudyTask(pages="a lot", subject="math")
except ValidationError as error:
    print("\n❌ Pydantic refused it:")
    print(error)
```

::: see
The first line works (`"25"` became `25`). The second fails with a clear message: `pages` should be a valid integer, but got `'a lot'`.
:::

::: tip Why validation matters
With Pydantic, bad data is caught **immediately**, with a clear message, instead of causing a strange bug ten steps later. When an LLM fills in your schema, Pydantic double-checks its work.
:::

<!-- cell -->

## Part 3 · Structured output from an LLM ✨

`llm.with_structured_output(StudyTask)` creates a version of the model that always replies with a `StudyTask` object instead of text.

```python {v=structured}
extractor = llm.with_structured_output(StudyTask)

result = extractor.invoke("I've got to get through forty pages of my algebra book before Friday")

print(type(result).__name__)
print(result)
print("Minutes at 6 per page:", result.pages * 6)
```

::: see
`StudyTask`, then `pages=40` with a subject, then a calculation. The word "forty" became the number `40`, and the code can do maths with it straight away.

Now look closely at the **subject**. It might be `'math'`, `'Math'` or even `'algebra'`. Because we said `subject: str`, *any* text is allowed. We'll fix that in Part 4.
:::

::: concept How it works
Behind the scenes, LangChain sends your schema to OpenAI, and the model is **required** to reply with JSON matching that schema. LangChain then turns the JSON into your Pydantic object. You get a real Python object with real types every time.
:::

<!-- cell -->

## Part 4 · Making the schema precise 🎯

Our `subject` field is a plain `str`, so the LLM could write "algebra", "Math" or "maths". Let's tighten it. Three tools help:

| Tool | Example | What it does |
|---|---|---|
| `Literal[...]` | `Literal["study", "account", "general"]` | Only these exact values are allowed |
| `Field(description=...)` | `Field(description="How sure you are")` | Tells the LLM what to put in the field |
| `Field(ge=..., le=...)` | `Field(ge=0, le=1)` | A number must be **g**reater-or-**e**qual / **l**ess-or-**e**qual |

Let's build the intent classifier we tried in Part 1, this time with a precise schema:

```python {v=intent-schema}
from pydantic import Field


class IntentClassification(BaseModel):
    """How to route a student's question."""

    intent: Literal["study", "account", "general"] = Field(
        description="study: study time, reading plans, badges or study tips. "
                    "account: logins, passwords, subscriptions, personal details. "
                    "general: anything else."
    )
    confidence: float = Field(ge=0, le=1, description="How sure you are, from 0 to 1")
    reasoning: str = Field(description="One short sentence explaining the choice")


classifier = llm.with_structured_output(IntentClassification)
print("✅ Classifier ready")
```

<!-- cell -->

Now the same three questions, plus a tricky one:

```python {v=classify}
questions = [
    "How long will 30 pages of physics take me?",
    "I forgot my password. How do I log in?",
    "Who created Study Buddy?",
    "Do my study minutes carry over if I cancel my subscription?",
]

for q in questions:
    c = classifier.invoke(q)
    print(f"{c.intent:<8} {c.confidence:.2f}  {q}")
    print(f"         ↳ {c.reasoning}")
```

::: see
Every answer is exactly `study`, `account` or `general`, with a confidence and a reason. The last question mixes study and account, so watch which one it picks and how confident it is.
:::

<!-- cell -->

And now the check that failed in Part 1 works every time:

```python {v=reliable-check}
c = classifier.invoke("How long will 30 pages of physics take me?")

if c.intent == "study":
    print("✅ Route to the study agent")
```

::: tip Descriptions are prompts
The text in `Field(description=...)` and the class docstring are sent to the LLM, just like a tool's docstring. Explaining **what belongs in each category** is what makes the classifier accurate.
:::

<!-- cell -->

## Part 5 · Lists and nested data 🧺

Schemas can contain **lists** and **other schemas**. Let's pull every reading task out of one message. We reuse our `StudyTask` shape, with a precise subject this time:

```python {v=nested}
class StudyTask(BaseModel):
    pages: int = Field(description="How many pages to read")
    subject: Literal["math", "science", "history", "other"]


class StudyPlan(BaseModel):
    tasks: list[StudyTask]


extract_plan = llm.with_structured_output(StudyPlan)
plan = extract_plan.invoke("This week: 30 pages of geometry, 50 pages about the French Revolution, "
                           "and 20 pages of a poetry book.")

for t in plan.tasks:
    print(f"  {t.subject:<8} {t.pages:>3} pages")
```

::: see
Three tasks: math 30 pages, history 50 pages, other 20 pages.
:::

<!-- cell -->

Here's the powerful part. The LLM does what it's good at, **understanding language**. Plain Python does what *it's* good at, **exact maths**:

```python {v=extract-then-calculate}
MINUTES_PER_PAGE = {"math": 6, "science": 5, "history": 4, "other": 3}

total = 0
for t in plan.tasks:
    minutes = t.pages * MINUTES_PER_PAGE[t.subject]
    total += minutes
    print(f"  {t.subject:<8} {t.pages:>3} pages -> {minutes:>3} minutes")

print(f"  {'TOTAL':<8} {'':>9} -> {total:>3} minutes")
```

::: see
180 + 200 + 60 = **440 minutes**, calculated by Python, so it's exactly right.
:::

::: concept Extract with the LLM, calculate with code
This pattern is everywhere in real AI apps: the LLM turns messy human language into clean data, then normal code takes over. It's reliable, cheap and easy to test.
:::

<!-- cell -->

## Part 6 · When the output doesn't fit ⚠️

The schema forces the model to reply in the right *shape*, but Pydantic still checks the *rules*, like `ge=0, le=1`. If something doesn't fit, you get an error. For anything important, ask for the raw reply too with `include_raw=True`, so a problem never crashes your program:

```python {v=include-raw}
safe_classifier = llm.with_structured_output(IntentClassification, include_raw=True)

out = safe_classifier.invoke("Hi there!")

print("Keys:         ", list(out))
print("Parsed:       ", out["parsed"])
print("Parsing error:", out["parsing_error"])
```

::: see
Three keys: `raw` (the model's original message), `parsed` (your object) and `parsing_error` (`None` when everything worked).
:::

::: tip The safe pattern
```python-show
out = safe_classifier.invoke(question)
if out["parsing_error"]:
    ...  # fall back: ask again, or use a safe default like "general"
else:
    intent = out["parsed"].intent
```
:::

<!-- cell -->

## 🎓 Project milestone · Study Buddy v0.2

Now let's upgrade Study Buddy. Version 0.1 sent **every** question into the tool loop. Version 0.2 **sorts first**, then picks the right path:

![Study Buddy v0.2: sort first, then answer](images/study-buddy-v02.png)

First, the agent loop and tools from Module 1, collected in one cell. You've seen all of this before.

```python {v=study-buddy-setup}
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool

BADGES = [(1_000, "Champion"), (600, "Focused"), (300, "Steady"), (0, "Starter")]


@tool
def calculate_study_time(pages: int, subject: Literal["math", "science", "history", "other"]) -> int:
    """Calculate how many minutes it takes to study a number of pages."""
    return pages * MINUTES_PER_PAGE[subject]


@tool
def get_badge(minutes: int) -> str:
    """Return the Study Buddy weekly badge (Starter, Steady, Focused or Champion) for the minutes studied this week."""
    for minimum, badge in BADGES:
        if minutes >= minimum:
            return badge


tools = [calculate_study_time, get_badge]
tools_by_name = {t.name: t for t in tools}
llm_with_tools = llm.bind_tools(tools)

STUDY_PROMPT = ("You are Study Buddy, an AI study assistant created by Kashif Amjad. Use the tools for every "
                "study-time or badge calculation. Never guess a number. Keep answers short and encouraging.")
GENERAL_PROMPT = ("You are Study Buddy, an AI study assistant created by Kashif Amjad. Answer general questions "
                  "in one or two friendly sentences. If you don't know something, say so honestly.")


def run_agent(question: str, max_steps: int = 5) -> str:
    """The agent loop from Module 1."""
    messages = [SystemMessage(STUDY_PROMPT), HumanMessage(question)]
    for _ in range(max_steps):
        ai_msg = llm_with_tools.invoke(messages)
        messages.append(ai_msg)
        if not ai_msg.tool_calls:
            return ai_msg.text
        for call in ai_msg.tool_calls:
            result = tools_by_name[call["name"]].invoke(call["args"])
            messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))
    return "Sorry, I couldn't finish within the step limit."


print("✅ Agent loop ready")
```

<!-- cell -->

Now the new part: `ask_study_buddy` classifies the question, then uses an ordinary `if` to choose the path. This is only possible because `intent` is **guaranteed** to be one of three exact values.

```python {v=study-buddy}
def ask_study_buddy(question: str) -> str:
    """Study Buddy v0.2: classify, then route."""
    route = classifier.invoke(question)

    if route.intent == "study":
        answer = run_agent(question)
    elif route.intent == "account":
        answer = ("I can't help with accounts or logins yet. Please contact your course "
                  "provider for help with your account.")
    else:
        answer = llm.invoke([SystemMessage(GENERAL_PROMPT), HumanMessage(question)]).text

    return f"[{route.intent}] {answer}"


for q in [
    "I have 20 pages of biology and 25 pages of algebra. How long will that take?",
    "I forgot my password. Can you reset it?",
    "Hi! Who created you?",
]:
    print("🙋", q)
    print("🎓", ask_study_buddy(q), "\n")
```

::: see
Each answer starts with its route:
- **[study]** with the correct total: 100 + 150 = **250 minutes**, from the tools.
- **[account]** with the polite "not yet" message, and no LLM call needed to write it.
- **[general]** with a short, friendly answer that says Study Buddy was created by **Kashif Amjad**.
:::

::: project Update your Study Buddy
Follow the checklist in the Module 2 guide to update `project/study_buddy.py` to v0.2. A reference copy is in `project/milestones/m02_study_buddy.py`.
:::

<!-- cell -->

## 🧪 Your turn

::: turn Exercise 1 · Add a "complaint" route
Students sometimes complain. Add `"complaint"` to the `intent` choices, describe it in the `Field` description, and add an `elif` in `ask_study_buddy` that replies with an apology and a promise that a human will follow up.
:::

::: turn Exercise 2 · Extract a student profile
Create a schema `StudentProfile` with `name: str`, `level: Literal["beginner", "intermediate", "advanced"]` and `favourite_subjects: list[str]`. Extract it from the text in the cell below.
:::

```python {v=your-turn}
class StudentProfile(BaseModel):
    name: str
    level: Literal["beginner", "intermediate", "advanced"]
    favourite_subjects: list[str] = Field(description="Subjects the student says they enjoy")


text = ("Hi, I'm Priya Sharma. I'm an intermediate student and I really enjoy physics and chemistry, "
        "plus a bit of history now and then.")

profile = llm.with_structured_output(StudentProfile).invoke(text)
print(profile)
```

::: solution Show a solution for Exercise 1
```python-show
class IntentClassification(BaseModel):
    """How to route a student's question."""
    intent: Literal["study", "account", "general", "complaint"] = Field(
        description="study: study time, reading plans, badges or study tips. "
                    "account: logins, passwords, subscriptions, personal details. "
                    "complaint: the student is unhappy or reporting a problem. "
                    "general: anything else."
    )
    confidence: float = Field(ge=0, le=1, description="How sure you are, from 0 to 1")
    reasoning: str = Field(description="One short sentence explaining the choice")

classifier = llm.with_structured_output(IntentClassification)

# In ask_study_buddy, before the final else:
#     elif route.intent == "complaint":
#         answer = "I'm sorry about this. Your message has been passed on, and someone will reply within 24 hours."
```
:::

<!-- cell -->

## ✅ Summary

::: check What you learned
- Free text is for people. **Code needs structured data.**
- **Pydantic** models describe the shape of data and **validate** it.
- `llm.with_structured_output(Model)` returns a typed Python object instead of text.
- `Literal`, `Field(description=...)` and `Field(ge=..., le=...)` make schemas precise. Descriptions act as prompts.
- Schemas can hold **lists** and **nested** models.
- **Extract with the LLM, calculate with code.**
- `include_raw=True` lets you handle bad output without crashing.
- You built **Study Buddy v0.2**: it classifies every question, then routes it.
:::

🎉 **That's the end of Level 1!** You know what agents are, how they talk to LLMs, how tools work and how to get clean data back. In **Level 2** you'll rebuild Study Buddy as a **LangGraph** graph, the way professional agents are built.
