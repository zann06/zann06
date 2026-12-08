# Security policy

This repository publishes a GitHub profile README. It is small, but it is
public and it runs an unattended scheduled workflow, so a few rules apply.

## What this repo does and does not contain

- **Contains:** generated SVG artwork, the Python generator, a cached snapshot
  of public GitHub data (`data.json`), and the README itself.
- **Does not contain:** secrets, tokens, API keys, private repository data, or
  personal contact details. The build refuses to publish a legal name, city,
  coordinates, phone number, or email address — see `scripts/privacy.py`. The
  private term list itself is supplied by a local git-ignored file or the
  `PRIVACY_DENYLIST` Actions secret, so it is never committed either.

`data.json` is written through an allow-list (`PUBLIC_USER_FIELDS`,
`PUBLIC_REPO_FIELDS` in `scripts/data.py`), so the snapshot only holds the
handful of numbers and links the artwork renders. Profile fields such as
`name`, `company`, `location`, and `email` are dropped, and free-text
repository descriptions are not stored at all.

## Reporting a problem

If you find something that should not be public — a leaked detail, an
unexpected external request, or a supply-chain concern — please open a private
security advisory on this repository (Security → Advisories → Report a
vulnerability) instead of a public issue.

Please include:

- the file and line (or the rendered URL),
- what is exposed and why it matters,
- a suggested fix if you have one.

## Hardening in place

- The only workflow permission is `contents: write`, and only on the job that
  commits refreshed artwork. The validation workflow is `contents: read`.
- Actions are pinned to commit SHAs, third-party Python dependencies are pinned
  in `requirements.txt`, and Dependabot watches both pip and GitHub Actions.
- All network access is read-only and limited to `api.github.com` and the
  public contribution calendar page.
- No `<script>` is used anywhere; all motion is CSS and respects
  `prefers-reduced-motion`.
- `scripts/check_privacy.py` runs before and after every automated rebuild, and
  in CI on every pull request.
