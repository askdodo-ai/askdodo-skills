# Askdodo Skills

Agent skills for choosing Askdodo models, checking costs and privacy, migrating existing integrations, and building text, image, video and audio workflows. Each skill is independently installable and contains its own API references and execution boundaries.

These are instructions for your agent. They do not install an Askdodo SDK, provision an account, or make API requests by themselves.

## Connect Codex or Claude Code

You need the client installed and signed in, a local clone of this repository, and Node.js/npm if using the optional [Skills CLI](https://github.com/vercel-labs/skills). No Askdodo SDK, MCP server or API key is needed to install or discover these skills. Client authentication is separate from Askdodo authentication.

Prepare the source path once, starting in this repository's root. Replace the destination with your actual project:

```sh
ASKDODO_SKILLS_SOURCE="$PWD"
cd /absolute/path/to/your-project
npx skills add "$ASKDODO_SKILLS_SOURCE" --list
```

Alternatively, from the destination project set `ASKDODO_SKILLS_SOURCE` to your clone's absolute path, for example `ASKDODO_SKILLS_SOURCE="$HOME/src/askdodo-skills"`. Discovery should list all 13 skills. Choose **one** installation block below; each installs only `askdodo-video-cost`. To install the whole pack instead, replace `--skill askdodo-video-cost` with `--skill '*'` (keep the quotes).

**Codex only:**

```sh
npx skills add "$ASKDODO_SKILLS_SOURCE" --skill askdodo-video-cost -a codex
```

**Claude Code only:**

```sh
npx skills add "$ASKDODO_SKILLS_SOURCE" --skill askdodo-video-cost -a claude-code
```

**Both clients:**

```sh
npx skills add "$ASKDODO_SKILLS_SOURCE" --skill askdodo-video-cost -a codex claude-code
```

Review destination and overwrite prompts before confirming. `codex` and `claude-code` are **Skills CLI target IDs**, not interchangeable client command names. The CLI may download its npm package; set `DISABLE_TELEMETRY=1` before `npx` to opt out of its telemetry.

### Project or personal installation

| Client | Skills CLI target | Project discovery directory | Personal discovery directory |
| --- | --- | --- | --- |
| Codex | `-a codex` | `<your-project>/.agents/skills/` | `~/.agents/skills/` |
| Claude Code | `-a claude-code` | `<your-project>/.claude/skills/` | `~/.claude/skills/` |

These are the default paths. Claude Code's personal path can change with `CLAUDE_CONFIG_DIR`. Project scope is the default; add `--global` deliberately to install for your user across projects, for example:

```sh
npx skills add "$ASKDODO_SKILLS_SOURCE" --skill askdodo-video-cost -a codex claude-code --global
npx skills list -a codex claude-code --global
```

When installing for both clients in the CLI's symlink mode, files live in `.agents/skills/<name>/`, with a `.claude/skills/<name>` link to them. The clients share those files. A Claude Code-only copy lives directly in `.claude/skills/<name>/`; `--copy` also requests separate client copies. The CLI copies local-source content into the installation, so source-checkout edits alone do not refresh it. Inspect the installation mode, summary and actual paths, especially before removing shared files.

For manual setup without npm, copy one **complete** `skills/askdodo-…` directory to the relevant discovery directory in the table. Preserve `SKILL.md`, `references/` and `scripts/` where present. Back up existing customizations before replacing a folder. Cloning this repository alone does not put its `skills/` directory on either client's discovery path.

### Open the destination project and verify

Check the installed files from the same destination project:

```sh
npx skills list -a codex
npx skills list -a claude-code
ls -ld .agents/skills/askdodo-video-cost .claude/skills/askdodo-video-cost
```

The `ls` example assumes both clients were installed in default symlink mode. CLI listing confirms files and links, not that a running client has loaded the instructions.

For **Codex**, run `codex` from that project, or select that project in the app/IDE. In the CLI, use `/skills` or type `$` to find `askdodo-video-cost`. Repository discovery scans `.agents/skills` from the working directory up to the repository root, and follows skill symlinks. Restart Codex if a new skill does not appear. See [Codex skill discovery and invocation](https://developers.openai.com/codex/skills/).

For **Claude Code**, run `claude` from that project. Type `/` and look for `askdodo-video-cost`, then select it or type `/askdodo-video-cost`. Project skills load from `.claude/skills`; complete skill folders can be symlinks. Restart if newly installed skills do not appear. See [Claude Code skills](https://code.claude.com/docs/en/skills).

Verified with Skills CLI **1.7.4**: local discovery, single-skill and full-pack project file installation, both-client coexistence, reinstalling changed local sources, and removal in temporary directories. Client versions were read only: Codex CLI **0.146.0**, Claude Code **2.1.340**. Client loading and model responses were not exercised; no model request or paid generation was sent. Check `npx skills --help` and your client version if behavior differs.

## Skills

| Skill | Use it for |
| --- | --- |
| [askdodo-overview](skills/askdodo-overview/SKILL.md) | First connections and API workflow planning |
| [askdodo-chat](skills/askdodo-chat/SKILL.md) | Text requests, streaming and supported chat features |
| [askdodo-choose-model](skills/askdodo-choose-model/SKILL.md) | Model selection against task and capability requirements |
| [askdodo-compare-prices](skills/askdodo-compare-prices/SKILL.md) | Comparisons with matching operations and billing units |
| [askdodo-privacy](skills/askdodo-privacy/SKILL.md) | Exact-route privacy labels and their limits |
| [askdodo-video-cost](skills/askdodo-video-cost/SKILL.md) | Video tiers, references and budget estimates |
| [askdodo-image-generation](skills/askdodo-image-generation/SKILL.md) | Text-to-image API workflows |
| [askdodo-image-editing](skills/askdodo-image-editing/SKILL.md) | Image editing inputs and result handling |
| [askdodo-video-generation](skills/askdodo-video-generation/SKILL.md) | Video submission, polling and delivery |
| [askdodo-audio](skills/askdodo-audio/SKILL.md) | Speech, transcription and audio API integration |
| [askdodo-migrate-openrouter](skills/askdodo-migrate-openrouter/SKILL.md) | Existing OpenRouter integrations |
| [askdodo-migrate-venice](skills/askdodo-migrate-venice/SKILL.md) | Existing Venice chat and media integrations |
| [askdodo-troubleshooting](skills/askdodo-troubleshooting/SKILL.md) | Errors, uncertain submissions and recovery |

## Try a task

Use the syntax for your client. These prompts request a public catalog estimate, without generation.

**Codex prompt** (enter inside Codex, not your shell):

```text
$askdodo-video-cost Compare Seedance 2.5 and 2.5 Flash at 5 and 10 seconds:
text-to-video, 720p, 16:9, audio on, no references, one clip per configuration.
State exact IDs, billing units, source and lookup date. Do not generate.
```

**Claude Code prompt** (enter inside Claude Code):

```text
/askdodo-video-cost Compare Seedance 2.5 and 2.5 Flash at 5 and 10 seconds:
text-to-video, 720p, 16:9, audio on, no references, one clip per configuration.
State exact IDs, billing units, source and lookup date. Do not generate.
```

You can also describe the task naturally, for example: “Use askdodo-choose-model to find a text model with function tools. Check the current public catalog and explain the tradeoffs. Do not generate.” Skill selection depends on the client; mention its name explicitly when you want a particular workflow.

Public discovery can be checked independently without a key:

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=all'
```

Expect a JSON object with a `data` array. Availability and prices can change; a successful catalog lookup does not verify your key, account access, balance or generation quality.

## Run the read-only helpers

Four standalone helpers use Python 3's standard library and HTTPS access to the public catalog. No API key, third-party Python package or generation request is needed:

| Helper | Purpose |
| --- | --- |
| [choose_model.py](skills/askdodo-choose-model/scripts/choose_model.py) | Filter text models by required capabilities and limits |
| [compare_prices.py](skills/askdodo-compare-prices/scripts/compare_prices.py) | Estimate uncached text input/output workload costs |
| [inspect_privacy.py](skills/askdodo-privacy/scripts/inspect_privacy.py) | Inspect exact text-route privacy fields |
| [video_cost.py](skills/askdodo-video-cost/scripts/video_cost.py) | Compare exact published text-to-video duration tiers |

Run this directly from the repository root:

```sh
python3 skills/askdodo-video-cost/scripts/video_cost.py \
  --model seedance-2-5-u --model seedance-2-5-flash-u \
  --seconds 5 --seconds 10 --resolution 720p \
  --aspect-ratio 16:9 --audio true --clips 1
```

The output includes lookup time, source, USD and Credits for each independent configuration. On 2026-12-25, the published 5s/10s tiers were USD 1.35/2.69 for standard and USD 0.89/1.76 for Flash. The helper uses the exact tier, with no references or extra services; it does not double a 5s price to estimate 10s. Missing or incompatible rows return `quote_required` rather than an invented total. Estimates do not lock future prices. Use `--help` on each script for its inputs.

## Update or remove

Update the source checkout through your normal Git workflow. If it has a configured upstream, `git pull --ff-only` updates without a merge commit. Review the changed instructions, then rerun the original local-path `skills add` command from the destination project, with the same skill names, targets and scope. This replaces the installed copy; local-source changes do not automatically propagate, and `skills update` should not be assumed to refresh this checkout. For manual copies, copy the reviewed complete folder again.

To roll back, reinstall from a clean source checkout at the previously reviewed commit. Record the installed source commit when reproducibility matters; preserve local changes before switching revisions.

To remove one skill from **all clients in this project**, run this from the destination project and review the prompt:

```sh
npx skills remove askdodo-video-cost
npx skills list -a codex claude-code
```

Omitting `-a` removes that named skill's client links and shared files. Repeat with the other installed names in the table to remove the pack. Avoid `--all`, which also removes unrelated skills. Match the original scope: add `--global` only for a personal installation.

To stop using it in **Claude Code only**, keep the shared Codex files and remove Claude Code's link:

```sh
npx skills remove askdodo-video-cost -a claude-code
```

Codex reads the shared `.agents/skills` directory directly. In CLI 1.7.4, `remove ... -a codex` can leave the shared directory when other detected clients use it, so Codex may still discover it even after a success message. To hide it only from Codex while retaining Claude Code's shared installation, use [Codex's skill-disable configuration](https://developers.openai.com/codex/skills/#enable-or-disable-local-codex-skills). Do not delete the shared directory to accomplish that. A two-target removal can also retain shared files for other detected clients; inspect the remaining paths and client pickers.

For manual copies, remove only the exact skill directory you installed. If it is a symlink, remove the link without following or deleting its shared target. Reload or restart the clients and verify that the skill disappeared. Removal does not revoke API keys, remove application configuration, cancel accepted jobs or refund usage.

## If the skill does not appear

- Confirm you installed from the destination project and opened that same project in the client. A project installation in the skills checkout does not apply to another repository.
- Run `npx skills list -a codex` or `npx skills list -a claude-code`; use `--global` to inspect a personal installation. Check the target ID and scope against the commands above.
- Check that `<discovery-directory>/askdodo-video-cost/SKILL.md` is readable and any symlink resolves. Copying just `SKILL.md` loses supporting files; rerun installation to repair incomplete folders.
- Use Codex's `$` picker or Claude Code's `/` menu, then restart the client. Check for duplicate names in project and personal directories and for client settings that disable the skill. Consult the linked client documentation for managed-policy restrictions.
- If npm cannot run the Skills CLI, check Node.js/npm and `npx skills --help`, or use manual installation. A missing skill is not fixed by adding an Askdodo key or configuring MCP.

## Credentials and execution

Public model catalogs need no API key and do not generate content. Authenticated inference can spend account Credits; installing a skill, checking a price or asking for code does not authorize a paid trial. The agent should follow the user's task authorization, check current prices and key spending controls, and report which checks actually ran. Unknown outcomes require inspecting existing jobs and Usage before any new submission.

Keep `ASKDODO_API_KEY` in server-side environment variables or your existing secret manager. Never paste a key into an agent prompt, commit it, expose it in browser code, or include it in screenshots and diagnostic logs. Migration requires a separate Askdodo credential; credentials and balances from other providers do not transfer. Skill installation does not grant the agent permission to upload private material, change account limits, publish work or alter unrelated configuration.

## Official references

- [Askdodo API overview and operation contracts](https://askdodo.com/askdodo-api/overview/)
- [Public capability and price catalog](https://gateway.askdodo.com/v1/api-models?type=all)
- [SDK-compatible model list](https://gateway.askdodo.com/api/v1/models?type=all)
- [Migrate from OpenRouter](https://askdodo.com/askdodo-api/guides/migrate-from-openrouter/)
- [Migrate from Venice](https://askdodo.com/askdodo-api/guides/migrate-from-venice/)

Repository licensing has not yet been specified. Do not assume a license from the CLI, linked services or upstream examples.
