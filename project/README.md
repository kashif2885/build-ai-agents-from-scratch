# 🎓 Course project · Study Buddy

You build one assistant across the whole course: **Study Buddy**, an AI study assistant created by **Kashif Amjad**. It helps students plan their reading and keep track of their progress. Every module adds one new ability.

**Study Buddy's rules**

| Subject | Minutes per page | | Minutes studied this week | Badge |
|---|---|---|---|---|
| 📐 math | 6 | | 0 – 299 | 🌱 Starter |
| 🔬 science | 5 | | 300 – 599 | 📘 Steady |
| 🏛️ history | 4 | | 600 – 999 | 🔥 Focused |
| 📚 other | 3 | | 1,000 or more | 🏆 Champion |

| Version | Module | New ability |
|---|---|---|
| v0.1 | 1 · What Is an AI Agent? | A hand-built agent loop with two tools |
| v0.2 | 2 · Talking to LLMs | Sorts each question (study, account or general) with structured output, then routes it |
| v0.3 | 3 · Your First Graph | Rebuilt as a LangGraph graph |
| … | … | … |

## How it works

- **Your version** lives in `project/study_buddy.py`. You create it in Module 1 and update it in every module, following the checklist at the end of each module guide.
- **Reference versions** live in [`milestones/`](milestones/). Use them to check your work, or to catch up if you skip a module.

Run your Study Buddy from the main course folder (with `.venv` active):

```bash
python project/study_buddy.py
```
