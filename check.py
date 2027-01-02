"""What the kit guard holds, each with its planted fault. In the folder of furb: PYTHONPATH=check uv run -q --no-project -p 3.14 python -B ../furb-guard/check.py"""
import os, pathlib, subprocess, sys
os.environ["WALLS"] = "1"  # it plays a wall of macOS, which the door else keeps in
import kit, play

HERE = str(pathlib.Path(__file__).resolve().parent)
def read(text):
  """What a program gave, without its own words"""
  return text.split("#program")[-1].partition("#reply")[2].split("#turn")[0]

def sets(w, **settings): w.load("guard", (pathlib.Path(w.kits["guard"]) / "agent.py").read_text(), **settings)

def says(w, program):
  """What the agent reads once it said why, which goes before each card."""
  w.go(program)
  return owed(w, "I clear the trash")
def owed(w, said): return w.go(f"answer({said!r}, [*asks][0])")

def rules(w):
  """A rule refuses with its reason wherever its words stand, what only looks like it runs, and only one with the words of furb takes that one away"""
  sets(w, rules=[{"words": "cargo build", "do": "refuse", "why": "one builds at a time"}, {"words": "git push", "do": "run"}])
  assert "one builds at a time" in read(w.go("await bash('cd . && cargo --offline build -p x')"))
  assert "xcargo builds" in read(w.go("""await bash(r"echo xcargo builds x*/bin/rm 'a|sudo b' \\\\' \\"a 'sudo\\"")"""))
  assert "A person has to" not in w.go("await bash('git push; echo on', ok=None)")
  assert "A person has to" in w.go("""await bash("true || sh -c 'sudo true'")""")

def apart(w):
  """What a program starts apart waits for a person too"""
  says(w, "start(lambda: bash('true || sudo true; touch c'))")
  assert "sudo true" in w.asked[-1][2] and not (w.folder / "c").exists()

def refused(w):
  """An agent that can do without a command takes it back with nobody asked, and after a no it reads his words, nothing ran, and it comes again only with what is new"""
  w.go("await bash('true || sudo true; touch c')")
  assert "It can stay" in w.go("answer(Refused('It can stay'), [*asks][0])") and not w.asked
  says(w, "await bash('true || sudo true; touch c')")
  assert "Take the bin" in w.go('="Take the bin"')
  assert not (w.folder / "c").exists()
  assert "He refused this before and said: Take the bin" in w.go("await bash('true || sudo true; touch c')")
  owed(w, "New is that the bin is full")
  w.go('="Run it"')
  assert "He refused" not in w.go("await bash('true || sudo true; touch c')")

def always(w):
  """A yes for all of a kind holds from then on, and lets nothing ride along"""
  says(w, "await bash('git push origin main', ok=None)")
  w.go('="Always run `git push *`"')
  assert "A person has to" not in w.go("await bash('git push origin other', ok=None)")
  assert "A person has to" in w.go("await bash('git push origin other; ls', ok=None)")

def crosses(w):
  """A command that a rule holds waits until the agent said why and a person let it, over a compact at each, and then gives what it gave without him"""
  assert "A person has to allow this" in w.go("a = bash('true || sudo true; echo gone')") and not w.asked
  w.go("forget()")
  owed(w, "I clear the trash")
  assert w.asked[-1][2].startswith("May `true || sudo true; echo gone` run in") and "I clear the trash" in w.asked[-1][2]
  w.go("forget()")
  assert "gone" in w.go('="Run it"') and "code 0" in w.go("print('code', (await a).code)")

def his(w):
  """What a person runs himself waits for nobody, and no agent changes his rules"""
  w.go("/# @ada\nawait bash('true || sudo true; touch c')")
  assert (w.folder / "c").exists() and not w.asked
  assert "by a person alone" in w.go("await call('furb', {'do': 'set', 'name': 'kits.guard.rules', 'value': []})")

