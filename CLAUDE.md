# USIVA — agent guide

_Last verified: 2026-12-06._

USIVA is a static Astro 7 informational site for U.S. immigration and visa planning and official-source navigation. It is not legal advice and makes no eligibility or filing decisions. Unit: reserve (Commander cmd-reserve); orbital.yaml declares team us-council and no seated owner.

## Build, test, ship

- Node 26.13.1, pnpm 12.23.0. Install with `corepack pnpm install --frozen-lockfile --config.allowBuilds.esbuild=true`. Never run an unfrozen install; it rewrites the lockfile.
- `corepack pnpm run check`, `corepack pnpm run build` (must yield `dist/index.html` and `dist/assets/`, never `dist/_astro/`), `pnpm test`, `pnpm run audit` (strict audit of `dist/`).
- CI builds; never build locally. `.gitlab-ci.yml` is self-contained: no launch-sequence include, no Dockerfile.
- Pipeline: `site:gates` (verify) on merge requests, `main` and `release/live`. `site:publish` (publish) runs only on a `release/live` push and commits the sealed `dist/` to GitLab `gh-pages`. `deploy-demo-pages` runs only on `demo`.
- Deploy: no cluster and no Argo CD application. GitLab `gh-pages` is mirrored to GitHub Pages, which serves usiva.org.
- Promote by MR from `main` to `release/live`. Roll back with `git revert` on `release/live`; never rewrite history.

## Layout and traps

- The file path is the URL contract (`build.format: 'file'`, `trailingSlash: 'never'`): `src/pages/about.astro` is `/about.html`.
- No content collections. Editorial data is typed TypeScript in `src/data/`. Every photo needs an alt-text entry in `media-manifest.ts`.
- Guides are Markdown in `src/pages/guides/`; their `sourceIds` must exist in `official-resources.ts`.
- Output must stay in `assets/`, never `_astro/`. CI fails on it.
- Do not put `CNAME` or `.nojekyll` in source; CI seals them. Never hand-edit `gh-pages`.
- Only `release/live` publishes. Pushes to `main` build and gate, and never publish.
- No secrets in repo, content or docs. `USIVA_GHPAGES_TOKEN` is a masked CI variable: name it, never its value or store path.
- GitLab is the source of truth. `docs/deployment/README.md` still calls GitHub the source; that is stale.
- Branches per orbital.yaml: work `agent/<seat>/<issue>-<slug>`, integration `integrate/<topic>`, default `main`.

## Binding decisions

- No ADRs exist in this repo. Binding decisions are `orbital.yaml` (static, no live users, no UI kit), the `.gitlab-ci.yml` header (GitLab as source of truth, FocusApiary/infrastructure#538) and the pinned security floors in `pnpm-workspace.yaml` (US-Council/usiva#31).

## Fleet standards

Fleet rules: `~/.claude/CLAUDE.md`. Ownership statement: hypervoid/hyperharness src/hyperharness/prompts/ownership.md. Do not copy either here.
