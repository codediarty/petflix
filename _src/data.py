# -*- coding: utf-8 -*-
"""PETFLIX(펫플릭스) 사이트 공통 데이터: 주소, 결제 상품, 스타일.
접수 서버(Apps Script Petflix.gs)의 PF_PACKS, PF_STYLES 와 이름, 가격이 같아야 한다."""

# 사이트 주소. 도메인을 연결하면 SITE 를 도메인으로, BASE 를 '' 로 바꾸고 CNAME 을 만든 뒤 다시 빌드한다.
SITE = 'https://petflix.skkc.co.kr'
BASE = ''
DOMAIN = 'petflix.skkc.co.kr'   # CNAME 파일을 만든다 (DNS: skkc.co.kr 아임웹 네임서버에 CNAME petflix -> codediarty.github.io)

# 네이버 서치어드바이저 소유 확인(메타 태그)
NAVER_VERIFY = '920986c0b656620ab7e8c0a3ba6dd9ada7cdc910'
# 검색엔진 소유 확인 파일: 파일 이름 -> 내용
SITE_VERIFY = {'google5c61affa21dc3e04.html': 'google-site-verification: google5c61affa21dc3e04.html'}

BRAND = 'PETFLIX'
BRAND_KO = '펫플릭스'
TAGLINE = '나와 우리 아이가 주인공인 한 장면'
LAUNCH = '2026-12-12'

# 접수 서버(합불·빌드업 접수 서버에 더한 Petflix.gs, kind 'pf')
API = 'https://script.google.com/macros/s/AKfycbzGUrdcDKrHkvtNDkD_GleICou7qxxcEPoyElN9qACz7wdAaJMhnpBVA8LsM48X0H7Ohw/exec'
SHOP = 'https://skkc.co.kr/shop_view/?idx='

OPERATOR = {
    'name': '성균관컨설팅',
    'url': 'https://www.skkc.co.kr',
    'ceo': '이채연',
    'bizNo': '272-32-01885',
    'mailOrderNo': '제 2026-경기송탄-0622 호',
    'address': '경기도 수원시 장안구 서부로 2066 성균관대학교 브릿지팩토리 (16419)',
    'email': 'contact@skkc.co.kr',
    'chat': 'https://skcdesk.channel.io/home',
}

# 결제 상품(아임웹 성균관컨설팅). idx 는 아임웹 상품 번호
PACKS = [
    {'id': 'one', 'name': '1장', 'title': '반려동물 합성사진 1장', 'price': 19000, 'cuts': 1, 'hours': 24, 'idx': '261',
     'line': '스타일 1개로 완성 사진 1장', 'items': ['완성 사진 1장 (긴 변 4,000px JPG)', '무료 수정 2회', '결제 후 24시간 안에 이메일로']},
    {'id': 'three', 'name': '3장', 'title': '반려동물 합성사진 3장', 'price': 39000, 'cuts': 3, 'hours': 24, 'idx': '262', 'best': True,
     'line': '스타일 3개까지, 완성 사진 3장', 'items': ['완성 사진 3장 (긴 변 4,000px JPG)', '스타일 최대 3개 섞기', '무료 수정 2회', '결제 후 24시간 안에 이메일로']},
    {'id': 'six', 'name': '6장', 'title': '반려동물 합성사진 6장', 'price': 69000, 'cuts': 6, 'hours': 48, 'idx': '263',
     'line': '스타일 6개까지, 완성 사진 6장', 'items': ['완성 사진 6장 (긴 변 4,000px JPG)', '스타일 최대 6개 섞기', '인화 규격(4x6, 5x7, 8x10)으로 잘라 드림', '무료 수정 2회', '결제 후 48시간 안에 이메일로']},
    {'id': 'video', 'name': '추억 영상', 'title': '반려동물 추억 영상 1편', 'price': 39000, 'cuts': 1, 'hours': 48, 'idx': '264',
     'line': '10초 영상 1편과 대표 사진 1장', 'items': ['10초 영상 1편 (가로 또는 세로)', '영상 속 대표 장면 사진 1장', '무료 수정 2회', '결제 후 48시간 안에 이메일로']},
]
PACK = {p['id']: p for p in PACKS}
REVISIONS = 2

# 자동 제작을 켰을 때만 True (접수 화면의 '사진을 만들고 있어요' 안내). 2026.12.13 결과물 품질 문제로 끔: 모든 주문은 사람이 만든다.
#   다시 켜려면 접수 서버 스크립트 속성 ST_ON = 1 (PC 제작 프로그램) 또는 OPENAI_API_KEY 를 넣고 여기를 True 로.
AUTO = False
REVISE_DAYS = 7
KEEP_DAYS = 30   # 보내 주신 사진을 지우는 기한(전달 후)

