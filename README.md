# Guard

Asks you before an agent runs a risky command. What an agent deletes outside the project goes into the trash, and you can protect files such as .env from it. After /read_only the agent changes no file at all.

<img src="window.webp" width="760" alt="A card asks whether git push may run, with the reason of the agent and the answers to press.">

It's a kit for [furb](https://github.com/uael/furb). In a session, type:

```
/install guard
```

## What it does from then on

| An agent runs | What happens |
| --- | --- |
| `git push` or `sudo` | a card asks you, with the reason. Run it once, allow it for the rest of this session, refuse it, or write what to do instead |
| `rm` in the project or in a temporary folder | deleted as usual |
| `rm` anywhere else | goes into the trash of your system, once you let agents write there |
| `rm` on your home or a folder with a git repository in it, `mv` of one to a temporary place, or of your home or a folder right in it | refused |
| `git reset --hard`, `git checkout .`, `git clean -fd`, `git stash` with no file named and the like | refused while there are uncommitted changes, unless that is in a temporary folder: they may be somebody else's |

Your own commands are never held.

## What you can add

Open `/config` and look for `Guard`:

| Setting | What it does |
| --- | --- |
| Rules for commands | run, ask or refuse, by the words of a command, such as `npm publish`. The first that fits counts |
| Protected files | no agent opens or changes these, such as `.env*` or `~/.ssh` |
| Folders open to writing | commands write only in the project and in these folders |

`/read_only` keeps the agent from changing any file, as for a review. `/read_only no` ends that.

## Limits

- It catches mistakes, not a program that deletes files by itself, such as a Python script. The network isn't watched.
- Protected files, folders open to writing and `/read_only` need macOS. Elsewhere no command runs while one is on.
- The trash needs the program `trash` or `gio`. Without one, the agent asks you.