ROWS = """{"did":"call","name":"run1","kind":"run","words":["","%s"]}
{"did":"call","name":"bash1","kind":"bash","by":"%s"}"""
def house(w):
  """A home with projects in it, and what a command there ends with"""
  h, kit_ = w.folder / "house", pathlib.Path(w.kits["guard"])
  shop = h / "src/github.com/ada/shop"
  for one in "src/github.com/ada/shop/.git", "src/github.com/ada/shop/lib", "src/github.com/ada/other/.git", "src/github.com/ada/plain/a", "notes/old", "t/x", ".cache/x": (h / one).mkdir(parents=True)
  (h / "link").symlink_to("notes")
  for name, does in ("furb", "cat $HOME/says"), ("trash", """echo "$@" > $HOME/went; [ ! -e $HOME/full ] || { echo '# Error, Domain=NS Code=5 "“a” stays." UserInfo={b}' >&2; exit 1; }"""):
    (h / name).write_text("#!/bin/sh\n" + does)
    (h / name).chmod(0o755)
  env = {"HOME": str(h), "PATH": f"{kit_}/bin:{h}:{os.environ['PATH']}", "FURB": str(h / "furb"), "FURB_SESSION": "s", "FURB_CALL": "bash1", "FURB_TOP": str(shop), "TMPDIR": str(h / "t")}
  def ends(command, by="reply1", hand=""):
    (h / "says").write_text(ROWS % (hand, by))
    (h / "went").write_text("")
    got = subprocess.run(["bash", "-c", command], cwd=shop, env=env, capture_output=True, text=True)
    assert "UserInfo" not in got.stderr, got.stderr
    return "no" if "furb did not" in got.stderr and got.returncode else got.stderr if got.returncode else "trash" if (h / "went").read_text() and "into the trash" in got.stderr else "go"
  subprocess.run("git init -q; touch lib/a; git add .; git -c user.name=a -c user.email=a@b commit -qm One; echo one > lib/a", shell=True, cwd=shop)
  return h, ends

def deletes(w):
  """What goes away is judged where it really lies: the project and what is temporary go at once, what lies outside comes into the trash, and what holds projects stays"""
  h, ends = house(w)
  own = 'export FURB_HOME=~/fh FURB_SESSION=s1; t=$FURB_HOME/sessions/s1/tree; git init -q $t; cd $t; touch a; git add a; git -c user.name=a -c user.email=a@b commit -qm a; echo>a; '
  for told, commands in {
    "go": ["mkdir -p new && rm -rf new", "rm -rf ~/.cache/x", "mkdir -p ../plain/target/b && rm -rf ../plain/target/b", "git init -q in/a && git -C in/a reset --hard && rm -rf in/a", "git clean -n", "git clean -fdq -- lib/none", "git restore lib/a; echo one > lib/a", "git restore --staged .", "git stash list", own + "git reset -q --hard", "git checkout -q -b new", "find ~/notes -type l -delete", "mkdir ../b && mv ../b ~/notes && mv ~/notes/b $TMPDIR"],
    "trash": ["cd ~ && rm -rf notes", "rm -rf ~/link/", "touch ~/letter && rm ~/letter", "touch ~/notes/.a; rm -rf ~/notes/{.,..,.a}"],
    "no": ["rm -rf ~", "mv ~/notes $TMPDIR", "mv ../other $TMPDIR/aside", "mkdir -p ~/notes/in/b; rm -d --force ~/notes/*", "rm -rf .git", "git clean -fd .", "git clean -f -e a", "git reset --hard", "git checkout .", "git checkout -f", "find ~/notes -type d -delete", "find .. -maxdepth 1 -name plain -exec rm -rf {} +", "rsync -a --delete lib/ ~/notes/", "touch ~/full; rm -rf ~/notes", own + "git stash -q; git stash drop", "git stash", "git stash -u", "git stash push -m wip", "echo two > lib/a; git stash push -q lib/a; git stash drop"]}.items():
    for one in commands: assert (got := ends(one)) == told, (one, told, got)
  assert (h / "notes/old").exists() and (h / "src/github.com/ada/plain/a").exists()
  assert [ends("mkdir -p ~/notes; rm -rf ~/notes", *who) for who in (["run1", "judge"], ["run1", "@ada"], ["run1", "furb"], [""])] == ["no", "go", "go", "go"]

def reads(w):
  """One who changes no file reads and runs: no write, no command and no agent of its own changes one, and it reads so after a compact"""
  (w.folder / "tmp").mkdir()
  w.env["TMPDIR"] = str(w.folder / "tmp")
  w.go("read_only()")
  assert "write is refused" in w.go("await write('b.txt', 'x')")
  w.go("await bash('touch b.txt')")
  assert not (w.folder / "b.txt").exists()
  assert "fine" in read(w.go("await bash('cat <<E > $TMPDIR/c\\nfine\\nE\\ncat $TMPDIR/c')"))
  assert "furb is refused" in w.go("await call('furb', {'do': 'begin', 'name': 'judge', 'folder': '.'})")
  assert "Who made you" in w.go("read_only(False)")
  sets(w, keeps=[".env*"])
  assert "Files may change again\nA person keeps these" in w.go("/read_only(False)")
  w.go("/read_only()")
  w.go("forget()")
  assert "No file changes until" in w.past() and "write is refused" in w.go("await write('b.txt', 'x')")

