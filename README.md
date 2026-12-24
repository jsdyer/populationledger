# Population Ledger

[Open Population Ledger](https://coolcode.ca/populationledger/) to explore changes in Canada's population. Compare two quarterly estimates for the country or any province or territory. See [Census Lens](https://coolcode.ca/census-lens/) for census profiles.

<!-- coolcode:guide -->
Pick a region and two dates. The first chart shows everyone living there, and the second shows non-permanent residents within that total. The lines use separate scales. Scroll down for a breakdown by status, then choose a quarter of migration activity. IRCC’s national targets are shown separately.
<!-- /coolcode:guide -->

## Measures

* [Statistics Canada 17-10-0009-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1710000901) covers population on the first day of each quarter. The complete table, including historical territorial groupings, is retained.
* [Statistics Canada 17-10-0121-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1710012101) covers non-permanent residents by status from July 1, 2021. The comparison uses only common dates. The share divides non-permanent residents by all residents in the same place on the same day. Everyone else combined is a subtraction, which cannot identify causes. The growth rate divides population change by the initial population.
* [Statistics Canada 17-10-0040-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1710004001) reports international migration over a quarter labelled by its first month. Quarterly non-permanent inflows minus outflows give the net figure. An outflow may include a change to permanent resident status within Canada. Historical fields with no count remain blank. Select a quarter independently. Changing the comparison end date resets this selector to the immediately preceding quarter.
* [IRCC](https://www.canada.ca/en/immigration-refugees-citizenship/corporate/immigration-system/levels.html) publishes national immigration levels targets. The dashboard reads the headline year for workers, student arrivals and permanent residents. Targets are prospective annual measures and do not enter the quarterly calculations.

The visible comparison starts in 2021. CSV downloads retain older dates for the selected region as far back as each underlying table goes. The archived JSON retains all supplied geographies. Revisions compare two consecutive saved editions at the latest shared date through the selected end date. Older observations in the first snapshot are not a reconstruction of earlier vintages. The latest estimates may be preliminary.

Selections are stored only in the URL fragment. No uploads or account are needed. The site’s navigation and metrics are enabled. Opening the original tables visits their publishers. Data adapted under the [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/reference/licence) and [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada) without endorsement.

## Expand or customize

1. Add any published region, for example `"British Columbia"`, to `shortcuts` in `config.json`. All common geographies remain selectable. To change sources, update the table URLs and matching IDs and label mappings in `scripts/refresh.py`. Review geographic changes before adjusting `minimum_regions`.
2. Install Python 3.11+ and curl. Run `python3 -m pip install -r requirements.txt` then `python3 scripts/refresh.py`. The script validates dimensions, reference dates, type subtotals, national counts, flow balances and all three IRCC targets before replacing the index. If the releases are out of step, the previous edition remains until the tables align.
3. Check the dates and fingerprints in `web/data/status.json`. Each changed set of observations or shortcuts gets its own immutable JSON under `web/data/archive/`. An unchanged edition updates the successful check time only. Commit configuration and data together, run the checks below and merge to main for GitHub Pages deployment. Keep `dist/` out of version control. For coverage changes update the [CoolCode catalogue and guide](https://github.com/jsdyer/jsdyer.github.io/blob/main/docs/tool-lifecycle.md).

## Checks and preview

```sh
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 scripts/build.py
python3 -m pip install -r tests/browser-requirements.txt
python3 -m playwright install chromium
python3 tests/browser_smoke.py
python3 -m http.server --directory dist 8000
```