# 스타일. people: need(사람 사진 필요) | optional(있으면 함께) | none(반려동물 단독)
STYLES = [
    {'id': 'hug', 'name': '꼭 끌어안은 투샷', 'desc': '버터빛 배경 앞에서 우리 아이를 꼭 끌어안은 한 장', 'bg': '#F3E3BF', 'people': 'need', 'page': 'dog-photo', 'tags': ['studio', 'cozy'], 'pick': '많이 골라요'},
    {'id': 'white', 'name': '화이트 스튜디오 투샷', 'desc': '흰 배경과 깨끗한 조명, 가장 기본이 되는 우리 둘 사진', 'bg': '#ECEEF1', 'people': 'need', 'page': 'dog-photo', 'tags': ['studio']},
    {'id': 'beach', 'name': '노을 바닷가', 'desc': '해 질 녘 바닷가를 함께 달리는 영화 같은 장면', 'bg': '#E9B77C', 'people': 'need', 'page': 'video', 'tags': ['outdoor'], 'pick': '스튜디오 추천'},
    {'id': 'cat', 'name': '창가의 고양이와 나', 'desc': '창가의 부드러운 빛, 품에 쏙 안긴 고양이', 'bg': '#E6E0D8', 'people': 'need', 'page': 'cat-photo', 'tags': ['cozy']},
    {'id': 'couple', 'name': '벤치 위 우리 셋', 'desc': '데님 커플룩과 나무 벤치, 웃음이 터진 순간', 'bg': '#E2D1B8', 'people': 'need', 'page': 'couple-photo', 'tags': ['cozy', 'outdoor']},
    {'id': 'poster', 'name': '영화 포스터', 'desc': '노을 진 도시, 주인공이 된 우리', 'bg': '#24314A', 'people': 'need', 'page': 'poster', 'tags': ['outdoor', 'day']},
    {'id': 'wedding', 'name': '웨딩 화보', 'desc': '드레스와 턱시도 사이, 나비넥타이를 맨 들러리', 'bg': '#F1ECE4', 'people': 'need', 'page': 'wedding', 'tags': ['studio', 'day']},
    {'id': 'knit', 'name': '니트 가족사진', 'desc': '니트를 맞춰 입고 소파에 모여 앉은 온 가족', 'bg': '#EFE6DA', 'people': 'need', 'page': 'family-photo', 'tags': ['cozy', 'studio']},
    {'id': 'christmas', 'name': '크리스마스', 'desc': '트리 불빛과 산타 모자, 커플 니트의 연말 사진', 'bg': '#8C2F2B', 'people': 'optional', 'page': 'christmas', 'tags': ['cozy', 'day']},
    {'id': 'hanbok', 'name': '한복 명절사진', 'desc': '한지 문살 아래 마루에 모인 한복 가족', 'bg': '#E8DCC8', 'people': 'need', 'page': 'hanbok', 'tags': ['day']},
    {'id': 'birthday', 'name': '생일 파티', 'desc': '풍선과 케이크, 고깔모자를 쓴 생일 주인공', 'bg': '#F4D6DC', 'people': 'optional', 'page': 'birthday', 'tags': ['day']},
    {'id': 'memorial', 'name': '무지개다리 추모', 'desc': '구름과 햇살 속에서 다시 안아 보는 순간', 'bg': '#DCE5EE', 'people': 'optional', 'page': 'memorial', 'tags': ['day']},
    {'id': 'classic', 'name': '벨벳 의자 화보', 'desc': '벨벳 의자와 렘브란트 조명, 반려동물 단독 화보', 'bg': '#2F3B33', 'people': 'none', 'page': 'profile', 'tags': ['pet', 'studio']},
    {'id': 'id', 'name': '증명사진', 'desc': '하늘색 배경에 셔츠 깃과 넥타이까지 단정하게', 'bg': '#C7D5E4', 'people': 'none', 'page': 'id-photo', 'tags': ['pet', 'studio']},
    {'id': 'oil', 'name': '명화 초상화', 'desc': '레이스 칼라와 벨벳 망토, 유화 붓 터치의 초상화', 'bg': '#4A3526', 'people': 'none', 'page': 'portrait', 'tags': ['pet']},
    {'id': 'restore', 'name': '사진 복원', 'desc': '흐리고 바랜 사진을 털결까지 선명하게 되살리기', 'bg': '#D9D4CC', 'people': 'none', 'page': 'restore', 'tags': ['pet']},
]
STYLE = {s['id']: s for s in STYLES}

PEOPLE_LABEL = {'need': '나와 함께', 'optional': '함께 또는 단독', 'none': '반려동물만'}
FILTERS = [('all', '전체'), ('studio', '스튜디오'), ('cozy', '아늑한'), ('outdoor', '야외'), ('day', '기념일'), ('pet', '반려동물만')]
