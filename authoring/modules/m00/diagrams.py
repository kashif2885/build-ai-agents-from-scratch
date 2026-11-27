from lib.diagram import Diagram


def setup_map():
    d = Diagram(1600, 900, title="How the pieces fit together",
                subtitle="Everything you install in this module, and how it connects")
    d.band(40, 160, 1080, 700, "Your computer", kind="code")
    d.band(1170, 160, 390, 700, "The cloud", kind="model")
    d.box("vscode", 90, 250, 320, 160, "VS Code", kind="code", icon="🧑‍💻", sub="where you read and run everything")
    d.box("nb", 700, 250, 360, 160, "Notebook", kind="code", icon="📓", sub="a <b>.ipynb</b> file made of cells")
    d.box("env", 90, 600, 320, 160, ".env file", kind="user", icon="🔑", sub="keeps your API key out of your code")
    d.box("py", 700, 600, 360, 160, "Python in .venv", kind="code", icon="🐍", sub="runs each code cell")
    d.box("openai", 1210, 250, 310, 170, "OpenAI API", kind="model", icon="🧠", sub="the LLM that answers")
    d.box("ls", 1210, 600, 310, 170, "LangSmith", kind="plain", shape="note", icon="📈", sub="records what your agent did<br><b>from Module 3</b>")
    d.arrow("vscode", "nb", "opens")
    d.arrow("nb", "py", "runs on")
    d.arrow("env", "py", "key is loaded")
    d.arrow("py", "openai", "sends your prompt", color="#1f5fa8")
    d.arrow("py", "ls", dashed=True)
    return d


def run_a_cell():
    d = Diagram(1600, 900, title="How to use a notebook",
                subtitle="Read the text, run the code, check the output. Then move to the next cell.")
    d.box("read", 80, 300, 400, 260, "Read", kind="instr", icon="📖", sub="Text cells explain what the next code does and why")
    d.box("run", 600, 300, 400, 260, "Run", kind="tool", icon="▶️", sub="Click a code cell and press <b>Shift + Enter</b>")
    d.box("check", 1120, 300, 400, 260, "Check", kind="good", icon="👀", sub="Compare the output with the <b>You should see</b> box")
    d.arrow("read", "run")
    d.arrow("run", "check")
    d.arrow("check", "read", "next cell", curve=-260, label_pos=0.5)
    d.text(80, 700, 1440, 90, "Run cells <b>in order, top to bottom</b>. If something looks wrong, use "
           "<b>Restart &amp; Run All</b> to start fresh.", size=28, color="#142023")
    return d


DIAGRAMS = {"setup-map": setup_map, "run-a-cell": run_a_cell}
