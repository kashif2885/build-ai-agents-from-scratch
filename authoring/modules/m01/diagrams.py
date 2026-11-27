from lib.diagram import Diagram


def autonomy_spectrum():
    d = Diagram(1600, 900, title="Who decides the next step?",
                subtitle="Three ways to use an LLM, from most predictable to most flexible")
    d.box("call", 80, 200, 440, 470, "One LLM call", kind="plain", icon="💬", size=36,
          sub="You ask once. It answers once.<br><br><b>Example:</b> “Rewrite this email to sound friendlier.”")
    d.box("wf", 580, 200, 440, 470, "Workflow", kind="code", icon="🛤️", size=36,
          sub="<b>Your code</b> decides the steps. The LLM fills in each step.<br><br><b>Example:</b> sort a ticket, then draft a reply.")
    d.box("agent", 1080, 200, 440, 470, "Agent", kind="model", icon="🤖", size=36,
          sub="<b>The LLM</b> decides the steps. It uses tools in a loop until the job is done.<br><br><b>Example:</b> sort out a customer's request from start to finish.")
    d.line(100, 740, 1500, 740, "the LLM gets more freedom", color="#0b6b61", width=6)
    d.text(80, 780, 600, 60, "More predictable · cheaper · easier to test", size=24, align="left")
    d.text(920, 780, 600, 60, "More flexible · handles surprises", size=24, align="left")
    return d


def agent_loop():
    d = Diagram(1600, 900, title="The agent loop",
                subtitle="Every agent, however advanced, runs some version of this loop")
    d.box("user", 60, 180, 300, 150, "You", kind="user", icon="🙋", sub="ask a question")
    d.box("think", 600, 170, 400, 170, "Think", kind="model", icon="🧠", sub="the LLM decides what to do next")
    d.box("answer", 1240, 180, 300, 150, "Answer", kind="good", icon="✅", sub="when the job is done")
    d.box("act", 1080, 600, 380, 160, "Act", kind="tool", icon="🔧", sub="run the tool it picked")
    d.box("observe", 140, 600, 380, 160, "Observe", kind="memory", icon="👀", sub="read the tool's result")
    d.arrow("user", "think", "question")
    d.arrow("think", "answer", "done")
    d.arrow("think", "act", "needs a tool", curve=-70)
    d.arrow("act", "observe", "result")
    d.arrow("observe", "think", "add it to what it knows", curve=-70, label_pos=0.45)
    d.text(560, 500, 480, 70, "🔁 repeat until the job is done", size=30, color="#0b6b61", weight=700)
    return d


def agent_anatomy():
    d = Diagram(1600, 900, title="What an agent is made of",
                subtitle="Four parts. Every agent framework gives you these same four.")
    d.box("core", 650, 330, 300, 300, "Agent", kind="accent", shape="circle", size=46)
    d.box("model", 80, 170, 480, 190, "Model", kind="model", icon="🧠", sub="The brain. Understands the request and decides what to do.")
    d.box("instr", 1040, 170, 480, 190, "Instructions", kind="instr", icon="📋", sub="The job description. A system prompt that sets role, rules and tone.")
    d.box("tools", 80, 610, 480, 190, "Tools", kind="tool", icon="🔧", sub="The hands. Functions it can call to look things up or take action.")
    d.box("memory", 1040, 610, 480, 190, "Memory", kind="memory", icon="🗂️", sub="What it remembers: this conversation, and facts about you.")
    for b in ("model", "instr", "tools", "memory"):
        d.arrow("core", b, color="#0b6b61")
    return d


def workflow_vs_agent():
    d = Diagram(1600, 900, title="Workflow vs agent, on the same question",
                subtitle="“How long will 40 pages of my algebra textbook take?”")
    d.band(40, 150, 1520, 320, "Workflow · your code decides", kind="code")
    d.box("q1", 80, 250, 250, 150, "Question", kind="user", icon="🙋")
    d.box("s1", 410, 250, 340, 150, "Step 1", kind="code", sub="Python calculates the minutes")
    d.box("s2", 830, 250, 340, 150, "Step 2", kind="model", sub="the LLM writes a friendly reply")
    d.box("a1", 1250, 250, 270, 150, "Answer", kind="good", icon="✅")
    d.arrow("q1", "s1"); d.arrow("s1", "s2"); d.arrow("s2", "a1")
    d.band(40, 500, 1520, 380, "Agent · the LLM decides", kind="model")
    d.box("q2", 80, 620, 250, 150, "Question", kind="user", icon="🙋")
    d.box("llm", 410, 620, 340, 150, "LLM", kind="model", icon="🧠", sub="what should I do next?")
    d.box("t1", 815, 545, 400, 95, "calculate_study_time", kind="tool", size=25)
    d.box("t2", 815, 760, 400, 95, "get_badge", kind="tool", size=25)
    d.box("a2", 1250, 620, 270, 150, "Answer", kind="good", icon="✅")
    d.arrow("q2", "llm")
    d.arrow("llm", "t1", curve=-45); d.arrow("t1", "llm", curve=-45)
    d.arrow("llm", "t2", curve=45); d.arrow("t2", "llm", curve=45)
    d.arrow("llm", "a2", "when done", label_pos=0.62)
    return d


