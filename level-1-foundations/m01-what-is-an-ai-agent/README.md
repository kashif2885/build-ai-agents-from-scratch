# Module 1 · What Is an AI Agent?

> **Level 1 · Foundations** · ⏱️ About 3 hours · 📓 2 notebooks · 🎬 2 videos

Everyone talks about "AI agents", but what actually *is* one? In this module you'll find out by building one yourself, from scratch, in plain Python. No framework and no magic: once you've written the loop at the heart of every agent, everything later in the course will make sense.

## 🎯 By the end of this module you will

- Explain the difference between **one LLM call**, a **workflow** and an **agent**
- Know what an LLM **can't** do on its own, and how **tools** fix that
- Understand **tool calling**: the LLM asks, your code runs the tool
- Name the **four parts** of every agent
- Write the **agent loop** yourself, with a **step limit**
- Build **Study Buddy v0.1**, the first version of the course project

## 🗂️ What's in this module

| # | Notebook | Video | Time |
|---|---|---|---|
| 1a | [`01a_what_is_an_agent.ipynb`](01a_what_is_an_agent.ipynb) | 🎬 *1a · What Is an AI Agent?* | ~45 min |
| 1b | [`01b_agent_loop_from_scratch.ipynb`](01b_agent_loop_from_scratch.ipynb) | 🎬 *1b · Build an Agent Loop from Scratch* | ~60 min |

**How to work through it:** read this guide (10 minutes), watch each video, then run each notebook yourself, cell by cell, and do the 🧪 *Your turn* exercises. Finish with the project milestone at the bottom of this page.

---

## 1 · What is an AI agent?

> **An AI agent is a program where an LLM decides which steps to take, uses tools to take them, and keeps going until the job is done.**

The key word is **decides**. There are three ways to use an LLM, and the difference between them is *who decides the next step*:

![Who decides the next step?](images/autonomy-spectrum.png)

| | One LLM call | Workflow | Agent |
|---|---|---|---|
| **Who decides the steps?** | Nobody: there's only one | Your code | The LLM |
| **Uses tools?** | No | Sometimes, in fixed places | Yes, when it chooses |
| **Predictable?** | Very | Very | Less |
| **Handles surprises?** | No | No | Yes |
| **Example** | Summarize this text | Sort a ticket, then draft a reply | Sort out a student's request from start to finish |

> [!TIP]
> **Think of hiring an assistant.** One LLM call is a quick question in the hallway. A workflow is a checklist they follow. An agent is a goal plus access to your systems: they work out the steps themselves.

---

## 2 · What an LLM can't do alone

LLMs are excellent at language and reasoning, but on their own they're **cut off from the world**:

| ✅ An LLM alone can | ❌ An LLM alone can't |
|---|---|
| Understand your question | Know private data, like your company's rules |
| Write clear, friendly text | Know about events after it was trained |
| Reason through a problem | Look anything up or take any action |
| Follow instructions | Do exact maths reliably every time |

In notebook 1a you'll ask an LLM about Study Buddy's study-time rules and watch it fail, because it has never seen them. **Tools** are how we connect an LLM to data and actions.

---

## 3 · Tool calling: the LLM asks, your code acts

A **tool** is just a Python function that the LLM is allowed to use. You describe it with a **name**, a **docstring** (what it does) and **type hints** (what inputs it takes), and LangChain shows that description to the LLM.

The single most important idea in this module:

> [!IMPORTANT]
> **The LLM never runs a tool itself.** It only sends back a *request*: "please run `calculate_study_time` with 40 pages of math". Your code runs the tool and sends the result back.

![How tool calling really works](images/tool-calling-sequence.png)

---

## 4 · The agent loop

Sending tool results back and asking again, until the LLM stops asking for tools, is the **agent loop**. Every agent runs some version of it.

![The agent loop](images/agent-loop.png)

In notebook 1b you'll write it yourself:

```python
for step in range(1, max_steps + 1):
    ai_msg = llm_with_tools.invoke(messages)        # 🧠 Think
    messages.append(ai_msg)
    if not ai_msg.tool_calls:                        # ✅ Done
        return ai_msg.text
    for call in ai_msg.tool_calls:                   # 🔧 Act
        result = tools_by_name[call["name"]].invoke(call["args"])
        messages.append(ToolMessage(str(result), tool_call_id=call["id"]))  # 👀 Observe
return "Sorry, I couldn't finish within the step limit."   # 🛑 Safety stop
```

