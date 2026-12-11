# -*- coding: utf-8 -*-
"""Item definitions shared by the ground-truth builder and the elicitation scripts (no heavy imports)."""
NAT = {1: 'China', 2: 'Japan', 3: 'Taiwan', 4: 'the United States', 5: 'Hong Kong', 6: 'Thailand', 7: 'Vietnam', 8: 'Malaysia',
       9: 'the Philippines', 10: 'Singapore', 11: 'Russia', 12: 'the Middle East', 13: 'Indonesia', 14: 'Canada', 15: 'Australia',
       16: 'the United Kingdom', 17: 'Mongolia', 18: 'Germany', 19: 'France', 20: 'India'}
NAT_KO = {1: '중국', 2: '일본', 3: '대만', 4: '미국', 5: '홍콩', 6: '태국', 7: '베트남', 8: '말레이시아', 9: '필리핀', 10: '싱가포르', 11: '러시아',
          12: '중동', 13: '인도네시아', 14: '캐나다', 15: '호주', 16: '영국', 17: '몽골', 18: '독일', 19: '프랑스', 20: '인도'}
# key: (label fragment in the survey file, English wording, Korean wording as in the questionnaire)
ACT = {
 'food':      ('식도락',   'Food tourism (local food and gastronomy)', '식도락(음식/미식) 관광'),
 'shopping':  ('쇼핑',     'Shopping', '쇼핑'),
 'nature':    ('자연경관', 'Viewing natural scenery', '자연경관 감상'),
 'wellness':  ('휴양',     'Rest and relaxation (wellness)', '휴양/휴식(웰니스)'),
 'heritage':  ('고궁',     'Visiting palaces and historic sites', '고궁/역사 유적지 방문'),
 'tradition': ('전통문화', 'Traditional culture experiences (wearing hanbok, taekwondo, Korean cooking, etc.)', '전통문화체험(한복체험, 태권도, 한국 음식 만들기 등)'),
 'museum':    ('박물관',   'Visiting museums and exhibition halls', '박물관, 전시관 관람'),
 'kpop':      ('K-POP',    'Visiting K-pop or Hallyu star-related performance venues and drama or film locations', 'K-POP/한류스타 관련 공연장 및 드라마/영화 촬영지 방문'),
 'perform':   ('연극',     'Watching performances such as plays, musicals or ballet', '연극, 뮤지컬, 발레 등 공연 관람'),
 'festival':  ('지역 축제', 'Taking part in local festivals', '지역 축제 참여'),
 'nightlife': ('유흥',     'Nightlife entertainment (nightlife activities and casinos)', '유흥(나이트라이프 활동 및 카지노)'),
 'amusement': ('오락',     'Amusement (visiting amusement parks and theme parks, etc.)', '오락(놀이공원 및 테마파크 방문 등)'),
 'beauty':    ('뷰티',     'Beauty tourism (visiting massage shops, hair salons, nail care, etc.)', '뷰티/미용 관광(마사지샵, 헤어샵, 네일케어 등 방문)'),
 'medical':   ('치료/건강검진', 'Medical treatment or health check-ups (dermatology, plastic surgery, hospital treatment, etc.)', '치료/건강검진(피부과, 성형외과, 내외과 입원, 수술 등)'),
 'sportwatch':('스포츠/레포츠 관람', 'Watching sports (baseball, football, basketball, etc.)', '스포츠/레포츠 관람(야구, 축구, 농구 등)'),
 'sportplay': ('스포츠/레포츠 참가', 'Taking part in sports or outdoor recreation (skiing, swimming, golf, camping, hiking, cycling, etc.)', '스포츠/레포츠 참가(스키, 수영, 골프, 캠핑, 등반, 자전거 등)'),
}
# trip-profile items, all on a percentage scale
PROF = {
 'leisure':   'whose main purpose of visit was leisure, recreation or holiday',
 'business':  'whose main purpose of visit was business or professional activities',
 'firsttime': 'who were visiting South Korea for the first time',
 'group':     'who travelled on a group package tour',
 'female':    'who were women',
 'under30':   'who were aged under 30',
 'over50':    'who were aged 50 or older',
 'week':      'who stayed 7 nights or longer',
 'verysat':   'who rated their overall trip as "very satisfied" (the top point of a five-point scale)',
 'revisit':   'who said they would "definitely" visit South Korea again (the top point of a five-point scale)',
}
