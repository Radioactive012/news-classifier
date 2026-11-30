# Live test: real articles and edge cases

Run on 01 December 2026 against https://news-classifier.assetdesk-archive-20261016.workers.dev (the live site, through its /api).

## Real articles

**30 / 42 correct** (71%) on today's articles from BBC News, The Guardian and The Hindu. The section an outlet filed a story under is taken as its true category. 0 request(s) failed.

| Outlet | Correct |
|---|---|
| BBC | 10 / 15 |
| Guardian | 10 / 15 |
| The Hindu | 10 / 12 |

| Outlet | Section | Headline | Prediction | Also related |
|---|---|---|---|---|
| BBC | sport | [Man City contact Pro Ref over five incidents in Arsenal draw](https://www.bbc.co.uk/sport/football/articles/c68x019reje4o?at_medium=RSS&at_campaign=rss) | ✅ sport (100%) |  |
| BBC | sport | [VAR-style manager challenges set for EFL Trophy trial](https://www.bbc.co.uk/sport/football/articles/cqj6lnnlj0w2o?at_medium=RSS&at_campaign=rss) | ✅ sport (100%) |  |
| BBC | sport | [Tactics, January spending and financial fears as Man Utd face relegation fight](https://www.bbc.co.uk/sport/football/articles/c64gnwre1z9wo?at_medium=RSS&at_campaign=rss) | ❌ business (63%) | sport |
| BBC | politics | [Burnham warns AI reaching a 'tipping point' as he calls for new safeguards](https://www.bbc.co.uk/news/articles/cmx28pdqp3r3o?at_medium=RSS&at_campaign=rss) | ❌ tech (99%) |  |
| BBC | politics | [Nick Eardley: Burnham wants to lead on AI security - but agreement won't be easy](https://www.bbc.co.uk/news/articles/c8n501602qwzo?at_medium=RSS&at_campaign=rss) | ❌ tech (98%) |  |
| BBC | politics | [Chancellor to advise households to consider fixing energy prices ahead of January increase](https://www.bbc.co.uk/news/articles/cm4gnp924ed8o?at_medium=RSS&at_campaign=rss) | ❌ business (99%) |  |
| BBC | business | [Should I fix my energy bill? Four things to consider as prices soar](https://www.bbc.co.uk/news/articles/crm4rygl4m3o?at_medium=RSS&at_campaign=rss) | ✅ business (98%) |  |
| BBC | business | [Chancellor to advise households to consider fixing energy prices ahead of January increase](https://www.bbc.co.uk/news/articles/cm4gnp924ed8o?at_medium=RSS&at_campaign=rss) | ✅ business (99%) |  |
| BBC | business | [Three questions facing Nvidia's Jensen Huang as he appears before Congress](https://www.bbc.co.uk/news/articles/c6174w90yr4eo?at_medium=RSS&at_campaign=rss) | ✅ business (51%) | tech |
| BBC | tech | [DWP cyber attack likely carried out using AI, says Burnham](https://www.bbc.co.uk/news/articles/cm0evxd9x850o?at_medium=RSS&at_campaign=rss) | ✅ tech (98%) |  |
| BBC | tech | [Three questions facing Nvidia's Jensen Huang as he appears before Congress](https://www.bbc.co.uk/news/articles/c6174w90yr4eo?at_medium=RSS&at_campaign=rss) | ❌ business (51%) | tech |
| BBC | tech | [Pensions and benefits services still down after 'cyber incident'](https://www.bbc.co.uk/news/articles/cm1wrgqyq4d8o?at_medium=RSS&at_campaign=rss) | ✅ tech (99%) |  |
| BBC | entertainment | [BBC funding must be 'fair to everyone', PM says after licence fee speculation](https://www.bbc.co.uk/news/articles/c3ewv4nkw8dno?at_medium=RSS&at_campaign=rss) | ✅ entertainment (85%) |  |
| BBC | entertainment | [PM says Channel 4 must 'listen carefully' to abuse victims over Huw Edwards film](https://www.bbc.co.uk/news/articles/c9ly4zz6vr22o?at_medium=RSS&at_campaign=rss) | ✅ entertainment (96%) |  |
| BBC | entertainment | [Rihanna speaks about 'terrifying' drive-by shooting at her home for first time](https://www.bbc.co.uk/news/articles/cr0jxd6w5zevo?at_medium=RSS&at_campaign=rss) | ✅ entertainment (97%) |  |
| Guardian | sport | [Nations Championship 2026 awards: from Dupont magic to the miracle of Cardiff](https://www.theguardian.com/sport/2026/nov/30/nations-championship-2026-awards-antoine-dupont-miracle-cardiff-rugby-union) | ✅ sport (100%) |  |
| Guardian | sport | [Manchester City cheats verdict leaves feeling in squad that referees are doing them no favours](https://www.theguardian.com/football/2026/nov/30/manchester-city-feeling-in-squad-referees-no-favours-cheats-verdict-arsenal-premier-league) | ✅ sport (100%) |  |
| Guardian | sport | [A World Cup walkover? Five big questions before England’s playoff against Ukraine - Suzanne Wrack](https://www.theguardian.com/football/2026/nov/30/england-women-world-cup-playoff-ukraine-qualifiers-sarina-wiegman-lionesses) | ✅ sport (100%) |  |
| Guardian | politics | [Spelling and grammar tests for primary school leavers to be scrapped in England](https://www.theguardian.com/education/2026/nov/30/gcse-exam-time-cut-england-curriculum-education) | ✅ politics (94%) |  |
| Guardian | politics | [Labour on collision course with unions as workers face real-terms pay cut next year](https://www.theguardian.com/society/2026/nov/30/labour-unions-public-sector-pay-real-terms-cut) | ❌ business (76%) | politics |
| Guardian | politics | [Burnham calls for global action on AI to avoid ‘significant harm’](https://www.theguardian.com/politics/2026/nov/30/andy-burnham-global-action-ai-avoid-significant-harm) | ❌ tech (99%) |  |
| Guardian | business | [Anthropic to announce it has cracked advanced data protection encryption](https://www.theguardian.com/technology/2026/nov/30/anthropic-to-announce-it-has-cracked-encryption-designed-to-protect-against-quantum-computers) | ❌ tech (100%) |  |
| Guardian | business | [Scottish Mortgage manager warns over ‘fraudulent’ claims it is in liquidation](https://www.theguardian.com/business/2026/nov/30/baillie-gifford-scottish-mortgage-investment-trust-false-claims-baillie-gifford) | ✅ business (96%) |  |
| Guardian | business | [Burnham calls for global action on AI to avoid ‘significant harm’](https://www.theguardian.com/politics/2026/nov/30/andy-burnham-global-action-ai-avoid-significant-harm) | ❌ tech (99%) |  |
| Guardian | tech | [Burnham calls for global action on AI to avoid ‘significant harm’](https://www.theguardian.com/politics/2026/nov/30/andy-burnham-global-action-ai-avoid-significant-harm) | ✅ tech (99%) |  |
| Guardian | tech | [Benefits recipients warned about fraud risk amid DWP hack](https://www.theguardian.com/society/2026/nov/30/benefits-recipients-warned-about-risk-amid-dwp-hack) | ✅ tech (95%) |  |
| Guardian | tech | [Nvidia’s Jensen Huang to face House questioning after affair with alleged Chinese spy](https://www.theguardian.com/technology/2026/nov/30/nvidia-jensen-huang-house-panels) | ✅ tech (47%) | politics, business |
| Guardian | entertainment | [David Mitchell would be perfect as Q – if Roger Moore were still James Bond](https://www.theguardian.com/film/2026/nov/30/david-mitchell-would-be-perfect-as-q-if-roger-moore-were-still-james-bond) | ✅ entertainment (100%) |  |
| Guardian | entertainment | [Post your questions for Toby Stephens](https://www.theguardian.com/film/2026/nov/30/post-your-questions-for-toby-stephens) | ✅ entertainment (100%) |  |
| Guardian | entertainment | [DreamQuil review – Elizabeth Banks and John C Reilly lead line is Stepford Wives-ish domestic-robot satire](https://www.theguardian.com/film/2026/nov/30/dreamquil-review-elizabeth-banks-and-john-c-reilly-lead-line-is-stepford-wives-ish-domestic-robot-satire) | ❌ tech (58%) | entertainment |
| The Hindu | sport | [Padikkal has worked hard to improve his technique: Kotak](https://www.thehindu.com/sport/cricket/padikkal-has-worked-hard-to-improve-his-technique-kotak/article71761384.ece) | ✅ sport (80%) | business |
| The Hindu | sport | [World chess championship: Sindarov doubles the trouble for Gukesh](https://www.thehindu.com/sport/world-chess-championship-sindarov-doubles-the-trouble-for-gukesh/article71762675.ece) | ✅ sport (98%) |  |
| The Hindu | sport | [PWL auction: UP Dominators buys Sujeet for a record fee of ₹67 lakh](https://www.thehindu.com/sport/pwl-up-dominators-buys-sujeet-for-a-record-fee-of-67-lakh/article71762296.ece) | ❌ business (59%) | sport |
| The Hindu | business | [Tata Sons Board clears listing plan, rejects Noel Tata’s restructuring proposal](https://www.thehindu.com/business/tata-sons-board-clears-listing-plan-rejects-noel-tatas-restructuring-proposal/article71761925.ece) | ✅ business (76%) | politics |
| The Hindu | business | [India’s 5G users to cross 1.2 bn by 2032 as data usage soars: Ericsson](https://www.thehindu.com/business/indias-5g-users-to-cross-12-bn-by-2032-as-data-usage-soars-ericsson/article71761449.ece) | ❌ tech (99%) |  |
| The Hindu | business | [BPCL’s ₹1.27-lakh cr. Andhra refinery to produce 5.4 MT of fuels, 3.4 MT of petrochemicals](https://www.thehindu.com/business/Industry/bpcls-127-lakh-cr-andhra-refinery-to-produce-54-mt-of-fuels-34-mt-of-petrochemicals/article71762385.ece) | ✅ business (97%) |  |
| The Hindu | tech | [Oura Ring 5 brings smaller, smarter health insights that complement care, says Jason Russell](https://www.thehindu.com/sci-tech/technology/oura-ring-5-smaller-smarter-health-insights-that-complement-care/article71759955.ece) | ✅ tech (67%) | business |
| The Hindu | tech | [Taiwan's Gigabyte traces AI servers reportedly found in China to Malaysian customer](https://www.thehindu.com/sci-tech/technology/taiwans-gigabyte-traces-ai-servers-reportedly-found-in-china-to-malaysian-customer/article71760049.ece) | ✅ tech (83%) | business |
| The Hindu | tech | [Smartphone prices surged around 17% in last 12 months, laptops and tablets rose 13.5% and 13.3%](https://www.thehindu.com/sci-tech/technology/smartphone-prices-surged-around-17-in-last-12-months-laptops-and-tablets-rose-135-and-133/article71753854.ece) | ✅ tech (95%) |  |
| The Hindu | entertainment | [‘Wings of Water’ by Sohan Lal zooms in on the indigenous Kuttanad duck and the need to save them](https://www.thehindu.com/entertainment/movies/sohan-lal-new-documentary-kuttand-duck/article71760272.ece) | ✅ entertainment (79%) | business |
| The Hindu | entertainment | [The eighth edition of Abhivyakti City Arts Project to kick off in Ahmedabad](https://www.thehindu.com/entertainment/art/the-eighth-edition-of-abhivyakti-city-arts-project-to-kick-off-in-ahmedabad/article71745928.ece) | ✅ entertainment (57%) | business |
| The Hindu | entertainment | [Abhinav Gomatam: We never treated ‘ENE Repeat’ like a cash cow](https://www.thehindu.com/entertainment/movies/abhinav-gomatam-we-never-treated-ene-repeat-like-a-cash-cow/article71760458.ece) | ✅ entertainment (100%) |  |

## Edge cases

**21 / 21** returned the expected status code.

| Input | Status | Expected | Result |
|---|---|---|---|
| Empty text | ✅ 422 | 422 | Please paste a news article first. |
| Only spaces and newlines | ✅ 422 | 422 | Please paste a news article first. |
| 19 words (one short) | ✅ 422 | 422 | The text is too short (19 words). Paste at least 20 words of an article. |
| Exactly 20 words | ✅ 200 | 200 | sport (100%) |
| Headline only, short | ✅ 422 | 422 | The text is too short (3 words). Paste at least 20 words of an article. |
| Very long article (truncated to 512 tokens) | ✅ 200 | 200 | sport (100%), truncated |
| Over 50,000 characters | ✅ 413 | 413 | The article is too long. Paste at most 50,000 characters. |
| ALL CAPS | ✅ 200 | 200 | sport (100%) |
| No punctuation, lowercase | ✅ 200 | 200 | sport (100%) |
| Emoji and symbols | ✅ 200 | 200 | sport (100%) |
| Pasted HTML | ✅ 200 | 200 | sport (99%) |
| Hindi (non-English) | ✅ 200 | 200 | politics (45%), related: business, entertainment, sport |
| Mixed topic: politics + business | ✅ 200 | 200 | politics (76%), related: business |
| Not news: a recipe | ✅ 200 | 200 | business (72%), related: entertainment, sport |
| Gibberish | ✅ 200 | 200 | tech (54%), related: business, entertainment, sport, politics |
| Numbers only | ✅ 200 | 200 | sport (47%), related: business, entertainment, politics |
| One word repeated | ✅ 200 | 200 | sport (99%) |
| Prompt injection text | ✅ 200 | 200 | sport (100%) |
| JSON-breaking characters | ✅ 200 | 200 | sport (100%) |
| GET on /predict | ✅ 405 | 405 |  |
| 300 KB raw upload | ✅ 413 | 413 |  |
