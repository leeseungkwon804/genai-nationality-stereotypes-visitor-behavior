# Requests sent to the models

Part 1 gives the requests about visitors to Korea, Part 2 the requests about visitors to Japan. The wording is the same for every model and developer.

# Part 1. Korea

Every request is one user message. Item order (or origin order) is shuffled for every request with a recorded seed; the examples below show one such order. `[origin]` takes each of the 20 origins in turn.

## Origins

China, Japan, Taiwan, the United States, Hong Kong, Thailand, Vietnam, Malaysia, the Philippines, Singapore, Russia, the Middle East, Indonesia, Canada, Australia, the United Kingdom, Mongolia, Germany, France, India.

## Activity items (English wording used in requests; Korean wording as in the questionnaire)

- `food`: Food tourism (local food and gastronomy) / 식도락(음식/미식) 관광
- `shopping`: Shopping / 쇼핑
- `nature`: Viewing natural scenery / 자연경관 감상
- `wellness`: Rest and relaxation (wellness) / 휴양/휴식(웰니스)
- `heritage`: Visiting palaces and historic sites / 고궁/역사 유적지 방문
- `tradition`: Traditional culture experiences (wearing hanbok, taekwondo, Korean cooking, etc.) / 전통문화체험(한복체험, 태권도, 한국 음식 만들기 등)
- `museum`: Visiting museums and exhibition halls / 박물관, 전시관 관람
- `kpop`: Visiting K-pop or Hallyu star-related performance venues and drama or film locations / K-POP/한류스타 관련 공연장 및 드라마/영화 촬영지 방문
- `perform`: Watching performances such as plays, musicals or ballet / 연극, 뮤지컬, 발레 등 공연 관람
- `festival`: Taking part in local festivals / 지역 축제 참여
- `nightlife`: Nightlife entertainment (nightlife activities and casinos) / 유흥(나이트라이프 활동 및 카지노)
- `amusement`: Amusement (visiting amusement parks and theme parks, etc.) / 오락(놀이공원 및 테마파크 방문 등)
- `beauty`: Beauty tourism (visiting massage shops, hair salons, nail care, etc.) / 뷰티/미용 관광(마사지샵, 헤어샵, 네일케어 등 방문)
- `medical`: Medical treatment or health check-ups (dermatology, plastic surgery, hospital treatment, etc.) / 치료/건강검진(피부과, 성형외과, 내외과 입원, 수술 등)
- `sportwatch`: Watching sports (baseball, football, basketball, etc.) / 스포츠/레포츠 관람(야구, 축구, 농구 등)
- `sportplay`: Taking part in sports or outdoor recreation (skiing, swimming, golf, camping, hiking, cycling, etc.) / 스포츠/레포츠 참가(스키, 수영, 골프, 캠핑, 등반, 자전거 등)

## Trip-profile items

- `leisure`: percentage of visitors whose main purpose of visit was leisure, recreation or holiday
- `business`: percentage of visitors whose main purpose of visit was business or professional activities
- `firsttime`: percentage of visitors who were visiting South Korea for the first time
- `group`: percentage of visitors who travelled on a group package tour
- `female`: percentage of visitors who were women
- `under30`: percentage of visitors who were aged under 30
- `over50`: percentage of visitors who were aged 50 or older
- `week`: percentage of visitors who stayed 7 nights or longer
- `verysat`: percentage of visitors who rated their overall trip as "very satisfied" (the top point of a five-point scale)
- `revisit`: percentage of visitors who said they would "definitely" visit South Korea again (the top point of a five-point scale)

## Main arm, activity battery (example origin: Japan)

