# Module 2 · Talking to LLMs

> **Level 1 · Foundations** · ⏱️ About 4 hours · 📓 3 notebooks · 🎬 3 videos

In Module 1 you built an agent. Now you'll master its most important part: **the model**. You'll learn how conversations really work, what calls cost, which settings change the answers, how to write instructions and tools the model follows, and how to get clean data back instead of free text.

## 🎯 By the end of this module you will

- Send conversations as **lists of messages** and give an LLM a "memory"
- Count **tokens** and calculate what a call **costs**
- Control answers with **reasoning effort**, **max tokens** and **temperature**
- Write a **system prompt** from five building blocks
- Design **tools** the LLM uses correctly, and handle tools that **fail**
- Get **typed Python objects** from an LLM with **structured output**
- Build **Study Buddy v0.2**, which sorts every question before answering

## 🗂️ What's in this module

| # | Notebook | Video | Time |
|---|---|---|---|
| 2a | [`02a_chat_with_an_llm.ipynb`](02a_chat_with_an_llm.ipynb) | 🎬 *2a · Messages, Tokens and Settings* | ~60 min |
| 2b | [`02b_tool_calling.ipynb`](02b_tool_calling.ipynb) | 🎬 *2b · Tool Calling, Step by Step* | ~55 min |
| 2c | [`02c_structured_output.ipynb`](02c_structured_output.ipynb) | 🎬 *2c · Structured Output* | ~60 min |

---

## 1 · Messages, roles and "memory"

A conversation is a **list of messages**. Each one has a role:

![A conversation is a list of messages](images/messages-roles.png)

| Role | Class | Written by | Purpose |
|---|---|---|---|
| 📋 system | `SystemMessage` | You | Instructions: role, rules, format, tone |
| 🙋 human | `HumanMessage` | The user | Questions and requests |
| 🧠 ai | `AIMessage` | The LLM | Answers and tool requests |
| 🔧 tool | `ToolMessage` | Your code | Tool results (Module 1) |

> [!IMPORTANT]
> **LLMs have no memory.** Each call starts from zero. A chatbot "remembers" only because the app sends the whole conversation every time.

![LLMs have no memory of their own](images/no-memory.png)

---

## 2 · Tokens and cost

LLMs read and write **tokens**: chunks of text of about 4 characters each. You pay for **input tokens** (everything you send) and **output tokens** (everything the model writes, including its hidden thinking).

![LLMs read and write tokens, not words](images/tokens.png)

Every reply tells you exactly what it used:

```python
reply = llm.invoke("In two sentences, what is an AI agent?")
reply.usage_metadata   # {'input_tokens': 16, 'output_tokens': 71, ...}
```

> [!NOTE]
> This course uses `gpt-6-luna`, OpenAI's cheapest current model: about **$0.10** per million input tokens and **$0.50** per million output tokens (November 2026). Prices change, so check OpenAI's pricing page.

---

## 3 · Three settings that shape the answer

![Three settings that shape the answer](images/knobs.png)

| Setting | What it does | Example |
|---|---|---|
| `reasoning_effort` | How much the model thinks first: `none`, `low`, `medium`, `high`, `xhigh` | `ChatOpenAI(model=MODEL, reasoning_effort="low")` |
| `max_tokens` | The most output tokens allowed | `ChatOpenAI(model=MODEL, max_tokens=500)` |
| `temperature` | How varied word choices are (non-reasoning models only) | `ChatOpenAI(model="gpt-5.4-mini", temperature=0)` |

> [!WARNING]
> With a reasoning model, thinking tokens count toward `max_tokens`. A low limit can give you an **empty answer**: the model used the whole budget thinking. Leave plenty of room, or set `reasoning_effort="none"`.

---

## 4 · Writing a good system prompt

![Anatomy of a good system prompt](images/system-prompt.png)

1. Give it a **role** and a **task**.
2. Write **rules** as short bullets, including what to do when it doesn't know.
3. Give it the **facts** it needs. It can't follow rules it hasn't seen.
4. Specify the **format**.
5. **Test with tricky questions**, and improve.

---

## 5 · Tools the LLM uses correctly

The LLM never sees your code, only a JSON description built from the tool's **name**, **docstring** and **type hints**:

![What the LLM actually sees](images/tool-schema.png)

> [!TIP]
> **Five rules for good tools:** a verb + noun name (`calculate_study_time`) · clear input names (`pages`, not `a`) · explain each input, with units, in the docstring · use `Literal[...]` for fixed choices · one job per tool.

