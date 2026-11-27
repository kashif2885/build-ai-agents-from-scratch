import html

from lib.diagram import Diagram
from lib.theme import MONO

# Strip quotes so MONO can sit inside single-quoted HTML style attributes.
MONO = MONO.replace("'", "")


def messages_roles():
    d = Diagram(1600, 900, title="A conversation is a list of messages",
                subtitle="Each message has a role. The LLM reads the whole list, top to bottom, every time.")
    rows = [
        ("sys", "instr", "📋 system", "You are Study Buddy, created by Kashif Amjad. Be short and friendly.", 160),
        ("hum", "user", "🙋 human", "How long will 40 pages of algebra take me?", 330),
        ("ai", "model", "🧠 ai", "About 240 minutes!", 500),
        ("hum2", "user", "🙋 human", "And 80 pages of history?", 670),
    ]
    for id, kind, role, text, y in rows:
        x, w = (300, 760) if kind == "model" else (80, 900)
        d.box(id, x, y, w, 130, f"<span style='font-size:22px;letter-spacing:0.06em;text-transform:uppercase'>{role}</span>"
              f"<br><span style='font-weight:400'>{text}</span>", kind=kind, size=28, align="left")
    d.box("llm", 1230, 300, 300, 300, "LLM", kind="model", icon="🧠", shape="circle", size=36)
    d.arrow("hum2", "llm", "the whole list", curve=60, color="#1f5fa8")
    d.text(1130, 640, 440, 120, "The LLM reads <b>all</b> of it to write the next message", size=26, color="#1f5fa8")
    return d


def no_memory():
    d = Diagram(1600, 900, title="LLMs have no memory of their own",
                subtitle="Each call starts from zero. Your code must send the history.")
    d.band(40, 150, 740, 710, "Two separate calls", kind="bad")
    d.box("a1", 90, 240, 640, 110, "🙋 “My name is Sara.”", kind="user", size=28)
    d.box("a1r", 90, 380, 640, 90, "🧠 “Nice to meet you, Sara!”", kind="model", size=26)
    d.box("a2", 90, 560, 640, 110, "🙋 “What's my name?”", kind="user", size=28)
    d.box("a2r", 90, 700, 640, 110, "🧠 “I don't know your name.” ❌", kind="model", size=26)
    d.text(90, 480, 640, 70, "– – – new call: nothing carried over – – –", size=24, color="#b3361f")
    d.band(820, 150, 740, 710, "One call with the history", kind="good")
    d.box("b", 870, 240, 640, 420, "<div style='text-align:left;font-weight:400;font-size:26px;line-height:1.9'>"
          "🙋 “My name is Sara.”<br>🧠 “Nice to meet you, Sara!”<br>🙋 “What's my name?”</div>", kind="plain", size=26)
    d.box("br", 870, 700, 640, 110, "🧠 “Your name is Sara.” ✅", kind="model", size=26)
    d.arrow("b", "br")
    return d


def tokens():
    import tiktoken
    enc = tiktoken.get_encoding("o200k_base")
    sentence = "I need to read 40 pages of my algebra textbook. How long will it take?"
    pieces = [enc.decode([i]) for i in enc.encode(sentence)]
    d = Diagram(1600, 900, title="LLMs read and write tokens, not words",
                subtitle=f"This {len(sentence)}-character question is {len(pieces)} tokens")
    colors = ["#e3edf8", "#fdf1dc", "#efe7f8", "#e2f2e6", "#fbe7ee"]
    chips = "".join(
        f"<span style='display:inline-block;background:{colors[i % 5]};border:2px solid #8a9a9e;border-radius:10px;"
        f"padding:8px 12px;margin:6px 4px;font-family:{MONO};font-size:34px;white-space:pre'>{html.escape(p).replace(' ', '·')}</span>"
        for i, p in enumerate(pieces))
    d.text(80, 190, 1440, 260, f"<div style='text-align:left'>{chips}</div>", size=30, color="#142023", align="left")
    d.text(80, 450, 1440, 50, "· marks a space. Common words are one token; numbers and rare words may be split.", size=24)
    d.box("rule", 80, 560, 680, 250, "Rule of thumb", kind="instr", icon="📏",
          sub="1 token ≈ 4 characters of English<br>100 tokens ≈ 75 words", size=32, sub_size=28)
    d.box("cost", 840, 560, 680, 250, "You pay per token", kind="tool", icon="💵",
          sub="cost = input tokens × input price<br>+ output tokens × output price", size=32, sub_size=28)
    return d


def knobs():
    d = Diagram(1600, 900, title="Three settings that shape the answer",
                subtitle="Set them when you create the model: ChatOpenAI(model=..., setting=...)")
    d.box("eff", 80, 200, 450, 560, "Reasoning effort", kind="model", icon="🧠", size=34, sub_size=25,
          sub="How long the model <b>thinks</b> before answering.<br><br><b>none · low · medium · high · xhigh</b><br><br>"
              "More effort: better on hard problems, but slower and more output tokens.<br><br>✅ gpt-6-luna")
    d.box("max", 575, 200, 450, 560, "Max tokens", kind="tool", icon="📏", size=34, sub_size=25,
          sub="The <b>most</b> output tokens the model may produce.<br><br>Caps length and cost.<br><br>"
              "⚠️ Thinking tokens count too: set it too low and the answer can come back <b>empty</b>.")
    d.box("temp", 1070, 200, 450, 560, "Temperature", kind="plain", icon="🎲", size=34, sub_size=25,
          sub="How <b>adventurous</b> word choices are.<br><br><b>0</b> = safe and focused<br><b>1.5</b> = varied and creative<br><br>"
              "Only on non-reasoning models, such as gpt-5.4-mini.<br>❌ not gpt-6-luna")
    return d


