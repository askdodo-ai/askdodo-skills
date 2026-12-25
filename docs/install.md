# Client installation

Choose a direct skill installation or a plugin installation. Installing both can create duplicate entries. Installation adds instructions; account authentication, MCP connections and paid API execution remain separate decisions. The default manifests contain no hooks, secret variables or MCP server declarations.

## Skills CLI or manual copy

From the destination project, use GitHub directly:

```sh
npx skills add askdodo-ai/askdodo-skills --list
npx skills add askdodo-ai/askdodo-skills --skill askdodo-video-cost -a codex claude-code
```

Choose a single target or `-a cursor` as appropriate. Replace the skill name with `'*'` to install the pack. Review npm download, destination and overwrite prompts. See [the README](../README.md#install-from-a-local-checkout) for local paths, personal scope, manual copies, refresh and safe removal of shared files. Direct invocation is `$askdodo-video-cost` in Codex and `/askdodo-video-cost` in Claude Code.

## Claude Code plugin

Inside Claude Code:

```text
/plugin marketplace add askdodo-ai/askdodo-skills
/plugin install askdodo@askdodo-skills
```

Review the installation scope in the client. For a local checkout, replace the GitHub source with `/absolute/path/to/askdodo-skills`. The marketplace file is `.claude-plugin/marketplace.json`, and the plugin manifest is `.claude-plugin/plugin.json`; skills stay at the root `skills/` directory.

Use `/plugin` to inspect enabled status and inventory. Invoke `/askdodo:askdodo-video-cost` after installing this plugin; plugin namespacing differs from direct skill installation. From the shell, `claude plugin validate /absolute/path/to/askdodo-skills --strict` checks the package without starting a model request.

Review upstream changes before `claude plugin marketplace update askdodo-skills`, then use the client's plugin update controls. Remove the installed plugin with `claude plugin uninstall askdodo@askdodo-skills` at the same scope; remove a no-longer-needed source with `claude plugin marketplace remove askdodo-skills`. Confirm the results in `/plugin`. See [Claude Code plugin installation](https://code.claude.com/docs/en/plugins/install) and [manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference).

## Codex plugin and repository marketplace

This repository supplies a portable `plugin.json`, a supported `.codex-plugin/plugin.json` compatibility manifest and `.agents/plugins/marketplace.json`. The repository marketplace's local `source.path` is `./`, resolved from the repository root, so the same skill folders are used without duplication.

For a reviewed local checkout, open that checkout as your project and use the supported Plugins interface to find the **Askdodo Skills (repository)** source. The marketplace makes the package discoverable; it does not enable it automatically. Choose the plugin deliberately and restart or start a new session if necessary.

The installed CLI may also support:

```sh
codex plugin marketplace add /absolute/path/to/askdodo-skills
codex plugin list
codex plugin add askdodo@askdodo-skills
```

For remote distribution, replace the local path with `askdodo-ai/askdodo-skills --ref main`; pin a reviewed Git ref when reproducibility matters. Client support and directory availability differ by surface/version. Check `codex plugin --help`; direct Skills CLI installation above is a fallback when plugin commands are absent.

Review changes before `codex plugin marketplace upgrade askdodo-skills`. To remove, use `codex plugin remove askdodo@askdodo-skills`, then `codex plugin marketplace remove askdodo-skills` if you no longer need the source. Removing the source alone is not a substitute for checking installed-plugin status. See [OpenAI plugin packaging and local marketplaces](https://developers.openai.com/plugins/build/plugins).

## Cursor plugin and rules

The package supplies `.cursor-plugin/plugin.json`, explicit `skills: "./skills/"`, `rules: "./rules/"` and the official Askdodo SVG logo. The rule is task-scoped (`alwaysApply: false`). No API key or MCP secret variable is required to load it.

For local plugin authoring, use your client's documented local-plugin folder or add-plugin controls with the reviewed repository root. A typical local-plugin location is `~/.cursor/plugins/local/askdodo/`; copy the complete reviewed repository there only when you deliberately want a personal plugin, preserving `.cursor-plugin/`, `skills/`, `rules/` and `assets/`. Reload the client and inspect the plugin's inventory. Remove that exact directory if it was a manual copy; uninstall through the UI if it was installed through the UI. We do not claim this package has been submitted to or approved by a public client marketplace.

If plugin loading is unavailable, use `npx skills add askdodo-ai/askdodo-skills --skill askdodo-video-cost -a cursor` or copy a complete skill directory into the client's supported skill discovery path. See [the current plugin format documentation](https://cursor.com/docs/plugins/building); this URL currently redirects to the vendor's Grok Build documentation while retaining `.cursor-plugin/plugin.json` compatibility.

## Locate an installed skill

If Codex guesses a personal skill path and cannot find `SKILL.md`, use the actual full installation path shown by the client or its installed-skill listing. A project skill normally lives under the destination project's `.agents/skills/<name>/`; a plugin can load its copy from a different cache path. Inspect that reported location and preserve the complete skill folder before considering reinstallation. Plain `rg` searches normally skip hidden directories such as `.agents`; inspect the current project's `.agents/skills/<name>/SKILL.md` directly or use the client's reported complete path. Resolve any root alias using the current session's mapping. A failed guessed path alone does not mean the skill is missing; avoid creating duplicate personal and project installations.

## Validation scope

On 2026-12-25, isolated temporary client homes were used with Codex CLI 0.146.0 and Claude Code 2.1.340. Both clients registered the local marketplace and installed `askdodo@askdodo-skills` version 0.1.0 successfully. Codex listed it as installed/enabled; Claude Code reported all 34 skills and zero hooks or MCP servers. `claude plugin validate . --strict` passed. Temporary configuration/cache directories were removed afterward. Cursor plugin fields were checked against its format documentation; Cursor runtime loading was not exercised. Offline integrity verifies local links, names, index and versions; it does not prove a running model follows instructions. Those version 0.1.0 installation checks excluded OAuth consent, authenticated account reads and paid generation. The separately documented [optional MCP acceptance check](mcp.md) does not change that historical installation scope or establish that every API workflow succeeds.
