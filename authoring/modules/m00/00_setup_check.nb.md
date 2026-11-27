---
title: Setup Check
module: Module 0
lesson: Lesson 0
minutes: 20
objectives:
  - Run your first notebook cells
  - Check that Python and the course packages are installed
  - Confirm that your OpenAI API key works
  - Get your very first answer from an LLM
---

## 👋 Welcome!

This is a **Jupyter notebook**. It mixes two kinds of cells:

| Cell type | What it looks like | What you do with it |
|---|---|---|
| 📝 **Text cell** | Normal text, like this one | Read it |
| 🐍 **Code cell** | A grey box with Python code and a `[ ]` on the left | Run it |

Every code cell in this course has a text cell above it that explains what the code does and why. Read the text, run the code, then check the output.

![How to use a notebook](images/run-a-cell.png)

::: tip How to run a cell
Click anywhere inside a code cell, then press **Shift + Enter**. The cell runs and the cursor jumps to the next cell. You can also click the ▶ button next to the cell.
:::

::: watch Pick the right Python first
At the top right of the notebook there is a **kernel picker**. It must say **.venv** (the course environment you created in the guide). If it says something else, click it and choose **.venv**. Using the wrong one is the most common reason for "module not found" errors.
:::

<!-- cell -->

## Step 1 · Your first code cell

Let's make sure the notebook can run Python at all. This cell does two things:

1. `print(...)` shows a message.
2. `2 + 2` is the last line of the cell, and a notebook automatically shows the value of the last line.

```python {v=hello}
print("Hello, future agent builder! 👋")
2 + 2
```

::: see
The message `Hello, future agent builder! 👋`, and underneath it the number `4`.
:::

<!-- cell -->

## Step 2 · Check your Python version

This course needs **Python 3.11 or newer** (we recommend 3.12). The `sys` module tells us which version is running this notebook.

The `f"..."` text is an **f-string**: anything inside `{curly braces}` is replaced with its value. You'll see f-strings everywhere in this course.

```python {v=python-version}
import sys

version = sys.version_info
print(f"You are running Python {version.major}.{version.minor}.{version.micro}")

if (version.major, version.minor) >= (3, 11):
    print("✅ Your Python version is good")
else:
    print("❌ Please install Python 3.12 (see Step 1 of the Module 0 guide)")
```

::: see
`✅ Your Python version is good`. If you see ❌, the notebook is probably using the wrong kernel. Check the kernel picker at the top right.
:::

<!-- cell -->

## Step 3 · Check the course packages

A **package** is code that someone else wrote and shared, so you don't have to write it yourself. You installed these packages in the guide with `pip install -r requirements.txt`:

| Package | What it does for you |
|---|---|
| `langchain` | Building blocks for LLM apps: messages, tools, agents |
| `langchain-openai` | Connects LangChain to OpenAI's models |
| `langgraph` | Builds agents as graphs (the heart of this course, from Module 3) |
| `python-dotenv` | Reads secret keys from your `.env` file |

This cell asks Python which version of each package is installed.

```python {v=packages}
from importlib.metadata import version, PackageNotFoundError

packages = ["langchain", "langchain-openai", "langgraph", "python-dotenv"]

for name in packages:
    try:
        print(f"✅ {name:<18} version {version(name)}")
    except PackageNotFoundError:
        print(f"❌ {name:<18} is not installed. Run: pip install -r requirements.txt")
```

::: see
Four lines, each starting with ✅. Your version numbers may be a little higher than the ones in the video. That's fine.
:::

<!-- cell -->

## Step 4 · Load your secret API key

To use OpenAI's models, your code has to prove who you are with an **API key**, a long secret password that starts with `sk-`.

::: analogy
An API key is like the key card for an office building. Anyone holding it can get in, and anything they do is charged to you. So you never stick it on the front door (your code). You keep it in your pocket (the `.env` file).
:::

The `.env` file sits in the main course folder and looks like this:

```text
OPENAI_API_KEY=sk-...your key...
OPENAI_MODEL=gpt-6-luna
```

`load_dotenv()` finds that file (it looks in this folder and every folder above it) and loads each line as an **environment variable**, a named value your program can read.

```python {v=load-env}
import os
from dotenv import load_dotenv

found = load_dotenv()
print("Found a .env file:", found)
```

::: see
`Found a .env file: True`. If you see `False`, you haven't created `.env` yet. Go back to Step 5 of the guide.
:::

