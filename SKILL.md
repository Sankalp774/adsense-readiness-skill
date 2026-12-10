---
name: adsense-readiness
description: Audit and implement website improvements for Google AdSense readiness and low-value-content recovery, covering content, working tools, trust, navigation, crawlability, privacy, and ad integration. Use when preparing or repairing a site for AdSense review.
---

# AdSense readiness

Improve the actual website and document evidence for review. Google decides approval; never promise a pass or treat an internal checklist as Google's assessment. Preserve the site's purpose, working features, design conventions, and chosen framework.

Read [the implementation framework](references/framework.md) and [sources and corrections](references/sources.md). For agents without skill-file loading, use [the portable prompt](prompts/adsense-readiness.md) with those files attached.

## Establish evidence

1. Inspect repository instructions, stack, routes, content sources, publishing pipeline, tests, analytics, and ad integrations. Read the exact rejection when available; distinguish content, reachability, verification, and policy problems.
2. Discover the URL, operator identity, audience, and Search Console/analytics evidence from available materials. Ask only for missing facts that block a particular change; continue independent work. Old audits are leads to recheck, never current findings.
3. Recheck applicable official Google sources before asserting current requirements. Record date and URLs. If browsing/account access is unavailable, mark those checks unverified and continue locally.
4. Inventory public URLs using routes/CMS/sitemaps and available Search Console evidence: articles, ideas, tools, categories, tags, search/filter variants, pagination, and trust pages. Record coverage and inaccessible portions. Deep-sample large collections transparently; identify unreviewed rows rather than claiming full inspection.

## Audit and implement

Use three pillars: substantial unique value; ongoing curation and structural maintenance; genuine user interest. Diagnose thin, derivative, unfinished, and poorly discoverable content with evidence. Low traffic or short text alone does not prove low value.

Create a prioritized backlog, then implement authorized applicable improvements. Do not stop at advice when asked to build or fix. Carry each framework area through to implementation, already-adequate evidence, a blocker, or a reason it does not apply.

- Fix policy/access failures and broken core functionality first. Improve templates and publishing checks so fixes reach the library.
- Prefer meaningful rewrites and relevant consolidation. Prepare destructive bulk deletion or migrations for review; do not apply blanket noindex or remove authentication as a shortcut.
- Never invent credentials, interviews, first-hand testing, market data, testimonials, contact details, publisher IDs, or account approval. Label estimates and research gaps. Keep unresolved identity/legal placeholders out of published pages.
- Noindex affects search; it neither exempts public pages from publisher policies nor fixes low-value content. Never cloak content for reviewers or temporarily conceal violations.
- Draft outreach recommendations; community posts, newsletters, deployment, and application submission need authorization for those actions. Preserve authorization already given.

## Verify and deliver

Run appropriate project build, lint/type checks, and existing tests. Use focused functional checks for calculations, matching, forms, routing, redirects, and metadata. Inspect representative rendered desktop/mobile pages: homepage, article/idea, category, tool, trust page, and missing URL. Verify the site remains useful with absent/blocked/unfilled ads. Never click live ads during testing.

Verify live deployment separately when accessible: responses, rendering, crawler access, canonical/robots directives, sitemap, configured verification, and consent behavior. A local build does not prove deployment, Google indexing, delivered email, configured CMP, or approval. Mark unknown checks explicitly.

Create/update these artifacts in the project's established documentation location:

- `adsense-audit.csv`: URL, page type, observed evidence/problem, original value, quality assessment, search/traffic evidence if available, disposition, priority, implementation status. Use unknown for missing evidence.
- `adsense-readiness.md`: source-check date/URLs, changes, validation evidence, remaining blockers, account-only steps, and final status. Distinguish official requirements, engineering recommendations, and editorial judgment. Use **needs work**, **ready for owner review**, or **insufficient evidence**; never **approved** without account evidence.
- A prioritized content/maintenance backlog with owners, dependencies, and suggested cadence. Timelines are planning aids, never required waiting periods. Schedule nothing unless requested.

Before recommending resubmission, verify substantive changes address the rejection, no known critical blockers remain, and the live site can be reviewed. Follow actual account instructions and displayed cooldowns; do not invent a fixed waiting period.
