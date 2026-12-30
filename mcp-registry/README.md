# Askdodo MCP Registry metadata

This directory describes Askdodo's hosted MCP endpoint for the [official MCP Registry](https://modelcontextprotocol.io/registry/quickstart). This repository distributes skills and connection documentation. The Registry entry includes the hosted endpoint and omits the optional server source `repository` and installable `packages`.

The endpoint is `https://gateway.askdodo.com/mcp` using Streamable HTTP and browser OAuth. Generation uses account Credits. See [connection instructions and permissions](../docs/mcp.md). The initial Registry metadata version is `0.1.0`. Backend deployments and the Skills package use their own versions.

Maintainers publish with the **Publish Askdodo MCP Registry metadata** workflow, manually from this repository's default `main` branch. It verifies a pinned official publisher with SHA-256 and Sigstore, validates the metadata, authenticates with GitHub Actions OIDC, publishes the fixed organization name and reads back the exact version. Authentication comes from the workflow's short-lived OIDC identity. An identical active version can be safely rerun. Changed metadata needs a new unique `version` because Registry publications are immutable.

To validate locally with a verified official publisher:

```sh
mcp-publisher validate mcp-registry/server.json --offline
```

Offline validation checks metadata syntax, schema and semantic rules. Authenticated tool execution and Registry publication require separate verification. Read the [official GitHub Actions guide](https://modelcontextprotocol.io/registry/github-actions) before changing the publishing workflow. Updating the publisher requires reviewing its release, SHA-256 and signature identity together.
