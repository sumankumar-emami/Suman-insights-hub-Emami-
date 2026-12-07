# Git drills

Do these exercises on your own practice branch. Copy your real terminal output
or add a screenshot for each exercise. Do not paste a made-up result.

## A. Branch and commit

Create a practice branch, make a small change, and commit it with a
Conventional Commit message.

**Evidence (paste command and output or add a screenshot):**

```text
> git switch -c drill/week-1-practice
Switched to a new branch 'drill/week-1-practice'
> git commit -m "docs: record drill A practice"
[drill/week-1-practice 3bfc75d] docs: record drill A practice
 1 file changed, 1 insertion(+), 1 deletion(-)
```

## B. Correct a commit message

Make a small commit with an intentionally incorrect message, then use
`git commit --amend` to fix its message. Do this before pushing the commit.

**Evidence (paste command and output or add a screenshot):**

```text
> git commit -m "wrong message"
ruff.................................................(no files to check)Skipped
black................................................(no files to check)Skipped
prettier.............................................(no files to check)Skipped
eslint...............................................(no files to check)Skipped
[drill/week-1-practice da34174] wrong message
1 file changed, 1 insertion(+), 1 deletion(-)
> git commit --amend -m "docs: record drill B practice"
ruff.................................................(no files to check)Skipped
black................................................(no files to check)Skipped
prettier.............................................(no files to check)Skipped
eslint...............................................(no files to check)Skipped
[drill/week-1-practice fed8b03] docs: record drill B practice
Date: Mon Dec 7 21:35:03 2026 +0530
1 file changed, 1 insertion(+), 1 deletion(-)
> git --no-pager log -1 --oneline
fed8b03 (HEAD -> drill/week-1-practice) docs: record drill B practice
```

## C. Resolve the seeded merge conflict

Ask your mentor to confirm that the `drill/conflict` branch is available in this
repository. Fetch it, follow your mentor's instructions to create the conflict,
resolve the conflict markers, and commit the resolution.

The new repository was empty when it was created, so the mentor's seeded branch
is not available here yet. Do not claim this drill is complete until your mentor
has provided the branch and you have resolved the conflict yourself.

**Evidence (paste command and output or add a screenshot):**

```text
> git branch --all --list "*drill/conflict*"
> git ls-remote --heads origin drill/conflict
```

**Status: BLOCKED.** Neither check returned a branch/ref. Ask the mentor to provide the seeded drill/conflict branch; do not claim this drill complete or create a substitute conflict.

## D. Undo a commit with `git revert`

Create a small practice commit, then use `git revert` to undo it without
rewriting history.

**Evidence (paste command and output or add a screenshot):**

```text
> git commit -m "docs: temporary drill D change"
ruff.................................................(no files to check)Skipped
black................................................(no files to check)Skipped
prettier.............................................(no files to check)Skipped
eslint...............................................(no files to check)Skipped
[drill/week-1-practice f1ae0ca] docs: temporary drill D change
1 file changed, 1 insertion(+), 1 deletion(-)
> git revert --no-edit f1ae0ca
[drill/week-1-practice b053153] Revert "docs: temporary drill D change"
Date: Mon Dec 7 21:50:53 2026 +0530
1 file changed, 1 insertion(+), 1 deletion(-)
> git --no-pager log -2 --oneline
b053153 (HEAD -> drill/week-1-practice) Revert "docs: temporary drill D change"
f1ae0ca docs: temporary drill D change
> git status --short --branch
## drill/week-1-practice
```

After the drill, the auto-generated revert subject was reworded with interactive rebase before pushing; the final revert commit is `eda8af5` `revert: undo temporary drill D change`.

## E. Merge versus rebase

In your own words, write at least five lines explaining how merge and rebase
differ. Include which one keeps a merge commit and what rebase does to commit
history.

**Your explanation (write this yourself):**

- Merging combines the work from two different branches while keeping their original commit history intact.
- When both branches have new changes, Git usually creates an extra "merge commit" to show where they joined, though a simple fast-forward merge does not need one.
- Rebasing takes the commits from my branch and reapplies them on top of an updated base branch.
- Because these replayed commits get brand-new IDs, the project history ends up looking like one clean, straight line.
- As a rule, I avoid rebasing commits I have already pushed and shared, since teammates might be building their work on top of those original commit IDs.
