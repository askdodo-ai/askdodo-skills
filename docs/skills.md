# Use Askdodo Skills with your agent

Askdodo Skills helps an agent choose exact models, compare current costs and privacy fields, integrate APIs, and deliver image, video and audio projects. It is a collection of instructions and read-only helpers maintained in [askdodo-ai/askdodo-skills](https://github.com/askdodo-ai/askdodo-skills), licensed under MIT. Installing it does not create an Askdodo account, configure an inference backend or authorize paid requests.

## Start without a key

With your agent client and Node.js/npm installed, run in your destination project:

```sh
npx skills add askdodo-ai/askdodo-skills --list
npx skills add askdodo-ai/askdodo-skills --skill askdodo-video-cost -a codex claude-code
```

Choose just `-a codex`, `-a claude-code` or `-a cursor` if appropriate. Review the installation prompts. To install all skills, use `--skill '*'`. For plugin packages and manual installation, see the [client installation guide](install.md).

Inside Codex, enter:

```text
$askdodo-video-cost I have USD 20. Compare 10-second Seedance 2.5 Flash clips:
text-to-video, 720p, 16:9, audio on, no references. Look up the current exact ID,
price tier and billing conditions, then estimate how many whole clips fit.
State the source and lookup date. Do not generate anything.
```

For a direct Claude Code skill installation, use `/askdodo-video-cost`; for the Claude plugin, use `/askdodo:askdodo-video-cost` instead. A public catalog check needs no Askdodo credential.

As a dated example, the 2026-12-25 public no-reference tier was USD 1.76 per 10-second Flash clip: 11 whole clips cost USD 19.36. This is an estimate for those exact conditions, not a guaranteed present price or an all-inclusive production budget. References, other models, narration, retries and composition can change the quote. Ask the agent to refresh prices before a spending decision.

## Choose a task

| Your goal | Start with |
| --- | --- |
| Connect an existing app | `askdodo-overview`, `askdodo-auth`, `askdodo-api-keys` |
| Select a text model | `askdodo-choose-model`, `askdodo-text-routing`, `askdodo-privacy` |
| Understand protocols and tools | `askdodo-chat`, `askdodo-responses`, `askdodo-web-search` |
| Build retrieval or classification | `askdodo-embeddings`, `askdodo-decisions` |
| Forecast usage and recover errors | `askdodo-compare-prices`, `askdodo-billing`, `askdodo-troubleshooting` |
| Deliver product photos or social covers | `askdodo-product-photoshoot`, `askdodo-social-covers` |
| Plan and deliver a multi-shot video | `askdodo-video-budget`, `askdodo-create-video`, `askdodo-explainer-video` |
| Deliver speech, transcription or audio | `askdodo-audio`, `askdodo-audio-speech`, `askdodo-audio-transcription`, `askdodo-create-audio` |
| Move from another provider | `askdodo-migrate-openrouter`, `askdodo-migrate-venice` |
| Connect remote tools through OAuth | `askdodo-mcp` and the [optional MCP guide](mcp.md) |

See the complete [skill navigation](../README.md#skills) and [machine-readable inventory](../skills.json). Every skill can be installed independently; companion links are optional. If one is absent, the current skill can use official documentation and REST guidance directly.

## From brief to deliverable

Describe the intended output, available source material, dimensions, duration, quality criteria and budget. Ask the agent to verify exact model IDs and operation-specific input constraints, quote the applicable tier, and show a plan before spending. For example:

```text
Use askdodo-product-photoshoot to plan four product images from my uploaded
photo: white background, lifestyle, detail and portrait. Preserve the product's
shape, colors, label and logo. Propose a model and exact costs first. Wait for
my approval before uploading the photo to Askdodo or generating images.
```

For a video, include shot lengths, reference requirements, narration/subtitle language and retry reserve. A task is complete when the requested files are available, verified against the brief and accompanied by relevant source/model/cost evidence. After a timeout, ask the agent to inspect an existing task rather than submit duplicates.

## Credentials, privacy and costs

Keep API keys in server-side environment variables or your secret manager. Do not put them into prompts, browser code, screenshots, source control or logs. Public model metadata does not prove your account can call a route. Privacy labels are route-specific published claims with limits; inspect the actual selected route before sending sensitive inputs.

Optional MCP uses browser OAuth rather than an API key. Connecting an account, reading its balance and generating paid content are different actions; authorize only the actions you need. Check current spending limits and account Credits. Installing a skill or requesting example code does not grant paid-operation permission.

## Maintain your installation

Record the reviewed source commit when reproducibility matters. Review upstream changes before updating, preserve customizations and use the same targets/scope as the original install. Follow [the README's shared-file removal guidance](../README.md#update-or-remove) when several clients share skill files; removing a symlink must not delete another client's target. Client removal does not revoke credentials, cancel accepted jobs or refund usage.

Read the [Askdodo API overview](https://askdodo.com/askdodo-api/overview/) and [public capability/price catalog](https://gateway.askdodo.com/v1/api-models?type=all) for current service facts. Maintained by askdodo-ai under [MIT](../LICENSE). Third-party product names and trademarks belong to their respective owners. Client plugin manifests do not imply public marketplace approval.
