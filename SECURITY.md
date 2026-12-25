# Security

Do not disclose API keys, OAuth tokens, private prompts, personal media or unredacted account information in issues or pull requests.

For a private report, use [GitHub's private vulnerability reporting](https://github.com/askdodo-ai/askdodo-skills/security/advisories/new) if it is enabled for this repository. If GitHub says private reporting is unavailable, contact the repository owner through a private channel you already trust; do not post exploit details or secrets in a public issue. No dedicated security email or response-time guarantee is claimed here.

Include the affected source commit, client/version, minimal redacted reproduction, expected behavior and impact. If a credential has leaked, revoke or rotate it in its issuing service; deleting a file from the latest commit does not remove Git history.

This package has no automatic execution hooks or bundled executable MCP server. Public catalog helpers need no credentials. Inference can spend Askdodo Credits, and remote MCP requires deliberate OAuth consent. Review third-party instructions and tool schemas before use, keep account limits appropriate, and inspect an accepted job before retrying after a timeout. The repository does not control upstream services or client policy.

Only the current default branch is actively maintained.
