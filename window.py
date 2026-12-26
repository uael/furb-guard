"""guard in the window: a command behind a wall stands there as the agent wrote it."""
OURS = re.compile(r"# .*\npython3 -B \S*/look\.py'? .* 3<<'guard-end'\n(.*)\nguard-end", re.S)

@on("row")
def _(talk, row):
  if row["did"] == "call" and row["kind"] == "bash" and (m := OURS.fullmatch(str(row["words"][0]))) and row["name"] in talk.acts: talk.acts[row["name"]].words[0] = m[1]

@draws("told")
def _(below, s):
  """What the agent reads of it, in his words."""
  if s.who != "guard": return below()
  return column("", text(("It changes no file until /read_only no" if s.text[:7] == "You cha" else "It may change files again", "dim"), lead=icon("notice"), left=2, inset=2))
