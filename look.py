#!/usr/bin/env -S python3 -B
"""`look.py WALL COMMAND` runs it behind a wall of macOS, and `look.py rm -rf X`, of bin/rm, ends with 0 when that may go and with 3 when the trash took it."""
import glob, json, os, pwd, re, shutil, subprocess, sys

def said(*words, **more): return subprocess.run(words, capture_output=True, text=True, stdin=subprocess.DEVNULL, **more).stdout.strip()

def true(path):
  """The path without links and in the letters that the disk has, since Secret and secret are one file on a Mac."""
  path = os.path.realpath(os.path.expanduser(path))
  if not os.path.exists(path): return path if os.path.dirname(path) == path else os.path.join(true(os.path.dirname(path)), os.path.basename(path))
  if sys.platform != "darwin" or path == os.path.realpath(os.path.expanduser("~")): return path  # the wall of furb notes who opens a home
  import fcntl
  try: at = os.open(path, 0x8000 | os.O_NONBLOCK)  # O_EVTONLY: it opens to ask, so a pipe holds nothing up
  except OSError: return path
  try: return os.fsdecode(fcntl.fcntl(at, 50, bytes(1024)).split(b"\0")[0]) or path  # F_GETPATH
  finally: os.close(at)

def rule(keep):
  """The expression for one that he keeps, in the few signs that Python and macOS read alike."""
  keep = os.path.expanduser(keep.rstrip("/") or "/")
  if keep[0] == "/":
    first, star, rest = keep.partition("*")
    folder, _, name = first.rpartition("/")
    keep = os.path.join(true(folder or "/"), name) + star + rest if star else true(keep)
  sign = lambda c: "[^/]*" if c == "*" else "." if c == '"' else f"[{c}]" if c in ".+?$(){}|[" else "\\" + c if c in "]^\\" else c
  return ("^" if keep[0] == "/" else "/") + "".join(map(sign, keep)) + "(/|$)"

def kept(keeps, path, folder):
  """Whether a person keeps this path from agents."""
  whole = true(os.path.join(os.path.expanduser(folder), os.path.expanduser(path)))
  return any(re.search(rule(one), whole) for one in keeps)

def wall(keeps, writes, only):
  """The wall of furb, a text since none begins in another, with what this one refuses. only: a command changes its $TMPDIR alone. writes: the folders in which it may write, none for each."""
  under = lambda paths: "".join(f" (subpath {json.dumps(os.path.realpath(os.path.expanduser(one)), ensure_ascii=False)})" for one in paths if one)
  here, own = [".", said("git", "rev-parse", "--git-common-dir")], os.environ.get("TMPDIR") or "/tmp"
  made = (os.environ.pop("FURB_WALL", "") or "(version 1)(allow default)") + '(allow process-exec)(allow process-exec (regex #"^/(usr/)?bin/(ls|ps|top|log)$") (with no-sandbox))'  # furb lets git out
  if only or writes:
    lent = [said("getconf", "DARWIN_USER_TEMP_DIR"), said("getconf", "DARWIN_USER_CACHE_DIR")] if only else [*here, "/tmp", own, *writes]
    made += f"(deny file-write*)(allow file-write*{under(['/dev', *lent])})"
  if only: made += f"(deny file-write*{under(here)})(allow file-write*{under([own])}" + ' (literal "/private/var/tmp") (regex #"^/private/var/tmp/sh-thd"))'  # a here-document of bash 3.2 writes there, or it tries the folder of the work
  return made + "".join(f'(deny file-read-data file-write* (regex #"{rule(one)}"))' for one in keeps)

OUT = "it lies outside of the project. Give what should go to rm, which puts it into the trash"
MADE = {"node_modules", "target", ".build", ".venv", "__pycache__", "DerivedData"}
CACHES = "~/.cache", "~/.npm", "~/.cargo", "~/.gradle", "~/.bun", "~/Library/Caches"
ALL = {"throw away all that is open in": "others work there too. Name what is yours, as in `git clean -fd -- FOLDER` or `git restore FILE`", "drop what is stashed in": "it can be the work of others. `git stash pop` puts it back into the files", "stash all that is open in": "others work there too. `git show HEAD:FILE` gives the text of before, and `git stash push -- FILE` takes yours alone"}

def takes(name, words):
  """What a call does, the folders that it takes away whole, and those out of which it takes a part. Nothing where nothing is lost."""
  if name == "find": return "delete files in", [], [] if "-type l" in " ".join(words) else [one for one in words if os.path.isdir(one)] or ["."]
  if name == "rsync": return "delete files in", [], words[-1:]
  if name == "git":
    at = next((n for n, one in enumerate(words) if one in ("clean", "reset", "checkout", "switch", "restore", "stash")), len(words))
    git, act, rest = lambda *more: said(name, *words[:at], *more), "".join(words[at:at + 1]), words[at + 1:]
    is_open = lambda *of: [os.path.basename(one.split(None, 1)[-1]) for one in git("status", "--porcelain", "-uno", "-z", *of).split("\0") if one]
    if act == "clean": lost = words[-1][0] == "-" or words[-2:-1] == ["-e"] or not words[-1].strip("./*:")
    elif act == "stash" and rest[:1] in (["drop"], ["clear"]): lost = git("stash", "list")
    elif act == "stash":
      act, does = "all", (rest or ["push"])[0]
      lost = (does[0] == "-" or does in ("push", "save")) and not any(one.strip("-./*:") and one[0] != "-" and is_open("--", one) for one in rest) and (is_open() or {"-u", "--include-untracked", "-a", "--all"} & {*rest} and git("status", "--porcelain"))
    elif act == "reset" or {"-f", "--force", "--discard-changes"} & {*rest}: lost = is_open()
    elif {"-S", "--staged"} & {*rest} and not {"-W", "--worktree"} & {*rest}: lost = []
    else: lost = [one for one in rest if one[:1] != "-" and is_open("--", one) not in ([], [os.path.basename(one)])]
    return [*ALL][("stash", "all").index(act) + 1 if act in ("stash", "all") else 0], [], git("rev-parse", "--show-toplevel").splitlines() if lost else []
  there = [one for one in words if one[:1] != "-" and os.path.lexists(one)]
  whole = [one for one in there if os.path.isdir(one) and (one[-1] == "/" or not os.path.islink(one))]
  if name == "mv": return "move away" if passes(true(words[-1]) + "/part") else "move", [one for one in whole if one != words[-1]], []
  return "delete", whole, {os.path.dirname(one) or "." for one in there if one not in whole}

