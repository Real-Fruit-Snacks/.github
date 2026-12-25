# Checking a change to the community files

Run these checks from the repository root in a Python 3.13 virtual environment.
The [GitHub workflow](../.github/workflows/check.yml) also checks the links on
pushes to `main`, pull requests and the fourth of each month.

## Forms and guidance

1. Install the dependencies with `python -m pip install -r scripts/requirements.txt`.
2. Run `python scripts/check.py`. It checks the three issue forms for duplicate
   labels and IDs, misspelled keys, the opening notice, missing fields and
   incorrect required flags.
   When adding or changing a field, update its ID, type and required flag in
   `FORMS` in [the checker](../scripts/check.py). It also checks that the
   issue chooser closes blank issues and links to the security policy, and
   that the funding file, contribution guide, security policy and pull request
   template are present.
3. In GitHub’s [issue chooser](https://github.com/Real-Fruit-Snacks/.github/issues/new/choose),
   follow the security link and open **Request a private contact**. Then preview
   a report with sample data. Check that the prompts make sense without a
   screenshot and that the optional details can stay blank. Leave the forms
   unsubmitted.
4. Read the [pull request template](../.github/PULL_REQUEST_TEMPLATE.md) as a
   contributor. Check that private details stay out of examples.

For interface changes, repeat the same action with the shortest and longest
content. Leave the pointer over **Next** and advance twice. Check that the
button stays under the pointer and the panel keeps its shape. Repeat with
the keyboard and at 200% zoom. Text should wrap without hiding actions or
moving focus. Let the layout adapt when the window or text size changes.

Each project can supply its own forms. See [GitHub’s issue form syntax](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms)
for field options.

## Cover artwork

The [paper plane](assets/community.svg) and [cover settings](assets/cover.toml)
use [RFS 3.3](https://real-fruit-snacks.github.io/rfs-brand/#covers).
Use the same trusted brand revision as the workflow.

1. Run `git clone --filter=blob:none --no-checkout https://github.com/Real-Fruit-Snacks/rfs-brand.git brand-source`.
2. Select the generator and tokens with `git -C brand-source sparse-checkout set --no-cone /tools/ /brand/tokens/rfs.tokens.json`.
3. Run `git -C brand-source checkout --detach a33b4b7862eb52ff3a6c88f0c0e42a31d8debe6b`.
4. Run `python scripts/check.py --brand brand-source`. This rebuilds the four
   README images in a temporary folder, compares them with the tracked files
   and checks that both themes and motion settings share a 1200 × 560 canvas.

To change the cover, edit the source drawing and run
`python brand-source/tools/make-cover.py docs/assets/cover.toml --out brand-source/rendered`.
Copy the four `cover-` files into `docs/assets`. Keep the social previews in
the local output folder. Review the flight and final frame in both themes at phone
and desktop widths. With reduced motion, the final frame should appear immediately.
