# SEO plan

Goal: show up when people search for a way to learn Catalan as a beginner, for example "learn Catalan app", "Catalan for beginners" or "learn Catalan online free".

Already in place: page titles and descriptions, canonical links, structured data (Course, FAQ, lessons), `sitemap.xml`, `robots.txt`, and public lesson pages that need no account.

Each task says who does it.
**Claude** tasks need nothing from Liam except a review before anything is deployed.
**Liam** tasks need his accounts, his name or his decision.

## 1. Measure

- [x] **Liam:** register `la-queta.com` in Google Search Console as a Domain property, verified with the DNS TXT record (steps in `DEPLOY.md`).
- [ ] **Liam:** in Search Console, submit `https://la-queta.com/sitemap.xml` and request indexing of `https://la-queta.com/`.
- [ ] **Liam:** optionally, add the site to Bing Webmaster Tools by importing it from Search Console.
- [ ] **Liam:** after two to four weeks, share the top searches and pages from Search Console (Performance → Queries, and Pages).

## 2. Research

Findings are in `research.md`.

- [x] **Claude:** check what currently ranks for the target searches, and what those pages offer that La Queta does not.
- [x] **Claude:** check which apps teach Catalan from English (for example, whether Duolingo only teaches it from Spanish), so any claim on the site is true.
- [x] **Claude:** list the questions beginners search for about Catalan (for example how hard it is, or how it differs from Spanish) that the FAQ could answer.
- [x] **Liam:** decide which angle the home page leads with, from Claude's findings.
  Decided: free Catalan for English speakers, from zero, in your browser.

## 3. Words on the site

- [x] **Claude:** rewrite the home page title, description, heading and intro around the target searches, on a branch for review.
- [x] **Claude:** add a short "who it is for" section to the home page.
- [x] **Claude:** add FAQ answers for the questions found in research.
- [x] **Claude:** review each lesson's page title and description against how people search for that topic.
  Titles already follow the search pattern ("Ser vs estar in Catalan"), so they stay; descriptions now say the lesson is in English.
  Revisit single titles with Search Console data (section 6).
- [ ] **Liam:** review and approve the changes before they are deployed.

## 4. Technical checks

Lighthouse (mobile, live site, 17 December 2026): home 87 performance, 100 accessibility, 100 best practices, 100 SEO; Ser vs Estar 99 / 93 / 100 / 100.
Fixed: CSS and JS sent uncompressed (nginx gzip), static files never cached (versioned URLs, one-year cache), Google Fonts blocking the first paint (served from the site), oversized screenshots (WebP), and the Learn/Test tabs marked up as a tablist of links (now a nav).
All 23 sitemap pages are reachable by links from the home page; every image has alt text; every page has a description and share tags, and no two descriptions are the same.

- [x] **Claude:** run a Lighthouse check on the home page and a lesson page, on mobile, and fix anything it finds.
- [x] **Claude:** check that every public page is linked from another public page, so search engines can reach it without the sitemap.
- [x] **Claude:** check image alt text and the share preview (title, description, image) on every public page.

## 5. Links from other sites

- [x] **Claude:** list communities and resource lists where Catalan learners look for help (for example r/catalan, r/Barcelona, expat forums, and lists of Catalan learning resources).
- [x] **Claude:** draft a post for each community and a short email to each list owner, for Liam to edit.
  Drafts are in `outreach.md`.
- [ ] **Liam:** post in the communities and send the emails from his own accounts.
- [x] **Liam:** decide whether to do a launch post (for example Show HN or Product Hunt), and post it.
  Decided (18 December 2026): no launch post for now; Liam will keep using and improving the app first.

## 6. Review the results

- [ ] **Claude:** from the Search Console data, find the searches where La Queta appears but is rarely clicked, and rewrite those pages' titles and descriptions.
- [ ] **Claude:** suggest the next lessons or pages to add, from searches that have no good page on the site yet.
