"""What the disk says of the paths that a person keeps from agents. `python3 look.py WALL` runs the command that stands in fd 3 behind a wall of macOS, and `python3 look.py rm -rf X`, of bin/rm, ends with 0 when that may go."""
import glob, itertools, json, os, pwd, re, shlex, subprocess, sys

def said(*words): return subprocess.run(words, capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.strip()

def true(path):
  """The path without links and in the letters that the disk has, since Secret and secret are one file on a Mac."""
  path = os.path.realpath(os.path.expanduser(path))
  if not os.path.exists(path): return path if os.path.dirname(path) == path else os.path.join(true(os.path.dirname(path)), os.path.basename(path))
  if sys.platform != "darwin": return path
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
  """What macOS refuses to a command. only: it changes nothing but its own $TMPDIR. writes: the folders in which it may write, beside its own, or none for each."""
  under = lambda paths: "".join(f" (subpath {json.dumps(os.path.realpath(os.path.expanduser(one)), ensure_ascii=False)})" for one in paths if one)
  here, own = [".", said("git", "rev-parse", "--git-common-dir")], os.environ.get("TMPDIR") or "/tmp"
  made = "(version 1)(allow default)"
  if only or writes:
    lent = [said("getconf", "DARWIN_USER_TEMP_DIR"), said("getconf", "DARWIN_USER_CACHE_DIR")] if only else [*here, "/tmp", own, *writes]
    made += f"(deny file-write*)(allow file-write*{under(['/dev', *lent])})"
  if only: made += f"(deny file-write*{under(here)})(allow file-write*{under([own])}" + ' (literal "/private/var/tmp") (regex #"^/private/var/tmp/sh-thd"))'  # a here-document of bash 3.2 writes there, or it tries the folder of the work
  return made + "".join(f'(deny file-read-data file-write* (regex #"{rule(one)}"))' for one in keeps)

# What goes away, judged as the command has it: after cd, ~, $HOME, a link, .. and xargs.

MANY = 20  # files that are as much as a folder
MADE = {"node_modules", "target", ".build", ".venv", "__pycache__", "DerivedData"}  # what a tool makes again
CACHES = "~/.cache", "~/.npm", "~/.cargo", "~/.gradle", "~/.bun", "~/Library/Caches"
OPEN = "throw away all that is open in"

def takes(name, words):
  """What a call does, the folders that it takes away whole, and those out of which it takes a part. Nothing where nothing is lost, as with links, a reset with no open change or the clean of one folder."""
  if name == "find": return "delete files in", [], [] if "-type l" in " ".join(words) else [one for one in words if os.path.isdir(one)] or ["."]
  if name == "rsync": return "delete files in", [], words[-1:]
  if name == "git":
    at = next((n for n, one in enumerate(words) if one in ("clean", "reset")), len(words))
    git, clean, last = lambda *more: said(name, *words[:at], *more), words[at:at + 1] == ["clean"], words[-1]
    lost = clean and (last[0] == "-" or words[-2:-1] == ["-e"] or not last.strip("./*:")) or words[at:] and not clean and git("status", "--porcelain", "-uno")
    return OPEN, [], git("rev-parse", "--show-toplevel").splitlines() if lost else []
  gone = words[:-1] if name == "mv" else words
  return "move away" if name == "mv" else "delete", [one for one in gone if os.path.isdir(one) and (one[-1] == "/" or not os.path.islink(one))], {os.path.dirname(one) or "." for one in gone if one[0] != "-"} if len(gone) > MANY else ()

def may(folder, whole, does):
  """Nothing when it may go, "ask", or why it never goes."""
  path, top = true(folder) + "/part" * (not whole), true(os.environ.get("FURB_TOP") or ".")
  under = lambda *those: any(path.startswith(true(one).rstrip("/") + "/") for one in those)
  if whole and any((true(one) + "/").startswith(path.rstrip("/") + "/") for one in (top, "~", pwd.getpwuid(os.getuid()).pw_dir)): return "it holds your project or the home of a person"
  if under(os.environ.get("TMPDIR") or "/tmp", *CACHES) or not under("~") and under("/tmp", "/var/tmp", "/var/folders") or MADE & {*path.split("/")}: return ""
  if does == OPEN: return "others work there too. Name what is yours, as in `git clean -fd -- FOLDER` or `git restore FILE`"
  if whole and path.endswith("/.git"): return "it is a repository"
  if under(top) and os.path.exists(top + "/.git"): return ""
  found = whole and next((one for deep in range(4) for one in glob.iglob(glob.escape(path) + "/*" * deep + "/.git")), "")
  return f"it is or holds a repository, {found}" if found else "" if under(top) else "ask"

def deletes(name, words):
  """Ends with 0 when it may go on. All else goes to the kit, which knows who began the command and asks a person."""
  does, whole, part = takes(name, words)
  told = {true(one): why for one in [*whole, *part] if (why := may(one, one in whole, does))}
  if not told: return
  what = f"{does} {', '.join([*told][:9])}{' and more' * (len(told) > 9)}"
  asks = os.environ.get("FURB_CALL", ""), os.getpid(), what, shlex.join([name, *words])[:2000], os.getcwd(), next((why for why in told.values() if why != "ask"), "")
  for _ in range(3):  # with no window open `furb run` can give up as his answer comes, which the kit says again
    if got := said(os.environ.get("FURB", "furb"), "run", os.environ.get("FURB_SESSION", ""), f"await kits['guard']['stands']{asks!r}"): break
  if got != "yes": sys.exit(f"furb did not {what}. {got or 'Nobody could be asked'}")

if __name__ == "__main__" and sys.argv[1][:1] != "[": deletes(sys.argv[1], sys.argv[2:])
elif __name__ == "__main__":
  keeps, writes, only = json.loads(sys.argv[1])
  with os.fdopen(3) as file: command = file.read()
  if not os.path.exists("/usr/bin/sandbox-exec"): sys.exit("No command runs here: to hold one to some folders furb needs macOS")
  if only: os.environ["UV_CACHE_DIR"] = os.environ.get("TMPDIR", "/tmp") + "/uv"
  code = subprocess.run(["/usr/bin/sandbox-exec", "-p", wall(keeps, writes, only), "bash", "-o", "pipefail", "-c", command]).returncode
  held = [f"it opens none of {', '.join(keeps)}, which a person keeps from agents"] * bool(keeps) + ["it writes in $TMPDIR alone, since you change no file"] * only + ["it writes in the folder of the work and those of the setting alone"] * bool(writes and not only)
  if code not in (0, 1): print(f"[a wall holds this command: {'; '.join(held)}]", file=sys.stderr)
  sys.exit(code)
