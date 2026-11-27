"""Shared colors and fonts for diagrams, slides and notebook callouts.

One color per concept, used everywhere in the course, so students learn it once:
  model (LLM) = blue, tool = amber, memory/state = purple,
  instructions = teal, user/human = rose, your code = slate.
"""

COURSE = "Build AI Agents from Scratch"
AUTHOR = "Kashif Amjad"

INK = "#142023"
MUTED = "#55666a"
BG = "#f6f8f8"
SURFACE = "#ffffff"
LINE = "#d7dfe0"
ACCENT = "#0b6b61"

FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "'Cascadia Code', Consolas, 'Courier New', monospace"

# kind -> (fill, stroke)
KINDS = {
    "model":   ("#e3edf8", "#1f5fa8"),
    "tool":    ("#fdf1dc", "#c27c0e"),
    "memory":  ("#efe7f8", "#6b3fa0"),
    "instr":   ("#e0efec", "#0b6b61"),
    "user":    ("#fbe7ee", "#b4325a"),
    "code":    ("#e9edef", "#44515a"),
    "good":    ("#e2f2e6", "#237a3b"),
    "bad":     ("#fbe5e2", "#b3361f"),
    "plain":   ("#ffffff", "#8a9a9e"),
    "accent":  ("#0b6b61", "#0b6b61"),
}

# Notebook callout styles: kind -> (icon, label, background, border)
CALLOUTS = {
    "concept": ("📘", "Concept",          "#e3edf8", "#1f5fa8"),
    "tip":     ("💡", "Tip",              "#e2f2e6", "#237a3b"),
    "watch":   ("⚠️", "Watch out",        "#fbf0dc", "#9a5a00"),
    "turn":    ("🧪", "Your turn",        "#efe7f8", "#6b3fa0"),
    "check":   ("✅", "Checkpoint",       "#e0efec", "#0b6b61"),
    "analogy": ("🧠", "Think of it like this", "#fbe7ee", "#b4325a"),
    "see":     ("👀", "You should see",   "#eef1f3", "#44515a"),
    "project": ("🎓", "Project milestone", "#fdf1dc", "#c27c0e"),
}
