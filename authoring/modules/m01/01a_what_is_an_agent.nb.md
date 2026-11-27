---
title: What Is an AI Agent?
module: Module 1
lesson: Lesson 1a
minutes: 45
objectives:
  - Explain the difference between **one LLM call**, a **workflow** and an **agent**
  - See what an LLM **can't** do on its own
  - Watch an LLM **choose a tool** by itself for the first time
  - Name the **four parts** every agent is made of
prerequisites:
  - Module 0 (Setup Check passes)
---

## 🎓 Meet our example: Study Buddy

All through this course you'll build **Study Buddy**, an AI study assistant created by **Kashif Amjad**. It helps students plan their reading and keep track of their progress. Its rules are simple:

| You read pages of… | It takes about |
|---|---|
| 📐 Math | **6** minutes per page |
| 🔬 Science | **5** minutes per page |
| 🏛️ History | **4** minutes per page |
| 📚 Anything else | **3** minutes per page |

| Minutes studied this week | Your badge |
|---|---|
| 0 – 299 | 🌱 Starter |
| 300 – 599 | 📘 Steady |
| 600 – 999 | 🔥 Focused |
| 1,000 or more | 🏆 Champion |

A student might ask: *"I need to read 40 pages of my algebra textbook. How long will that take?"* Let's see three different ways to answer that, and discover what an **AI agent** really is along the way.

<!-- cell -->

## 🤖 So what is an AI agent?

::: concept AI agent
An **AI agent** is a program where an **LLM decides which steps to take**, uses **tools** to take them, and keeps going **until the job is done**.
:::

The important word is **decides**. Look at the three ways of using an LLM below. The difference between them is *who decides the next step*.

![Who decides the next step?](images/autonomy-spectrum.png)

::: analogy
Imagine you hire a new assistant.
- **One LLM call** is like asking them a quick question in the hallway. They answer from memory, once.
- A **workflow** is like giving them a checklist: "Do step 1, then step 2, then step 3." They follow it exactly.
- An **agent** is like giving them a goal and access to the school's systems: "Sort out this student's question." They figure out the steps themselves.
:::

Let's try all three in code.

<!-- cell -->

## ⚙️ Setup

This is the same setup as Module 0: load the secret key from `.env`, then create the model object `llm`.

```python {v=setup}
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()
MODEL = os.getenv("OPENAI_MODEL") or "gpt-6-luna"
llm = ChatOpenAI(model=MODEL)

print(f"✅ Ready. Using model: {MODEL}")
```

::: tip Which model are we using?
The course uses **`gpt-6-luna`**, OpenAI's newest small model. It's fast, very cheap, and handles tools well, which is everything an agent needs. Bigger models think harder but cost more. You'll learn how to choose a model in Module 2.

LLMs write new text every time, so **your answers will be worded differently from the video**. The facts and numbers should match.
:::

<!-- cell -->

## Part 1 · Just an LLM 💬

First, the simplest option: send the question straight to the LLM, one call, no help.

```python {v=llm-only}
question = "I need to read 40 pages of my algebra textbook for Study Buddy. How long will that take?"

answer = llm.invoke(question)
print(answer.text)
```

::: see
The LLM **doesn't know Study Buddy's rules**. It might say it can't know, or it might guess a number. Either way, it can't give a reliable answer.
:::

<!-- cell -->

### What went wrong?

Nothing is wrong with the LLM. It is doing exactly what it can. An LLM on its own:

| An LLM alone **can** | An LLM alone **can't** |
|---|---|
| ✅ Understand your question | ❌ Know private information, like Study Buddy's rules |
| ✅ Write clear, friendly text | ❌ Know anything that happened after it was trained |
| ✅ Reason about a problem | ❌ Look anything up or take any action |
| ✅ Follow instructions | ❌ Do exact maths reliably every time |

::: concept The big idea
LLMs are great at **language and reasoning**, but they're cut off from the world. To be useful, they need to be connected to **data and actions**. Everything in this course is about making that connection.
:::

<!-- cell -->

## Part 2 · A workflow 🛤️

In a **workflow**, *your code* decides the steps. Let's write Study Buddy's rules as ordinary Python functions. No AI here, just plain code that is always correct.

Two things to notice, because they matter a lot in Part 3:

- **Type hints** such as `pages: int` say what kind of value each input is.
- The **docstring** (the text in `"""triple quotes"""`) explains what the function does, in plain English.

```python {v=rules}
MINUTES_PER_PAGE = {"math": 6, "science": 5, "history": 4, "other": 3}
BADGES = [(1_000, "Champion"), (600, "Focused"), (300, "Steady"), (0, "Starter")]


def calculate_study_time(pages: int, subject: str) -> int:
    """Calculate how many minutes it takes to study a number of pages.

    subject must be one of: math, science, history, other.
    """
    rate = MINUTES_PER_PAGE.get(subject, 3)
    return pages * rate


def get_badge(minutes: int) -> str:
    """Return the Study Buddy weekly badge (Starter, Steady, Focused or Champion) for the minutes studied this week."""
    for minimum, badge in BADGES:
        if minutes >= minimum:
            return badge
```