Now let's check that the key is there and looks right. Notice that we **never print the key itself**. We only check that it exists and starts with `sk-`.

```python {v=check-key}
key = os.getenv("OPENAI_API_KEY", "")

if key.startswith("sk-") and "your-openai-api-key" not in key:
    print("✅ OPENAI_API_KEY is set")
elif not key:
    print("❌ OPENAI_API_KEY is missing. Copy .env.example to .env and paste your key into it.")
else:
    print("❌ OPENAI_API_KEY doesn't look right. It should start with sk-")
```

::: watch Never print or share your key
Don't write `print(key)`, don't paste your key into a notebook cell, and never upload your `.env` file anywhere. The course's `.gitignore` file already stops Git from saving `.env`.
:::

<!-- cell -->

## Step 5 · Talk to an LLM 🎉

This is the moment everything comes together. We'll send one message to an OpenAI model and print its reply.

| Line | What it does |
|---|---|
| `from langchain_openai import ChatOpenAI` | Brings in LangChain's connector for OpenAI chat models |
| `MODEL = os.getenv(...)` | Reads the model name from `.env` (or uses `gpt-6-luna` if it is blank) |
| `llm = ChatOpenAI(model=MODEL)` | Creates the model object. **LLM** stands for *Large Language Model* |
| `llm.invoke("...")` | Sends your message and waits for the answer |
| `reply.text` | The text of the answer |

```python {v=first-llm}
from langchain_openai import ChatOpenAI

MODEL = os.getenv("OPENAI_MODEL") or "gpt-6-luna"
llm = ChatOpenAI(model=MODEL)

reply = llm.invoke("Welcome a new student to a course about building AI agents. One friendly sentence.")
print(reply.text)
```

::: see
One friendly welcome sentence. **Your sentence will be different from the one in the video.** LLMs write new text every time. That's normal, not a mistake.
:::

::: tip What just happened?
Your notebook sent your message over the internet to OpenAI. The model wrote a reply and sent it back. That round trip is called an **API call**, and it costs a tiny amount (a fraction of a cent for a message like this).
:::

<!-- cell -->

## Step 6 · LangSmith (not needed yet)

From Module 3 you'll use **LangSmith** to record and inspect everything your agents do. You don't need it today. This cell only tells you whether the key is already set up.

```python {v=langsmith}
if os.getenv("LANGSMITH_API_KEY", "").startswith("lsv2_"):
    print("✅ LANGSMITH_API_KEY is set. You're ready for Module 3.")
else:
    print("ℹ️ LANGSMITH_API_KEY is not set yet. That's fine: you only need it from Module 3.")
```

<!-- cell -->

## 🧪 Your turn

::: turn Ask your own question
Change the text in `my_question` to anything you like, then run the cell. Try a few different questions. For example:

- "Explain what an API key is to a 10-year-old."
- "Give me three fun facts about octopuses."
- "What's a good name for a coffee shop run by robots?"
:::

```python {v=your-turn}
my_question = "Explain what an API key is to a 10-year-old, in two sentences."

print(llm.invoke(my_question).text)
```

<!-- cell -->

## ✅ You're all set up

::: check What you should have now
- ✅ Python 3.11 or newer
- ✅ All four course packages
- ✅ A working OpenAI API key, loaded from `.env`
- ✅ Your first answer from an LLM

If every check passed, you're ready for **Module 1: What Is an AI Agent?**
:::

### 🛠️ If something went wrong

| What you see | What to do |
|---|---|
| `ModuleNotFoundError: No module named 'langchain'` | The kernel isn't `.venv`. Pick `.venv` in the kernel picker at the top right, then run the cells again. |
| `Found a .env file: False` | Create `.env` in the main course folder: copy `.env.example`, rename the copy to `.env`, and paste in your key. |
| `AuthenticationError` or `401` | The key is wrong or was deleted. Create a new key on the OpenAI website and paste it into `.env`. |
| `RateLimitError` or `429` with "insufficient_quota" | Your OpenAI account has no credit. Add a payment method or credit in the OpenAI billing page. |
| `NotFoundError` about the model | Your account can't use that model. Change `OPENAI_MODEL` in `.env` to another model, such as `gpt-5.4-mini`. |
| You changed `.env` but nothing changed | Restart the notebook (**Restart** button at the top) so it loads `.env` again. |
