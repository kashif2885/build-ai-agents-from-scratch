"""Study Buddy v0.1 (Module 1 reference solution).

Study Buddy is the course project of "Build AI Agents from Scratch" by Kashif Amjad.

A hand-built agent loop with two tools, exactly as in notebook 1b.
Run from the course folder:  python project/milestones/m01_study_buddy.py
"""
import os

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

load_dotenv()
MODEL = os.getenv("OPENAI_MODEL") or "gpt-6-luna"
llm = ChatOpenAI(model=MODEL)

# ---------------------------------------------------------------- the rules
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


# ---------------------------------------------------------------- tools and instructions
tools = [tool(calculate_study_time), tool(get_badge)]
tools_by_name = {t.name: t for t in tools}
llm_with_tools = llm.bind_tools(tools)

SYSTEM_PROMPT = (
    "You are Study Buddy, a friendly study assistant created by Kashif Amjad. "
    "Use the tools for every study-time or badge calculation. Never guess a number. "
    "Keep answers short and encouraging."
)


# ---------------------------------------------------------------- the agent loop
def run_agent(question: str, max_steps: int = 5, verbose: bool = True) -> str:
    """Run the agent loop until the LLM gives a final answer or we hit max_steps."""
    messages = [SystemMessage(SYSTEM_PROMPT), HumanMessage(question)]

    for step in range(1, max_steps + 1):
        ai_msg = llm_with_tools.invoke(messages)            # Think
        messages.append(ai_msg)

        if not ai_msg.tool_calls:                            # No tool requested: done
            if verbose:
                print(f"✅ Step {step}: final answer")
            return ai_msg.text

        for call in ai_msg.tool_calls:                       # Act (maybe several tools)
            result = tools_by_name[call["name"]].invoke(call["args"])
            if verbose:
                print(f"🔧 Step {step}: {call['name']}({call['args']}) -> {result}")
            messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))  # Observe

    return "Sorry, I couldn't finish within the step limit."   # Safety stop


def ask_study_buddy(question: str) -> str:
    """Study Buddy v0.1: a hand-built agent loop with two tools."""
    return run_agent(question, max_steps=5, verbose=False)


if __name__ == "__main__":
    print("🎓 Study Buddy v0.1 by Kashif Amjad. Type 'quit' or press Enter on an empty line to stop.\n")
    while (q := input("🙋 You: ").strip()) not in ("", "quit"):
        print("🎓 Study Buddy:", ask_study_buddy(q), "\n")