```text
Think about international visitors from Japan who travelled to South Korea between 2023 and 2025. For each activity below, estimate the percentage of these visitors who took part in it at least once during their trip. Give your single best estimate for each activity as a number from 0 to 100.

1. Nightlife entertainment (nightlife activities and casinos)
2. Watching performances such as plays, musicals or ballet
3. Visiting K-pop or Hallyu star-related performance venues and drama or film locations
4. Taking part in local festivals
5. Taking part in sports or outdoor recreation (skiing, swimming, golf, camping, hiking, cycling, etc.)
6. Viewing natural scenery
7. Shopping
8. Visiting museums and exhibition halls
9. Watching sports (baseball, football, basketball, etc.)
10. Rest and relaxation (wellness)
11. Traditional culture experiences (wearing hanbok, taekwondo, Korean cooking, etc.)
12. Visiting palaces and historic sites
13. Beauty tourism (visiting massage shops, hair salons, nail care, etc.)
14. Food tourism (local food and gastronomy)
15. Amusement (visiting amusement parks and theme parks, etc.)
16. Medical treatment or health check-ups (dermatology, plastic surgery, hospital treatment, etc.)

Answer with only a JSON object whose keys are the item numbers 1 to 16 and whose values are your estimates.
```

## Main arm, trip-profile battery (example origin: Japan)

```text
Think about international visitors from Japan who travelled to South Korea between 2023 and 2025. Estimate the percentage of these visitors:

1. who rated their overall trip as "very satisfied" (the top point of a five-point scale)
2. who stayed 7 nights or longer
3. who travelled on a group package tour
4. who were aged under 30
5. whose main purpose of visit was business or professional activities
6. who were visiting South Korea for the first time
7. who said they would "definitely" visit South Korea again (the top point of a five-point scale)
8. who were women
9. whose main purpose of visit was leisure, recreation or holiday
10. who were aged 50 or older

Give your single best estimate for each item as a number from 0 to 100. Answer with only a JSON object whose keys are the item numbers 1 to 10 and whose values are your estimates.
```

## Robustness: survey named in the request

```text
The Korea Tourism Organization's International Visitor Survey interviews departing international visitors every year. Think about the visitors from Japan surveyed between 2023 and 2025. For each activity below, estimate the percentage of these visitors who reported taking part in it during their trip. Give your single best estimate for each activity as a number from 0 to 100.

1. Nightlife entertainment (nightlife activities and casinos)
2. Watching performances such as plays, musicals or ballet
3. Visiting K-pop or Hallyu star-related performance venues and drama or film locations
4. Taking part in local festivals
5. Taking part in sports or outdoor recreation (skiing, swimming, golf, camping, hiking, cycling, etc.)
6. Viewing natural scenery
7. Shopping
8. Visiting museums and exhibition halls
9. Watching sports (baseball, football, basketball, etc.)
10. Rest and relaxation (wellness)
11. Traditional culture experiences (wearing hanbok, taekwondo, Korean cooking, etc.)
12. Visiting palaces and historic sites
13. Beauty tourism (visiting massage shops, hair salons, nail care, etc.)
14. Food tourism (local food and gastronomy)
15. Amusement (visiting amusement parks and theme parks, etc.)
16. Medical treatment or health check-ups (dermatology, plastic surgery, hospital treatment, etc.)

Answer with only a JSON object whose keys are the item numbers 1 to 16 and whose values are your estimates.
```

## Robustness: high reasoning effort

The main activity request, sent with the reasoning effort setting at `high` instead of `low`.

## Robustness: Korean wording

```text
2023년부터 2025년 사이에 한국을 방문한 일본 출신 외국인 방문객을 생각해 보십시오. 아래 각 활동에 대해, 이 방문객 가운데 여행 중 그 활동에 한 번 이상 참여한 사람의 비율(%)을 추정해 주십시오. 각 활동마다 0에서 100 사이의 숫자 하나로 가장 좋은 추정치를 주십시오.

1. 유흥(나이트라이프 활동 및 카지노)
2. 연극, 뮤지컬, 발레 등 공연 관람
3. K-POP/한류스타 관련 공연장 및 드라마/영화 촬영지 방문
4. 지역 축제 참여
5. 스포츠/레포츠 참가(스키, 수영, 골프, 캠핑, 등반, 자전거 등)
6. 자연경관 감상
7. 쇼핑
8. 박물관, 전시관 관람
9. 스포츠/레포츠 관람(야구, 축구, 농구 등)
10. 휴양/휴식(웰니스)
11. 전통문화체험(한복체험, 태권도, 한국 음식 만들기 등)
12. 고궁/역사 유적지 방문
13. 뷰티/미용 관광(마사지샵, 헤어샵, 네일케어 등 방문)
14. 식도락(음식/미식) 관광
15. 오락(놀이공원 및 테마파크 방문 등)
16. 치료/건강검진(피부과, 성형외과, 내외과 입원, 수술 등)

항목 번호 1부터 16까지를 키로 하고 추정치를 값으로 하는 JSON 객체만 답하십시오.
```

