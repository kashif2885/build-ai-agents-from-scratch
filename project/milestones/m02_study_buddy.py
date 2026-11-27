"""Study Buddy v0.2 (Module 2 reference solution).

Study Buddy is the course project of "Build AI Agents from Scratch" by Kashif Amjad.

New in v0.2: every question is classified first (structured output),
then routed: study -> agent loop with tools, account -> polite "not yet",
general -> one plain LLM call.
Run from the course folder:  python project/milestones/m02_study_buddy.py
"""
import os
from typing import Literal

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

load_dotenv()
MODEL = os.getenv("OPENAI_MODEL") or "gpt-6-luna"
llm = ChatOpenAI(model=MODEL)

# ---------------------------------------------------------------- the rules
MINUTES_PER_PAGE = {"math": 6, "science": 5, "history": 4, "other": 3}
BADGES = [(1_000, "Champion"), (600, "Focused"), (300, "Steady"), (0, "Starter")]


@tool
def calculate_study_time(pages: int, subject: Literal["math", "science", "history", "other"]) -> int:
    """Calculate how many minutes it takes to study a number of pages.

    pages: how many pages the student needs to read.
    subject: what the pages are about. Algebra, geometry and calculus are math;
    biology, chemistry and physics are science; anything about the past is history;
    anything else is other.
    """
    if pages <= 0:
        raise ValueError("pages must be a positive whole number")
    return pages * MINUTES_PER_PAGE[subject]


@tool
def get_badge(minutes: int) -> str:
    """Return the Study Buddy weekly badge (Starter, Steady, Focused or Champion) for the minutes studied this week."""
    for minimum, badge in BADGES:
        if minutes >= minimum:
            return badge


# ---------------------------------------------------------------- the agent loop (v0.1)
tools = [calculate_study_time, get_badge]
tools_by_name = {t.name: t for t in tools}
llm_with_tools = llm.bind_tools(tools)

STUDY_PROMPT = ("You are Study Buddy, an AI study assistant created by Kashif Amjad. Use the tools for every "
                "study-time or badge calculation. Never guess a number. Keep answers short and encouraging.")
GENERAL_PROMPT = ("You are Study Buddy, an AI study assistant created by Kashif Amjad. Answer general questions "
                  "in one or two friendly sentences. If you don't know something, say so honestly.")


def safe_invoke(tool_to_run, args: dict) -> str:
    """Run a tool. If it fails, return the error as text instead of crashing."""
    try:
        return str(tool_to_run.invoke(args))
    except Exception as error:
        return f"Error: {error}"


def run_agent(question: str, max_steps: int = 5) -> str:
    """Think -> act -> observe, until the LLM stops asking for tools."""
    messages = [SystemMessage(STUDY_PROMPT), HumanMessage(question)]
    for _ in range(max_steps):
        ai_msg = llm_with_tools.invoke(messages)
        messages.append(ai_msg)
        if not ai_msg.tool_calls:
            return ai_msg.text
        for call in ai_msg.tool_calls:
            result = safe_invoke(tools_by_name[call["name"]], call["args"])
            messages.append(ToolMessage(content=result, tool_call_id=call["id"]))
    return "Sorry, I couldn't finish within the step limit."


# ---------------------------------------------------------------- new in v0.2: classify, then route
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


if __name__ == "__main__":
    print("🎓 Study Buddy v0.2 by Kashif Amjad. Type 'quit' or press Enter on an empty line to stop.\n")
    while (q := input("🙋 You: ").strip()) not in ("", "quit"):
        print("🎓 Study Buddy:", ask_study_buddy(q), "\n")
