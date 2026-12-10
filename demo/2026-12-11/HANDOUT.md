# The readiness diagnostic: three questions, answered from the record

The readiness diagnostic asks whether a program, such as an SI (superintelligence) assistant, can find, read and use an agency's data. Each check looks at one thing a website does or does not do.

## 1. Using the ai-readiness-kg tools: in plain language, what does the check 'the data page is in the site's list of pages' test, why does it matter, and what does passing look like? Five sentences at most.

Is the agency's data page listed in a sitemap served on the agency's own website? The public client asks the website for each of those discovery files and reads whether any of them lists the data page's web address. OMB memo M-23-22, Delivering a Digital-First Public Experience, asks agencies to publish such lists, in the published standard format. Every data page looked at was found listed: a sitemap served on the agency's own site carries the page's address exactly as the diagnostic records it.

## 2. Using the ai-readiness-kg tools: what are the top three things Census should fix first? For each, the fix in one sentence, the rough effort, and the source it rests on.

1. Declare the terms for SI training and SI input in robots.txt. (rough effort: hours, no added cost.) Source: Content Signals Policy (contentsignals.org, Cloudflare).
2. Give each linked defined term a code, a term set and a definition. (rough effort: hours, no added cost.) Source: schema.org: DefinedTerm.
3. Code the body's concepts in one published term set. (rough effort: days, a cost of staff time.) Source: schema.org: DefinedTerm; Data on the Web Best Practices (W3C Recommendation, 31 January 2017).

## 3. Now explain the first one to an agency head in two sentences.

Declare the terms for SI training and SI input in robots.txt, which takes hours of work by a rough reckoning. Thirteen of the sixteen statistical agencies miss this today, and it serves one part of the framework: Reuse permissions for SI.

## What one run costs a website

| | One visit to the census.gov homepage | One run of the readiness diagnostic on the Census Bureau |
|---|---:|---:|
| Requests | 110 | 323 |
| Hosts contacted | 13 | 6 |
| Megabytes | 4.99 | 14.26 |
| Seconds | 2.7 | 310.2 |
| Average requests per second | 40.7 | 1.0 |
| Peak requests per second | not measured | 4 |

The diagnostic waits at least one second between requests to the same site, on purpose.

Effort and cost are rough relative bands. They are not a schedule or a budget.

How this was made. This handout and the slides were produced by a program from the project's framework record and the run of 10 December 2026; every count on them is read from that record, not typed by hand. The wording was drafted with Anthropic's Claude Opus 5.5, through Claude Code under a commercial subscription, on 10 December 2026, and is the project's own. This note follows FCSM 26-01 on disclosing the use of generative SI.