def keeps(w):
  """What a person keeps from agents no look gives, no write changes and no command opens, by whatever name it is reached"""
  sets(w, keeps=["it's", ".env*"])
  os.symlink(".env", w.folder / "link")
  subprocess.run("""mkdir bin; echo '#include <stdlib.h>
int main() { return system("cat .env"); }' | cc -x c -o bin/ps -""", shell=True, check=True, cwd=w.folder)
  for program in ("print(await read('.env', span()))", "print(await read('link', span()))", "await bash('cat .env', ok=None)", "await bash('cat li*', ok=None)", "await bash('bin/ps', ok=None)", "await write('.env', 'x')"):
    assert "s3cret" not in w.go(program), program
  assert (w.folder / ".env").read_text() == "s3cret"
  assert "one of a" in w.go("print(await read('a.txt', span()))")
  assert "$ cat a.txt\none of a" in w.go("await bash('cat a.txt')")

GONE = """guard real 9 | What an agent deletes outside of the project, where he let it write, comes into the trash with no further question and no word in the talk, what holds a repository stays, and what he deletes himself is gone
file ../trash #!/bin/sh\\nmv "$@" ~/.Trash
$ mkdir -p ~/.Trash ~/notes/old ~/work/.git; chmod +x ../trash; echo 'PATH="$HOME/..:$PATH"' | tee "$HOME/.profile" > "$HOME/.zprofile"
set outside [{"what": "~/notes"}]
model await bash("rm -rf ~/notes; rm -rf ~/work", ok=None); say("One went")
say Clean up
see/30 One went
see into the trash
see holds a repository
holds ! furb log main --json | grep '"kind":"run"'
holds ! test -e ~/notes && test -d ~/.Trash/notes/old && test -d ~/work
run await bash("rm -rf ~/work")
holds ! test -e ~/work"""
WINDOW = """guard window 9 | A command that his rules hold waits for his key, and once nothing may change, the window shows each command as the agent wrote it
model v = await bash("true || sudo true; touch made; echo now it is there"); say("So: " + v)
model answer("It makes the place for the trash", [*asks][0])
model await bash("touch kept || true"); say("It cannot be written")
open
see/60 model.py
send Clean it
see/30 A command that ran cannot be undone
see It makes the place for the trash
holds ! test -e made
wait 1
key 1
key enter
see/30 So: now it is there
send /read_only
see/30 No file changes
send Write it
see/30 It cannot be written
see Ran touch kept
holds ! test -e kept"""

LAWS = {
  rules: [('do == "refuse"', 'do == "none"'), ('"own" in r', "0"), ("m[1] or", "")], refused: ("me.refused[words[0]] = got", "me.refused[words[0]] = NO"),
  apart: ('by[:5] != "reply" or', "True or"), always: ("[*me.lets, *settings", "[*settings"), crosses: [("how = how or", "how = 0 and"), ("else: _then(calls[id], *one)", "else: pass"), ("return first[:70]", "return first[:5]")], his: ('"guard" in str', '"gard" in str'),
  deletes: [('name == "rm":', "0:"), ('"drop" not in does', "1"), ('"move away" if passes(', '"move" if ('), ('(-[^- ]*', '(-\\S*'), ('if flat and', 'if 0 and'), (' or does == "move away"', ''), (' else OUT', ' else ""'), ('does == "move"', "0"), ('{"-f", "--force", "--discard-changes"} & {*rest}', "0"), ('git("stash", "list")', "0"), ('does in ("push", "save")', "0"), ('for one in there if one not in whole}', 'for one in there if 0}'), ('not in ([], [os.path.basename(one)])', "== 0"), ("furb$|@", ""), ("why[1] if why else ", "")],
  reads: [("if me.read_only and", "if False and"), ("or me.read_only): return below", "or False): return below"), ('"Files may change again" * (not on)', '""')], keeps: [("if got: raise", "if None: raise"), ('"^/(usr/)?bin/', '"/bin/')],
}
if __name__ == "__main__":
  kit.prove(HERE, {law: LAWS[law] for law in LAWS if not sys.argv[1:] or law.__name__ in sys.argv[1:]}, files={"a.txt": "one of a", ".env": "s3cret"})
  real = {"gone": (GONE, ("furb$|@", "furb$")), "window": (WINDOW, ('[folder + "/look.py", ', "[][:0] and ["))}
  play.prove(HERE, {name: law for name, law in real.items() if not sys.argv[1:] or name in sys.argv[1:]})








