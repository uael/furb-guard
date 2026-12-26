"""guard: holds an agent that only judges or looks to change no file, and asks a person before what his rules name."""
import json, shlex
COMMANDS = {"read_only": "Let the agent change no file. It reads and looks until /read_only no"}
FIRST = {"guard_rules": lambda: guarded()}
vars(me).update({"read_only": False, "lets": [], "held": {}, "born": "", "free": [], "answered": {}} | vars(me))  # born: where it began. free: the commands that no agent began. answered: what he said of a deletion, by its command and process. lets: the rules by which a person let more of the same run. held: the calls that wait, each with what goes out then, or the name of that

@on("begin")
def _begins(*_): me.born = me.born or me.cwd
RUN, NO, END = "Run it", "Refuse it", "guard-end"
OWN = "sudo", "git push", "/bin/rm"  # what waits for a person beside his own rules, unless one of them has the same words. bin/rm holds what deletes
ASKS = "sessions", "find", "past", "whole", "context", "settings", "models"  # what `furb` can be asked with nothing changed

def read_only(on: bool = True):
  """Change no file from here on, for one who judges or looks: write() is refused, and a command writes in $TMPDIR alone. Begin such a one by start_agent("judge", first="await kit('guard')\\nread_only()"). Who began it ends that by read_only(False) there, or a person by /read_only no."""
  if not on and program.get()[:5] == "reply": raise Refused("you were made to change no file. Who made you can end that, or a person by /read_only no")
  me.read_only = on
  tell("guard", guarded() or "You may change files again")

def guarded():
  said = ["You change no file: write() is refused, a command writes in $TMPDIR alone, and you say what should change to who asked you"] * me.read_only + [f"A person keeps these from agents: {', '.join(settings['keeps'])}"] * bool(settings["keeps"])
  return "\n".join(said) or None

# What a rule means.

_ONE = r"[^;&|\n`$<>()]*"  # one command, and nothing that begins another
_WORD, _GAP = r"""(?:"[^"]*"|'[^']*'|[^\s"'])+""", r"(?:\s|\\\n)+"
_TAKES = r"-(?:[Cc]|-(?:git-dir|work-tree|namespace|exec-path|config-env))"  # an option whose value is the next word, as of git
_OPTIONS = rf"{_GAP}(?:(?:{_TAKES}{_GAP}{_WORD}|(?!{_TAKES}\s)-{_WORD}){_GAP})*"

def _fits(words, command, whole):
  """Its words can stand anywhere in a command, with options between them, and -r stands in -vrf too. But a rule that lets run means all of the command as it stands, so nothing rides along."""
  one = lambda word: rf"-\w*{word[1]}\w*" if not whole and re.fullmatch(r"-[A-Za-z]", word) else re.escape(word)
  found = (_ONE if whole else r"[\s\S]*?").join((r"\s+" if whole else _OPTIONS).join(map(one, part.split())) for part in re.split(r"\s*\*", words))
  return bool(re.fullmatch(rf"\s*{found}\s*", command) if whole else re.search(rf"(?<![\w-]){found}(?![\w-])", command))

def _rule(command):
  """What the first rule that means a command says of it, and why."""
  return next(((r["do"], r.get("why", "")) for r in [*me.lets, *settings["rules"], *({"words": one, "do": "ask"} for one in OWN if one not in [r["words"] for r in settings["rules"]])] if _fits(r["words"], command, r["do"] == "run")), (settings["others"], ""))

def _like(command):
  """The rule for more of the same: the program with its first word, or this command alone when it does several things."""
  one, *more = command.split()
  if re.search(r"[;&|\n`$<>()*]", command): return command
  return " ".join([one, *more[:1]] if more and more[0].isalpha() else [one]) + " *"

# The one door through which each call goes out.

def call(kind, *words, made=None, show=None):
  how, by = {"made": made, "show": show}, program.get()
  if not by or by[:5] == "first" or hand.get() == "furb" or hand.get()[:1] == "@":  # what a person runs, and what furb and its kits do by themselves
    a = below["call"](kind, *words, **how)
    if kind == "bash": me.free = [*(one for one in me.free if one in calls), a.id]
    return a
  if kind == "furb" and "guard" in str(words[0].get("name", "")) and words[0]["do"] == "set": raise Refused("what holds you is changed by a person alone, in /config")
  if me.read_only and (kind == "write" and words[0][:8] != "$TMPDIR/" or kind == "furb" and words[0]["do"] not in ASKS): raise Refused(f"{kind} is refused: you read and run, and change no file. Say what should change to who asked you")
  if kind in ("read", "write") and settings["keeps"] and not (kind == "read" and words[2]) and "://" not in words[0]:
    return _then(below["call"]("look", __name__, "kept", [settings["keeps"], words[0], words[1 if kind == "read" else 2]]), kind, words, how)
  if kind != "bash": return below["call"](kind, *words, **how)
  do, why = _rule(words[0])
  if do == "refuse" or do == "ask" and me.read_only: raise Refused(f"a rule of a person refuses this command{f', since {why}' * bool(why)}: {words[0][:300]}\nTake another way, or ask him")
  if do == "run": return _goes(kind, words, how)
  return _then(_asks(f"May this run{f' in {words[3]}' * (words[3] != me.born)}?{f' {why}.' * bool(why)}\n```sh\n{words[0][:4000]}\n```", [_always(words[0]), "as long as this agent lives"]), kind, words, how)
