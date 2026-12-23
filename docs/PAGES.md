# Public demo deployment

The Cloudflare Pages build prepares one read-only document and its HTTP headers. The local simulator, databases, credentials and administration routes stay outside the output directory.

| Setting | Value |
|---|---|
| Repository | sushantkumar31/CausalOps |
| Production branch | main |
| Framework preset | None |
| Build command | python3 build_pages.py |
| Build output directory | public-demo |

Run `python build_pages.py` locally to inspect the exact output. Connect the repository through Cloudflare Pages using the account owner's GitHub installation, limited to CausalOps. Verify the HTTPS URL, evidence selector, release links and absence of administration controls before changing the canonical links or disabling GitHub Pages. See [Cloudflare's Git integration guide](https://developers.cloudflare.com/pages/configuration/git-integration/github-integration/).

Keep the full service stack on loopback. The lab uses a local trusted-operator boundary and a simulated recovery control plane. Hosting that application behind a public reverse proxy would require a different authentication and isolation design.