Let's test the functions. Same input, same output, every single time.

```python {v=rules-test}
print("Math, 40 pages      ->", calculate_study_time(40, "math"), "minutes")
print("History, 80 pages   ->", calculate_study_time(80, "history"), "minutes")
print("450 minutes         ->", get_badge(450))
print("1,200 minutes       ->", get_badge(1_200))
```

::: see
`240` minutes, `320` minutes, `Steady` and `Champion`.
:::

<!-- cell -->

Now the workflow itself. The steps are **fixed by our code**:

1. **Step 1 (Python):** calculate the study time, the new weekly total and the badge.
2. **Step 2 (LLM):** turn those numbers into a friendly sentence.

```python {v=workflow}
def study_workflow(pages: int, subject: str, minutes_so_far: int) -> str:
    # Step 1: Python does the maths. Always the same steps, in the same order.
    minutes = calculate_study_time(pages, subject)
    total = minutes_so_far + minutes
    badge = get_badge(total)

    # Step 2: the LLM writes a friendly message using those exact numbers.
    prompt = (
        f"Write one short, encouraging sentence for a student whose reading will take "
        f"{minutes} minutes and bring their week to {total} minutes, which earns the {badge} badge."
    )
    return llm.invoke(prompt).text


print(study_workflow(40, "math", minutes_so_far=200))
```

::: see
An encouraging sentence that mentions **240 minutes**, **440 minutes** and the **Steady** badge. The numbers are right because Python calculated them.
:::

<!-- cell -->

### Workflows are reliable, but rigid

Our workflow gets the numbers right every time. But look at what it needs: `pages`, `subject` and `minutes_so_far`, already separated and cleaned up.

A real student doesn't talk like that. They say things like:

- *"I've got 40 pages of algebra and 80 pages of history, how long is that?"*
- *"Which badge do I get for 650 minutes?"*
- *"Hi! What can you help me with?"*

Our workflow can't handle any of these. We'd need extra code for every possible kind of question.

::: tip When workflows are the right choice
If you **know the steps in advance** and they never change, use a workflow. It's cheaper, faster and easier to test than an agent. A good engineer doesn't use an agent for everything.
:::

<!-- cell -->

## Part 3 · An agent 🤖

Now the exciting part. We'll give the LLM our two functions as **tools**, and let **the LLM decide** when to use them.

![Workflow vs agent](images/workflow-vs-agent.png)

### Step 1 · Turn the functions into tools

`tool(...)` wraps a normal Python function so that an LLM can see it. It reads three things from the function:

| From your function | Becomes | Why the LLM needs it |
|---|---|---|
| The **name** `calculate_study_time` | The tool's name | To ask for it |
| The **docstring** | The tool's description | To know *when* to use it |
| The **type hints** | The tool's inputs | To know *what* to send |

This is why we wrote clear docstrings and type hints in Part 2.

```python {v=make-tools}
from langchain_core.tools import tool

tools = [tool(calculate_study_time), tool(get_badge)]

for t in tools:
    print(f"🔧 {t.name}")
    print(f"   description: {t.description.splitlines()[0]}")
    print(f"   inputs:      {list(t.args)}")
```

::: see
Two tools, `calculate_study_time` (inputs `pages` and `subject`) and `get_badge` (input `minutes`), each with its description.
:::

<!-- cell -->

### Step 2 · Give the tools to the LLM

`llm.bind_tools(tools)` creates a version of our model that **knows these tools exist**. It doesn't run anything yet. Every time we call it, the list of tools is sent along with our message.

```python {v=bind}
llm_with_tools = llm.bind_tools(tools)
print("✅ The LLM now knows about:", [t.name for t in tools])
```

<!-- cell -->

### Step 3 · Ask the same question again

Watch closely. This is the most important cell in the lesson.

```python {v=first-tool-call}
response = llm_with_tools.invoke("I need to read 40 pages of my algebra textbook. How long will that take?")

print("Text answer: ", repr(response.text))
print("Tool request:", response.tool_calls)
```

::: see
- The **text answer is empty** (`''`). The LLM didn't answer yet.
- Instead there's a **tool request**: it asks us to call `calculate_study_time` with `pages: 40` and `subject: 'math'`.
:::

::: concept Three things just happened
1. **The LLM decided** it needed a tool. We never told it to use one.
2. **It picked the right tool** out of the two.
3. **It worked out the inputs**: it turned "algebra" into the subject `math` by itself, using the docstring.

That decision-making is what makes this an agent, not a workflow.
:::

<!-- cell -->

### Step 4 · The LLM decides when *not* to use a tool

A good agent doesn't use tools for everything. Let's ask something that needs no calculation.

```python {v=no-tool}
response = llm_with_tools.invoke("Hi! What can you help me with?")

print("Text answer: ", response.text)
print("Tool request:", response.tool_calls)
```

::: see
This time there **is** a text answer, and the tool request list is **empty** (`[]`). The LLM decided no tool was needed.
:::

<!-- cell -->

### Step 5 · A harder question

