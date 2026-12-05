# Rodrigo Pantoja Navajas

I build reproducible Python tools and browser-based reference projects at the intersection of **business operations, supply-chain analytics, data quality and AI-enabled automation**. My portfolio emphasizes explicit assumptions, independently reproducible evidence, maintainable tools and clear technical communication.

**Quick start:** [Operations case study](docs/portfolio-case-study.md) · [Five-minute technical review](docs/portfolio-review-guide.md) · [Guía en español](docs/guia-portafolio-es.md)

[![CSV quality CI](https://github.com/rodrix91/csv-quality-report/actions/workflows/ci.yml/badge.svg)](https://github.com/rodrix91/csv-quality-report/actions/workflows/ci.yml)
[![Operations CI](https://github.com/rodrix91/ops-field-brief/actions/workflows/ci.yml/badge.svg)](https://github.com/rodrix91/ops-field-brief/actions/workflows/ci.yml)
[![Inventory CI](https://github.com/rodrix91/inventory-policy-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/rodrix91/inventory-policy-lab/actions/workflows/ci.yml)
[![Kit library CI](https://github.com/rodrix91/rodrix-agent-kits/actions/workflows/site-quality.yml/badge.svg)](https://github.com/rodrix91/rodrix-agent-kits/actions/workflows/site-quality.yml)
[![Stack directory CI](https://github.com/rodrix91/stack-registry/actions/workflows/static-site.yml/badge.svg)](https://github.com/rodrix91/stack-registry/actions/workflows/static-site.yml)
[![Profile documentation CI](https://github.com/rodrix91/rodrix91/actions/workflows/docs.yml/badge.svg)](https://github.com/rodrix91/rodrix91/actions/workflows/docs.yml)
[![Synthetic portfolio demos](https://github.com/rodrix91/rodrix91/actions/workflows/portfolio-demos.yml/badge.svg)](https://github.com/rodrix91/rodrix91/actions/workflows/portfolio-demos.yml)

> **Repository access (verified 4 December 2026):** [stack-registry](https://github.com/rodrix91/stack-registry) is public, as are the other projects featured below. Reviewers can inspect their source, documentation and available workflow evidence. This observation does not change repository visibility or establish deployment or adoption.

## Start here: pick a review path

| If you want to assess... | Start with | What you can verify |
|---|---|---|
| **Operations and supply-chain decisions** | [Reproducible business case study](docs/portfolio-case-study.md) | Synthetic input quality checks, operational controls and inventory-policy assumptions |
| **Data quality, testing and automation** | [Five-minute reviewer guide](docs/portfolio-review-guide.md) | Runnable CLI examples, deliberate failure cases, test suites and CI evidence |
| **Bilingual web tools and developer experience** | [Agent kit library](https://github.com/rodrix91/rodrix-agent-kits) and [stack registry](https://github.com/rodrix91/stack-registry) | Browser-only discovery, bilingual interfaces, accessibility and automated static-site checks |

These are **independent, reproducible portfolio examples**. They do not imply a deployed customer integration, commercial adoption or certified installations.

**For operations leaders and recruiters:** [Read the operations decision brief](docs/operations-decision-brief.md) for business checkpoints, explicit go/no-go review criteria and accountable decision-making. The examples are synthetic and independently testable.

**Reproducible CLI demonstrations:** [Three independent, pinned synthetic examples with automated checks](docs/portfolio-smoke-checks.md), including explicit UTF-8 subprocess output on Linux, Windows and macOS.

**New to this portfolio?** [Start with the five-minute reviewer guide](docs/portfolio-review-guide.md) for reproducible examples, business questions and limitations. **¿Prefieres español?** [Consulta la guía de evaluación en español](docs/guia-portafolio-es.md), con comandos, resultados previstos y límites documentados.

## Portfolio at a glance

| Project | Business question | What reviewers can verify |
|---|---|---|
| [CSV Quality Report](https://github.com/rodrix91/csv-quality-report) | Is a business data export fit for use? | CSV profiling, baseline drift, quality gates and strict input validation |
| [Ops Field Brief](https://github.com/rodrix91/ops-field-brief) | Are operational records complete and reliable? | Duplicate keys, missing fields, concentration and reusable CI controls |
| [Inventory Policy Lab](https://github.com/rodrix91/inventory-policy-lab) | How might inventory policies perform? | Forecast backtests, service-level assumptions, EOQ and policy replay |
| [Rodrix Agent Kits](https://github.com/rodrix91/rodrix-agent-kits) | Can users discover a suitable developer kit? | Bilingual local search, accessibility, browser and static-build tests |
| [Stack Registry](https://github.com/rodrix91/stack-registry) | Can a tool catalog preserve reliable metadata? | Catalog validation, browser-only discovery and static output checks |

For the detailed technical inventory, including historical regression and compatibility milestones, see [engineering history](docs/engineering-history.md#detailed-portfolio-evidence-4-december-2026-snapshot). The three Python tools are separate reference implementations, not a deployed integrated platform.

## Recent verification (4–5 December 2026, UTC)

The following completed runs were observed on the default branches. These are dated workflow results, not claims of current uptime, customer adoption or complete security coverage.

| Project | Latest observed successful relevant run |
|---|---|
| CSV Quality Report | [CI, 5 Dec 2026](https://github.com/rodrix91/csv-quality-report/actions/runs/47453631130) |
| Inventory Policy Lab | [CI, 3 Dec 2026](https://github.com/rodrix91/inventory-policy-lab/actions/runs/47122385130) |
| Ops Field Brief | [Full CI, 5 Dec 2026](https://github.com/rodrix91/ops-field-brief/actions/runs/47451887559) |
| Rodrix Agent Kits | [Site quality, 4 Dec 2026](https://github.com/rodrix91/rodrix-agent-kits/actions/runs/47356626174) |
| Stack Registry | [Static site quality, 4 Dec 2026](https://github.com/rodrix91/stack-registry/actions/runs/47353378240) |

Recent merged examples: [CSV file-path safety (#335)](https://github.com/rodrix91/csv-quality-report/pull/335), [Ops dependency integrity (#186)](https://github.com/rodrix91/ops-field-brief/pull/186), and [Ops dependency maintenance (#187)](https://github.com/rodrix91/ops-field-brief/pull/187). Historical test counts below remain explicitly dated.

## Dated engineering evidence (31 October 2026, UTC)

These are **historical CI-verified snapshots from 31 October 2026**, not a live count of tests, stars, downloads, adoption, or production deployments. For the current build status, use the CI badges and workflow links above. The historical milestones and reproducible case studies remain documented below.

Python **3.14 is now explicitly listed in the package metadata** of all three projects, after passing their Linux, Windows and macOS test matrices. Python 3.10 remains supported by `ops-field-brief`; the other two projects require Python 3.11 or newer. These are tested compatibility claims, not claims of deployment or adoption.

| Repository | Verified evidence | Recent improvement |
|---|---|---|
| [csv-quality-report](https://github.com/rodrix91/csv-quality-report) | [2,065 passing tests, 100% line/branch coverage and 15/15 `main` CI jobs](https://github.com/rodrix91/csv-quality-report/actions/runs/41163468920) | [Merged PR #246](https://github.com/rodrix91/csv-quality-report/pull/246) rejects contradictory column metrics in reusable GitHub Action reports |
| [ops-field-brief](https://github.com/rodrix91/ops-field-brief) | [357 passing tests, 100% line/branch coverage and 17/17 `main` CI jobs](https://github.com/rodrix91/ops-field-brief/actions/runs/41165456388) | [Merged PR #133](https://github.com/rodrix91/ops-field-brief/pull/133) verifies optional row-count quality gates against reported rows |
| [inventory-policy-lab](https://github.com/rodrix91/inventory-policy-lab) | [1,346 passing tests, 100% line/branch coverage and 15/15 `main` CI jobs](https://github.com/rodrix91/inventory-policy-lab/actions/runs/41164862493) | [Merged PR #123](https://github.com/rodrix91/inventory-policy-lab/pull/123) rejects duplicate JSON keys and non-finite values in Action reports |
| [rodrix-agent-kits](https://github.com/rodrix91/rodrix-agent-kits) | [Completed `main` quality workflow](https://github.com/rodrix91/rodrix-agent-kits/actions/runs/41166029195), including accessibility and Lighthouse smoke checks | [Merged PR #17](https://github.com/rodrix91/rodrix-agent-kits/pull/17) adds accent-insensitive bilingual kit search and more efficient ranking |
| [stack-registry](https://github.com/rodrix91/stack-registry) | [Completed `master` static quality workflow](https://github.com/rodrix91/stack-registry/actions/runs/41166852864), including catalog integrity and site build checks | [Merged PR #20](https://github.com/rodrix91/stack-registry/pull/20) adds accent-insensitive directory search and shareable sort URLs |

The three Python projects are **alpha-stage reference implementations**, while the two web repositories are browser-facing reference sites. None of these work samples is a claim of enterprise deployment, customer adoption, or measured business outcomes. Reproducible synthetic examples
and documented caveats are available in the reviewer guide and case study.

The three Python projects are intentionally complementary: profile data quality, validate operational extracts, then model inventory decisions. The two JavaScript/Astro projects demonstrate a separate focus on information architecture, bilingual user experience, testable local search and static-site quality. All three publish `CITATION.cff` metadata for reproducible citation.

**[Explore a reproducible supply-chain case study](docs/portfolio-case-study.md)** — three independent synthetic demos, the business questions they answer, and their verified engineering evidence. The examples do not imply a deployed customer integration.

Across the three Python projects, GitHub Actions dependencies are pinned by commit SHA. Current release workflows are configured to produce SHA-256 checksums and GitHub/Sigstore provenance attestations for new wheel and source-distribution releases; these guarantees are not retroactive to older releases. `ops-field-brief` has not yet published its first GitHub release (tracked in [issue #16](https://github.com/rodrix91/ops-field-brief/issues/16)).

## Explore my projects

### [csv-quality-report](https://github.com/rodrix91/csv-quality-report)
**Data quality and validation.** Profile CSV exports, check field types and missingness, validate business rules, reject ambiguous historical JSON baselines and fail pipelines when a documented quality gate is breached. Includes strict datetime validation and an opt-in GitHub Action.

[Source and quickstart](https://github.com/rodrix91/csv-quality-report) · [Verified CI](https://github.com/rodrix91/csv-quality-report/actions/runs/41163468920)

### [ops-field-brief](https://github.com/rodrix91/ops-field-brief)
**Operational data integrity.** Summarize required-field completeness, duplicate business keys, and counterparty concentration for business exports. Handles common Excel separators, gzip CSV and legacy line endings, with a reusable CI Action.

[Source and quickstart](https://github.com/rodrix91/ops-field-brief) · [Verified CI](https://github.com/rodrix91/ops-field-brief/actions/runs/41165456388)

### [inventory-policy-lab](https://github.com/rodrix91/inventory-policy-lab)
**Inventory analytics and decisions.** Explore demand classification, forecast backtests, reorder levels, safety stock, EOQ, and policy replay with explicit assumptions and out-of-sample evaluation. Uses reproducible synthetic examples; no customer deployments are claimed.

[Source and quickstart](https://github.com/rodrix91/inventory-policy-lab) · [Verified CI](https://github.com/rodrix91/inventory-policy-lab/actions/runs/41164862493)

### [rodrix-agent-kits](https://github.com/rodrix91/rodrix-agent-kits)
**Developer-facing kit library.** A bilingual catalog with a browser-only kit finder, downloadable examples, accessible page checks and synthetic tests. Its automated quality suite covers Astro, accessibility, links, and Lighthouse; this is not evidence of paid subscribers or production customer usage.

[Source and README](https://github.com/rodrix91/rodrix-agent-kits) · [Verified CI](https://github.com/rodrix91/rodrix-agent-kits/actions/runs/41166029195)

### [stack-registry](https://github.com/rodrix91/stack-registry)
**MCP and agent-tool discovery.** A categorized registry with bilingual keyword matching, shareable search filters, metadata provenance checks, and static-site security tests. Individual installation snippets are identified as copied or validated according to the project's documented verification method, not independently certified integrations.

[Source and README](https://github.com/rodrix91/stack-registry) · [Verified CI](https://github.com/rodrix91/stack-registry/actions/runs/41166852864)

For deeper technical decisions, limitations, formulas, regression evidence, and past milestones, read the **[complete engineering history](docs/engineering-history.md)**. For a fast hands-on evaluation, start with the [five-minute reviewer guide](docs/portfolio-review-guide.md) or its [Spanish version](docs/guia-portafolio-es.md).

## Current focus

- Building small, useful developer and data tools
- Data-quality workflows and automation
- Reproducible Python projects
- Browser-only search, internationalization, accessible static sites, and verified information catalogs
- Testing, documentation, and maintainable CLI design
- Open-source contributions where I can add concrete value
- Data quality for logistics, supply chain and trade datasets

## Languages & tools

Python · pytest · Ruff · mypy · JavaScript/TypeScript · Node.js · Astro · Git · GitHub Actions · Markdown · CSV/data workflows · R

## Spoken languages

Spanish (native) · English · Portuguese · Italian

## Collaboration

I am interested in practical open-source projects involving Python, data tooling, automation, documentation, developer experience, and quality engineering.

I am especially glad to help where logistics or supply chain analytics, or Spanish-language and Latin American use cases, are underserved.

Contributing guidelines: [csv-quality-report](https://github.com/rodrix91/csv-quality-report/blob/main/CONTRIBUTING.md), [ops-field-brief](https://github.com/rodrix91/ops-field-brief/blob/main/CONTRIBUTING.md), and [inventory-policy-lab](https://github.com/rodrix91/inventory-policy-lab/blob/main/CONTRIBUTING.md).

## Archived coursework

These repositories preserve early coursework and are not current product work:

- [datasciencecoursera](https://github.com/rodrix91/datasciencecoursera) (2020 Coursera R archive, with [option-aware matrix-cache regression tests](https://github.com/rodrix91/datasciencecoursera/pull/4) verified on Linux, Windows and macOS)
- [ProgrammingAssignment2](https://github.com/rodrix91/ProgrammingAssignment2) (preserved R Programming assignment, now with an implemented matrix-inverse cache and [passing Linux, Windows and macOS regression checks](https://github.com/rodrix91/ProgrammingAssignment2/actions/runs/40122011625))
- [datasharing](https://github.com/rodrix91/datasharing) (preserved third-party guide plus an independent, synthetic data handoff companion with [self-contained file checks](https://github.com/rodrix91/datasharing/pull/21) and [cross-platform validation](https://github.com/rodrix91/datasharing/actions/workflows/handoff.yml))

## Contact

[LinkedIn](https://www.linkedin.com/in/rodrigo-p-625862153)
