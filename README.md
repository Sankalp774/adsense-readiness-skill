# AdSense Readiness

![adsense-readiness-skill project poster](docs/artwork/project-poster.png)

A reusable skill that helps coding agents audit a website, implement improvements, and verify readiness for Google AdSense review. It covers low-value content, original research, working tools, trust and privacy pages, consent, navigation, mobile usability, crawlability, and ad configuration.

A skill is a folder of instructions your coding agent can read when you ask for this work. It does not need your Google password, API keys, or an `.env` file. Google makes the approval decision; this project cannot guarantee approval.

## Get the files

Download the latest release ZIP from [Releases](https://github.com/Sankalp774/adsense-readiness-skill/releases), extract it, and open a terminal in the extracted folder. Or clone the repository:

```sh
git clone https://github.com/Sankalp774/adsense-readiness-skill.git
cd adsense-readiness-skill
```

## Claude Code and Codex

The installer needs Python 3.10 or newer, with no extra packages. On Windows, use `py -3` instead of `python3` if needed. Install for the website you want to improve, replacing the example path with its actual folder:

```sh
# Claude Code
python3 scripts/install.py --agent claude-code --project "/path/to/your/website"

# Codex
python3 scripts/install.py --agent codex --project "/path/to/your/website"
```

For all your projects, use `--user` in place of `--project` and its path. The installer prints its destination, copies only the skill files, and refuses to overwrite an existing installation. To update, back up and remove only the printed `adsense-readiness` folder, then reinstall.

Open your website project in the agent and run:

| Agent | Example request |
| --- | --- |
| Claude Code | `/adsense-readiness Audit this website and implement the improvements needed for AdSense review.` |
| Codex | `Use $adsense-readiness to audit this website, implement the applicable improvements, and verify readiness for AdSense review.` |

Add your public URL and exact rejection message if available. The agent can begin with the repository even without Search Console access. If the skill does not appear, start a new session or restart the agent.

Manual installation also works: copy `SKILL.md`, `references/`, `agents/`, `prompts/`, and `LICENSE` into a folder named `adsense-readiness` inside the appropriate directory:

| Agent | This website only | All projects |
| --- | --- | --- |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| Codex | `.agents/skills/` | `~/.agents/skills/` |

These locations and invocation methods follow the [Claude Code skill documentation](https://code.claude.com/docs/en/skills) and [Codex skill documentation](https://learn.chatgpt.com/docs/build-skills). `agents/openai.yaml` is optional Codex display metadata; it contains no credentials, hooks, or runtime agent configuration.

## Grok Build and other coding agents

Open [the complete portable prompt](prompts/adsense-readiness.md), copy the entire file, and paste it into the coding agent working on your website. Alternatively, upload that single file and ask the agent to apply it. It includes the full workflow, framework, and source links; no companion files or native skill loader are needed.

This is the fallback for Grok Build, Cursor, Copilot, Gemini, and other agents when native skill support is unavailable or uncertain. Actual browsing, editing, testing, and deployment depend on the tools available in that agent. Native installation has been packaged for Claude Code and Codex; the other agents use the portable prompt.

## What to expect

The agent inventories pages, prioritizes problems, and implements applicable improvements in your existing stack. It should produce:

- `adsense-audit.csv` with page findings and dispositions.
- `adsense-readiness.md` with changes, test evidence, remaining blockers, and readiness status.
- A practical content and maintenance backlog.

These are outputs in your website project, not files this repository already contains. Missing facts or account access must be reported honestly. The workflow does not invent research, traffic, author credentials, contact details, or publisher IDs. Deployment, outreach, and account submission follow the permissions you actually grant.

## Checks and maintenance

```sh
python3 scripts/release.py --check
python3 -m unittest discover -s tests -v
```

The checks cover package integrity, relative links, portable-prompt freshness, common secret patterns, private paths, safe installation, and release contents. They do not prove AdSense approval or certify legal compliance. Installation and prompt packaging are tested locally; end-to-end execution inside each commercial agent is not claimed.

After editing the skill or references, regenerate the portable prompt with `python3 scripts/release.py --build-prompt`. Build the distributable ZIP with `python3 scripts/release.py --archive`; it uses an explicit file list and includes installation scripts, tests, and documentation. No Python dependencies are downloaded by these commands.

Official policy links and the verification date are in [sources](references/sources.md). Recheck applicable policies before using the guidance. No article, word, traffic, or waiting-period quota guarantees approval.

MIT licensed. Independent community project; not affiliated with Google or the agent vendors.