def _asks(text, *more):
  ways = [[RUN, "this once"], *more, [NO, "or write why, or what to do in its place"]]
  return below["call"]("ask", "@people", "str", text, {"kind": "one", "options": [{"value": one, "label": one, "said": said} for one, said in ways], "free": True, "final": "A command that ran cannot be undone"})
async def stands(id, process, what, command, cwd, why):
  # look.py calls this for a command that deletes, and reads what it prints. The command is paused meanwhile, so its time stands too
  one = f"{id} {process}"
  if one in me.answered: return print(me.answered[one])
  if not id or id in me.free or not why and any(r["do"] == "run" and _fits(r["words"], command, True) for r in settings["rules"]): return print("yes")
  if why or me.read_only: return print(f"It is refused, since {why or 'you change no file'}")
  if id not in calls: return print("Its command is over")
  pause(id)
  got = NO
  try: got = await _asks(f"May this {what}?\n```sh\n{command}\n```\nin {cwd}")
  except Refused as why: got = why
  finally:
    me.answered[one] = "yes" if got == RUN else "A person refused it" + f" and says: {got}" * (got != NO)
    id in held and resume(id)
  print(me.answered[one])
def start(f, *words):  # what a program lets run apart is still its own, and the rules mean it
  by = program.get()
  if by[:5] != "reply" or getattr(f, "__module__", "") in kits: return below["start"](f, *words)
  async def apart():
    program.set(by)
    await came(f(*words))
  apart.__module__ = f.__module__  # whose it is, so a newer guard does not end it
  below["start"](apart)
def _always(command): return f"Always run `{_like(command)[:80]}`"

def _then(a, kind, words, how={}):
  """The call goes out once a has its answer, and a ends by what comes of it. So the program that waits sees no difference, and neither a stop nor a compact loses it."""
  me.held[a.id] = [kind, words]
  def takes(got):
    del me.held[a.id]
    if kind != "bash":
      if got: raise Refused(f"a person keeps {words[0]} from agents. Go on without it, or ask him for what you need of it")
    elif got == _always(words[0]): me.lets.append({"words": _like(words[0]), "do": "run"})
    elif got != RUN: raise Refused(f"a person refused this command: {words[0][:300]}" + f"\nHe says: {got}" * (got != NO))
    was = program.set(a.program)
    try: b = _goes(kind, words, how)
    finally: program.reset(was)
    _joins(a, b)
  a.set_result = takes
  return a

def _joins(a, b):
  b.heard, me.held[a.id] = True, b.id
  def ends(_):
    me.held.pop(a.id, None)
    if a.done(): return
    if b.cancelled(): Call.cancel(a)
    elif b.exception(): a.set_exception(b.exception())
    else: Call.set_result(a, b.result())
  def cancel(msg=None):
    b.cancel(msg)
    return Call.cancel(a, msg)
  a.cancel = cancel
  b.add_done_callback(ends)

def _goes(kind, words, how):
  """A command goes behind a wall when a person keeps something, or when it may write in some folders alone."""
  if kind != "bash" or not (settings["keeps"] or settings["writes"] or me.read_only): return below["call"](kind, *words, **how)
  command, *more = words
  wall = json.dumps([settings["keeps"], settings["writes"], me.read_only])
  head = f"# {command.strip().splitlines()[0]}\npython3 -B {shlex.quote(folder + '/look.py')} {shlex.quote(wall)} 3<<'{END}'"
  return below["call"](kind, f"{head}\n{command}\n{END}", *more, made=guard_out, show=how.get("show"))

def guard_out(path, text, code):
  return Out(re.sub(r"^\$ # (.*)(\n[\s\S]*|$)", lambda m: "$ " + m[1] + f", exit {code}" * bool(m[2] and code), path), text, code)

@on("begin")
def _again(*_):
  for id, one in [*me.held.items()]:
    if id not in calls or isinstance(one, str) and one not in calls: del me.held[id]
    elif isinstance(one, str): _joins(calls[id], calls[one])
    else: _then(calls[id], *one)
