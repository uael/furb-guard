"""guard: holds an agent that only judges or looks to change no file, and asks a person before what his rules name."""
import json, shlex
COMMANDS = {"read_only": "Let the agent read and run, but change no file, until /read_only no"}
FIRST = {"guard_rules": lambda: guarded()}
HERE = "guard_rules"
vars(me).update({"read_only": False, "lets": [], "held": {}, "refused": {}} | vars(me))  # refused: his words at each no. lets: his rules for more of the same. held: the calls that wait, with what goes out then, or its name

RUN, NO = "Run it", "Refuse it"
OWN = "sudo", "git push", "/bin/rm"  # what waits for a person beside his own rules, unless one of them has the same words. bin/rm holds what deletes
SAID = r"""(?s)\\[^\n]|(sh -\w*c |eval )?('[^']*'|"(?:\\.|[^"\\])*")"""  # what stands in quotes runs nothing
ASKS = "sessions", "find", "past", "whole", "context", "settings", "models"  # what `furb` can be asked with nothing changed

def read_only(on: bool = True):
  """Change no file from here on, for one who judges or looks: write() is refused, and a command writes in $TMPDIR alone. Begin such a one by start_agent("judge", first="await kit('guard')\\nread_only()"). Who began it ends that by read_only(False) there, or a person by /read_only no."""
  if not on and program.get()[:5] == "reply": raise Refused("you were made to change no file. Who made you can end that, or a person by /read_only no")
  me.read_only = on
  return "\n".join(filter(None, ["Files may change again" * (not on), guarded()]))

def guarded():
  said = ["No file changes until /read_only no: write() is refused, a command writes in $TMPDIR alone, and you say what should change to who asked you"] * me.read_only + [f"A person keeps these from agents: {', '.join(settings['keeps'])}"] * bool(settings["keeps"])
  return "\n".join(said) or None

_ONE = r"[^;&|\n`$<>()]*"  # one command, and nothing that begins another
_WORD, _GAP = r"""(?:"[^"]*"|'[^']*'|[^\s"'])+""", r"(?:\s|\\\n)+"
_TAKES = r"-(?:[Cc]|-(?:git-dir|work-tree|namespace|exec-path|config-env))"  # an option whose value is the next word, as of git
_OPTIONS = rf"{_GAP}(?:(?:{_TAKES}{_GAP}{_WORD}|(?!{_TAKES}\s)-{_WORD}){_GAP})*"

def _fits(words, command, whole):
  """Its words can stand anywhere in a command, with options between them, and -r stands in -vrf too. But a rule that lets run means all of the command as it stands, so nothing rides along."""
  one = lambda word: rf"-\w*{word[1]}\w*" if not whole and re.fullmatch(r"-[A-Za-z]", word) else re.escape(word)
  found = (_ONE if whole else r"[\s\S]*?").join((r"\s+" if whole else _OPTIONS).join(map(one, part.split())) for part in re.split(r"\s*\*", words))
  return bool(re.fullmatch(rf"\s*{found}\s*", command) if whole else re.search(rf"(?<![\w*~.-]){found}(?![\w-])", command))

def _rule(command):
  """What the first rule that means a command says of it, and why."""
  bare = re.sub(SAID, lambda m: m[0] if m[1] or "$(" in m[0] else "_", command)
  return next(((r["do"], r.get("why", "")) for r in [*me.lets, *settings["rules"], *({"words": one, "do": "ask", "own": 1} for one in OWN if one not in [r["words"] for r in settings["rules"]])] if _fits(r["words"], bare if "own" in r else command, r["do"] == "run")), ("run", ""))

def _like(command):
  """The rule for more of the same: the program with its first word, or this command alone when it does several things."""
  one, *more = command.split()
  if re.search(r"[;&|\n`$<>()*]", command): return command
  return " ".join([one, *more[:1]] if more and more[0].isalpha() else [one]) + " *"

