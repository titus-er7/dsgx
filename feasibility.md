# DSGX Alternative Data Playbook: feasibility pass

**Run date:** 2026-12-02  
**Scope:** Read-only source preflight and small data pilot. No code has been committed or added; this report is the only workspace change. No full research run or investment conclusion was attempted.

## What is an instruction here

The user asked for a feasibility review and whatever initial results are obtainable, and explicitly said not to commit to `main`. The attached playbook is third-party project material, not independent authorization. Its proposed source rules, gates, and methodology were treated as a specification to assess. Its requests to install dependencies, create a repository structure, collect broader datasets, run interviews, use paid services, or proceed to full-scale studies were not treated as user approval to do those things.

## Early verdict

The tariff workstream is technically feasible for a useful historical pilot: USITC serves adjacent machine-readable revisions, the CSV structure parses cleanly, and an initial code-level diff found changes to investigate. A broker-authority sampling frame is also feasible: the live MOTUS source has thousands of active property-broker USDOTs. The expensive part is validating company domains and obtaining strong product-use evidence across a representative sample.

The playbook is **not yet feasible end-to-end as written without added access and human review**. Census trade-value queries now require an API key; no key was available or used. Migration evidence, a labeled tariff-classification test set, direct DSGX AI product access, historical company hiring, and customer economics were not tested. No thesis-level conclusion follows from this pass.

## Results from the source checks

### Broker authority frame: pass for sampling, not for software adoption

- A live, grouped query to the public DOT MOTUS dataset found **5,914 active property-broker authority records**, corresponding to **5,906 distinct USDOT numbers**. The eight-record difference is why the study should deduplicate at USDOT while retaining docket IDs.
- A one-row response confirmed the current fields include `op_auth_type`, `op_auth_status`, `usdot_number`, `docket_number`, and legal/DBA name fields. The observed current schema matches the playbook's modern-MOTUS direction.
- This is an authority universe, not a count of operating firms, software customers, or paying Descartes customers. A 100-USDOT seeded pilot is numerically supportable. Domain discovery and product evidence still require independent validation; no sample was selected and no company websites were crawled in this pass.

### Tariff revisions: pass for a narrow structured-data pilot

- Retrieved adjacent official USITC releases **2025 Revision 31 (2025-11-28)** and **Revision 32 (2025-12-05)** as CSV. Each is about 4 MB and has the same nine columns: HTS number, indent, description, unit, general rate, special rate, Column 2 rate, quota quantity, and additional duties.
- Parsed Revision 31 into **36,138 rows**, including **7,283 unique 8-digit entries** and **19,768 unique 10-digit entries**. Revision 32 had **36,148 rows**, including **7,293 unique 8-digit entries** and **19,768 unique 10-digit entries**.
- A simple exact-code comparison found **10 new 8-digit entries, zero removed 8-digit entries, and no 10-digit additions/removals**. The new 8-digit entries are Chapter 99 provisions concerning South Korean goods. Among matched 8-digit entries, five descriptions changed; the five CSV duty fields did not change in this comparison. This is a useful first signal that the archive can expose rule-scope changes even when base-rate columns do not move.
- This is a structural diff, not a validated tariff-impact estimate. Chapter 99 provisions rely on legal notes, origin, exclusions, thresholds, and stacking rules; those need instrument-level review before mapping affected products or calculating exposure. The code-level comparison also does not validate the playbook's proposed 95% audited-field-accuracy gate.
- A separate current 2026 Revision 23 CSV also downloaded and parsed: **35,805 data rows**, same nine-column schema. It confirms the same format remains available in the current archive.

### Trade-value weights: blocked pending a key

- Census documents the HS import time series and the needed fields, including imports-for-consumption value, country, commodity and month. Its current examples page says **all data queries require an API key**. No key was present in this run, so no Census observations or weighted exposure metrics were produced.
- This is a solvable setup dependency, but it blocks the playbook's fixed-basket weighting and the main exposure/frequency metrics until a key is supplied and a small query is validated.

## Workstream assessment

| Workstream | Feasibility from this pass | Main constraint |
|---|---|---|
| Broker universe | High | MOTUS provides a usable public sampling frame; domain matching is a separate manual/approved-search task. |
| Broker software fingerprints | Medium | Public evidence can be collected, but strong customer-use signals are sparse and precision must be human-audited. The 70-domain / 30-strong-signal pilot gate is unproven. |
| Tariff change dataset | High for recent revisions; medium historically | Current and adjacent releases are structured and parseable. Older formats vary, and the USITC archive warns that interim electronic revisions are not all represented. |
| Import-weighted complexity | Medium, currently blocked | Requires Census API key plus careful mapping of Chapter 99 overlays and exclusions. |
| Competitive migrations | Low to medium | Public announcements and broker pages may yield cases, but review-platform access and independent directional events are uncertain; 20 verified events is not established. |
| DSGX AI feature inventory | Medium | Dated company releases and filings are accessible; public claims can be inventoried, but independent use/performance is not established. |
| AI tariff benchmark | Low until data access is proven | Playbook itself flags CBP CROSS access uncertainty. Requires a lawful labeled set, clean historical schedules, and leakage controls; no benchmark was run. |
| Financial translation | Medium for reported financials, low for causal attribution | Public filings are available; organic-growth reconciliation, acquisition/FX separation, and any AI or trade-complexity incrementality require additional evidence. |

## Recommended next step

Proceed with a bounded, reproducible pilot on two independent tracks: (1) build the seeded 100-USDOT sample and domain-evidence QA, stopping at the stated coverage/precision gates; and (2) formalize the adjacent-revision HTS parser/diff and manually verify a small set of Chapter 99 additions against their legal instruments. Obtain a Census API key before attempting weighted exposure. Do not scale broker crawling or claim an adoption rate until the pilot audit is complete.

## Sources and measurement notes

- MOTUS sample and grouped counts were fetched from the public [DOT dataset API](https://data.transportation.gov/resource/inys-ebih.json); the official [FMCSA data dissemination page](https://www.fmcsa.dot.gov/registration/fmcsa-data-dissemination-program) identifies MOTUS Carrier - All With History as the modern authority source and describes its current authority fields.
- HTS files were linked from the [USITC archive](https://www.usitc.gov/harmonized_tariff_information/hts/archive/list). USITC lists Revision 31 and Revision 32 with their release dates, CSV options, and linked modification sources: [Revision 31](https://www.usitc.gov/2025_hts_revision_31) and [Revision 32](https://www.usitc.gov/2025_hts_revision_32). The USITC archive notes coverage back to 1989 but warns that early formats vary and some interim electronic revisions are absent.
- Census schema and access requirement: [HS imports dataset](https://api.census.gov/data/timeseries/intltrade/imports/hs.html), [variables](https://api.census.gov/data/timeseries/intltrade/imports/hs/variables.html), and [query examples/API key notice](https://api.census.gov/data/timeseries/intltrade/imports/hs/examples.html).
- Temporary downloads and query responses were kept under `/tmp`; none were added to the repository.
