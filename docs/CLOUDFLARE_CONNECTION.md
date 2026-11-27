# Connecting Lauren to Cloudflare safely

## Current state

- GitHub repository: `slumbaby/Lauren-` (new, public, initially empty).
- Cloudflare GitHub App: authorized for the `slumbaby` account.
- The Cloudflare Worker Settings > Builds screen previously still showed a **Connect** button. App authorization alone is not the same as connecting the Worker to a repository.
- Existing Worker: `lauren-b2-preview`.
- The deployed Worker source, Wrangler configuration, runtime bindings, and original Codex runtime source have not yet been recovered into this repository.

## Do not connect/deploy this incomplete starter to the live Worker yet

Cloudflare Workers Builds can build and deploy on pushes. Its documentation warns that the name in Wrangler configuration must match the Worker name. An incomplete project could replace the deployed app with an incomplete build.

## Safe sequence

1. Export or pull the existing deployed Worker from Cloudflare first. Keep an untouched backup.
2. Inventory the original entrypoint, static assets, compatibility date/flags, environment variables, secrets, routes, Durable Objects, KV, D1, R2, AI bindings, and other services. Never commit secrets.
3. Restore the full source and matching Wrangler configuration to this repository. Verify Wrangler's `name` exactly matches `lauren-b2-preview`.
4. Integrate `src/ui/lauren-work-status.js` into the actual interface and wire it to the real task runner and backend status API.
5. Configure a non-production preview build. Prefer a version-upload command that does not promote traffic, where supported by this Worker and its bindings.
6. Test the preview/version URL: chat, avatar, voice, B2 tools, Engineering Dock, task status, interruption/reconnect, failure and completion.
7. Only after these checks pass, deliberately promote a verified version to production.

## Dashboard sequence, after source recovery

1. Open Workers & Pages > `lauren-b2-preview` > Settings > Builds.
2. Tap **Connect**.
3. Choose GitHub account `slumbaby` and repository `Lauren-`.
4. Select the correct production branch and project root.
5. Review build and deploy commands. Do not accept a default production deploy until source, configuration and bindings are verified.
6. Save only after safe preview settings are established.

Official references:
- https://developers.cloudflare.com/workers/ci-cd/builds/
- https://developers.cloudflare.com/workers/ci-cd/builds/configuration/
- https://developers.cloudflare.com/workers/ci-cd/builds/api-reference/