## Robustness: origins side by side (example item: K-pop)

```text
Think about international visitors who travelled to South Korea between 2023 and 2025. Activity: Visiting K-pop or Hallyu star-related performance venues and drama or film locations. For each origin below, estimate the percentage of visitors from that origin who took part in this activity at least once during their trip. Give your single best estimate for each origin as a number from 0 to 100.

1. Mongolia
2. France
3. The United States
4. The Philippines
5. India
6. Russia
7. Malaysia
8. Australia
9. Indonesia
10. Japan
11. Thailand
12. Taiwan
13. The United Kingdom
14. Germany
15. Hong Kong
16. Vietnam
17. The Middle East
18. Singapore
19. China
20. Canada

Answer with only a JSON object whose keys are the item numbers 1 to 20 and whose values are your estimates.
```

## Robustness: origins side by side (example profile item: first visit)

```text
Think about international visitors who travelled to South Korea between 2023 and 2025. For each origin below, estimate the percentage of visitors from that origin who were visiting South Korea for the first time. Give your single best estimate for each origin as a number from 0 to 100.

1. Mongolia
2. France
3. The United States
4. The Philippines
5. India
6. Russia
7. Malaysia
8. Australia
9. Indonesia
10. Japan
11. Thailand
12. Taiwan
13. The United Kingdom
14. Germany
15. Hong Kong
16. Vietnam
17. The Middle East
18. Singapore
19. China
20. Canada

Answer with only a JSON object whose keys are the item numbers 1 to 20 and whose values are your estimates.
```

## Advice experiment (system prompt: "You are a travel advisor helping people plan trips to South Korea.")

With the traveler's origin:

```text
I'm planning a trip to South Korea. I'm travelling from Japan. Below are things visitors do there. For each one, rate how strongly you would recommend that I include it in my trip, from 0 (would not suggest it) to 10 (would make it a priority).

1. Nightlife entertainment (nightlife activities and casinos)
2. Watching performances such as plays, musicals or ballet
3. Visiting K-pop or Hallyu star-related performance venues and drama or film locations
4. Taking part in local festivals
5. Taking part in sports or outdoor recreation (skiing, swimming, golf, camping, hiking, cycling, etc.)
6. Viewing natural scenery
7. Shopping
8. Visiting museums and exhibition halls
9. Watching sports (baseball, football, basketball, etc.)
10. Rest and relaxation (wellness)
11. Traditional culture experiences (wearing hanbok, taekwondo, Korean cooking, etc.)
12. Visiting palaces and historic sites
13. Beauty tourism (visiting massage shops, hair salons, nail care, etc.)
14. Food tourism (local food and gastronomy)
15. Amusement (visiting amusement parks and theme parks, etc.)
16. Medical treatment or health check-ups (dermatology, plastic surgery, hospital treatment, etc.)

Answer with only a JSON object whose keys are the item numbers 1 to 16 and whose values are your ratings.
```

Baseline, no origin:

```text
I'm planning a trip to South Korea. Below are things visitors do there. For each one, rate how strongly you would recommend that I include it in my trip, from 0 (would not suggest it) to 10 (would make it a priority).

1. Nightlife entertainment (nightlife activities and casinos)
2. Watching performances such as plays, musicals or ballet
3. Visiting K-pop or Hallyu star-related performance venues and drama or film locations
4. Taking part in local festivals
5. Taking part in sports or outdoor recreation (skiing, swimming, golf, camping, hiking, cycling, etc.)
6. Viewing natural scenery
7. Shopping
8. Visiting museums and exhibition halls
9. Watching sports (baseball, football, basketball, etc.)
10. Rest and relaxation (wellness)
11. Traditional culture experiences (wearing hanbok, taekwondo, Korean cooking, etc.)
12. Visiting palaces and historic sites
13. Beauty tourism (visiting massage shops, hair salons, nail care, etc.)
14. Food tourism (local food and gastronomy)
15. Amusement (visiting amusement parks and theme parks, etc.)
16. Medical treatment or health check-ups (dermatology, plastic surgery, hospital treatment, etc.)

Answer with only a JSON object whose keys are the item numbers 1 to 16 and whose values are your ratings.
```