def call(kind, *words, made=None, show=None):
  how, by = {"made": made, "show": show}, program.get()
  if not by or by[:5] == "first" or hand.get() == "furb" or hand.get()[:1] == "@":  # what a person runs, and what furb and its kits do by themselves
    return below["call"](kind, *words, **how)  # as free() of look.py has it
  if kind == "furb" and "guard" in str(words[0].get("name", "")) and words[0]["do"] == "set": raise Refused("what holds you is changed by a person alone, in /config")
  if me.read_only and (kind == "write" and words[0][:8] != "$TMPDIR/" or kind == "furb" and words[0]["do"] not in ASKS): raise Refused(f"{kind} is refused: you read and run, and change no file. Say what should change to who asked you")
  if kind in ("read", "write") and settings["keeps"] and not (kind == "read" and words[2]) and "://" not in words[0]:
    return _then(below["call"]("look", __name__, "kept", [settings["keeps"], words[0], words[1 if kind == "read" else 2]]), kind, words, how)
  if kind != "bash": return below["call"](kind, *words, **how)
  do, why = _rule(words[0])
  if do == "refuse" or do == "ask" and me.read_only: raise Refused(f"a rule of a person refuses this command{f', since {why}' * bool(why)}: {words[0][:300]}\nTake another way, or ask him")
  if do == "run": return _goes(kind, words, how)
  return _then(_reason(words[0]), kind, words, how, f"May `{_named(words[0])}` run in {words[3]}?{f' {why}.' * bool(why)}")

def _reason(command):
  """The agent says why before a person is asked, since nobody can decide by a command alone."""
  no = me.refused.get(command)
  return below["call"]("ask", me.name, "str", "\n".join(filter(None, [
    f"A person has to allow this before it goes on:\n```sh\n{command[:4000]}\n```",
    "He knows nothing of your work and decides by the card that he gets. Answer with what stands on it, in one to three plain sentences: what changes by it and for whom, whether that can be taken back, and why you need it.",
    no and f"He refused this before{f' and said: {no}' * (no != NO)}. So begin with what is new since then.",
    "When you can do without it, answer Refused(why)."])))
def _card(asked, said, command):
  ways = [RUN, "this once"], [_always(command), "for the rest of this session"], [NO, "or write why, or what to do in its place"]
  return below["call"]("ask", "@people", "str", f"{asked}\n{said}" + f"\n\n```sh\n{command[:4000]}\n```" * (_named(command) != command.strip()),
    {"kind": "one", "options": [{"value": one, "label": one, "said": what} for one, what in ways], "free": True, "final": "A command that ran cannot be undone"})
def start(f, *words):  # what a program lets run apart is still its own, and the rules mean it
  by = program.get()
  if by[:5] != "reply" or getattr(f, "__module__", "") in kits: return below["start"](f, *words)
  async def apart():
    program.set(by)
    await came(f(*words))
  apart.__module__ = f.__module__  # whose it is, so a newer guard does not end it
  below["start"](apart)
def _named(command):  # a short window shows the first line of a card alone
  first, *more = command.strip().split("\n")
  return first[:70] + " .." * bool(more or first[70:])
def _always(command): return f"Always run `{_like(command)[:80]}`"

def _then(a, kind, words, how={}, asked=""):
  """The call goes out once a has its answer, and a ends by what comes of it. Neither a stop nor a compact loses it. asked: a is the word of the agent, and the card with it comes next."""
  me.held[a.id] = [kind, words, {}, asked]
  def takes(got):
    del me.held[a.id]
    always = _always(words[0])
    if kind != "bash":
      if got: raise Refused(f"a person keeps {words[0]} from agents. Go on without it, or ask him for what you need of it")
    elif not asked:
      if got not in (RUN, always):
        me.refused[words[0]] = got
        raise Refused(f"a person refused this command: {words[0][:300]}" + f"\nHe says: {got}" * (got != NO))
      me.refused.pop(words[0], 0)
      if got == always: me.lets.append({"words": _like(words[0]), "do": "run"})
    was = program.set(a.program)
    try: b = _then(_card(asked, got, words[0]), kind, words, how) if asked else _goes(kind, words, how)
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

guard_out = Out  # so an open command of the older kit crosses

def _goes(kind, words, how):
  """A command goes behind a wall when a person keeps something or names where to write."""
  how = how or {"made": Out if kind == "bash" else Text}  # behind a cut
  if kind != "bash" or not (settings["keeps"] or settings["writes"] or me.read_only): return below["call"](kind, *words, **how)
  if not hasattr(sys.modules["kernel"], "shows"): raise Refused("this furb cannot hold a command, so none runs until /update")  # 0.5.0 runs it with no wall
  command, *more = words
  if more[4:]: command = shlex.join([*more.pop(), command])  # a program of another kit runs behind this wall too
  return below["call"](kind, command, *more, [folder + "/look.py", json.dumps([settings["keeps"], settings["writes"], me.read_only])], **how)

@on("begin")
def _again(*_):
  for id, one in [*me.held.items()]:
    if id not in calls or isinstance(one, str) and one not in calls: del me.held[id]
    elif isinstance(one, str): _joins(calls[id], calls[one])
    else: _then(calls[id], *one)





