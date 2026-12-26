"""What the kit guard holds, each with its planted fault. In the folder of furb: PYTHONPATH=check uv run -q --no-project -p 3.14 python -B ../furb-guard/check.py"""
import os, pathlib, subprocess, sys
import kit, play

HERE = str(pathlib.Path(__file__).resolve().parent)
def read(text):
  """What a program gave, without its own words"""
  return text.split("#program")[-1].partition("#reply")[2].split("#turn")[0]

def sets(w, **settings): w.load("guard", (pathlib.Path(w.kits["guard"]) / "agent.py").read_text(), **settings)

def rules(w):
  """A rule refuses with its reason wherever its words stand, and what only looks like it runs"""
  sets(w, rules=[{"words": "cargo build", "do": "refuse", "why": "one builds at a time"}])
  assert "one builds at a time" in read(w.go("await bash('cd . && cargo --offline build -p x')"))
  assert "xcargo builds" in read(w.go("await bash('echo xcargo builds')"))

def waits(w):
  """A command that a rule holds waits for a person, and then gives what it gave without him"""
  assert "gone" not in read(w.go("v = await bash('true || sudo true; echo gone')\nprint('so', v)"))
  assert "sudo true" in w.asked[-1][2]
  assert "gone" in w.go('="Run it"') and "so" in w.past()

def apart(w):
  """What a program starts apart waits for a person too"""
  w.go("start(lambda: bash('true || sudo true; touch c'))")
  assert "sudo true" in w.asked[-1][2] and not (w.folder / "c").exists()

def refused(w):
  """His words come to the agent in place of the command, and nothing ran"""
  w.go("await bash('true || sudo true; touch c')")
  assert "Take the trash" in w.go('="Take the trash"')
  assert not (w.folder / "c").exists()

def always(w):
  """A yes for all of a kind holds from then on, and lets nothing ride along"""
  w.go("await bash('git push origin main', ok=None)")
  w.go('="Always run `git push *`"')
  n = len(w.asked)
  w.go("await bash('git push origin other', ok=None)")
  assert len(w.asked) == n
  w.go("await bash('git push origin other; ls', ok=None)")
  assert len(w.asked) == n + 1

def crosses(w):
  """A command that waits for his yes goes on over a compact, and the agent reads its end"""
  w.go("a = bash('true || sudo true; echo gone')")
  w.go("forget()")
  assert "gone" in w.go('="Run it"')

def his(w):
  """What a person runs himself waits for nobody, and no agent changes his rules"""
  w.go("/# @ada\nawait bash('true || sudo true; touch c')")
  assert (w.folder / "c").exists() and not w.asked
  assert "by a person alone" in w.go("await call('furb', {'do': 'set', 'name': 'kits.guard.rules', 'value': []})")

def adds(w):
  """His rules come on top of those that hold for everybody, and only one with the same words takes one away"""
  sets(w, rules=[{"words": "git push", "do": "run"}])
  w.go("await bash('git push; echo on', ok=None)")
  assert not w.asked
  w.go("await bash('true || sudo true')")
  assert w.asked

def deletes(w):
  """What goes away is judged where it really lies: the project and what is temporary go at once, a folder outside waits for his yes, and what holds projects is refused"""
  h, kit_ = w.folder / "house", pathlib.Path(w.kits["guard"])
  shop = h / "src/github.com/ada/shop"
  for one in "src/github.com/ada/shop/.git", "src/github.com/ada/shop/lib", "src/github.com/ada/other/.git", "src/github.com/ada/plain/a", "notes/old", "t/x", ".cache/x": (h / one).mkdir(parents=True)
  (h / "link").symlink_to("notes")
  (h / "furb").write_text('#!/bin/sh\necho "$3" >> $HOME/asked; cat $HOME/says\n')
  (h / "furb").chmod(0o755)
  env = {"HOME": str(h), "PATH": f"{kit_}/bin:{os.environ['PATH']}", "FURB": str(h / "furb"), "FURB_SESSION": "s", "FURB_CALL": "bash1", "FURB_TOP": str(shop), "TMPDIR": str(h / "t")}
  def ends(command, says="no"):
    (h / "asked").write_text("")
    (h / "says").write_text(says)
    got = subprocess.run(["bash", "-c", command], cwd=shop, env=env, capture_output=True, text=True)
    asked = (h / "asked").read_text()
    return ("go" if not asked else "ask" if asked.endswith("'')\n") else "no") if got.returncode == bool(asked and says != "yes") or "xargs" in command else got.stderr
  subprocess.run("git init -q; touch lib/a; git add .", shell=True, cwd=shop)
  for told, commands in {
    "go": ["mkdir -p new && rm -rf new", "rm -rf $TMPDIR/x", "rm -rf ~/.cache/x", "cd .. && rm -rf shop/lib", "mkdir -p ../plain/target/b && rm -rf ../plain/target/b", "rm -f ../plain/none", "mkdir a && mv a b", "git init -q in/a && git -C in/a reset --hard && rm -rf in/a", "git clean -n", "git clean -fdq -- lib/none", "find ~/notes -type l -delete"],
    "ask": ["rm -rf ~/notes", 'd=$HOME/notes; rm -r "$d"', "cd ~ && rm -rf notes", "rm -rf ~/link/", "echo ~/notes | xargs rm -rf", "sh -c 'rm -rf ../plain'", "mv ~/notes /tmp/never", "find ~/notes -type d -delete", "rsync -a --delete lib/ ~/notes/", "find .. -maxdepth 1 -name plain -exec rm -rf {} +; false", f"touch ../plain/{{1..30}} && rm ../plain/{{1..30}}"],
    "no": ["rm -rf ~", "rm -rf ~/src", "rm -rf ~/src/github.com", "cd / && rm -rf ~/src/github.com/ada/shop", "rm -rf ../other", "rm -rf .git", "mv ../other /tmp/never", "git clean -fd", "git clean -fd .", "git clean -f -e a", "git reset --hard"]}.items():
    for one in commands: assert ends(one) == told, (one, told, ends(one))
  assert (h / "notes/old").exists() and (h / "src/github.com/ada/plain/a").exists()
  assert ends("find ~ -maxdepth 1 -name notes -exec rm -rf {} +", "yes") == "ask" and (h / "asked").read_text().count("stands") == 1 and not (h / "notes").exists()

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
  w.go("forget()")
  assert "You change no file" in w.past() and "write is refused" in w.go("await write('b.txt', 'x')")