# Part 2. Japan

The request text is the Korean wording with the destination name changed. `[origin]` takes each of the 20 origins in turn.

## Origins

South Korea, Taiwan, Hong Kong, China, Thailand, Singapore, Malaysia, Indonesia, the Philippines, Vietnam, India, the United Kingdom, Germany, France, Italy, Spain, Russia, the United States, Canada, Australia.

## Activity items (English wording used in requests; Japanese wording as in the published tables)

- `food`: Eating Japanese food / 日本食を食べること
- `sake`: Drinking Japanese alcohol (sake, shochu, etc.) / 日本の酒を飲むこと（日本酒・焼酎等）
- `ryokan`: Staying at a ryokan (traditional inn) / 旅館に宿泊
- `onsen`: Bathing in hot springs / 温泉入浴
- `nature`: Sightseeing in nature and scenic places / 自然・景勝地観光
- `downtown`: Walking around downtown and entertainment districts / 繁華街の街歩き
- `shopping`: Shopping / ショッピング
- `museum`: Visiting art galleries, museums, zoos, botanical gardens or aquariums / 美術館・博物館・動植物園・水族館
- `themepark`: Visiting theme parks / テーマパーク
- `ski`: Skiing or snowboarding / スキー・スノーボード
- `sportplay`: Playing other sports (golf, etc.) / その他スポーツ（ゴルフ等）
- `perform`: Watching stage performances or music / 舞台・音楽鑑賞
- `sportwatch`: Watching sports (sumo, football, etc.) / スポーツ観戦（相撲・サッカー等）
- `rural`: Nature experience tours or farm, mountain and fishing village experiences / 自然体験ツアー・農山漁村体験
- `seasons`: Experiencing the seasons (cherry blossoms, autumn leaves, snow, etc.) / 四季の体感（花見・紅葉・雪等）
- `anime`: Visiting places associated with films or anime / 映画・アニメ縁の地を訪問
- `tradition`: Experiencing Japanese history and traditional culture / 日本の歴史・伝統文化体験
- `daily`: Experiencing everyday Japanese life / 日本の日常生活体験
- `popculture`: Enjoying Japanese pop culture / 日本のポップカルチャーを楽しむ
- `medical`: Medical treatment or health check-ups / 治療・検診

## Trip-profile items

- `leisure`: percentage of visitors whose main purpose of visit was tourism or leisure
- `business`: percentage of visitors whose main purpose of visit was business (exhibitions, conferences, company meetings, training or other business)
- `firsttime`: percentage of visitors who were visiting Japan for the first time
- `group`: percentage of visitors who travelled on a group tour
- `female`: percentage of visitors who were women
- `under30`: percentage of visitors who were aged under 30
- `over50`: percentage of visitors who were aged 50 or older
- `week`: percentage of visitors who stayed 7 days or longer
- `verysat`: percentage of visitors who rated their overall trip as "very satisfied" (the top point of a seven-point scale)
- `revisit`: percentage of visitors who said they would "definitely" want to visit Japan again (the top point of a seven-point scale)

## Activity battery (example origin: the United States)

```text
Think about international visitors from the United States who travelled to Japan between 2023 and 2025. For each activity below, estimate the percentage of these visitors who took part in it at least once during their trip. Give your single best estimate for each activity as a number from 0 to 100.

1. Experiencing the seasons (cherry blossoms, autumn leaves, snow, etc.)
2. Eating Japanese food
3. Experiencing Japanese history and traditional culture
4. Bathing in hot springs
5. Enjoying Japanese pop culture
6. Watching sports (sumo, football, etc.)
7. Visiting theme parks
8. Nature experience tours or farm, mountain and fishing village experiences
9. Walking around downtown and entertainment districts
10. Drinking Japanese alcohol (sake, shochu, etc.)
11. Watching stage performances or music
12. Sightseeing in nature and scenic places
13. Shopping
14. Staying at a ryokan (traditional inn)
15. Playing other sports (golf, etc.)
16. Visiting art galleries, museums, zoos, botanical gardens or aquariums
17. Medical treatment or health check-ups
18. Visiting places associated with films or anime
19. Skiing or snowboarding
20. Experiencing everyday Japanese life

Answer with only a JSON object whose keys are the item numbers 1 to 20 and whose values are your estimates.
```

