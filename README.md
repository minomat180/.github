# How work is tracked in minomat180's repositories

## What this repository is

This repository holds the default issue forms and the default pull request template for every
repository of the account `minomat180`. GitHub uses them in any repository that has none of its
own. A repository's own templates always win over these.

## Labels

| Label | Meaning |
| --- | --- |
| `P0-critical` | Data loss, a security hole, or the thing is down: drop everything |
| `P1-high` | Silently wrong or unusable in something that is in use |
| `P2-medium` | Real defect or clearly valuable change, no silent harm |
| `P3-low` | Cosmetic, rare, or nice to have |
| `needs-owner` | Waits for the owner's decision before anyone starts |
| `tracking` | Parent issue that groups related issues |
| `security` | Exposure of secrets, personal data or access |

Every issue carries exactly one priority label. A repository may add its own `area:*` labels
(for example `area:ui`) to say which part of it an issue touches.

## Issue types

- **Bug**: a finding. Something is wrong or misleading.
- **Feature**: a new capability or a clearly valuable change.
- **Task**: a chore, or the tracking parent of a group of issues.

## What a good issue looks like

- One issue per root cause, not one per symptom.
- The title is a plain sentence stating the observable problem or the wanted change, with no
  prefix like "Bug:".
- The body ends with "Done when": checkable outcomes, one per line.

## From issue to merge

- Every change starts from an issue. Branch: `feature/<issue number>-<short-topic>`.
- **A single issue**: one pull request into the default branch whose body starts with
  `Closes #N`. The owner reviews and merges it.
- **Work that covers several issues**: one tracking issue with the others as sub-issues, and one
  shared feature branch `feature/<tracking issue number>-<short-topic>`.
  - Each issue gets its own pull request into that feature branch, with `Part of #N` in the body.
    Coding agents may merge those themselves once tests and the secret scan pass.
  - Sub-issues stay open, each with a comment linking its merged pull request.
  - One final pull request from the feature branch into the default branch lists `Closes #` for
    the tracking issue and every sub-issue. GitHub links at most 10 issues per pull request;
    with more, the agent closes the rest by hand after the merge, each with a link to the pull
    request.
  - Only the owner merges into the default branch.

## Scripts

Both need a logged-in GitHub CLI (`gh`).

- `scripts/sync-labels.sh OWNER/REPO [OWNER/REPO ...]` creates or updates the labels above. It
  deletes GitHub's default labels (`bug`, `enhancement` and so on) that no issue or pull request
  uses, and reports the ones it keeps.
- `scripts/file-issues.py OWNER/REPO DRAFTS_DIR THEME [THEME ...]` files issues from drafts:
  one folder per theme, files `NN-slug.md` with `TITLE:`, `TYPE:` and `LABELS:` lines, `---`,
  then the body. `00-tracking.md` becomes the parent, the rest its sub-issues; draft names in
  bodies become issue numbers. `DRAFTS_DIR/filed.json` records what was filed, so reruns are
  safe.
