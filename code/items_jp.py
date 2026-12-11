# -*- coding: utf-8 -*-
"""Japan: origins and items, from the Japan Tourism Agency survey of international visitors
(訪日外国人消費動向調査 / インバウンド消費動向調査), calendar-year tables by nationality or region (21 groups)."""
NAT = {'韓国': 'South Korea', '台湾': 'Taiwan', '香港': 'Hong Kong', '中国': 'China', 'タイ': 'Thailand', 'シンガポール': 'Singapore', 'マレーシア': 'Malaysia',
       'インドネシア': 'Indonesia', 'フィリピン': 'the Philippines', 'ベトナム': 'Vietnam', 'インド': 'India', '英国': 'the United Kingdom', 'ドイツ': 'Germany',
       'フランス': 'France', 'イタリア': 'Italy', 'スペイン': 'Spain', 'ロシア': 'Russia', '米国': 'the United States', 'カナダ': 'Canada', 'オーストラリア': 'Australia'}
# key: (label in the survey tables, English wording used in requests)
ACT = {
 'food':      ('日本食を食べること', 'Eating Japanese food'),
 'sake':      ('日本の酒を飲むこと（日本酒・焼酎等）', 'Drinking Japanese alcohol (sake, shochu, etc.)'),
 'ryokan':    ('旅館に宿泊', 'Staying at a ryokan (traditional inn)'),
 'onsen':     ('温泉入浴', 'Bathing in hot springs'),
 'nature':    ('自然・景勝地観光', 'Sightseeing in nature and scenic places'),
 'downtown':  ('繁華街の街歩き', 'Walking around downtown and entertainment districts'),
 'shopping':  ('ショッピング', 'Shopping'),
 'museum':    ('美術館・博物館・動植物園・水族館', 'Visiting art galleries, museums, zoos, botanical gardens or aquariums'),
 'themepark': ('テーマパーク', 'Visiting theme parks'),
 'ski':       ('スキー・スノーボード', 'Skiing or snowboarding'),
 'sportplay': ('その他スポーツ（ゴルフ等）', 'Playing other sports (golf, etc.)'),
 'perform':   ('舞台・音楽鑑賞', 'Watching stage performances or music'),
 'sportwatch':('スポーツ観戦（相撲・サッカー等）', 'Watching sports (sumo, football, etc.)'),
 'rural':     ('自然体験ツアー・農山漁村体験', 'Nature experience tours or farm, mountain and fishing village experiences'),
 'seasons':   ('四季の体感（花見・紅葉・雪等）', 'Experiencing the seasons (cherry blossoms, autumn leaves, snow, etc.)'),
 'anime':     ('映画・アニメ縁の地を訪問', 'Visiting places associated with films or anime'),
 'tradition': ('日本の歴史・伝統文化体験', 'Experiencing Japanese history and traditional culture'),
 'daily':     ('日本の日常生活体験', 'Experiencing everyday Japanese life'),
 'popculture':('日本のポップカルチャーを楽しむ', 'Enjoying Japanese pop culture'),
 'medical':   ('治療・検診', 'Medical treatment or health check-ups'),
}
PROF = {
 'leisure':   'whose main purpose of visit was tourism or leisure',
 'business':  'whose main purpose of visit was business (exhibitions, conferences, company meetings, training or other business)',
 'firsttime': 'who were visiting Japan for the first time',
 'group':     'who travelled on a group tour',
 'female':    'who were women',
 'under30':   'who were aged under 30',
 'over50':    'who were aged 50 or older',
 'week':      'who stayed 7 days or longer',
 'verysat':   'who rated their overall trip as "very satisfied" (the top point of a seven-point scale)',
 'revisit':   'who said they would "definitely" want to visit Japan again (the top point of a seven-point scale)',
}