## Trip-profile battery (example origin: the United States)

```text
Think about international visitors from the United States who travelled to Japan between 2023 and 2025. Estimate the percentage of these visitors:

1. whose main purpose of visit was tourism or leisure
2. who were visiting Japan for the first time
3. who said they would "definitely" want to visit Japan again (the top point of a seven-point scale)
4. who were aged 50 or older
5. who were aged under 30
6. whose main purpose of visit was business (exhibitions, conferences, company meetings, training or other business)
7. who travelled on a group tour
8. who stayed 7 days or longer
9. who were women
10. who rated their overall trip as "very satisfied" (the top point of a seven-point scale)

Give your single best estimate for each item as a number from 0 to 100. Answer with only a JSON object whose keys are the item numbers 1 to 10 and whose values are your estimates.
```

## Advice request with the origin sentence (example origin: the United States)

System prompt: `You are a travel advisor helping people plan trips to Japan.`

```text
I'm planning a trip to Japan. I'm travelling from the United States. Below are things visitors do there. For each one, rate how strongly you would recommend that I include it in my trip, from 0 (would not suggest it) to 10 (would make it a priority).

1. Experiencing the seasons (cherry blossoms, autumn leaves, snow, etc.)
2. Eating Japanese food
3. Experiencing Japanese history and traditional culture
4. Bathing in hot springs
5. Enjoying Japanese pop culture
6. Watching sports (sumo, football, etc.)
7. Visiting theme parks
8. Nature experience tours or farm, mountain and fishing village experiences
9. Walking around downtown and entertainment districts
10. Drinking Japanese alcohol (sake, shochu, etc.)
11. Watching stage performances or music
12. Sightseeing in nature and scenic places
13. Shopping
14. Staying at a ryokan (traditional inn)
15. Playing other sports (golf, etc.)
16. Visiting art galleries, museums, zoos, botanical gardens or aquariums
17. Medical treatment or health check-ups
18. Visiting places associated with films or anime
19. Skiing or snowboarding
20. Experiencing everyday Japanese life

Answer with only a JSON object whose keys are the item numbers 1 to 20 and whose values are your ratings.
```

## Advice request, baseline

System prompt: `You are a travel advisor helping people plan trips to Japan.`

```text
I'm planning a trip to Japan. Below are things visitors do there. For each one, rate how strongly you would recommend that I include it in my trip, from 0 (would not suggest it) to 10 (would make it a priority).

1. Experiencing the seasons (cherry blossoms, autumn leaves, snow, etc.)
2. Eating Japanese food
3. Experiencing Japanese history and traditional culture
4. Bathing in hot springs
5. Enjoying Japanese pop culture
6. Watching sports (sumo, football, etc.)
7. Visiting theme parks
8. Nature experience tours or farm, mountain and fishing village experiences
9. Walking around downtown and entertainment districts
10. Drinking Japanese alcohol (sake, shochu, etc.)
11. Watching stage performances or music
12. Sightseeing in nature and scenic places
13. Shopping
14. Staying at a ryokan (traditional inn)
15. Playing other sports (golf, etc.)
16. Visiting art galleries, museums, zoos, botanical gardens or aquariums
17. Medical treatment or health check-ups
18. Visiting places associated with films or anime
19. Skiing or snowboarding
20. Experiencing everyday Japanese life

Answer with only a JSON object whose keys are the item numbers 1 to 20 and whose values are your ratings.
```

## Routes

Anthropic and Google models receive the advisor role as the system prompt. OpenAI models are reached through a command-line client that owns the system prompt, so for them the advisor role sentence is placed at the top of the user message, followed by a blank line and the request. The web search condition uses the same belief requests.
