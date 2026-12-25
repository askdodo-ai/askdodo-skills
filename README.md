# Askdodo Skills

Agent skills for choosing Askdodo models, checking costs and privacy, migrating existing integrations, and building text, image, video and audio workflows. Each skill is independently installable and contains its own API references and execution boundaries.

These are instructions for your agent. They do not install an Askdodo SDK, provision an account, or make API requests by themselves.

## Install from a local clone

Requirements: a local checkout of this repository, an agent that supports skills, and Node.js/npm for the optional [Skills CLI](https://github.com/vercel-labs/skills). The commands below use Codex as the target agent. The CLI may download its own npm package; installing these instructions does not require an Askdodo API key.

From the checkout root, discover the skills without installing anything:

```sh
npx skills add . --list
```

Install into the project where you want to use them. Keep the absolute source path before changing directories; replace the destination with your actual project:

```sh
# Run this line from the askdodo-skills checkout root.
ASKDODO_SKILLS_SOURCE="$PWD"
cd /absolute/path/to/your-project

# Install one skill for Codex in this project.
npx skills add "$ASKDODO_SKILLS_SOURCE" --skill askdodo-chat -a codex

# Or install all 13 skills for Codex in this project.
npx skills add "$ASKDODO_SKILLS_SOURCE" --skill '*' -a codex

# Inspect the resulting project installation.
npx skills list -a codex
```

Review the CLI's destination and overwrite prompts. These commands use project scope; `--global` is a separate, deliberate choice. For another supported agent, select its CLI identifier instead of `codex`. Reload your agent session if the new skills do not appear.

For manual installation, copy one complete `skills/askdodo-…` folder into the skill directory documented by your agent. Preserve its `SKILL.md` and any references. Do not overwrite an existing local customization without retaining a copy.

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

Invoke the installed skill by name in an agent that supports `$skill-name`, or describe the task naturally:

```text
Use $askdodo-choose-model to find a text model with function tools.
Check the current public catalog and explain the tradeoffs. Do not generate.

Use $askdodo-video-cost to compare Seedance 2.5 and 2.5 Flash at 5 and 10
seconds: text-to-video, 720p, 16:9, audio on, no references, one clip per
configuration. State exact IDs, billing units, source and lookup date.

Use $askdodo-migrate-openrouter to adapt this project's chat client.
Preserve rollback settings and use public discovery only for verification.
```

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

Update the source checkout through your normal Git workflow. If it has a configured upstream, `git pull --ff-only` updates without creating a merge commit. Review the changed skill instructions, then rerun the same local-path `skills add` command from the destination project. Do not assume CLI update tracking refreshes a local source automatically. For manual copies, copy the reviewed skill folder again.

To roll back, use a clean source checkout at your previously reviewed commit and reinstall the same skill from that path. Keep the commit you installed if reproducibility matters; review local edits before changing a checkout's revision.

Remove a project installation from that destination project:

```sh
npx skills remove askdodo-chat -a codex
```

Repeat with the other installed names to remove the pack. Match the original scope: add `--global` only if you deliberately installed globally. For a manual copy, remove only the folder you installed. Removing a skill does not revoke API keys, remove application configuration, cancel accepted jobs or refund usage.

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
