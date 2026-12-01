# App Store review notes (guideline 1.4.1 - medical apps)

Drugcopeia's dose calculator and interaction checker fall under App Store
guideline 1.4.1 ("medical apps that could provide inaccurate data or
information... must be released by a hospital, insurance company, university
or other approved entity, or... clearly disclosed methodology").

Positioning for submission (owner decision, 2026-12-01):

- Author and reviewer: Dr. Hussein El-Nagmy, pharmacist. Pharmacy is a
  regulated, licensed health profession; the app is authored and its clinical
  content reviewed by the pharmacist-owner. Every dose entry carries a
  machine-readable review block (reviewer + reviewedOn), and the pregnancy
  dataset carries a top-level review record. The review badge is shown in-app
  on every dose result.
- Methodology disclosure: every dose entry cites its sources (DailyMed
  product labels, WHO pocket book) in the entry itself, linked from the
  result card. The calculation is a single documented function
  (clinical-tools.js computeDose) with caps and a unit-tested suite.
- Scope limits shown in-app: pediatric weight-based doses only, five
  medicines, age and weight bounds enforced, every result carries
  "confirm with the product label" wording.
- Remaining content task before submission: migrate the pregnancy dataset off
  the retired FDA letter categories (A/B/C/D/X, abolished 2015) to current
  PLLR-style narrative summaries. The dataset already stores narrative text;
  the letter is display metadata to be replaced entry by entry.
