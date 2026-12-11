# Cross-destination analysis: fixed before any Japanese model answer was analysed

Written 2026-12-10 14:32 KST. At this time the Japanese behavioral record (`data/jp_truth_cells.csv`) existed and the
Japanese belief requests were still being collected; no accuracy statistic had been computed on them.

## Shared origins (17)
China, Taiwan, Hong Kong, Thailand, Singapore, Malaysia, Indonesia, the Philippines, Vietnam, India,
the United Kingdom, Germany, France, Russia, the United States, Canada, Australia.
(Korea only: Japan, the Middle East, Mongolia. Japan only: South Korea, Italy, Spain.)

## Shared items (20)
Trip profile (10, same keys in both destinations): leisure, business, firsttime, group, female, under30, over50, week,
verysat, revisit. Wording differs where the surveys differ (5-point versus 7-point satisfaction and return scales,
7 nights versus 7 days, group package tour versus group tour).

Activities (10 pairs, Korea key = Japan key):
food = food; shopping = shopping; nature = nature; museum = museum; tradition = tradition; kpop = popculture;
perform = perform; amusement = themepark; medical = medical; sportwatch = sportwatch.

Not matched and left out: Korea wellness, heritage, festival, nightlife, beauty, sportplay (the Korean item includes
skiing, the Japanese survey separates it); Japan sake, ryokan, onsen, downtown, ski, sportplay, rural, seasons, anime, daily.

## Quantities
Within each destination the shared 17 x 20 block is double-centered (D_kr, D_jp), for the survey and for each model.
  portable part  = (D_kr + D_jp) / 2    what an origin does more or less than others in both destinations
  specific part  = (D_kr - D_jp) / 2    what an origin does differently in one destination than in the other
Reported for the survey and for each model: correlation of D_kr with D_jp; variance share of the specific part;
share captured (slope) of the survey's portable part and of its specific part by the model's corresponding part.
Benchmark for what is measurable: the same slopes with the 2024 survey as the predictor of the 2025 survey.

## Expectations stated in advance
E1. Model beliefs about an origin are more similar across the two destinations than the origin's behavior is
    (correlation of D_kr with D_jp is higher for models than for the survey).
E2. Models capture more of the portable part than of the specific part.
Both are reported whichever way they come out.