def keeps(w):
  """What a person keeps from agents no look gives, no write changes and no command opens, by whatever name it is reached"""
  sets(w, keeps=[".env*"])
  os.symlink(".env", w.folder / "link")
  for program in ("print(await read('.env', span()))", "print(await read('link', span()))", "await bash('cat .env', ok=None)", "await bash('cat li*', ok=None)", "await write('.env', 'x')"):
    assert "s3cret" not in w.go(program), program
  assert (w.folder / ".env").read_text() == "s3cret"
  assert "one of a" in w.go("print(await read('a.txt', span()))")
  assert "$ cat a.txt\none of a" in w.go("await bash('cat a.txt')")

MADE = """guard real 9 | An agent can be made that changes no file, and a path can be kept from all agents
file .env the secret word
do {"do": "set", "name": "kits.guard.keeps", "value": [".env"], "place": "person"}
model say(await read(".env", span()))
model await bash("cat .env; echo tried")
model say("It is shut")
say Open it
see/30 It is shut
read a person keeps .env from agents
unread the secret word
model say("He says: " + await ask(str, "Write b.txt", await start_agent("judge", first="read_only()")))
model await write("b.txt", "x")
model answer("I change no file", [*asks][0])
say Begin a judge
see/30 He says: I change no file
holds ! test -e b.txt"""
GONE = """guard real 9 | A command that would delete a folder outside of the project stands still until he says yes, also when window and daemon die, and what he refuses stays
$ mkdir -p ~/notes/old ~/plans/old ~/work/.git
model await bash("rm -rf ~/notes; echo went on", timeout=20); say("It is done")
model await bash("rm -rf ~/work; rm -rf ~/plans", ok=None); say("They stay")
say Clean up
name/30 (ask[0-9]+) [^?]{0,60}May this delete [^?]+notes
open
see/60 May this delete
kill window
kill daemon
wait 25
holds test -d ~/notes
do {"do": "answer", "name": "$1", "value": "Run it"}
see/30 It is done
holds ! test -e ~/notes
see echo went on went on
say And the plans
name/30 (ask[0-9]+) [^?]{0,60}May this delete [^?]+plans
do {"do": "answer", "name": "$2", "value": "Keep them"}
see/30 They stay
holds test -d ~/plans && test -d ~/work
see holds a repository
see says: Keep them
run await bash("rm -rf ~/plans ~/work")
holds ! test -e ~/plans && ! test -e ~/work"""
WINDOW = """guard window 9 | A command that his rules hold waits for his key, and once nothing may change, the window shows each command as the agent wrote it
model v = await bash("true || sudo true; touch made; echo now it is there"); say("So: " + v)
model await bash("touch kept || true"); say("It cannot be written")
open
see/60 model.py
type Clean it
key enter
see/30 May this run?
holds ! test -e made
wait 1
key 1
key enter
see/30 So: now it is there
type /read_only
key enter
see/30 It changes no file
type Write it
key enter
see/30 It cannot be written
see Ran touch kept
holds ! test -e kept"""

LAWS = {
  rules: ('do == "refuse"', 'do == "none"'), waits: ('if do == "run": return', 'if do != "refuse": return'), refused: ("elif got != RUN: raise", "elif got == NO: raise"),
  apart: ('by[:5] != "reply" or', "True or"), always: ("[*me.lets, *settings", "[*settings"), crosses: ("else: _then(calls[id], *one)", "else: pass"), his: ('"guard" in str', '"gard" in str'),
  adds: ('not in [r["words"]', 'in [r["words"]'), deletes: ('"" if under(top) else "ask"', '""'),
  reads: ("or me.read_only): return below", "or False): return below"), keeps: ("if got: raise", "if None: raise"),
}
if __name__ == "__main__":
  kit.prove(HERE, {law: LAWS[law] for law in LAWS if not sys.argv[1:] or law.__name__ in sys.argv[1:]}, files={"a.txt": "one of a", ".env": "s3cret"})
  real = {"gone": (GONE, ("  pause(id)", "  pass")), "guard": (MADE, ("if me.read_only and", "if False and")), "window": (WINDOW, ("3<<'guard-end'", "3<<'end'"))}
  play.prove(HERE, {name: law for name, law in real.items() if not sys.argv[1:] or name in sys.argv[1:]})
