# Releasing diagram-scribe

New versions go to PyPI from GitHub only. Nothing is uploaded from a laptop,
so files that live only on your computer (like `.claude/` or `.env`) can never
end up in a release.

## How a release works

1. You make a GitHub release.
2. GitHub builds the package from a fresh copy of the repo.
3. It checks the package. The release stops if:
   - the release tag doesn't match the version in `pyproject.toml`
   - a local or secret file got in (`.claude/`, `.env`, keys, and similar)
   - the secret scanner (gitleaks) finds anything that looks like a key
4. If every check passes, GitHub sends the package to PyPI.

No PyPI password or token is stored anywhere. PyPI trusts this one workflow
file in this one repo, and nothing else.

Every pull request runs the same build and checks, without publishing, so a
problem shows up before a release.

## Steps for a new version (about 5 minutes)

1. In `pyproject.toml`, raise `version` (for example `0.1.1` to `0.1.2`).
   Merge that change to `main`.
2. On GitHub, open **Releases**, then **Draft a new release**.
3. Under **Choose a tag**, type `v` plus the version, for example `v0.1.2`,
   and pick **Create new tag on publish**. Target: `main`.
4. Add a title and a few notes, then press **Publish release**.
5. Open the **Actions** tab and watch **Publish to PyPI**. When it's green, the
   new version is on https://pypi.org/project/diagram-scribe/.

If a check fails, nothing is published. Fix the problem, then delete the
release and its tag on GitHub and make them again.

## One-time PyPI setup

This is already done for this project: version 0.1.1 was published this way.
These are the values, in case it ever needs setting up again. On pypi.org, open
your project, then **Manage**, then **Publishing**, and add a GitHub publisher:

| Field | Value |
| --- | --- |
| Owner | `amod0017` |
| Repository name | `diagram-scribe` |
| Workflow name | `publish.yml` |
| Environment name | `pypi` (PyPI calls this optional; filling it in means only runs using the `pypi` environment can publish) |

Keep the workflow file named `publish.yml`. If it's renamed, PyPI will refuse
the upload until the publisher above is updated to match.

## Optional extra safety

- **Approve each release yourself:** on GitHub, open **Settings**, then
  **Environments**, then **pypi**, and add yourself under
  **Required reviewers**. Each release then waits for your click before it goes
  to PyPI.
- **Remove old upload tokens:** if you ever made a PyPI API token for uploading
  from your laptop, delete it on pypi.org under **Account settings**, then
  **API tokens**. GitHub doesn't need one.

## If the secret scan flags something that isn't a secret

The scanner settings are in `.gitleaks.toml`. Only add an exception there if
you're sure the flagged text is not a real key, and keep the exception as
narrow as you can (one rule, one file).