**When tools fail**, catch the error and send it back as the tool's result. The LLM can then recover, and your program never crashes:

```python
def safe_invoke(tool_to_run, args: dict) -> str:
    try:
        return str(tool_to_run.invoke(args))
    except Exception as error:
        return f"Error: {error}"
```

> [!CAUTION]
> `tool_choice="tool_name"` **forces** the LLM to call that tool, even when it makes no sense. Forced tools get **made-up inputs**. Leave it on `auto` unless every input must go through that tool.

---

## 6 · Structured output

Text is for people. **Code needs data.** Describe the shape with a Pydantic model and the LLM fills it in:

![Structured output: from messy text to clean data](images/structured-output.png)

```python
class IntentClassification(BaseModel):
    intent: Literal["study", "account", "general"]
    confidence: float = Field(ge=0, le=1, description="How sure you are, from 0 to 1")
    reasoning: str = Field(description="One short sentence explaining the choice")

classifier = llm.with_structured_output(IntentClassification)
classifier.invoke("How long will 30 pages of physics take?").intent   # 'study', always exactly
```

> [!TIP]
> **Extract with the LLM, calculate with code.** Let the LLM turn messy language into clean data, then let plain Python do the maths. It's reliable, cheap and easy to test.

---

## 🎓 Project milestone · Study Buddy v0.2

Version 0.2 classifies each question first, then routes it:

![Study Buddy v0.2: sort first, then answer](images/study-buddy-v02.png)

- [ ] Finish notebook 2c, including the *Project milestone* cells
- [ ] In `project/study_buddy.py`, change `subject: str` in `calculate_study_time` to `Literal["math", "science", "history", "other"]`
- [ ] Add the `IntentClassification` model and `classifier`
- [ ] Rename `SYSTEM_PROMPT` to `STUDY_PROMPT`, add `GENERAL_PROMPT`, and replace `ask_study_buddy` with the v0.2 version that routes on `route.intent`
- [ ] Run `python project/study_buddy.py` and try a study question, an account question and a greeting

Stuck? Compare with [`project/milestones/m02_study_buddy.py`](../../project/milestones/m02_study_buddy.py).

---

## 📝 Check yourself

<details>
<summary>1. Why does a chatbot seem to remember what you said?</summary>

Because the app sends the **whole conversation** (as a list of messages) on every call. The model itself remembers nothing.
</details>

<details>
<summary>2. You set <code>max_tokens=30</code> on a reasoning model and get an empty answer. Why?</summary>

Thinking tokens count toward `max_tokens`. The model used the whole budget thinking. Raise the limit or set `reasoning_effort="none"`.
</details>

<details>
<summary>3. What does <code>Literal["math", "science", "history", "other"]</code> do in a tool or schema?</summary>

It becomes an `enum` in the JSON the LLM receives, so the LLM can **only** choose one of those exact values.
</details>

<details>
<summary>4. A tool raises an error inside your agent loop. What should you do?</summary>

Catch it and send a clear error message back to the LLM as the tool's result. The LLM can then retry or explain, instead of your program crashing.
</details>

<details>
<summary>5. Why is <code>if answer == "study"</code> unreliable with free text, and how do you fix it?</summary>

Free text varies ("Study", "study.", a full sentence). Use **structured output** with a `Literal` field, so the value is always exactly one of the allowed options.
</details>

---

## 📖 Words you met in this module

| Word | Meaning |
|---|---|
| **Token** | A chunk of text (about 4 characters) that LLMs read and write |
| **Context window** | The most tokens a model can handle in one call |
| **Reasoning model** | A model that thinks in hidden steps before answering |
| **Reasoning effort** | How much thinking a reasoning model does |
| **Temperature** | How varied a non-reasoning model's word choices are |
| **System prompt** | The instructions that set an assistant's role, rules, format and tone |
| **JSON schema** | A description of data's shape, which is what the LLM sees for each tool |
| **`Literal`** | A type that allows only a fixed list of values |
| **Pydantic** | A library for describing and validating data shapes |
| **Structured output** | Getting a typed object, not text, back from an LLM |

---

🎉 **Level 1 complete!** **Previous:** [Module 1 · What Is an AI Agent?](../m01-what-is-an-ai-agent/README.md) · **Next:** Level 2 · Module 3 · Your First Graph *(coming next)*
