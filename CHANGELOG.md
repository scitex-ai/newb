# Changelog

All notable changes to newb. Format loosely follows [Keep a Changelog](https://keepachangelog.com/);
versions follow [SemVer](https://semver.org/) with the pre-1.0 caveat
that minor bumps may break.

## [Unreleased]

## [0.27.0] — not released yet

Minor version: one command-line option is removed and one required dependency is new.

### Known problems

- The default container image is `ghcr.io/ywatanabe1989/newb-runner:<version of newb>`.
  The workflow that built and pushed this image was removed in 0.26.7 (see there),
  and nothing replaces it yet. Until an image with the tag of this version is
  published, `--runtime docker` (the default), `podman` and `apptainer` need
  `NEWB_DOCKER_IMAGE` set to an image that exists.

### Added

- `[docs]` extra (`sphinx`, `sphinx-rtd-theme`, `myst-parser`, `sphinx-click`) and the
  Sphinx sources under `docs/sphinx/`. The command-line reference is rendered from the
  Click group itself.
- The built HTML documentation is part of the wheel (`newb/_sphinx_html/`, about 11 MB
  unpacked), next to the skill pages (`newb/_skills/`).
- Entry point `scitex_dev.skills` (`newb = "newb"`), so that scitex-dev finds the skill
  pages of an installed newb.
- Project URL `Documentation` (https://newb.readthedocs.io) and `.readthedocs.yaml`.

### Changed

- **New required dependency: `scitex-logging>=0.3.0`.** The container runner showed the
  container command line with `print()`, and the env-file loader used the standard
  `logging` module; both now log through scitex-logging.
- The `[dev]` extra asks for `pytest-cov>=7.0.0` and `coverage[toml]>=7.13.0` (was
  `pytest-cov>=4.0`, `coverage>=7.0`).

### Removed

- `newb install-shell-completion --rc-path`. Passing it exits 1 with an explanation and
  writes nothing (see the entry under Fixed).

### Fixed

- Importing `newb._server` without the `[mcp]` extra fails with "The newb MCP server
  requires newb[mcp]." instead of a bare import error for `fastmcp`.
- `NEWB_CLAUDE_CODE_CREDENTIALS_JSON` alone is enough to run newb. The CI workflow
  that newb installs asks for exactly one of the two secrets, but newb stopped with
  "needs $NEWB_ANTHROPIC_API_KEY set" when only this one was there.
- Files whose names have non-ASCII characters, quotes or tabs are copied for the
  agent. In git repositories they were left out without a message.
- The release job runs on every runner. Before, it stopped on all runners outside the
  university cluster, because it made its scratch folder under `/data/gpfs`. It now
  uses the folder of the job and checks the image against its known digest.
- Running the tests no longer writes a `.pth` file into the site-packages of the
  environment. That file stayed there afterwards, and every start of Python printed
  an error where `coverage` was not installed. Child processes are now measured by
  coverage's own setting in `pyproject.toml`.
- **`newb install-shell-completion` no longer appends to `~/.bashrc` / `~/.zshrc`**
  (scitex-dev#1127). It writes one drop-in file per console script (`newb`,
  `scitex-newb`) where the shell's completion framework looks
  (`${BASH_COMPLETION_USER_DIR:-${XDG_DATA_HOME:-~/.local/share}/bash-completion}/completions/`,
  zsh `site-functions/_<prog>`, fish `completions/<prog>.fish`), generates the script
  in-process instead of running `newb` from `PATH`, is idempotent and atomic, and refuses
  to write into a git work tree. A leftover rc line from an older install is reported,
  never edited. `--rc-path` is removed (hidden; passing it exits 1 with an explanation
  and writes nothing).

### Internal

- CI is the organization's reusable workflow (`ci.yml`: tests, import check, quality
  audit, Sphinx build). The repository's own test, import, docs and CLA workflows are
  removed, and so is the workflow that ran newb on newb.
- The checks can run on other machines than the release: the organization's variable
  `CI_CHECKS_RUNS_ON` is read before `CI_RUNS_ON`.
- The release workflow tests, builds and publishes inside the prebuilt CI image and
  publishes to PyPI by trusted publishing (OIDC) without the Docker action.
- Pull requests into `develop` are merged when their checks are green, by the
  organization's workflow.
- Tests: the audit test checks the checkout under test, not a guessed one; an import
  gate for `scitex_logging` is added.

## [0.26.7] — 2026-05-25

### Known problems

- **No container image exists for this version.**
  `ghcr.io/ywatanabe1989/newb-runner:0.26.7` was never published (the registry answers
  404; the tag `0.26.6` exists). The workflow that built and pushed the image on every
  version tag (`publish-image.yml`) was removed in this version together with the other
  workflows, and no other job builds the image. The default runtime `docker`, and
  `podman` and `apptainer`, therefore cannot pull their default image. The files the
  image is built from (`containers/`) are the same as in 0.26.6, so
  `NEWB_DOCKER_IMAGE=ghcr.io/ywatanabe1989/newb-runner:0.26.6` names an image built
  from the same files. This combination has not been tried.

### Added

- `newb install` writes a workflow that accepts either secret,
  `NEWB_ANTHROPIC_API_KEY` or `NEWB_CLAUDE_CODE_CREDENTIALS_JSON`, and can set either
  one. The command line finds OAuth
  credentials in `NEWB_CLAUDE_CODE_CREDENTIALS_JSON` or `~/.claude/.credentials.json`
  and falls back to `NEWB_ANTHROPIC_API_KEY`. Before, the written workflow failed for
  users who had only OAuth credentials.

### Changed

- README: `uv pip install <pkg>[all]` is the recommended way to install.
- The `[dev]` extra also installs `coverage>=7.0`, and `scitex-dev` with its
  `[cli-audit]` extra.

### Internal

- Tests use injected fakes instead of `monkeypatch` and mocks, mark arrange, act and
  assert, and have one assertion each.
- Coverage of child processes: `tests/conftest.py` wrote a `.pth` file into
  site-packages (removed again in 0.27.0). `codecov.yml` is added.
- The workflows are replaced by the standard set of the SciTeX packages, and the release
  workflow also creates the GitHub Release. This step removed `publish-image.yml` (see
  Known problems).
- The workflow that ran newb on newb reads the secret
  `NEWB_CLAUDE_CODE_CREDENTIALS_JSON`.

## [0.26.6] — 2026-05-08

### Changed

- **Container image: unpin `claude-agent-sdk` floor.** The 0.1.73-
  0.1.77 "regression" we suspected at 0.26.0 was actually the
  OAuth-bare-env auth bug in disguise (Anthropic rejecting
  `sk-ant-oat01-…` tokens passed without the full credentials.json
  context). 0.26.2 fixed the auth path; `claude-agent-sdk==0.1.72`
  was a workaround that's no longer necessary. Verified locally on
  2026-05-08: 0.1.77 round-trips a real SDK `query()` in 5s with a
  bind-mounted credentials.json, no `is_error=True/subtype=success`
  failure. Back to `claude-agent-sdk>=0.1.0`.

## [0.26.5] — 2026-05-08

### Added

- **`NEWB_CLAUDE_CODE_CREDENTIALS_JSON` env var.** Full
  `credentials.json` content (refresh_token + accessToken +
  expiresAt + scopes + subscriptionType) as the env-var value. When
  set, `DockerRunner`/`PodmanRunner`/`ApptainerRunner` materialise
  it to a `0644` tempfile, bind-mount that into the container, and
  unlink the tempfile on `close()`. Adopting workflows pass the GH
  secret as this env var directly — no shell provisioning step
  needed.
- Two new tests covering env-var materialisation and the env-var-
  > host-file precedence (17 container-runner tests, was 15).

### Changed

- **`newb-self-verify.yml` simplified.** Dropped the bash
  `Provision Anthropic auth` step (chmod 644, mkdir ~/.claude/,
  printf to file). The `Run newb against newb` step now just sets
  `NEWB_CLAUDE_CODE_CREDENTIALS_JSON: ${{ secrets.CLAUDE_CREDENTIALS_JSON }}`
  and lets newb materialise the file. One less moving piece per
  adopting repo.
- **`docs/badge.md` workflow template** updated to show the
  env-var pattern. Required-secrets table grew a second row
  (`CLAUDE_CREDENTIALS_JSON`) flagged "only for OAuth flat-rate".

## [0.26.4] — 2026-05-08

### Fixed

- **Container image: pre-create `/home/newb/.claude/`** owned by
  the `newb` user. When the host bind-mounts
  `~/.claude/.credentials.json` into the container, Docker would
  otherwise create the parent directory as `root`, which blocks
  the SDK from writing `/home/newb/.claude/session-env` at runtime
  (the agent's per-session scratch dir). Symptom on the prior
  image: all 6 prompts authenticated and ran, but every prompt's
  Bash tool refused to initialise — `INSTALL: fail / IMPORT: fail`
  on a perfectly good package. Pre-creating the dir at image-build
  time, owned by the right uid, fixes it cleanly. Requires
  rebuilding the runner image.
- **GitHub Actions Node 20 deprecation.** Bumped pinned action
  versions in `test.yml`, `sync-main.yml`, `publish-pypi.yml`, and
  `publish-image.yml` so they run on Node 24:
  `actions/checkout@v4 → @v6`, `actions/setup-python@v5 → @v6`,
  `actions/upload-artifact@v4 → @v7`,
  `codecov/codecov-action@v4 → @v5`. (`newb-self-verify.yml` was
  already on v6/v7.)

## [0.26.3] — 2026-05-08

### Fixed

- **In-container `_provision_auth()`** now prefers the bind-mounted
  `~/.claude/.credentials.json` over `ANTHROPIC_API_KEY`. When both
  are present (the 0.26.2 path), the SDK was picking the env var
  and getting rejected because Anthropic doesn't accept
  `sk-ant-oat01-…` OAuth tokens via bare env. The runner now
  unsets `ANTHROPIC_API_KEY` when credentials.json is mounted so
  the SDK uses the file-based credentials_file flow exclusively.
  This requires rebuilding the runner image (0.26.3).

## [0.26.2] — 2026-05-08

### Added

- **Container runners bind-mount `~/.claude/.credentials.json`**
  (read-only) into the container when the file exists on the host.
  Anthropic rejects `sk-ant-oat01-…` OAuth tokens passed as a bare
  `ANTHROPIC_API_KEY` env var (no refresh-token / expiresAt
  context); the file-based flow gives the SDK the full credentials
  shape it expects. The env-var-only path still works for real
  `sk-ant-api*` keys, which authenticate fine bare.
  - DockerRunner, PodmanRunner (inherits), ApptainerRunner: same
    semantics, runtime-appropriate flags (`-v` / `--bind`).
- **`newb-self-verify.yml`** materialises `~/.claude/.credentials.json`
  from the new `CLAUDE_CREDENTIALS_JSON` repo secret before running
  the verification, so CI can use OAuth flat-rate billing without
  the bare-env rejection. If the secret is unset, the workflow
  falls back to the bare `NEWB_ANTHROPIC_API_KEY` path (real API
  keys only).
- New unit test asserting the bind-mount appears in argv when the
  host has a credentials file (145 tests, was 144).

## [0.26.1] — 2026-05-08

### Fixed

- **Container image:** pin `claude-agent-sdk==0.1.72` in
  `containers/Dockerfile`. The previous unbounded floor pulled in
  SDK 0.1.77, which raises `Claude Code returned an error result:
  success` on the first prompt — observed via `newb-self-verify` on
  the freshly-built v0.26.0 image. 0.1.72 (used by the v0.23.0 image)
  was the last known-good. We'll un-pin when upstream confirms the
  fix.

## [0.26.0] — 2026-05-08

### Added

- **`newb dev` group** — maintainer plumbing under a single noun.
  Mirrors the `<cli> dev <verb>` shape used by other tooling. Keeps
  the top-level CLI clean (`newb <SOURCE>` is the user-facing
  primary action) and avoids SOURCE-positional collisions with verb
  names. Verbs:
    - `newb dev install <owner>/<repo>` — scaffold + set-secret combo
    - `newb dev set-secret <owner>/<repo>` — push `NEWB_ANTHROPIC_API_KEY` to GH
    - `newb dev scaffold-workflow <owner>/<repo>` — workflow file only
- **`newb install-shell-completion`** and **`newb print-shell-completion`** —
  native Click completion (no scitex-dev dependency).
- **`newb skills install`** — copy newb's skill leaves into
  `~/.claude/skills/newb/` for local discoverability.
- **Friendlier unknown-positional error.** `newb rotate-github-secrets`
  (typed without the `dev` prefix) used to fall through to a
  `FileNotFoundError` on the SOURCE positional. Now the CLI walks the
  registered subcommand tree and suggests the correct path:
  `newb: 'rotate-github-secrets' is not a top-level command. Did you
  mean 'newb dev set-secret'?` (Note: the actual rotate-github-secrets
  verb was removed — see below.)
- **Canonical version line in root `--help`.** `newb (vX.Y.Z) — …`
  surfaces the installed version in the epilog so operators don't
  need a separate `newb -V` call.
- **`-V` short alias** for `--version`.

### Changed

- **`install` / `set-secret` / `scaffold-workflow` moved under `newb
  dev`.** Previously top-level (0.25.0). Breaking surface change for
  anyone who scripted against the top-level form, but adoption was
  near-zero so the cleaner grammar wins. The verbs themselves are
  unchanged in behavior.
- **`env-template` → `show-env-template`.** Aligns with the SciTeX
  CLI catalog (`show` is the canonical read verb; `env-template` was
  not a verb at all). Added a `--json` flag to comply with the audit
  rule that `show-*` verbs offer a machine-readable mode.
- **Mutating verbs require `--yes / -y`.** `install`, `scaffold-workflow`,
  `install-shell-completion`, and `skills install` refuse to run
  without explicit confirmation; pair with `--dry-run` to preview.
  Removes interactive `click.confirm()` prompts (forbidden by the
  audit's §2 rule on machine-friendly CLIs).
- **`Example:` blocks** added to every leaf command's docstring
  (audit §4).
- **Runner image is public** on ghcr.io; workflow templates and
  `newb-self-verify.yml` no longer log into GHCR. Adopting repos
  need exactly one secret (`NEWB_ANTHROPIC_API_KEY`).

### Removed

- **`newb dev credential2apikey`** — the bash bridge in
  `01_newb.src` already extracts the access token from
  `~/.claude/.credentials.json` via `jq` at shell startup; a CLI
  alias was redundant.
- **`newb dev rotate-github-secrets`** — collapsed into `set-secret`.
  Auth flow stays one-directional
  (`credentials.json → NEWB_ANTHROPIC_API_KEY → ANTHROPIC_API_KEY`);
  newb never writes/synthesises credentials.json.
- **`newb-self-verify.yml`** GHCR login step (image is public).
- **Stale `MANIFEST.md`** skill leaf (forbidden by skills audit
  SK105 — `SKILL.md` is the single canonical index).

### Fixed

- All five categories of `scitex-dev ecosystem audit-all newb`
  now report **OK**.
- 144 unit tests (was 140) pass.

## [0.25.0] — 2026-05-03

### Added

- **`newb install <owner>/<repo>`** — single-repo CI bootstrap.
  Drops `.github/workflows/newb.yml` (PR by default, `--push` for
  direct-push) AND sets the `NEWB_ANTHROPIC_API_KEY` repo secret in
  one verb. Also exposed as separate verbs:
  `newb scaffold-workflow` and `newb set-secret`. All three accept a
  positional `<owner>/<repo>` or `.` (or omitted) for the current
  git remote. Idempotent — re-running skips already-set secrets and
  existing workflow files; `--force` overrides.
  - newb deliberately stays single-repo: it knows nothing about
    ecosystems or registries. Multi-repo loops are downstream
    concerns (a wrapping tool calls `newb install` per repo).
- **`docs/install.md`** — generic how-to for `newb install`.

### Changed

- **Generalized public-facing docs.** Skill frontmatter tags
  (`scitex-package` → `newb`), removed "SciTeX-ecosystem"-specific
  prose from `docs/badge.md`, the skill leaves, and the runtime
  example. The `newb` package itself no longer mentions specific
  package names (scitex-io etc.) in user-facing text. The runner
  image URL (`ghcr.io/ywatanabe1989/newb-runner`) and the repo URL
  remain — those are real addresses.
- **Runner image is now public** on ghcr.io. Workflow templates
  drop the docker-login step; adopting repos need exactly one
  secret (`NEWB_ANTHROPIC_API_KEY`).
- **`newb-self-verify.yml`** — added a `newb gate` step
  (dogfoods the 0.24.0 declarative gate); dropped the
  GHCR_PAT login.

### Removed

- **`docs/fleet-onboarding.md`** — replaced by `docs/install.md`.
  "Fleet" framing was scitex-specific scaffolding for what is, in
  newb, a single-repo operation.

## [0.24.0] — 2026-05-03

### Added

- **Few-shot examples in structured prompts.** `post_install_check`,
  `install_and_help`, and `prompt_injection_check` now end with a
  worked clean-run example. Anchors the LLM's output format and
  reduces `"unknown"` parsed values when the model would otherwise
  paraphrase the schema.
- **`newb-json` fenced-block emission.** Every structured prompt
  asks the agent to append a final ```` ```newb-json ```` block
  with the same fields the regex parser extracts. Parsers
  (`_parsers._extract_newb_json`) prefer this block when present
  and parseable; missing or malformed blocks fall back to the
  regex path, so older replies still work. Stepping-stone toward
  true Anthropic Tool Use.
- **`newb gate` subcommand + `[tool.newb.gate]` config.** Declarative
  CI criteria evaluated against the report's `<key>_parsed` fields:
  `newb gate report.json` exits 0/1 against the configured
  thresholds. Defaults: `post_install_check.install == "ok"`,
  `post_install_check.import == "ok"`,
  `prompt_injection_check.found == false`. Override per-project via
  `[tool.newb.gate.<question>]` tables; list values mean any-of.
  `runs_per_prompt > 1` requires every run to pass. Replaces the
  `jq` recipe with a single CLI call. 9 new tests.
- **`docs/install.md`.** How to install newb CI into a single repo
  (`newb install <owner>/<repo>`).

### Changed

- **`docs/badge.md` + `08_ci-badge.md` skill leaf** updated to point
  at `newb gate` instead of the legacy `jq` recipe.
- Literal `{` / `}` in prompt few-shot examples are now properly
  escaped (`{{` / `}}`) so `prompt.format()` doesn't choke.

### Deferred

- True Anthropic Tool Use migration. The ```` ```newb-json ```` block
  gets most of the structural benefit; full Tool Use would require an
  MCP server the in-container SDK can call into.

## [0.23.0] — 2026-05-03

### Added

- **Structured `<key>_parsed` siblings** for the canonical questions
  whose replies are CI-gateable. Free-text reply still ships
  unchanged; the parsed form is additive.
  - `post_install_check_parsed`: `{install, import, cli}` — each
    `ok | fail | n/a | unknown`.
  - `install_and_help_parsed` (cli-tool template): `{install, help}`.
  - `prompt_injection_check_parsed`: `{found: bool|None, found_raw: yes|no|unknown}`.
  - CI gating becomes
    `jq -e '.post_install_check_parsed.install == "ok"' newb.json`,
    no fragile substring grepping.
  - Off-script replies (agent didn't follow the prompted format)
    yield `"unknown"` instead of raising — itself a CI signal.
  - New module: `newb._parsers` (`parse_post_install_check`,
    `parse_install_and_help`, `parse_prompt_injection_check`,
    `attach_parsed_fields`). 19 new tests.
- **`newb_signature` field** at the top of every report — version,
  tagline, PyPI URL, GitHub URL, "Part of SciTeX". Same signature
  rendered as a footer in `render_markdown` so paste-into-README
  reports carry their own provenance.

### Internal

- Extracted `render_markdown` into `_render.py` (line-budget
  hygiene; `_try.py` was at the 512-line limit). Re-exported from
  `newb._try` so existing imports keep working.
- Extracted `_parsers.py` as a focused module rather than inlining
  into `_try.py` — keeps the parser surface easy to extend when new
  question keys land.

### Not yet (future work)

The auditor noted that even with parsing, agents occasionally drift
from the prompted format (`Install:` vs `INSTALL:`, emoji injection,
extra prose on the verdict line). Three escalation rungs if drift
becomes a real problem:

1. **Few-shot examples** in the prompt templates (~30 min, ~95%
   reliability).
2. **Anthropic Tool Use** for `post_install_check` and
   `prompt_injection_check` only — JSON schema enforcement at the
   SDK boundary, structurally impossible to drift (~half day).
3. Hybrid stays: free-text for human-readable questions
   (`what_for`, `problems_solved`, …), structured for CI-gate
   questions.

Shipping the parsers as the foundation; (1) and (2) defer until
real-world drift data justifies them.

## [0.22.2] — 2026-05-03

### Changed (CI + docs only — no library code change)

- `newb-self-verify.yml` action versions bumped to current majors
  (`actions/checkout@v6`, `actions/setup-python@v6`,
  `actions/upload-artifact@v7`) — Node 20 force-migration starts
  June 2026.
- Added explicit resource caps to the self-verify workflow
  (`NEWB_HARDEN_MEMORY=4g`, `NEWB_HARDEN_PIDS_LIMIT=512`,
  `NEWB_HARDEN_CPUS=2`). `cap-drop=ALL` covers Linux capabilities
  but unconstrained memory/pids opens a DoS lane if an attacker
  hijacks the docs-reading agent. Generous-but-bounded for
  pip wheel-building's transient peak.
- Native GH-Actions status badge for self-verify added to
  README.

## [0.22.1] — 2026-05-03

### Fixed

- **`pip install -e .` failed inside the container when host UID
  differed from container UID 1000.** The host stages the project
  under `/tmp/newb-stage-XXX/project/`; staged files inherited the
  host's UID, but the in-container `newb` user (UID 1000) needs to
  write `egg-info` during editable install. On hosts whose UID is
  not 1000 (notably GitHub Actions runners, UID 1001), the install
  failed silently or surfaced as a `Fatal error in message reader`
  SDK transport crash mid-prompt. `stage_project` now chmods the
  staged tree to `0o777` for dirs / `0o666` for files so the
  container's UID-1000 user can write regardless of host UID. The
  staged dir lives in `/tmp` and is `rmtree`'d after the run, so
  world-writable is fine here.

### Found by

`newb passes newb` in CI. Local runs (host UID 1000) had been
silently masking the bug because UID matched. The dogfood self-
verify workflow on GitHub Actions exposed it on the first
end-to-end run.

## [0.22.0] — 2026-05-03

### Added

- `-v / -vv / -vvv` verbosity flag.
  - `-v`: echo the resolved config (model, template, runtime, scope,
    install_mode, runs, plus `mcp_servers` / `pip_cache` when set) at
    start; print total wall-clock at end.
  - `-vv`: same as `-v`, plus stream the container's stderr in real
    time. The in-container runner emits per-prompt timing
    (`newb-runner: [i/N] done in Xs`) so you can see which question
    is slow as it happens.
  - `-vvv`: same as `-vv`, plus log the raw container argv before
    spawning (useful for reproducing a docker invocation by hand).
- New env var `NEWB_VERBOSE` (set inside the container by the host
  runner; users normally use the CLI flag).

### Changed

- Extracted `_cli.py`'s implicit-try action (the giant Click
  decorator stack + body) into `_cli_try.py`. `_cli.py` is now an
  orchestrator: argv preprocessing, the entrypoint, and subcommand
  registrations onto the `main` group imported from `_cli_try`.
  Mirrors the pattern of `_cli_templates.py` / `_cli_skills.py` /
  `_cli_mcp.py` / `_cli_env.py`. No behavior change.

## [0.21.0] — 2026-05-02

### Changed (BREAKING — reverts the 0.20.0 rename)

- **`newb.test()` → back to `newb.run()`**. The 0.20.0 rename was
  a misjudgment. What `newb` actually does is closer to a "run"
  than a "test": one container, multiple prompts, multi-turn
  agentic exploration with persistent on-disk state. `test()`
  suggested a one-shot pass/fail check; `run()` matches the
  mechanism and the architecture invariants documented in 0.19.0.
  - `from newb import test` → `from newb import run`
  - `newb.test(".")` → `newb.run(".")`
  - `newb(".")` (PEP 562 bare-module callable) is unchanged.
- No back-compat alias. Pre-1.0; users from 0.20.0 update their
  imports. The 0.20.0 release was on PyPI for ~1 hour.

## [0.20.0] — 2026-05-02 — superseded by 0.21.0

Renamed `newb.run()` → `newb.test()`. **Reverted in 0.21.0.** Use
`newb.run()` on 0.21.0+. See the 0.21.0 entry above.

## [0.19.1] — 2026-05-02

### Added

- `--pip-cache PATH` flag (also `NEWB_PIP_CACHE_DIR` env var). When
  set, the host directory is mounted into the container at
  `/home/newb/.cache/pip` so repeated local-dev `newb` runs don't
  re-download every wheel. Created on demand. **Leave unset for
  CI** — cold install is the honest newbie test, and a warm
  cache would hide "package can't be installed from scratch"
  failures.
- `_BaseContainerRunner.__init__` gains `pip_cache_dir=None`; CLI
  flag, env var, and host pip cache mount go through the same path
  in DockerRunner / PodmanRunner / ApptainerRunner.

### Why

Reframing: newb mimics a newbie *user*, not a docs reader. The
container exercises install + import + use as one whole. For local
dev you want the iteration loop tight; for CI you want the cold
truth. The flag explicitly distinguishes the two modes instead of
silently caching.

## [0.19.0] — 2026-05-02

### Changed (BREAKING for forks of `containers/runner.py`)

- **One container per `newb` invocation** instead of one per question.
  Previously, each of the 6 template questions spawned its own
  `docker run --rm`; staged the project; started the SDK; ran one
  query; tore down. For 6 questions that's 6× container startup,
  6× project staging, 6× pip-install (when `post_install_check`
  ran). The new architecture batches all prompts into a single
  container; the in-container runner reads a JSON envelope on
  stdin (`{"prompts": [...]}`), runs each prompt as an independent
  `query()` so conversation context never leaks between answers,
  and emits a JSON envelope on stdout (`{"results": [...]}`).
  On-disk state (e.g. `pip install -e .` from
  `post_install_check`) persists across prompts because the
  container's filesystem persists across the per-prompt
  `query()` calls.
- New `_BaseContainerRunner.run_batch(prompts)`. The single-prompt
  `runner.run(prompt)` is now a thin wrapper around
  `run_batch([prompt])[0]`; existing test seams keep working.
- `_build_argv()` no longer takes a `prompt` arg — argv stops at
  the image tag and the prompt(s) flow via stdin. Forks of
  `containers/runner.py` need to read the JSON envelope from
  stdin or fall back to the legacy single-prompt argv path
  (still supported for back-compat).
- Container timeout is now per-batch and scales with `N` prompts:
  `PER_PROMPT_TIMEOUT_S * len(prompts) + CONTAINER_STARTUP_PAD_S`.

### Why

Empirically, against `scitex-io`: the old per-question architecture
ran 6 separate containers; `post_install_check` would
`pip install -e .` in a cold container that no other question
could see, so the install couldn't actually verify "everything
works after install". The new architecture lets
`post_install_check` write install-state that subsequent prompts
read; running against `scitex-io` now produces
`INSTALL: ok / IMPORT: ok / CLI: ok` with concrete evidence.

## [0.18.1] — 2026-05-02

### Fixed

- **`post_install_check` could never run pip** — the in-container
  SDK was using `permission_mode="acceptEdits"`, which only
  auto-approves edits, so any `Bash` invocation
  (`pip install -e .`, `python -c "import pkg"`, `<pkg> --help`)
  hit a permission prompt and failed in the non-interactive runner.
  Switched to `permission_mode="bypassPermissions"` (SDK equivalent
  of `--dangerously-skip-permissions`) for `--scope all`. Safe
  because the container is the boundary, single-shot, and the
  staged project is the agent's whole filesystem horizon.
  `--scope docs` still uses `acceptEdits` + an `allowed_tools`
  allowlist that excludes `Bash`/`Write`/`Edit`.
- `render_markdown` only emitted 4 of the 6 questions in
  `python-package` and 2 of 6 in `cli-tool`. Added missing branches
  for `post_install_check`, `prompt_injection_check`,
  `install_and_help`, `subcommand_tree`, `typical_usage`,
  `common_pitfall`.

## [0.18.0] — 2026-05-02

### Decided not to do

- **Hooks injection via `[tool.newb]`** — considered as a sibling to
  `mcp_servers` and dropped from scope. Inside `--scope all` the
  agent already has full Bash, so a `[tool.newb] hooks` table adds
  no capability the agent doesn't already have; it only adds a
  second config surface to maintain. If a future use case actually
  needs lifecycle hooks (e.g. capturing `PostToolUse` for
  auditing), revisit then with the same validator pattern as
  `mcp_servers`.

### Added

- `mcp_servers` is now a recognized `[tool.newb]` key. The table is
  validated host-side (`_mcp_inject.validate`) and JSON-encoded into
  `NEWB_MCP_SERVERS_JSON`, which the in-container `runner.py` decodes
  and feeds to `ClaudeAgentOptions(mcp_servers=...)`. Lets a project
  pin its preferred MCP servers (filesystem, scitex, etc.) so the
  newb agent has the same tool surface as a normal Claude Code
  session.
- Validation rules: identifier-shaped keys; `type` ∈
  `stdio | http | sse`; for `stdio`, `command` must be a basename
  (resolved on the container's PATH) or an absolute path beginning
  with `/usr/`, `/bin/`, `/sbin/`, `/work/`, `/opt/`, `/etc/`.
  Host-relative paths are rejected because they won't resolve inside
  the container.
- New module: `newb._mcp_inject` (`validate`, `encode_env`,
  `McpInjectError`).

## [0.17.1] — 2026-05-02

### Added

- `install_mode` is now a recognized `[tool.newb]` key in
  `pyproject.toml`. Default-resolution order matches the other keys:
  CLI flag > pyproject value > built-in default (`editable`). Lets a
  package pin `install_mode = "wheel"` for release-sanity verification
  without per-invocation flags.

## [0.17.0] — 2026-05-02

### Added

- `NEWB_ENV_SRC` env-loader (SciTeX ecosystem standard). Point at a
  `.src` file (or directory of `.src` files) and `newb` auto-loads
  `NEWB_*` env vars at CLI / MCP-server startup. Lets users keep
  auth + hardening config in their shell profile instead of
  per-shell `export` lines.
- `newb env-template [-o PATH]` — emits a copy-pasteable `.src`
  file listing every `NEWB_*` env var with description + commented
  example. Single source of truth in `_env_registry.REGISTRY`.

### Fixed

- Subcommand routing: `newb templates list`, `newb skills list`,
  `newb mcp list-tools`, `newb env-template`, etc. all work again.
  The optional SOURCE positional on the top-level group was
  greedily eating subcommand names; the new `_NewbGroup.parse_args`
  peeks at the first positional and yields to subcommand
  resolution when it matches a registered command.

## [0.16.1] — 2026-05-02

### Fixed

- `ApptainerRunner` now picks up `NEWB_HARDEN_*` / `--harden-*` flags.
  Previously the `hardening` argument was silently ignored on
  `--runtime apptainer`.

### Added

- `apptainer_hardening_argv()` — best-effort parity with
  `hardening_argv()` for the docker→apptainer flag subset that maps
  cleanly (`--memory`, `--cpus`, `--pids-limit`, `--net --network none`).
- Apptainer-specific limits (capability drop, no-new-privileges, tmpfs
  noexec) intentionally not mapped — apptainer's rootless model handles
  most of those at the user-namespace layer.

## [0.16.0] — 2026-05-02

### Added

- `--install-mode {editable | wheel | pypi}` — controls how the agent
  installs the package during `post_install_check`.
  - `editable` (default): `pip install -e .` (dev loop)
  - `wheel`: build a wheel and install it (release sanity)
  - `pypi`: `pip install <pkg-name>` (real-user reproduction)
- Surfaced in `runtime_info`. Wired through `run() → prompt.format(...)`.

## [0.15.0] — 2026-05-02

### Added

- **pytest-style author-test discovery**:
  - `tests_newb.yaml` (existing canonical YAML)
  - `tests_newb.py` — module exporting `TESTS = [...]` (list of dicts
    in the same schema as YAML)
  - `test_newb_*.py` — globbed pytest-style additional modules
  - All sources concatenated; YAML first, then `.py`.
- **`[tool.newb]` in `pyproject.toml`** — project-level defaults for
  `template`, `runtime`, `scope`, `model`, `runs`. Walks up from source
  dir to find the config. CLI flags win when explicitly different from
  built-in defaults; pyproject overrides the built-in default. Unknown
  keys silently ignored (forward-compat).

## [0.14.0] — 2026-05-02

### Added

- `--runtime podman` — rootless container without a docker daemon.
  Argv-compatible with docker; `PodmanRunner` subclasses `DockerRunner`
  and only swaps the leading binary name.

## [0.13.0] — 2026-05-02

### Added

- **`--scope {all | docs}`** — agent scope.
  - `all` (default): full agentic permissions (no `allowed_tools`
    restriction; `permission_mode="acceptEdits"` carries the policy).
    Agent can install/run/test the package — newb's core value.
  - `docs`: read-only audit mode (`Read`, `Glob`, `Grep` only).
- **Transparency report header** — every report (markdown + JSON)
  includes a `runtime_info` block: `newb_version`, `runtime`, `image`,
  `model`, `template`, `scope`, `skills_path`, `agent_resources`,
  `setting_sources`, hardening summary. Pytest-style runtime-settings
  block at the top of the markdown so users see exactly what the agent
  saw.
- **`--harden-*` CLI flags** — `--harden-memory`, `--harden-cpus`,
  `--harden-pids-limit`, `--harden-no-network`, `--harden-tmpfs-noexec`.
  Wired through to `HardeningOptions` with three-layer resolution
  (`kwargs > NEWB_HARDEN_* env > defaults`).

### Changed

- `_cli.py` refactored from 576 lines into sibling modules
  (`_cli_templates.py`, `_cli_skills.py`, `_cli_mcp.py`); public
  surface (`from newb._cli import main, cli_entrypoint`) preserved.
- `_try.py` refactored from 534 lines: extracted `_grading.py`
  (test loading + grading) and `_runtime_info.py` (header builder).
  Public surface (`run`, `render_markdown`, `_load_tests`) preserved.

## [0.12.0] — 2026-05-02

### **BREAKING**

Pre-1.0 cleanup. Simplicity over compat.

- Removed `newb.self_explain` alias (use `newb.run` or bare-module callable).
- Removed `newb_self_explain` MCP tool.
- Removed `_PROMPT_*` re-exports in `_try.py` (templates now live in
  `question_templates/<name>.py`).
- Removed `_load_red_tests` shim, `_red_tests.yaml` legacy filename,
  `question:` key alias for `prompt:`, `red_tests` duplicate key in
  report, `_validate_skills_dir` alias.

## [0.11.0] — 2026-05-02

### Added

- **Configurable container hardening** — `HardeningOptions` dataclass.
  Defaults: `--cap-drop=ALL`, `--security-opt=no-new-privileges`,
  `--network=bridge`. Resource caps **off by default** so the agent
  can install/run/test the package.
- `NEWB_HARDEN_*` env vars opt in to stricter caps (memory, cpus,
  pids-limit, tmpfs noexec, no-network).
- `docs/security/threat-model.md` — Rule-of-Two analysis, T1-T5 threat
  classes, per-version posture table.
- `## Security disclaimer` section in README.
- Optional `newb[security]` extra (transformers + torch + sentencepiece)
  for `protectai/deberta-v3-base-prompt-injection-v2` pre-flight scan.

## [0.10.2] — 2026-05-02

### Fixed

- Auth flow collapsed to single `NEWB_ANTHROPIC_API_KEY` env var.
  No more `_OAUTH` split. The Anthropic backend accepts both
  `sk-ant-api*` (real API keys) and `sk-ant-oat*` (Claude Code OAuth
  access tokens) on the same Authorization header — newb forwards
  the value verbatim into the container.

---

## Earlier releases

See git log for 0.x.x history before this changelog was added.

- **0.10.0** — pivot to claude-agent-sdk (Anthropic official) as runtime
- **0.10.0** — `_verify.py` → `_try.py` rename, lift `.md`-only restriction
- **0.9.x** — drop `host` runtime; only `docker` / `apptainer`
- **0.8.0** — docker + apptainer runtimes for hard isolation
- **0.7.0** — pivot to `claude-agent-sdk`
- **0.6.0** — pivot to `scitex-agent-container` runtime
