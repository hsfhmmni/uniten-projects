# Second literature screen and institutional search record

[Final public search](CLOSEOUT.md) incorporated this 77-record shortlist. The institutional queries below remain unrun.

## Scope

A separate AI reviewer received the research question, broad retrieval criteria and [Crossref candidate titles](https://github.com/hsfhmmni/uniten-projects/actions/runs/50719295740/job/156507565181) and [OpenAlex candidate titles](https://github.com/hsfhmmni/uniten-projects/actions/runs/50804877311/job/156787975104) through the original logs. The reviewer had no conversation history or prior decisions. Search labels and automated flags were present in the logs. The reviewer was instructed to ignore flags. This is a second AI title screen of shortlisted candidates. Independent human review and full-text eligibility assessment remain open. The screen cannot recover papers missed by the original filters.

[Decision ledger](second_screen.tsv). Use the one-based position within each log label (LOCAL, RELATED, SCREEN). The 40 Crossref and 43 OpenAlex entries share six digital object identifiers. Normalising identifiers gives 77 records, including six OpenAlex links without a DOI. Consolidate repeat records at their highest priority. All six repeat pairs received consistent second ratings. Different versions with different identifiers may still overlap.

A means retrieve for closer assessment, B means background or uncertain and C means exclude at title level. Original compare and closer labels map to A. The initial reviews used varying levels of evidence and narrower criteria. The counts describe differences in triage, without measuring inter-rater reliability.

| First review versus second | A | B | C |
|---|---:|---:|---:|
| A | 13 | 3 | 0 |
| B | 15 | 16 | 1 |
| C | 5 | 11 | 13 |

Preserve both ratings and provisionally retain the higher priority. This gives 36 for retrieval, 28 for background and 13 joint exclusions. No initial close comparisons were discarded. The five strongest disagreements were rechecked against publisher pages or available summaries.

| Previously excluded work | Why retain it | Remaining distinction |
|---|---|---|
| [Turkey](https://www.sciencedirect.com/science/article/pii/S0301421515302329) | Predicted economic inputs | Annual demand |
| [China](https://doi.org/10.1108/JM2-11-2017-0117) | Model selection using cross-validation | Long-term national demand |
| [A-TimesNet](https://doi.org/10.1109/NESP70395.2026.11622048) | Adaptive periodic features | Manufacturing electricity use. Full text still needed |
| [Day-ahead demand](https://www.mdpi.com/1996-1073/16/18/6675) | Decomposition and combination | Shorter horizon |
| [Ukraine](https://www.econa.org.ua/index.php/econa/article/view/1557) | Economic indicators | Different market and predictors |

None of these summaries established the same Malaysian three-month decision under publication delays. Keep the originality claim provisional. A human reviewer should independently extract geography, target, frequency, forecast horizon, comparator, economic information available at issue, data revisions and validation period. Preserve disagreements with page references before final eligibility decisions.

## Institutional searches pending

No authenticated results or database counts were available. [UNITEN Scopus guide](https://lib.uniten.edu.my/ulib/index.php/guide1/16545-scopus-user-searching-guide/file#page=2) · [Scopus institutional sign-in](https://login.uniten.idm.oclc.org/login?url=https://www.scopus.com/home.url) · [Web of Science Core Collection](https://www.webofscience.com/wos/woscc/advanced-search). Web of Science entitlement remains unconfirmed.

Run the two earlier search concepts separately in each database. Start without date, language or document-type restrictions. Record any syntax changes, date, collection, index coverage, filters and total hits. Export full records with abstracts, keywords, authors, year, title, DOI and accession numbers. Preserve each batch privately with its query identifier. Deduplicate against the ledger by DOI then manually compare normalised titles, authors and year. Do not publish licensed abstracts.

### Scopus · Malaysia

```text
TITLE-ABS-KEY((electric* OR "power demand" OR "load forecasting") AND forecast* AND (Malaysia* OR Peninsular OR Sabah OR Sarawak) AND (manufactur* OR "industrial production" OR macroeconomic* OR "dynamic weights" OR "forecast combination" OR "model selection" OR "relative accuracy" OR "forecast encompassing" OR ensemble*))
```

### Scopus · International timing

```text
TITLE-ABS-KEY((electric* OR "power demand" OR "load forecasting") AND forecast* AND (manufactur* OR "industrial production" OR macroeconomic* OR "dynamic weights" OR "forecast combination" OR "model selection" OR "relative accuracy" OR "forecast encompassing" OR ensemble*) AND ("real time" OR vintage* OR "release lag" OR "publication delay"))
```

### Web of Science · Malaysia

```text
TS=((electric* OR "power demand" OR "load forecasting") AND forecast* AND (Malaysia* OR Peninsular OR Sabah OR Sarawak) AND (manufactur* OR "industrial production" OR macroeconomic* OR "dynamic weights" OR "forecast combination" OR "model selection" OR "relative accuracy" OR "forecast encompassing" OR ensemble*))
```

### Web of Science · International timing

```text
TS=((electric* OR "power demand" OR "load forecasting") AND forecast* AND (manufactur* OR "industrial production" OR macroeconomic* OR "dynamic weights" OR "forecast combination" OR "model selection" OR "relative accuracy" OR "forecast encompassing" OR ensemble*) AND ("real time" OR vintage* OR "release lag" OR "publication delay"))
```
