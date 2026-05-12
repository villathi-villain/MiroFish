# Sources

Every claim about Singapore demographics, behaviour, or commerce that the SG
society model encodes must trace to a public source listed here. Where a
number is currently a model parameter rather than a measured value, the YAML
carries a `TODO(calibrate)` tag and the parameter is intended to be tuned by
the continuous-loop deliverable. Where a number is unknown and should be
looked up, the YAML carries a `TODO(source)` tag.

Do not add a numeric value to any YAML in this directory without adding the
source to this file (URL + access date), or marking the value `TODO(source)`.

## Demographics

| Topic | Source | URL | Accessed |
|---|---|---|---|
| Resident population CMIO breakdown (Chinese / Malay / Indian / Others) | SingStat, "Population in Brief" annual | https://www.population.gov.sg/our-population/population-in-brief/ | 2026-05-12 |
| HDB share of resident population (~77–78%) | HDB Annual Reports | https://www.hdb.gov.sg/about-us/news-and-publications/annual-reports | 2026-05-12 |
| Household income deciles, median household income from work | SingStat, Key Household Income Trends | https://www.singstat.gov.sg/find-data/search-by-theme/households/household-income/latest-data | 2026-05-12 |
| Resident population by planning area | SingStat, Geographic Distribution tables | https://www.singstat.gov.sg/find-data/search-by-theme/population/geographic-distribution/latest-data | 2026-05-12 |
| Non-resident workforce composition (EP / SP / WP / S Pass) | MOM, Foreign Workforce Numbers | https://www.mom.gov.sg/documents-and-publications/foreign-workforce-numbers | 2026-05-12 |
| Age cohort population breakdown | SingStat | https://www.singstat.gov.sg/find-data/search-by-theme/population/population-and-population-structure/latest-data | 2026-05-12 |
| Religion distribution | SingStat Census of Population | https://www.singstat.gov.sg/find-data/search-by-theme/population/religion/latest-data | 2026-05-12 |

## Geography

| Topic | Source | URL | Accessed |
|---|---|---|---|
| 55 URA planning areas, 5-region grouping | URA Master Plan | https://www.ura.gov.sg/Corporate/Planning/Master-Plan | 2026-05-12 |
| Planning-area boundaries (machine-readable) | data.gov.sg | https://beta.data.gov.sg/collections | 2026-05-12 |

## Digital and media

| Topic | Source | URL | Accessed |
|---|---|---|---|
| Digital channel adoption (WhatsApp, social, e-commerce) | We Are Social / Meltwater "Digital 2024 Singapore" | https://datareportal.com/reports/digital-2024-singapore | 2026-05-12 |
| Annual Survey on Infocomm Usage by Households and Individuals | IMDA | https://www.imda.gov.sg/about-imda/research-and-statistics/sgdigital | 2026-05-12 |

## Payments

| Topic | Source | URL | Accessed |
|---|---|---|---|
| PayNow adoption and e-payments | MAS Annual Reports | https://www.mas.gov.sg/news/annual-report | 2026-05-12 |
| Association of Banks in Singapore PayNow stats | ABS | https://www.abs.org.sg/consumer-banking/pay-now | 2026-05-12 |

## Regulation / policy

| Topic | Source | URL | Accessed |
|---|---|---|---|
| Personal Data Protection Act (PDPA) | PDPC | https://www.pdpc.gov.sg | 2026-05-12 |
| HDB pet ownership policy (approved dog breeds, size cap) | HDB | https://www.hdb.gov.sg/residential/living-in-an-hdb-flat/getting-started-to-live-in-an-hdb-flat/keeping-pets | 2026-05-12 |
| HDB cat-keeping framework (operative Sep 2024) | AVS (NParks) | https://www.nparks.gov.sg/avs/pets | 2026-05-12 |
| Singapore Food Agency — pet food import / labelling | SFA | https://www.sfa.gov.sg | 2026-05-12 |
| Singapore Code of Advertising Practice | CASE | https://www.case.org.sg | 2026-05-12 |
| Public holidays | MOM | https://www.mom.gov.sg/employment-practices/public-holidays | 2026-05-12 |

## Macroeconomic / commercial signal feeds (for D3 ingestion)

| Topic | Source | URL | Accessed |
|---|---|---|---|
| Retail sales index, CPI, unemployment | SingStat | https://www.singstat.gov.sg | 2026-05-12 |
| Open datasets, transport ridership | data.gov.sg | https://beta.data.gov.sg | 2026-05-12 |
| Real-estate transactions | URA REALIS / data.gov.sg | https://www.ura.gov.sg/realis | 2026-05-12 |
| Macroeconomic data | MAS | https://www.mas.gov.sg/statistics | 2026-05-12 |
| Public sentiment feedback | Reach.gov.sg | https://www.reach.gov.sg | 2026-05-12 |

## Pet category specific

| Topic | Source | URL | Accessed |
|---|---|---|---|
| Pet ownership rates in Singapore | AVS (where published) / Rakuten Insight surveys | https://www.nparks.gov.sg/avs/pets | 2026-05-12 |
| Pet expo (Singapore Pet Expo at Singapore Expo / Suntec) | Singapore Expo | https://www.singaporeexpo.com.sg | 2026-05-12 |

## Mobility infra (JB cross-border substitution)

| Topic | Source | URL | Accessed |
|---|---|---|---|
| RTS Link (Johor–Singapore Rapid Transit System) milestones | LTA | https://www.lta.gov.sg | 2026-05-12 |

## Open TODOs

- Resident population share by 5-region cluster (currently `null` placeholders in `regions.yaml`).
- Real CAC ranges by paid channel (proprietary; placeholders in `channels.yaml`).
- PLC slotting fees per SKU per door (proprietary).
- Vet detailing-rep cost-per-conversion anchors (proprietary).
- Pet ownership probability by housing × ethnicity (cohort-level joint).
- Calibration of kiasu/kiasi-driven scarcity-framing multiplier from observed ad-creative testing.
- Calibration of JB substitution elasticity and RTS-post-opening adjustment.

These TODOs are the candidate-feed list for the D3 ingestion connectors. They
should not be silently filled in with guessed values.