def tool_calling_sequence():
    d = Diagram(1600, 900, title="How tool calling really works",
                subtitle="The LLM only asks for a tool. Your code runs it.")
    cols = {"you": 300, "llm": 800, "tool": 1300}
    d.box("you", 140, 140, 320, 100, "Your code", kind="code", icon="🐍", size=28)
    d.box("llm", 640, 140, 320, 100, "LLM", kind="model", icon="🧠", size=28)
    d.box("tool", 1140, 140, 320, 100, "Tool", kind="tool", icon="🔧", size=28)
    for x in cols.values():
        d.line(x, 250, x, 745, color="#b8c4c6", dashed=True, head=False, width=3)
    msgs = [
        ("you", "llm", "① question + list of tools", "#1f5fa8"),
        ("llm", "you", "② “please call calculate_study_time(40, math)”", "#1f5fa8"),
        ("you", "tool", "③ run calculate_study_time(40, math)", "#c27c0e"),
        ("tool", "you", "④ 240", "#c27c0e"),
        ("you", "llm", "⑤ “the tool returned 240”", "#1f5fa8"),
        ("llm", "you", "⑥ “That will take about 240 minutes!”", "#237a3b"),
    ]
    y = 290
    for a, b, lab, c in msgs:
        x1, x2 = cols[a], cols[b]
        if a == "tool" or b == "tool":
            x1, x2 = (cols["you"], cols["tool"]) if a == "you" else (cols["tool"], cols["you"])
        off = 8 if x2 > x1 else -8
        d.line(x1 + off, y, x2 - off, y, lab, color=c, label_size=22, label_dy=-26)
        y += 80
    d.text(140, 770, 1320, 90, "Steps ② to ⑤ can repeat several times. That repetition <b>is</b> the agent loop.",
           size=28, color="#142023")
    return d


def loop_as_graph():
    d = Diagram(1600, 900, title="The same loop, drawn as a graph",
                subtitle="A preview of Module 3, where LangGraph draws this for you")
    d.box("start", 860, 150, 240, 80, "START", kind="accent", shape="pill", size=28)
    d.box("agent", 800, 300, 360, 150, "agent", kind="model", icon="🧠", sub="the LLM thinks")
    d.box("tools", 1200, 560, 340, 140, "tools", kind="tool", icon="🔧", sub="run the chosen tool")
    d.box("end", 860, 740, 240, 80, "END", kind="accent", shape="pill", size=28)
    d.arrow("start", "agent")
    d.arrow("agent", "tools", "wants a tool", curve=-120)
    d.arrow("tools", "agent", "result", curve=-120)
    d.arrow("agent", "end", "done", label_pos=0.4)
    d.text(60, 300, 640, 400,
           "<div style='text-align:left'><b>Boxes</b> are steps (nodes).<br><br><b>Arrows</b> are the paths between "
           "them (edges).<br><br>The loop between <b>agent</b> and <b>tools</b> is the same loop you'll build by hand "
           "in this module.</div>", size=30, color="#142023", align="left")
    return d


def where_agents_go_wrong():
    d = Diagram(1600, 900, title="Where agents go wrong, and the fix",
                subtitle="You'll build every one of these fixes later in the course")
    cards = [
        ("loop", 80, 170, "🔁 Loops forever", "Keeps calling tools and never answers.<br><b>Fix:</b> a step limit (this module)."),
        ("made", 830, 170, "🎭 Makes things up", "Answers confidently from guesswork.<br><b>Fix:</b> tools and documents (Modules 4 and 8)."),
        ("cost", 80, 520, "💸 Costs too much", "Uses many calls and tokens for simple jobs.<br><b>Fix:</b> limits and smaller models (Module 14)."),
        ("bad", 830, 520, "🚨 Does something risky", "Takes an action nobody approved.<br><b>Fix:</b> human approval (Module 7)."),
    ]
    for id, x, y, title, sub in cards:
        d.box(id, x, y, 690, 300, title, kind="bad", sub=sub, size=36, sub_size=26, align="left")
    return d


DIAGRAMS = {
    "autonomy-spectrum": autonomy_spectrum,
    "agent-loop": agent_loop,
    "agent-anatomy": agent_anatomy,
    "workflow-vs-agent": workflow_vs_agent,
    "tool-calling-sequence": tool_calling_sequence,
    "loop-as-graph": loop_as_graph,
    "where-agents-go-wrong": where_agents_go_wrong,
}