def under(path, *those): return any(path.startswith(true(one).rstrip("/") + "/") for one in those)

def passes(path):
  """What is temporary, so a move there deletes."""
  return under(path, os.environ.get("TMPDIR") or "/tmp", *CACHES) or not under(path, "~") and under(path, "/tmp", "/var/tmp", "/var/folders")

def may(folder, whole, does):
  """Nothing when it may go, OUT, or why it never goes."""
  path, top = true(folder) + "/part" * (not whole), true(os.environ.get("FURB_TOP") or ".")
  if whole and any((true(one) + "/").startswith(path.rstrip("/") + "/") for one in (top, "~", pwd.getpwuid(os.getuid()).pw_dir)): return "it holds your project or the home of a person"
  if does[:4] == "move" and os.path.dirname(path) == true("~"): return "it stands right in the home of a person"
  if does == "move" or passes(path) or MADE & {*path.split("/")}: return ""
  if does in ALL: return "" if "drop" not in does and under(path, f"{os.environ.get('FURB_HOME')}/sessions/{os.environ.get('FURB_SESSION')}/tree") else ALL[does]  # a tree of this agent alone, but a stash is shared
  if whole and path.endswith("/.git"): return "it is a repository"
  if under(path, top) and os.path.exists(top + "/.git"): return ""
  found = whole and next((one for deep in range(4) for one in glob.iglob(glob.escape(path) + "/*" * deep + "/.git")), "")
  return f"it is or holds a repository, {found}" if found else "" if under(path, top) or does == "move away" else OUT

def trash(paths):
  """Puts these into the trash, or says why not."""
  got = subprocess.run([*(["trash"] if shutil.which("trash") else ["env", "gio", "trash"]), *paths], capture_output=True, text=True, env=os.environ | {"FURB_ASKED": "1"})
  why = re.search(r'Domain=.*?"(.*?)" UserInfo', got.stderr)  # macOS says all that it knows
  return got.returncode and f"the trash did not take it, so ask a person: {why[1] if why else got.stderr.strip()}"

def free(call):
  """Whether a person or furb began it, by the log, so no session hears of it."""
  for last in "100", "10000", "9999999":
    for one in map(json.loads, said(os.environ.get("FURB", "furb"), "log", os.environ["FURB_SESSION"], "--json", "--last", last).splitlines()):
      if one["did"] == "call" and one["name"] == call:
        if one["kind"] == "run": return bool(re.match("furb$|@", one["words"][1]))  # by whose hand
        return free(one["by"]) if one["by"][:3] == "run" else one["by"][:5] != "reply"

def deletes(name, words):
  """What may go goes, what never may ends here, and what lies outside of the project comes into the trash."""
  if name == "rm": words = [one for one in words if os.path.basename(one) not in (".", "..")]  # as rm does: `.*` names both
  does, whole, part = takes(name, words)
  told = {true(one): why for one in [*whole, *part] if (why := may(one, one in whole, does))}
  if not told or free(os.environ["FURB_CALL"]): return
  what, flat = ", ".join(told)[:300], name == "rm" and not re.search(" (-[^- ]*[rR]|--r)", " ".join(["", *words]))
  stays = [one for one in whole if flat and os.listdir(one)]
  gone = [true(one) if one[-1] == "/" else os.path.abspath(one) for one in words if one[0] != "-" and os.path.lexists(one) and one not in stays]
  why = next((why for why in told.values() if why != OUT), "") or (OUT if name != "rm" else gone and trash(gone))
  if why: sys.exit(f"furb did not {does} {what}, since {why}")
  if gone: print(f"furb put it into the trash and deleted nothing in {what}. Its space is free once a person empties the trash", file=sys.stderr)
  sys.exit(f"furb did not delete {stays}, since rm takes a folder with -r alone" if stays else 3)

if __name__ == "__main__" and sys.argv[1][:1] != "[": deletes(sys.argv[1], sys.argv[2:])
elif __name__ == "__main__":
  keeps, writes, only = json.loads(sys.argv[1])
  if not os.path.exists("/usr/bin/sandbox-exec"): sys.exit("No command runs here: to hold one to some folders furb needs macOS")
  if only: os.environ["UV_CACHE_DIR"] = os.environ.get("TMPDIR", "/tmp") + "/uv"
  code = subprocess.run(["/usr/bin/sandbox-exec", "-p", wall(keeps, writes, only), "bash", "-o", "pipefail", "-c", sys.argv[2]]).returncode
  held = [f"it opens none of {', '.join(keeps)}, which a person keeps from agents"] * bool(keeps) + ["it writes in $TMPDIR alone, since you change no file"] * only + ["it writes in the project and the folders of the setting alone"] * bool(writes and not only)
  if code not in (0, 1): print(f"[a wall holds this command: {'; '.join(held)}]", file=sys.stderr)
  sys.exit(code)








