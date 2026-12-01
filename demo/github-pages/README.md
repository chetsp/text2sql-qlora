# Query Lab — public recorded text-to-SQL demo

Research demo by Chetana Patel. Static site deployed through GitHub Actions to https://chetsp.github.io/text2sql-qlora/.

The website displays real recorded model outputs and measured aggregate scores. **It does not run an LLM, accept live SQL-generation requests, or execute SQL.** The walkthrough has explicitly labeled hand-authored examples. Browser-imported files remain local and are never uploaded. A public static site cannot host CUDA inference by itself.

## Results
Selected all-projections rank-16 QLoRA adapter: 68.87% execution accuracy (710/1,031) versus 55.29% (570/1,031) pretrained. Both share the same union-excluded scoring subset. Exact match over 1,034 questions is 43.71% versus 26.21%. One seed, original Spider public dev reserved as local test; these are custom metrics, not official Spider test-suite or hidden-test results.

The 12 recorded examples intentionally include 4 corrections, 3 regressions, 3 persistent failures, and 2 shared successes; they are curated, not a random accuracy sample. Live inference is not connected.

## GitHub Pages setup
In repository Settings → Pages, the source is GitHub Actions. The pages.yml workflow publishes only demo/github-pages. It runs when that folder or the workflow changes on main and can be started manually. index.html, styles.css, app.js, and data/ use relative paths so the project URL works.

## Dataset attribution
Questions, schema excerpts and reference SQL derive from Spider, Yu et al. (2018), https://yale-lily.github.io/spider, distributed upstream under CC BY-SA 4.0. Preserve that attribution and the applicable ShareAlike license for dataset-derived material. See DATA_NOTICE.txt. No model weights, SQLite databases, authentication data, private reports, or full experiment archive are included.