> [!WARNING]
> **Always give the loop a limit.** Without `max_steps`, a confused agent could keep calling tools forever, and every call costs money.

---

## 5 · What an agent is made of

Every agent, in every framework, has the same four parts:

![What an agent is made of](images/agent-anatomy.png)

| Part | What it is | In Module 1 |
|---|---|---|
| 🧠 **Model** | The LLM that understands and decides | `ChatOpenAI(...)` |
| 📋 **Instructions** | The system prompt: role, rules, tone | `SYSTEM_PROMPT` in 1b |
| 🔧 **Tools** | Functions it can call | `calculate_study_time`, `get_badge` |
| 🗂️ **Memory** | What it remembers | Not yet: coming in Module 5 |

---

## 6 · When *not* to build an agent

Agents are powerful but less predictable and more expensive than plain code. Before building one, ask:

1. **Do the steps change from request to request?** If not, use a workflow.
2. **Does it need tools or data the LLM doesn't have?** If not, one LLM call may be enough.
3. **Is it OK if it sometimes takes a different path?** If not, use a workflow, or add human approval (Module 7).

![Where agents go wrong](images/where-agents-go-wrong.png)

---

## 7 · Why graphs?

The agent loop has a shape: think, maybe use a tool, think again, stop. That shape is a **graph**. From Module 3, you'll build agents as graphs with **LangGraph**, so you can see, control and test every step.

![The same loop, drawn as a graph](images/loop-as-graph.png)

---

## 🎓 Project milestone · Study Buddy v0.1

You'll build one project across the whole course: **Study Buddy**, an AI study assistant created by Kashif Amjad. Version 0.1 is the agent loop from notebook 1b.

- [ ] Finish notebook 1b, including the *Project milestone* cell
- [ ] Create the file `project/study_buddy.py`
- [ ] Copy into it: the setup code (imports, `.env`, model), `MINUTES_PER_PAGE`, `BADGES`, both functions, the tools, `SYSTEM_PROMPT`, `run_agent` and `ask_study_buddy`
- [ ] Add this at the bottom, so you can chat with it in the terminal:
  ```python
  if __name__ == "__main__":
      while (q := input("🙋 You: ").strip()) not in ("", "quit"):
          print("🎓 Study Buddy:", ask_study_buddy(q))
  ```
- [ ] Run it from the course folder with `python project/study_buddy.py` and ask it a few questions

Stuck? Compare with the reference copy: [`project/milestones/m01_study_buddy.py`](../../project/milestones/m01_study_buddy.py).

---

## 📝 Check yourself

<details>
<summary>1. What is the difference between a workflow and an agent?</summary>

In a workflow, **your code** decides the steps. In an agent, **the LLM** decides the steps (which tools to use, in what order, and when to stop).
</details>

<details>
<summary>2. When the LLM "uses a tool", who actually runs the tool?</summary>

**Your code.** The LLM only returns a request (`tool_calls`) with the tool name and inputs.
</details>

<details>
<summary>3. How does your loop know the LLM has finished?</summary>

The LLM's reply has an **empty** `tool_calls` list. It answered instead of asking for a tool.
</details>

<details>
<summary>4. Why does every result need a <code>tool_call_id</code>?</summary>

So the LLM knows which request each result answers, especially when it asked for several tools at once.
</details>

<details>
<summary>5. Why do tools need good docstrings and type hints?</summary>

They're what the LLM reads to decide **when** to use a tool and **what inputs** to send. A vague docstring leads to wrong tool choices.
</details>

---

## 📖 Words you met in this module

| Word | Meaning |
|---|---|
| **AI agent** | A program where an LLM decides the steps, uses tools, and loops until done |
| **Workflow** | A program where your code decides fixed steps, and an LLM may fill some in |
| **Tool** | A function the LLM can ask to use |
| **Tool call** | The LLM's request to run a tool, with a name, inputs and an id |
| **Agent loop** | Think → Act → Observe, repeated until the LLM gives a final answer |
| **System prompt** | Instructions that set the agent's role, rules and tone |
| **Message types** | `SystemMessage`, `HumanMessage`, `AIMessage`, `ToolMessage` |
| **Step limit** | A maximum number of loop rounds, so an agent can't run forever |

---

**Previous:** [Module 0 · Setup](../m00-setup/README.md) · **Next:** [Module 2 · Talking to LLMs](../m02-talking-to-llms/README.md)
