# Public demo deployment

The Cloudflare Pages build prepares one read-only document and its HTTP headers. The local simulator, databases, credentials and administration routes stay outside the output directory.

| Setting | Value |
|---|---|
| Repository | sushantkumar31/CausalOps |
| Production branch | main |
| Framework preset | None |
| Build command | python3 build_pages.py |
| Build output directory | public-demo |

The official recorded demo is [causalops.pages.dev](https://causalops.pages.dev/). The production branch is main and the GitHub integration is scoped to CausalOps. Run `python build_pages.py` locally to inspect the exact output. See [Cloudflare's Git integration guide](https://developers.cloudflare.com/pages/configuration/git-integration/github-integration/).

Keep the full service stack on loopback. The lab uses a local trusted-operator boundary and a simulated recovery control plane. Hosting that application behind a public reverse proxy would require a different authentication and isolation design.
