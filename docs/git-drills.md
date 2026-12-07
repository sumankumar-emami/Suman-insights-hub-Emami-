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

Practice change: correcting a commit message with git commit --amend.

## C. Resolve the seeded merge conflict

Ask your mentor to confirm that the `drill/conflict` branch is available in this
repository. Fetch it, follow your mentor's instructions to create the conflict,
resolve the conflict markers, and commit the resolution.

The new repository was empty when it was created, so the mentor's seeded branch
is not available here yet. Do not claim this drill is complete until your mentor
has provided the branch and you have resolved the conflict yourself.

**Evidence (paste command and output or add a screenshot):**

_Complete after resolving the mentor-seeded conflict._

## D. Undo a commit with `git revert`

Create a small practice commit, then use `git revert` to undo it without
rewriting history.

**Evidence (paste command and output or add a screenshot):**

_Complete after running the drill._

## E. Merge versus rebase

In your own words, write at least five lines explaining how merge and rebase
differ. Include which one keeps a merge commit and what rebase does to commit
history.

**Your explanation (write this yourself):**

_Complete after learning and writing your explanation._
