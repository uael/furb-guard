# Guard, a kit of [furb](https://github.com/uael/furb2)

You have a say in what agents do on your machine.

To begin, type `/install uael/furb-guard`.

| You want | Do |
|---|---|
| a yes before a folder outside of the project is deleted or moved away, and before `git push` and `sudo` | nothing: the question names the folder, and the agent goes on with your answer. Your home, what holds a repository and all open changes of one are never thrown away |
| a rule of your own | `/config`, Guard, Rules for commands: words, `run`, `ask` or `refuse`, and why. The first that fits counts |
| files that no agent opens | Protected files there, such as `.env*` or `~/.ssh` |
| commands that write in some folders alone | Folders open to writing there |
| an agent that changes no file | `/read_only`, or `read_only()` in the first program of one that an agent begins |

macOS holds each command to the last three, by whatever name it reaches a file. On another system no command runs then. What you run yourself waits for nobody. A question stops a mistake, and not a program that deletes by itself, as in Python. The network is held by nothing.
