# Module 0 · Setup

> **Level 1 · Foundations** · ⏱️ About 1 hour · 📓 1 notebook · 🎬 1 video

Before you build your first agent, you need a working toolbox. In this module you'll install everything, get your API key, and run your first notebook. Take it slowly: once this works, every other module just works too.

![How the pieces fit together](images/setup-map.png)

## ✅ What you'll have at the end

- [ ] Python 3.12 installed
- [ ] VS Code with the Python and Jupyter extensions
- [ ] The course files on your computer
- [ ] A course environment (`.venv`) with all packages installed
- [ ] An OpenAI API key saved safely in a `.env` file
- [ ] The setup notebook running with every check passing

---

## Step 1 · Install Python 3.12

Python is the programming language we use for the whole course.

**Windows**
1. Go to [python.org/downloads](https://www.python.org/downloads/) and download **Python 3.12** (any 3.12.x version).
2. Run the installer. On the first screen, **tick "Add python.exe to PATH"**. This is important.
3. Click **Install Now**.

**macOS**
1. Go to [python.org/downloads](https://www.python.org/downloads/) and download the **Python 3.12** macOS installer.
2. Open it and follow the steps.

**Check it worked.** Open a terminal (Windows: **PowerShell**, macOS: **Terminal**) and type:

```bash
python --version        # Windows
python3.12 --version    # macOS
```

You should see `Python 3.12.x`.

> [!TIP]
> Newer Python versions (3.13, 3.14) may work, but some packages take a few months to support a new version. Python 3.12 is the safe choice for this course.

---

## Step 2 · Install VS Code

VS Code is the editor where you'll read guides, run notebooks and write code.

1. Download it from [code.visualstudio.com](https://code.visualstudio.com/) and install it.
2. Open VS Code, click the **Extensions** icon on the left (four squares), and install:
   - **Python** (by Microsoft)
   - **Jupyter** (by Microsoft)

> [!NOTE]
> Prefer working in a browser? You can use **JupyterLab** instead of VS Code. It's included in the course packages: run `jupyter lab` in the terminal after Step 4. The videos use VS Code, but everything else is the same.

---

## Step 3 · Get the course files

**Option A: with Git** (if you have it installed)

```bash
git clone https://github.com/kashif2885/build-ai-agents-from-scratch.git
cd build-ai-agents-from-scratch
```

**Option B: without Git.** On the [course page on GitHub](https://github.com/kashif2885/build-ai-agents-from-scratch), click **Code → Download ZIP**, unzip it, and remember where you put the folder.

Then in VS Code: **File → Open Folder…** and choose the `build-ai-agents-from-scratch` folder.

---

## Step 4 · Create the course environment

A **virtual environment** is a private box of Python packages just for this course. It stops this course's packages from clashing with anything else on your computer. Ours is called `.venv`.

In VS Code, open a terminal with **Terminal → New Terminal**. Make sure it's inside the course folder, then run:

**Windows (PowerShell)**

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**macOS / Linux**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

After activating, your terminal line starts with `(.venv)`. The install takes a few minutes.

> [!WARNING]
> **Windows: "running scripts is disabled on this system"?** Run this once, then try `Activate.ps1` again:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```

---

## Step 5 · Get your OpenAI API key

The **API key** is a secret password that lets your code use OpenAI's models. Usage is billed to your OpenAI account, but a lesson costs only cents.

1. Go to [platform.openai.com](https://platform.openai.com/) and sign up or log in.
2. Open **Settings → Billing** and add a small amount of credit.
3. In **Settings → Limits**, set a **monthly budget** so you can never spend more than you planned.
4. Open **API keys** and click **Create new secret key**.
5. **Copy the key now.** OpenAI shows it only once. It starts with `sk-`.

Now save the key in a `.env` file. The course folder has a template called `.env.example`. Make a copy called `.env`:

```powershell
Copy-Item .env.example .env     # Windows
```

```bash
cp .env.example .env            # macOS / Linux
```

Open `.env` in VS Code and replace `your-openai-api-key` with your real key:

```text
OPENAI_API_KEY=sk-...paste-your-key-here...
OPENAI_MODEL=gpt-6-luna
```

Save the file.

> [!CAUTION]
> Your key is like a credit card number. **Never** paste it into a notebook, share it in a chat, or upload `.env` anywhere. The course's `.gitignore` already stops Git from saving `.env`. If a key ever leaks, delete it on the OpenAI website and create a new one.

---

## Step 6 · (Optional for now) Get a LangSmith key

You'll need **LangSmith** from **Module 3**, to see inside your agents. You can set it up now or later.

1. Sign up at [smith.langchain.com](https://smith.langchain.com/).
2. Go to **Settings → API Keys → Create API Key** and copy it. It starts with `lsv2_`.
3. Paste it into `.env` next to `LANGSMITH_API_KEY=`. Leave `LANGSMITH_TRACING=false` until Module 3.

---

## Step 7 · Run the setup notebook

1. In VS Code's file list, open **`level-1-foundations/m00-setup/00_setup_check.ipynb`**.
2. Click **Select Kernel** (top right) → **Python Environments** → choose **.venv**.
3. Click into the first code cell and press **Shift + Enter**. Keep going, cell by cell.

![How to use a notebook](images/run-a-cell.png)

🎬 **Video:** *Module 0 · Setup Check* walks through the notebook cell by cell.

Every check should show ✅. If one shows ❌, the message tells you what to fix, and the table below covers the common problems.

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| `python` is not recognized (Windows) | Python isn't on PATH. Re-run the installer, choose **Modify**, and tick **Add Python to environment variables**. Or use `py -3.12` instead of `python`. |
| `ModuleNotFoundError` in the notebook | The notebook isn't using `.venv`. Click the kernel name (top right) and pick `.venv`. |
| `.venv` doesn't appear in the kernel list | Close and reopen VS Code with the course folder open. Make sure the Python and Jupyter extensions are installed. |
| `Found a .env file: False` | `.env` is missing or in the wrong place. It must be in the main course folder, next to `requirements.txt`. |
| `AuthenticationError` / `401` | The key is wrong. Copy it again carefully, with no spaces or quotes around it. |
| `RateLimitError` with `insufficient_quota` | Your OpenAI account has no credit. Add some under **Billing**. |
| Model not found | Change `OPENAI_MODEL` in `.env` to a model your account can use, such as `gpt-5.4-mini`. |
| You edited `.env` but nothing changed | Click **Restart** at the top of the notebook, then run the cells again. |

---

## 📖 Words you met in this module

| Word | Meaning |
|---|---|
| **Terminal** | A window where you type commands instead of clicking |
| **Package** | Ready-made code you install, like `langchain` |
| **Virtual environment (`.venv`)** | A private set of packages for one project |
| **Notebook (`.ipynb`)** | A file mixing text cells and runnable code cells |
| **Kernel** | The Python program that runs a notebook's code cells |
| **API** | A way for one program to talk to another over the internet |
| **API key** | A secret password that identifies you to an API |
| **`.env` file** | A file holding secrets as `NAME=value` lines, kept out of your code |
| **LLM** | Large Language Model: an AI that reads and writes text, like GPT |

---

**Next:** [Module 1 · What Is an AI Agent?](../m01-what-is-an-ai-agent/README.md)
