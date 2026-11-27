# Build AI Agents from Scratch

**A free course by Kashif Amjad**, made to help anyone learn to build AI agents, starting from zero.

Learn what AI agents are, build them as graphs with **LangGraph**, connect them to tools and **MCP** servers, then trace, version and evaluate them with **LangSmith**. You start from zero, and every step comes with an illustrated guide, a notebook you run cell by cell, and a video walkthrough.

## 🚀 Start here

1. Open **[Module 0 · Setup](level-1-foundations/m00-setup/README.md)** and follow it step by step.
2. Then continue with **[Module 1 · What Is an AI Agent?](level-1-foundations/m01-what-is-an-ai-agent/README.md)**.

## 🔁 How every module works

| Step | What you do |
|---|---|
| 1 · **Read the guide** | The module's `README.md`: ideas, diagrams and instructions (about 10 minutes) |
| 2 · **Watch the video** | Part 1 explains the ideas with diagrams. Part 2 walks through the notebook cell by cell |
| 3 · **Run the notebook** | Run every cell yourself with **Shift + Enter** and compare with the *You should see* boxes |
| 4 · **Your turn** | Exercises at the end of each notebook, with hints and solutions |
| 5 · **Add to the project** | Add the module's feature to **Study Buddy**, the course project ([`project/`](project/README.md)) |

## 🗺️ Course map

| Level | Module | Status |
|---|---|---|
| **1 · Foundations** | M0 · Setup | ✅ Ready |
| | M1 · What Is an AI Agent? | ✅ Ready |
| | M2 · Talking to LLMs | ✅ Ready |
| **2 · Create Your First Agent** | M3 · Your First Graph: State, Nodes, Edges | 🔜 |
| | M4 · Tools & the ReAct Agent | 🔜 |
| | M5 · Memory | 🔜 |
| | M6 · Workflow Patterns | 🔜 |
| | M7 · Human-in-the-Loop & Streaming | 🔜 |
| **3 · Advanced Concepts of AI Agents** | M8 · RAG | 🔜 |
| | M9 · Model Context Protocol (MCP) | 🔜 |
| | M10 · Subagents: When, Why and How | 🔜 |
| **4 · Agent Evaluation and Production Environment** | M11 · Tracing with LangSmith | 🔜 |
| | M12 · Prompt Hub | 🔜 |
| | M13 · Evaluating Agents | 🔜 |
| | M14 · Going Live | 🔜 |
| | ★ Final capstone | 🔜 |

## 🎨 The colored boxes in notebooks

| Box | Meaning |
|---|---|
| 📘 **Concept** | The idea, explained simply |
| 🧠 **Think of it like this** | A real-world comparison |
| 💡 **Tip** | A shortcut or good habit |
| ⚠️ **Watch out** | A common mistake and how to avoid it |
| 👀 **You should see** | What the output of the cell above should look like |
| 🧪 **Your turn** | An exercise for you |
| 🎓 **Project milestone** | What to add to the course project |
| ✅ **Checkpoint** | What you should have working now |

Diagrams use the same colors everywhere: 🟦 **blue** = the model (LLM), 🟧 **amber** = tools, 🟪 **purple** = memory and state, 🟩 **teal** = instructions, 🟥 **rose** = the user, ⬛ **grey** = your own code.

## 📁 Folder layout

```text
build-ai-agents-from-scratch/
├── level-1-foundations/
│   ├── m00-setup/                  ← guide (README.md), notebook, images
│   ├── m01-what-is-an-ai-agent/
│   └── m02-talking-to-llms/
├── project/                        ← Study Buddy, the AI study assistant you build
├── requirements.txt                ← course packages (pinned versions)
├── .env.example                    ← copy to .env and add your keys
└── authoring/                      ← tools that build the notebooks, diagrams and videos
```

## 🧰 What you'll use

Python 3.12 · LangChain 1.x · LangGraph 1.2 · OpenAI models · LangSmith · MCP · FastAPI

---

Created by **Kashif Amjad**.
