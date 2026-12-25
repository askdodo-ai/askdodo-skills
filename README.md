# Askdodo Skills

![Original Askdodo Skills package icon](assets/askdodo-skills.svg)

**Go from an Askdodo task to a model choice, a budget and a verified deliverable.** Start with a public price check, connect an existing integration, or plan a product photo set and explainer video.

[Start with the public guide](docs/skills.md) · [Browse skills](#skills) · [Client plugins](docs/install.md) · [Optional OAuth MCP](docs/mcp.md) · [MIT license](LICENSE)

Agent skills for choosing Askdodo models, checking costs and privacy, migrating existing integrations, and building text, image, video and audio workflows. Each skill is independently installable and contains its own API references and execution boundaries.

These are instructions for your agent. They do not install an Askdodo SDK, provision an account, or make API requests by themselves.

## Install from GitHub

With Node.js/npm and your agent client installed, run from your destination project:

```sh
npx skills add fabledodo/askdodo-skills --list
npx skills add fabledodo/askdodo-skills --skill askdodo-video-cost -a codex claude-code
```

Install all 34 skills for both clients:

```sh
npx skills add fabledodo/askdodo-skills --skill '*' -a codex claude-code
```

Choose one target (`-a codex`, `-a claude-code` or `-a cursor`) if you use a single client. To install the complete pack, replace `--skill askdodo-video-cost` with `--skill '*'`. Review destination and overwrite prompts. `npx` may download the Skills CLI package; use `DISABLE_TELEMETRY=1` before `npx` to opt out of its telemetry. Pin a reviewed source commit for reproducible installations. No Askdodo account, API key or MCP connection is needed to install skills or inspect public prices.

For the Claude Code plugin, enter inside Claude Code:

```text
/plugin marketplace add fabledodo/askdodo-skills
/plugin install askdodo@askdodo-skills
```

Plugin skills use the namespace `/askdodo:askdodo-video-cost`; direct skill installs use `/askdodo-video-cost`. Choose one distribution method to avoid duplicate skills. See [Codex and Cursor plugin installation](docs/install.md) and [the standalone guide](docs/skills.md).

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

## Skills

<!-- skill-count: 34 -->

Each skill is independently installable. Companion links are optional navigation; current official documentation and REST provide fallbacks. [Machine-readable inventory](skills.json).

### Connect and understand the API

| Skill | Use it for |
| --- | --- |
| [askdodo-overview](skills/askdodo-overview/SKILL.md) | First connection and operation planning |
| [askdodo-auth](skills/askdodo-auth/SKILL.md) | Request authentication and credential handling |
| [askdodo-api-keys](skills/askdodo-api-keys/SKILL.md) | Key setup, rotation and spending controls |
| [askdodo-models](skills/askdodo-models/SKILL.md) | Exact public model and configuration discovery |
| [askdodo-responses](skills/askdodo-responses/SKILL.md) | Responses route compatibility and supported operations |
| [askdodo-chat](skills/askdodo-chat/SKILL.md) | Chat requests, streaming and tools |
| [askdodo-embeddings](skills/askdodo-embeddings/SKILL.md) | Embedding inputs, batching and retrieval |
| [askdodo-decisions](skills/askdodo-decisions/SKILL.md) | Structured decision requests |
| [askdodo-web-search](skills/askdodo-web-search/SKILL.md) | Supported search and retrieval features |
| [askdodo-billing](skills/askdodo-billing/SKILL.md) | Estimates, reservations, charges and refunds |
| [askdodo-mcp](skills/askdodo-mcp/SKILL.md) | Optional OAuth MCP connection and tool discovery |

### Choose, budget and troubleshoot

| Skill | Use it for |
| --- | --- |
| [askdodo-choose-model](skills/askdodo-choose-model/SKILL.md) | Capability-based model selection |
| [askdodo-text-routing](skills/askdodo-text-routing/SKILL.md) | Route a text workload across suitable models |
| [askdodo-compare-prices](skills/askdodo-compare-prices/SKILL.md) | Compare matching billing units and workloads |
| [askdodo-privacy](skills/askdodo-privacy/SKILL.md) | Exact-route privacy fields and limitations |
| [askdodo-video-cost](skills/askdodo-video-cost/SKILL.md) | Exact published video duration tiers |
| [askdodo-video-budget](skills/askdodo-video-budget/SKILL.md) | Multi-shot video budgets and retry reserves |
| [askdodo-troubleshooting](skills/askdodo-troubleshooting/SKILL.md) | Errors, uncertain submissions and recovery |
| [askdodo-migrate-openrouter](skills/askdodo-migrate-openrouter/SKILL.md) | Migrate an existing OpenRouter integration |
| [askdodo-migrate-venice](skills/askdodo-migrate-venice/SKILL.md) | Migrate an existing Venice integration |

### Use media APIs

| Skill | Use it for |
| --- | --- |
| [askdodo-image-generation](skills/askdodo-image-generation/SKILL.md) | Text-to-image requests and output handling |
| [askdodo-image-editing](skills/askdodo-image-editing/SKILL.md) | Image editing inputs and result recovery |
| [askdodo-video-generation](skills/askdodo-video-generation/SKILL.md) | Submit, poll and retrieve video |
| [askdodo-audio](skills/askdodo-audio/SKILL.md) | Audio API integration and capability routing |
| [askdodo-audio-speech](skills/askdodo-audio-speech/SKILL.md) | Text-to-speech voices, formats and billing |
| [askdodo-audio-transcription](skills/askdodo-audio-transcription/SKILL.md) | Transcription, timestamps and subtitles |
| [askdodo-audio-generation](skills/askdodo-audio-generation/SKILL.md) | Supported audio generation operations |
| [askdodo-voice-design](skills/askdodo-voice-design/SKILL.md) | Supported voice design and consent boundaries |

### Deliver creative work

| Skill | Use it for |
| --- | --- |
| [askdodo-create-image](skills/askdodo-create-image/SKILL.md) | Brief, generate, revise and export an image |
| [askdodo-create-video](skills/askdodo-create-video/SKILL.md) | Deliver a video from a brief and shot plan |
| [askdodo-create-audio](skills/askdodo-create-audio/SKILL.md) | Deliver audio against a script and timing brief |
| [askdodo-product-photoshoot](skills/askdodo-product-photoshoot/SKILL.md) | Create a consistent product image set |
| [askdodo-social-covers](skills/askdodo-social-covers/SKILL.md) | Deliver platform cover variants |
| [askdodo-explainer-video](skills/askdodo-explainer-video/SKILL.md) | Plan and assemble an explainer with narration and captions |

## Local installation details

<details>
<summary>Local source paths, personal scope, manual copies and client verification</summary>

## Install from a local checkout

You need the client installed and signed in, a local clone of this repository, and Node.js/npm if using the optional [Skills CLI](https://github.com/vercel-labs/skills). No Askdodo SDK, MCP server or API key is needed to install or discover these skills. Client authentication is separate from Askdodo authentication.

Prepare the source path once, starting in this repository's root. Replace the destination with your actual project:

```sh
ASKDODO_SKILLS_SOURCE="$PWD"
cd /absolute/path/to/your-project
npx skills add "$ASKDODO_SKILLS_SOURCE" --list
```

Alternatively, from the destination project set `ASKDODO_SKILLS_SOURCE` to your clone's absolute path, for example `ASKDODO_SKILLS_SOURCE="$HOME/src/askdodo-skills"`. Discovery should list all skills in the [generated inventory](skills.json). Choose **one** installation block below; each installs only `askdodo-video-cost`. To install the whole pack instead, replace `--skill askdodo-video-cost` with `--skill '*'` (keep the quotes).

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

Verified with Skills CLI **1.7.4**: local discovery, single-skill and full-pack project file installation, both-client coexistence, reinstalling changed local sources, and removal in temporary directories. Separately, Codex CLI **0.146.0** and Claude Code **2.1.340** successfully registered the repository marketplace and installed version 0.1.0 in isolated temporary client homes. Codex listed it as enabled; Claude reported all **34 skills** with zero hooks and MCP servers. No model response, OAuth account connection or paid generation was exercised. See [plugin validation scope](docs/install.md#validation-scope). Check `npx skills --help` and your client version if behavior differs.

</details>

## Run the read-only helpers

Eight standalone helpers use Python 3's standard library. Most read the public HTTPS catalog; the project budget helper combines local line items. No API key, third-party Python package or generation request is needed:

| Helper | Purpose |
| --- | --- |
| [choose_model.py](skills/askdodo-choose-model/scripts/choose_model.py) | Filter text models by required capabilities and limits |
| [compare_prices.py](skills/askdodo-compare-prices/scripts/compare_prices.py) | Estimate uncached text input/output workload costs |
| [inspect_privacy.py](skills/askdodo-privacy/scripts/inspect_privacy.py) | Inspect exact text-route privacy fields |
| [video_cost.py](skills/askdodo-video-cost/scripts/video_cost.py) | Compare exact published text-to-video duration tiers |
| [route_text.py](skills/askdodo-text-routing/scripts/route_text.py) | Rank eligible text routes against a workload and budget |
| [image_cost.py](skills/askdodo-image-generation/scripts/image_cost.py) | Quote model-specific image size, inputs and output counts |
| [audio_cost.py](skills/askdodo-audio/scripts/audio_cost.py) | Quote supported audio billing units and quantities |
| [project_budget.py](skills/askdodo-video-budget/scripts/project_budget.py) | Combine video project line items, overhead and retry reserve |

Run this directly from the repository root:

```sh
python3 skills/askdodo-video-cost/scripts/video_cost.py \
  --model seedance-2-5-u --model seedance-2-5-flash-u \
  --seconds 5 --seconds 10 --resolution 720p \
  --aspect-ratio 16:9 --audio true --clips 1
```

Run additional public estimates without credentials:

```sh
python3 skills/askdodo-text-routing/scripts/route_text.py --tools --input-tokens 1000 --output-tokens 500 --requests 20 --budget-usd 1 --limit 3
python3 skills/askdodo-image-generation/scripts/image_cost.py --model chroma-u-p --capability t2i --size 1K --jobs 3
python3 skills/askdodo-audio/scripts/audio_cost.py --model chatterbox-hd --characters 1000
python3 skills/askdodo-video-budget/scripts/project_budget.py --help
```

The video output includes lookup time, source, USD and Credits for each independent configuration. On 2026-12-25, the published 5s/10s tiers were USD 1.35/2.69 for standard and USD 0.89/1.76 for Flash. The helper uses the exact tier, with no references or extra services; it does not double a 5s price to estimate 10s. Missing or incompatible rows return `quote_required` rather than an invented total. Estimates do not lock future prices. Use `--help` on each script for its inputs.

## Update or remove

For GitHub-source Skills CLI installs, inspect `npx skills check` and review upstream changes before `npx skills update`; retain the original source, target and scope. For plugin installs, follow the matching client update/removal steps in [the installation guide](docs/install.md). The following local-checkout guidance and shared-file safeguards remain applicable.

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

This repository is licensed under [MIT](LICENSE). It is maintained by fabledodo and does not claim an official relationship with Askdodo, OpenAI, Anthropic or Cursor. The icon is an original package identifier. API access and upstream services retain their own terms.
