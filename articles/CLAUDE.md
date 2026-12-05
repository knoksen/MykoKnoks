# Instructions for Claude: MykoKnoks articles

This folder publishes https://mykoknoks.jarlhalla.com/articles/. Once the VPS pull is installed
(claude/Deploy-MykoKnoksArticles.ps1 in the JarlhallaGroup project), anything under
`articles/site/articles/` on `main` goes live within about 10 minutes. Treat `main` as production.

## Hard rules

1. Never push article changes to `main` without an approval recorded in Notion: either (a) a page in the Jarlhalla Editorial Calendar whose title starts with `APPROVED — MykoKnoks:` and names the article, or (b) the 3-day objection period below has passed for a `DRAFT — MykoKnoks:` page. Drafts go to a branch `draft/myko-<slug>`.
   - **3-day objection period (Jarle's decision, 5 December 2026):** a draft counts as approved when at least 3 full days have passed since the last commit on its draft branch, and neither the page body nor its comments contain `STOPP` (any case) or corrections not yet worked in. If Jarle has written corrections, apply them to the draft branch, write `Rettelser innarbeidet <YYYY-MM-DD>` at the top of the page, and wait 3 new days from that commit. When publishing under (b), first rename the page `APPROVED — MykoKnoks: <title>` and add the line `Auto-godkjent <YYYY-MM-DD> etter 3 dager uten innsigelse` at the top. Every new draft page gets the line `Publiseres automatisk tidligst <date> hvis du ikke skriver STOPP her.`
2. This pipeline only changes files inside `articles/`. Never touch app code, data, workflows or the root README from here. The live front page and `/app/` are not in this folder.
3. Never put secrets, tokens, personal data, exact localities or observer identities in this repo. It is public.
4. Do not delete or rewrite published articles. Corrections only when Jarle or the Notion page asks; set `"updated"`.
5. Run `python3 articles/build/build.py` and commit `articles/content/`, `articles/images/` and `articles/site/` together. A commit where `site/` does not match the sources is a bug.
6. Never give species identification, edibility, consumption, medicinal or cultivation-for-consumption advice.

## Editorial standard

- Audience: researchers, architects, engineers, material developers and students in Norway and the Nordics. English, with `no_title`, `no_summary` (60–110 words) and `no_dek` (one sentence) in Norwegian.
- Themes: mycelium composites (insulation, panels, acoustic and packaging materials), fungal biomanufacturing on agricultural and wood residues, fungal decay, mould and durability of bio-based building materials, fungi for upcycling and bioremediation, and the standards, testing and regulation that decide whether such materials can be used (EU CPR, EPD/EN 15804, fire and moisture testing, TEK17 where relevant).
- Each article is anchored in one recent research result (preferably peer-reviewed, within about 12 months; preprints labelled as not peer-reviewed). State study, date, method, scale and limitations. Separate what the study shows, what is a proposal or hearing, and the article's own assessment. Write the month of checking into the text.
- At least five verifiable sources, primary first (DOI, EUR-Lex, standards bodies, SINTEF, NTNU, RISE, VTT, Enova, dibk.no). Number them `[1]`… in the text; `## Sources` is a numbered list with title, link and date. Never invent a source, figure, test result, clause number or quote. BioBuild Evidence Lab figures are unverified and must not be used as facts.
- No claims of MykoKnoks or Jarlhalla research results, partners or certifications.
- End with `## What this means for MykoKnoks` (marked as the article's view), optionally related reading (only URLs confirmed HTTP 200), and a one-line disclaimer in italics.
- Check for duplicates in `articles/content/`, the Notion calendar, sustainarc.jarlhalla.com/articles/ and jarlhalla.com.
- Plain, precise sentences. No hype, no emojis.

## Front matter (JSON, then a line `---`)

Fields: `slug` (= file name), `title`, `seo_title` (≤ 60), `description` (≤ 160), `dek`, `date`, `updated`, `minutes`, `tags`, `image`, `image_alt`, `no_title`, `no_summary`, `no_dek`. The build checks these.

## Illustrations

One SVG per article in `articles/images/<image>.svg`, 1200×675, `viewBox="0 0 1200 675"`, with `<title>` and `aria-label`. Flat editorial style in the landing page palette: paper `#FAF8F3`, band `#E8ECDF`, warm `#F2E3D8`, ink `#14332E`, leaf `#3F7A55`, soft leaf `#B5CBA0`, accent `#A6481F`, line `#D5DACC`. Explain the idea, keep important content within y = 22…652, no photos, logos or real people. Render to PNG and look at it.

## After a merge to main

Check `https://mykoknoks.jarlhalla.com/articles/<slug>/` returns 200 and shows the title, and `/articles/` lists it. Then rename the Notion page `PUBLISHED — MykoKnoks: …` with date and live URL. If not live after 30 minutes, report it (VPS log `/var/log/mykoknoks-articles-pull.log`).
