# Maintaining This Wiki

## Source of truth

The wiki pages live in this repository under
`docs/wiki/`. The GitHub wiki is a mirror — the
`Publish Wiki` workflow copies the files there on
every push to `main`.

## To change a page

Edit the file in `docs/wiki/` and open a pull
request. Never edit pages directly in the wiki editor:
the next publish overwrites them.

## Reading order

The pages form a chain, each ending with a Next link
to the following page. The chain is:

Home → The Reference Network → Lab 00 → Lab 01 →
Lab 02 → Lab 03 → Lab 04 → Lab 05 → Lab 06 →
Capstone → Glossary → Troubleshooting → Contributing
→ Roadmap → Maintaining This Wiki → Home.

The tests enforce the chain: `tests/test_links.py`
checks every page in the chain exists, every internal
link resolves, and every Next link points at the next
page. If you add a page, add it to the chain in that
file and give it a Next link.

## First run

The wiki's git repository does not exist until the
first page is created in the Wiki tab on GitHub. If the
Publish Wiki workflow fails at the clone step, create
any first page in the Wiki tab and re-run the workflow.

Next: [Home](Home)
