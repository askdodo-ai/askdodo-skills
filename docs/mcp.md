# Optional Askdodo MCP connection

The skills work without MCP. Public model and price catalogs need no key or account connection. Enable MCP only when you choose to let your client use Askdodo tools. The repository's default plugins do not bundle a server, open a login flow, request secrets or install a local executable.

Askdodo exposes a remote streamable HTTP endpoint at `https://gateway.askdodo.com/mcp`. It uses browser OAuth, without an Askdodo API key. On 2026-12-25, its [protected resource metadata](https://gateway.askdodo.com/.well-known/oauth-protected-resource/mcp) declared scope `mcp` and its [authorization server metadata](https://gateway.askdodo.com/.well-known/oauth-authorization-server) was publicly available. A connection can have a daily quota; generation uses account Credits. Check the actual consent screen, account limits and current pricing before authorizing operations.

## Codex

Add this entry to the appropriate trusted project `.codex/config.toml`, preserving existing configuration, or use the CLI below if you deliberately want its user configuration scope. [Copyable TOML](../examples/mcp/codex.toml):

```toml
[mcp_servers.askdodo]
url = "https://gateway.askdodo.com/mcp"
```

```sh
codex mcp add askdodo --url https://gateway.askdodo.com/mcp
codex mcp login askdodo
```

The add command can offer OAuth automatically; proceed only when ready to connect. Use `codex mcp list` to inspect configuration, `codex mcp logout askdodo` to clear its local OAuth session, and `codex mcp remove askdodo` to remove a CLI-managed entry. A project TOML entry should be removed from that project file. See [Codex MCP](https://developers.openai.com/codex/mcp/).

## Claude Code

From the intended destination project, add the HTTP server at project scope:

```sh
claude mcp add --transport http --scope project askdodo https://gateway.askdodo.com/mcp
```

Review `.mcp.json` before sharing it. [Copyable JSON](../examples/mcp/claude.json):

```json
{"mcpServers":{"askdodo":{"type":"http","url":"https://gateway.askdodo.com/mcp"}}}
```

Open `/mcp` in Claude Code to select the server and authenticate in your browser. Inspect connection status there. Remove the matching project entry when finished, or use `claude mcp remove --scope project askdodo`. See [Claude Code MCP](https://code.claude.com/docs/en/mcp).

## Cursor

Merge [this JSON](../examples/mcp/cursor.json) into the destination project's `.cursor/mcp.json`, preserving other servers:

```json
{"mcpServers":{"askdodo":{"url":"https://gateway.askdodo.com/mcp"}}}
```

Use the client's MCP settings to authenticate and review available tools. Remove only this server entry to disconnect it from the project. Consult the current [Cursor MCP guide](https://cursor.com/docs/context/mcp); client UI and OAuth support can vary by version.

## Tool permissions and recovery

Inspect runtime `tools/list` after connecting. Tool names and schemas can change. Public examples include `list_models`, `get_balance`, `quote_video`, `generate_image`/`get_image_result`, `generate_video`/`get_video_result` and `generate_audio`/`get_audio_result`; this guide does not claim these are present in your current client session. Account balance reads require account-access authorization even though they do not generate content. Model listing can use the public catalog instead.

The 2026-12-25 local acceptance session observed `list_models` with required `type` restricted to `image`, `video` or `audio`. Do not send `text` or `all` to that schema; inspect your session's schema again before use. Text discovery can use the unauthenticated [public text catalog](https://gateway.askdodo.com/v1/api-models?type=text).

Review tool inputs and returned task IDs. A quote is separate from generation permission. Confirm uploads, paid operations and budget as required by your task. After a timeout, retrieve an existing result before creating another job. Removing local configuration or logging out does not cancel accepted jobs, refund Credits or necessarily revoke server-side authorization; use Askdodo's account connection controls for revocation when available.

A temporary loopback public client was used for the 2026-12-25 OAuth acceptance check with authorization code, S256 PKCE and only the `mcp` scope. Authenticated initialization and discovery of nine tools succeeded. A single `list_models` call with `type: image` returned 54 models whose IDs and image modes matched the public catalog. The temporary access and refresh tokens were revoked afterward; existing client credentials and connections were preserved. No balance read or paid inference was performed. These results do not establish that a separate Codex, Claude Code or Cursor session is signed in.
