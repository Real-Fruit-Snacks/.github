# Contributing to an RFS project

This guide covers projects without a contribution guide of their own. If the project’s README or documentation says something different, follow that.

## Before you start

- Look through the project’s open issues. For a larger change, open a **Feature request** first so we can agree on the result.
- Keep security concerns out of public issues and pull requests. Follow the [security policy](https://github.com/Real-Fruit-Snacks/.github/blob/main/SECURITY.md).

## Make the change

1. Fork the project and create a branch from `main`.
2. Set it up with the steps in its README or `docs` folder.
3. Keep the change to one task. Leave unrelated formatting and refactoring for another pull request.
4. If a file says it was generated, change its source and run the generator again.
5. Add or update a test when the behavior changes. Update the documentation and changelog if the project has them.

## Test it

Run the checks from the project’s documentation. The files in `.github/workflows` show what GitHub runs on each pull request.
Try the change yourself on the platform it affects. If you couldn’t run a check, say so in the pull request.

## Keep private data out

Use sample data in tests, examples, screenshots and logs. Before you commit, look through the changed files for account names, private file paths, keys and passwords.

## Open the pull request

Fill in the template. Describe what changed, how you tested it and what still needs checking. Small pull requests are easier to review.