Now a question with reading in two different subjects.

```python {v=two-tools}
response = llm_with_tools.invoke("I need to read 40 pages of algebra and 80 pages of history. How long is that?")

for call in response.tool_calls:
    print(f"🔧 {call['name']}({call['args']})")
```

::: see
**Two** tool requests in one go: one for the algebra (`math`) and one for the history (`history`). The LLM split the question into steps by itself.
:::

<!-- cell -->

### 🤔 But wait… where is the final answer?

You may have noticed that the LLM only **asked** for tools. It never actually ran them, and never gave a final answer.

::: concept The LLM never runs tools itself
An LLM can only produce text. When it "uses a tool", it really sends back a **request**: "please run `calculate_study_time` with these inputs". **Your code** must run the tool and send the result back. Then the LLM can continue.
:::

![How tool calling really works](images/tool-calling-sequence.png)

Sending results back and asking again, over and over until the LLM is done, is called the **agent loop**. You'll build it yourself in the next lesson, **1b**.

![The agent loop](images/agent-loop.png)

<!-- cell -->

## Part 4 · What an agent is made of 🧩

Every agent, in every framework, is built from the same four parts.

![What an agent is made of](images/agent-anatomy.png)

Here's where each part is (or will be) in our Study Buddy example:

| Part | In our code so far | Where you'll build it |
|---|---|---|
| 🧠 **Model** | `llm = ChatOpenAI(...)` | ✅ Done |
| 📋 **Instructions** | Not yet | Lesson 1b (a system prompt) and Module 2 |
| 🔧 **Tools** | `calculate_study_time`, `get_badge` | ✅ Done, more in Module 4 |
| 🗂️ **Memory** | Not yet: it forgets after every call | Module 5 |

<!-- cell -->

## Part 5 · Where agents go wrong ⚠️

Giving an LLM freedom is powerful, and it also creates new ways to fail. Knowing them early makes you a much better agent builder.

![Where agents go wrong](images/where-agents-go-wrong.png)

::: tip Should I build an agent? Ask these three questions
1. **Do the steps change from request to request?** If not, use a workflow.
2. **Does it need tools or data the LLM doesn't have?** If not, a single LLM call may be enough.
3. **Is it OK if the LLM sometimes takes a different path?** If not, use a workflow or add human approval.

If you answered **yes** to all three, an agent is a good fit.
:::

<!-- cell -->

## Part 6 · Why this course builds agents as graphs 🕸️

The agent loop has a shape: think, maybe use a tool, go back and think again, eventually stop. That shape is a **graph**: boxes (steps) joined by arrows (paths).

![The same loop, drawn as a graph](images/loop-as-graph.png)

In Module 3 you'll use **LangGraph** to build agents exactly like this. Drawing an agent as a graph means you can **see** every step, **control** every path and **test** every part. That's why the course is graph-first.

<!-- cell -->

## 🧪 Your turn

::: turn Exercise 1 · Agent or not?
For each situation, decide whether you'd use **one LLM call**, a **workflow** or an **agent**. Then open the answers.

1. Translate every product description on a website into Spanish.
2. A customer-support assistant that can look up orders, issue refunds and answer questions.
3. Summarize a meeting transcript.
4. Every night: download sales data, calculate totals, email a report.
5. A research helper that searches the web, reads pages and writes a report on any topic you give it.
:::

::: solution Show the answers
1. **One LLM call** for each description (or a simple workflow looping over them). The task is the same every time.
2. **Agent.** Every customer needs different steps and different tools.
3. **One LLM call.** Text in, summary out.
4. **Workflow.** The steps are fixed and known in advance. No need for an LLM to decide anything.
5. **Agent.** Which pages to search and read depends on what it finds along the way.
:::

::: turn Exercise 2 · What will the LLM ask for?
Change `my_question` and run the cell. Before you run it, **predict** which tools the LLM will request and with what inputs. Try these:

- "I have 25 pages of biology to read. How long will it take?"
- "Which badge do I get for 650 minutes of study?"
- "What's the capital of France?" (no tool needed!)
:::

```python {v=your-turn}
my_question = "I have 25 pages of biology to read. How long will it take?"

response = llm_with_tools.invoke(my_question)
print("Text answer: ", response.text or "(none: it wants a tool)")
for call in response.tool_calls:
    print(f"🔧 {call['name']}({call['args']})")
```

<!-- cell -->

## ✅ Summary

::: check What you learned
- An **AI agent** is a program where the **LLM decides the steps**, uses **tools**, and loops until the job is done.
- **One LLM call** answers once. A **workflow** follows steps your code decides. An **agent** decides its own steps.
- An LLM alone can't see private data or take actions. **Tools** connect it to the world.
- `tool(...)` turns a Python function into a tool. The **name, docstring and type hints** tell the LLM how to use it.
- The LLM **never runs a tool itself**. It sends a **request**, and your code runs it.
- Every agent has four parts: **model, instructions, tools, memory**.
:::

**Next:** in **Lesson 1b** you'll write the agent loop yourself, in plain Python, and build the first version of **Study Buddy**.