def system_prompt():
    d = Diagram(1600, 900, title="Anatomy of a good system prompt",
                subtitle="Five parts. You don't always need all five, but each one removes guesswork.")
    parts = [
        ("Role", "Who the assistant is", "You are Study Buddy, an AI study assistant created by Kashif Amjad."),
        ("Task", "What it helps with", "You help students plan their study time and stay motivated."),
        ("Rules", "What it must and mustn't do", "Only use the study rules below. If you don't know, say so. Never invent a policy."),
        ("Format", "How answers look", "Answer in at most 3 short sentences. Use bullet points for lists."),
        ("Tone", "How it sounds", "Warm, clear and encouraging. No jargon."),
    ]
    kinds = ["instr", "model", "bad", "tool", "user"]
    y = 175
    for (name, what, ex), k in zip(parts, kinds):
        d.box(f"p{name}", 80, y, 330, 120, name, kind=k, sub=what, size=32, sub_size=21)
        d.text(450, y, 1070, 120, f"<span style='font-family:{MONO};font-size:25px;color:#142023'>“{ex}”</span>",
               align="left")
        y += 140
    return d


def tool_schema():
    d = Diagram(1600, 900, title="What the LLM actually sees",
                subtitle="@tool turns your Python function into a JSON description. That's all the LLM gets.")
    py = html.escape('''@tool
def calculate_study_time(
    pages: int,
    subject: Literal["math", "science",
                     "history", "other"],
) -> int:
    """Calculate how many minutes it
    takes to study a number of pages."""
    ...''')
    js = html.escape('''{
  "name": "calculate_study_time",
  "description": "Calculate how many minutes it
                  takes to study a number of pages.",
  "parameters": {
    "pages":   {"type": "integer"},
    "subject": {"enum": ["math", "science",
                         "history", "other"]}
  }
}''')
    pre = (f"style='margin:0;text-align:left;font-family:{MONO};font-size:21px;font-weight:400;line-height:1.5;"
           f"white-space:pre;font-variant-ligatures:none'")
    d.box("py", 60, 180, 660, 560, f"<pre {pre}>{py}</pre>", kind="code", size=21, align="left")
    d.box("js", 880, 180, 660, 560, f"<pre {pre}>{js}</pre>", kind="model", size=21, align="left")
    d.arrow("py", "js", "@tool", color="#c27c0e")
    d.text(60, 770, 1480, 80, "Name ➜ <b>name</b> · docstring ➜ <b>description</b> · type hints ➜ <b>parameters</b> · "
           "<code>Literal[…]</code> ➜ a fixed list of allowed values", size=26, color="#142023")
    return d


def structured_output():
    d = Diagram(1600, 900, title="Structured output: from messy text to clean data",
                subtitle="You describe the shape you want. The LLM fills it in. Your code gets a Python object.")
    d.box("text", 60, 300, 380, 300, "Messy text", kind="user", icon="💬",
          sub="“I've got to get through forty pages of my algebra book”", size=30, sub_size=24)
    d.box("schema", 560, 170, 440, 230, "Your schema", kind="instr", icon="📐",
          sub=f"<span style='font-family:{MONO}'>class StudyTask(BaseModel):<br>&nbsp;&nbsp;pages: int<br>&nbsp;&nbsp;subject: str</span>",
          size=30, sub_size=22)
    d.box("llm", 560, 500, 440, 200, "LLM", kind="model", icon="🧠", sub="with_structured_output(StudyTask)", size=30, sub_size=22)
    d.box("obj", 1120, 300, 420, 300, "Python object", kind="good", icon="📦",
          sub=f"<span style='font-family:{MONO}'>StudyTask(<br>&nbsp;&nbsp;pages=40,<br>&nbsp;&nbsp;subject='math')</span>",
          size=30, sub_size=24)
    d.arrow("text", "llm")
    d.arrow("schema", "llm", "shape to fill")
    d.arrow("llm", "obj")
    d.text(1120, 640, 420, 140, f"<span style='font-family:{MONO}'>t.pages</span> ➜ 40<br>"
           f"<span style='font-family:{MONO}'>t.subject</span> ➜ 'math'", size=26, color="#142023")
    return d


def study_buddy_v02():
    d = Diagram(1600, 900, title="Study Buddy v0.2: sort first, then answer",
                subtitle="A structured-output classifier decides which path each question takes")
    d.box("q", 60, 380, 260, 150, "Question", kind="user", icon="🙋", size=30)
    d.box("cls", 420, 330, 360, 250, "Classify", kind="instr", icon="📐",
          sub="IntentClassification<br>intent · confidence · reasoning", size=32, sub_size=22)
    d.box("r", 960, 150, 560, 170, "study → the agent loop", kind="model", icon="🔧",
          sub="tools calculate study time and badges (from Module 1)", size=28, sub_size=22)
    d.box("a", 960, 370, 560, 170, "account → a polite “not yet”", kind="plain", icon="🔒",
          sub="Study Buddy can't see accounts yet", size=28, sub_size=22)
    d.box("g", 960, 590, 560, 170, "general → one LLM call", kind="good", icon="💬",
          sub="a short, friendly answer, no tools", size=28, sub_size=22)
    d.arrow("q", "cls")
    d.arrow("cls", "r", curve=-30)
    d.arrow("cls", "a")
    d.arrow("cls", "g", curve=30)
    return d


DIAGRAMS = {
    "messages-roles": messages_roles,
    "no-memory": no_memory,
    "tokens": tokens,
    "knobs": knobs,
    "system-prompt": system_prompt,
    "tool-schema": tool_schema,
    "structured-output": structured_output,
    "study-buddy-v02": study_buddy_v02,
}
