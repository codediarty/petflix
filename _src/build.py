# -*- coding: utf-8 -*-
"""PETFLIX 펫플릭스 정적 사이트 빌드
사용: python3 build.py [출력 폴더]   (기본 dist. 이미지는 img.py 가 같은 폴더에 만든다)"""
import os, sys, json, re, shutil, hashlib, html
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import *  # noqa
from pages import LANDINGS, LANDING, HOME_FAQ, HOME_LINKS, FAQ_GROUPS, GUIDE, EN

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'dist'))
TODAY = date.today().isoformat()
E = lambda s: html.escape(str(s), quote=True)


def u(path=''):
    """사이트 안 주소(BASE 붙임)"""
    return BASE + path


def au(path=''):
    return SITE + path


def won(n):
    return f'{n:,}원'


def jd(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


VER = {}


def asset(path):
    """캐시 무효화를 위해 파일 내용 해시를 붙인다"""
    full = os.path.join(OUT, path.lstrip('/'))
    if path not in VER and os.path.exists(full):
        VER[path] = hashlib.md5(open(full, 'rb').read()).hexdigest()[:8]
    return u(path) + ('?v=' + VER[path] if path in VER else '')


MARK = ('<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false"><rect width="48" height="48" rx="11" fill="#F2B544"/>'
        '<path d="M9 17v-4.5A3.5 3.5 0 0 1 12.5 9H17M31 9h4.5A3.5 3.5 0 0 1 39 12.5V17M39 31v4.5a3.5 3.5 0 0 1-3.5 3.5H31M17 39h-4.5A3.5 3.5 0 0 1 9 35.5V31" fill="none" stroke="#1E2430" stroke-width="3.2" stroke-linecap="round"/>'
        '<g fill="#1E2430"><ellipse cx="24" cy="29.6" rx="6.4" ry="5.1"/><circle cx="16.9" cy="23.2" r="2.6"/><circle cx="21" cy="18.4" r="2.6"/><circle cx="27" cy="18.4" r="2.6"/><circle cx="31.1" cy="23.2" r="2.6"/></g></svg>')
I_PERSON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4.5 20.5a7.5 7.5 0 0 1 15 0"/></svg>'
I_PAW = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><ellipse cx="12" cy="15.6" rx="4.6" ry="3.8"/><circle cx="6.4" cy="10.6" r="2"/><circle cx="9.6" cy="6.9" r="2"/><circle cx="14.4" cy="6.9" r="2"/><circle cx="17.6" cy="10.6" r="2"/></svg>'
I_MENU = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'

ORG = {'@type': 'Organization', '@id': au('/#org'), 'name': 'PETFLIX', 'alternateName': ['펫플릭스', 'PETFLIX 펫플릭스'], 'url': au('/'),
       'logo': au('/assets/img/icons/icon-512.png'), 'email': OPERATOR['email'], 'slogan': TAGLINE,
       'parentOrganization': {'@type': 'Organization', 'name': OPERATOR['name'], 'url': OPERATOR['url']}}
WEBSITE = {'@type': 'WebSite', '@id': au('/#website'), 'url': au('/'), 'name': 'PETFLIX 펫플릭스', 'alternateName': ['펫플릭스', 'PETFLIX'], 'inLanguage': 'ko-KR', 'publisher': {'@id': au('/#org')}}


def offers():
    return [{'@type': 'Offer', 'name': p['title'], 'price': p['price'], 'priceCurrency': 'KRW', 'availability': 'https://schema.org/InStock',
             'url': (SHOP + p['idx']) if p['idx'] else au('/price/'), 'seller': {'@id': au('/#org')}} for p in PACKS]


def faq_ld(faq):
    return {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}


def crumb_ld(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': au(p)} for i, (n, p) in enumerate(items)]}


def head(m):
    path = m['path']
    canon = au(path)
    og = au('/assets/img/og/' + m.get('og', 'home') + '.jpg')
    graph = [ORG, WEBSITE, {'@type': 'WebPage', '@id': canon + '#page', 'url': canon, 'name': m['title'], 'description': m['desc'],
                            'isPartOf': {'@id': au('/#website')}, 'inLanguage': m.get('lang', 'ko-KR'), 'primaryImageOfPage': {'@type': 'ImageObject', 'url': og},
                            'datePublished': LAUNCH, 'dateModified': TODAY}]
    graph += m.get('ld', [])
    robots = 'noindex,follow' if m.get('noindex') else 'index,follow,max-image-preview:large,max-snippet:-1'
    alt = ''
    if m.get('hreflang'):
        alt = (f'<link rel="alternate" hreflang="ko" href="{au("/")}">\n<link rel="alternate" hreflang="en" href="{au("/en/")}">\n'
               f'<link rel="alternate" hreflang="x-default" href="{au("/")}">\n')
    pre = ''.join(f'<link rel="preload" as="image" href="{E(x[0])}" imagesrcset="{E(x[1])}" imagesizes="{E(x[2])}" fetchpriority="high">\n' for x in m.get('preload', []))
    return f'''<!doctype html>
<html lang="{m.get('htmllang', 'ko')}" data-base="{BASE}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(m['title'])}</title>
<meta name="description" content="{E(m['desc'])}">
{('<meta name="keywords" content="' + E(m['kw']) + '">' + chr(10)) if m.get('kw') else ''}<link rel="canonical" href="{canon}">
<meta name="robots" content="{robots}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="PETFLIX 펫플릭스">
<meta property="og:locale" content="{'en_US' if m.get('htmllang') == 'en' else 'ko_KR'}">
<meta property="og:title" content="{E(m.get('ogtitle', m['title']))}">
<meta property="og:description" content="{E(m['desc'])}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{E(m.get('ogtitle', m['title']))}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(m.get('ogtitle', m['title']))}">
<meta name="twitter:description" content="{E(m['desc'])}">
<meta name="twitter:image" content="{og}">
<meta name="theme-color" content="#36405A">
<meta name="application-name" content="펫플릭스">
<meta name="format-detection" content="telephone=no">
{('<meta name="naver-site-verification" content="' + NAVER_VERIFY + '">' + chr(10)) if NAVER_VERIFY else ''}{alt}<link rel="icon" href="{u('/favicon.ico')}" sizes="48x48">
<link rel="icon" type="image/svg+xml" href="{u('/assets/img/icons/mark.svg')}">
<link rel="apple-touch-icon" href="{u('/assets/img/icons/apple-touch-icon.png')}">
<link rel="manifest" href="{u('/site.webmanifest')}">
<link rel="alternate" type="application/rss+xml" title="펫플릭스" href="{au('/rss.xml')}">
{pre}<link rel="stylesheet" href="{u('/assets/fonts/pretendard/pretendardvariable-dynamic-subset.css')}">
<link rel="stylesheet" href="{asset('/assets/css/site.css')}">
<script type="application/ld+json">{jd({'@context': 'https://schema.org', '@graph': graph})}</script>
</head>
'''


def header(cur='', make_here=False):
    nav = [('스타일', '/styles/'), ('가격', '/price/'), ('사진 고르는 법', '/guide/'), ('자주 묻는 질문', '/faq/')]
    links = ''.join(f'<a href="{u(p)}"' + (' aria-current="page"' if p == cur else '') + f'>{n}</a>' for n, p in nav)
    cta = '#make' if make_here else u('/#make')
    return f'''<body>
<a class="skip" href="#main">본문 바로가기</a>
<header class="top"><div class="wrap">
<a class="logo" href="{u('/')}" aria-label="PETFLIX 펫플릭스 처음 화면">{MARK}<span class="word">PETFLIX</span><span class="ko">펫플릭스</span></a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav" aria-label="메뉴 열기">{I_MENU}</button>
<nav class="nav" id="nav" aria-label="주요 메뉴">{links}</nav>
<a class="btn btn-gold" href="{cta}">사진 올리기</a>
</div></header>
<main id="main">
'''


def footer(scripts=(), sticky=False):
    half = (len(LANDINGS) + 1) // 2
    a = ''.join(f'<li><a href="{u("/" + p["slug"] + "/")}">{E(p["crumb"])}</a></li>' for p in LANDINGS[:half])
    b = ''.join(f'<li><a href="{u("/" + p["slug"] + "/")}">{E(p["crumb"])}</a></li>' for p in LANDINGS[half:])
    js = ''.join(f'<script src="{asset("/assets/js/" + s)}" defer></script>\n' for s in ('config.js', 'store.js', 'site.js') + tuple(scripts))
    st = f'<a class="btn btn-gold btn-lg sticky-cta" href="#make">사진 두 장 올리고 시작하기</a>\n' if sticky else ''
    o = OPERATOR
    return f'''</main>
{st}<footer class="foot"><div class="wrap">
<div class="foot-grid">
<div><a class="logo" href="{u('/')}">{MARK}<span class="word">PETFLIX</span><span class="ko">펫플릭스</span></a>
<p class="tagline">{TAGLINE}</p>
<p style="margin-top:10px">따로 찍은 사진 두 장으로 만드는 반려동물 합성사진. 생성형 AI로 장면을 만들고 사람이 보정해 완성해요.</p></div>
<div><h2>만들 수 있는 사진</h2><ul>{a}</ul></div>
<div><h2>더 많은 장면</h2><ul>{b}<li><a href="{u('/styles/')}">스타일 모음</a></li></ul></div>
<div><h2>안내</h2><ul><li><a href="{u('/price/')}">가격</a></li><li><a href="{u('/guide/')}">사진 고르는 법</a></li><li><a href="{u('/faq/')}">자주 묻는 질문</a></li><li><a href="{u('/order/')}">접수 확인</a></li><li><a href="{u('/terms/')}">이용약관</a></li><li><a href="{u('/privacy/')}"><b>개인정보처리방침</b></a></li><li><a href="{u('/refund/')}">환불 정책</a></li><li><a href="{u('/en/')}" hreflang="en">English</a></li><li><a href="mailto:{o['email']}">{o['email']}</a></li><li><a href="{o['chat']}" rel="noopener">채팅 상담</a></li></ul></div>
</div>
<p class="biz">PETFLIX 펫플릭스는 {o['name']}이 운영해요. 상호 {o['name']} | 대표 {o['ceo']} | 사업자등록번호 {o['bizNo']} | 통신판매업 신고 {o['mailOrderNo']}<br>주소 {o['address']} | 이메일 {o['email']}<br>결과물은 생성형 AI로 만들고 사람이 보정한 이미지예요. © 2026 PETFLIX</p>
</div></footer>
{js}</body>
</html>
'''


def img_look(sid, sizes='(max-width:700px) 46vw, (max-width:1000px) 30vw, 270px', eager=False, alt=None):
    s = STYLE.get(sid)
    name = s['name'] if s else '선물용 액자 사진'
    desc = s['desc'] if s else '액자에 넣은 반려동물 사진'
    alt = alt or f'{name} 스타일 예시: {desc}'
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="{u(f"/assets/img/looks/{sid}-480.webp")}" srcset="{u(f"/assets/img/looks/{sid}-480.webp")} 480w, {u(f"/assets/img/looks/{sid}-960.webp")} 960w" '
            f'sizes="{sizes}" width="480" height="600" alt="{E(alt)}" {load} decoding="async">')


def thumb_of(p):
    # 쓰임새 목록에 쓰는 작은 그림: 화면마다 겹치지 않게 따로 정한 그림이 있으면 그것을 쓴다
    t = p.get('thumb') or p['hero']
    return t if (t in STYLE or t == 'gift') else 'hug'


def look_card(sid, self_slug=''):
    s = STYLE[sid]
    href = '#make' if s['page'] == self_slug else u('/' + s['page'] + '/')
    badge = f'<span class="badge">{E(s["pick"])}</span>' if s.get('pick') else ''
    return (f'<li class="look" data-tags="{" ".join(s.get("tags", []))}">{badge}<a href="{href}"' + (f' data-pick-style="{sid}"' if s['page'] == self_slug else '') + f'><figure class="print">{img_look(sid)}</figure>'
            f'<span class="look-name"><span class="swatch" style="--bg:{s["bg"]}"></span>{E(s["name"])}</span><span class="look-desc">{E(s["desc"])}</span></a>'
            f'<div class="look-foot"><span class="tag">{PEOPLE_LABEL[s["people"]]}</span><a class="pick-style" href="{u("/?style=" + sid + "#make")}" data-pick-style="{sid}">이걸로 만들기</a></div></li>')


CHIPS = ['품에 안긴 모습으로', '모두 정면을 보게', '밝고 화사한 색감으로', '안경은 그대로', '털 색은 원본과 똑같이', '배경은 단색으로']


def maker(style='knit', pack='three', title='지금 바로 맡기기', lead='사진 올리기부터 결제까지 2분이면 끝나요. 결제를 마치면 사진이 자동으로 접수돼요.', ph=None):
    ph = ph or '예) 강아지를 품에 꼭 안은 모습으로, 둘 다 카메라를 보게 해 주세요. 안경은 그대로 두고 배경은 밝게요.'
    opts = ''.join(
        f'<label class="opt" title="{E(s["desc"])}"><input type="checkbox" name="style" value="{s["id"]}"><span class="im" style="--bg:{s["bg"]}" data-order="">'
        f'<img src="{u("/assets/img/looks/" + s["id"] + "-200.webp")}" width="200" height="250" alt="" loading="lazy" decoding="async"></span><span class="nm">{E(s["name"])}</span></label>'
        for s in STYLES)
    packs = ''.join(
        f'<label class="pk"><input type="radio" name="pack" value="{p["id"]}"' + (' checked' if p['id'] == pack else '') + '><span class="box">' +
        (f'<span class="best">추천</span>' if p.get('best') else '') +
        f'<span class="nm">{E(p["name"])}</span><span class="pr">{won(p["price"])}</span><span class="ln">{E(p["line"])}</span></span></label>'
        for p in PACKS)
    chips = ''.join(f'<button type="button" data-chip="{E(c)}">{E(c)}</button>' for c in CHIPS)
    return f'''<section class="sec maker-sec" id="make" aria-labelledby="makeTitle"><div class="wrap">
<form class="maker" id="maker" data-style="{style}" data-pack="{pack}" novalidate>
<div class="maker-head"><h2 id="makeTitle">{E(title)}</h2><p>{E(lead)}</p></div>
<ol class="mk-steps">
<li class="mk-step"><h3 class="mk-title"><span class="n">1</span>사진 올리기</h3>
<div class="slots">
<div class="slot" data-role="person"><div class="slot-top"><span class="slot-ico">{I_PERSON}</span><div><div class="slot-label">내 사진 <em data-need>필수</em></div><div class="slot-sub">함께 나올 사람 한 명당 한 장, 셀카도 좋아요 (최대 {5}장)</div></div></div>
<ul class="thumbs" aria-live="polite"></ul><button type="button" class="add">내 사진 고르기</button><input type="file" accept="image/*,.heic,.heif" multiple hidden data-input="person"></div>
<div class="slot" data-role="pet"><div class="slot-top"><span class="slot-ico">{I_PAW}</span><div><div class="slot-label">우리 아이 사진 <em>필수</em></div><div class="slot-sub">얼굴이 잘 보이는 사진 1~{4}장, 여러 마리도 돼요</div></div></div>
<ul class="thumbs" aria-live="polite"></ul><button type="button" class="add">우리 아이 사진 고르기</button><input type="file" accept="image/*,.heic,.heif" multiple hidden data-input="pet"></div>
</div>
<p class="slot-hint">같이 찍은 사진은 필요 없어요. 각자 찍은 사진이면 돼요. 올린 사진은 결제를 마칠 때까지 이 기기에만 보관돼요. <a href="{u('/guide/')}">어떤 사진이 잘 나오나요?</a></p>
</li>
<li class="mk-step"><h3 class="mk-title"><span class="n">2</span>스타일 고르기 <small id="mkStyleNote"></small></h3>
<div class="opts" role="group" aria-label="스타일">{opts}</div>
<div class="field"><label for="mkReq">원하는 연출 <small>(선택, 자유롭게 적어 주세요)</small></label>
<textarea id="mkReq" maxlength="2000" placeholder="{E(ph)}"></textarea>
<div class="chips" aria-label="자주 쓰는 요청">{chips}</div></div>
</li>
<li class="mk-step"><h3 class="mk-title"><span class="n">3</span>패키지 고르고 결제하기</h3>
<div class="packs" role="radiogroup" aria-label="패키지">{packs}</div>
<div class="pay">
<p class="mk-err" id="mkErr" role="alert" hidden></p>
<button type="submit" class="btn btn-gold btn-lg" id="mkPay">결제하고 맡기기</button>
<p class="pay-sum" id="mkSum"></p>
<p class="fine">결제는 운영사 {OPERATOR['name']}의 결제 화면(아임웹)에서 진행돼요. 결제를 마치면 펫플릭스로 돌아와 사진과 요청사항이 자동으로 접수되고, 결제하신 이메일로 접수 확인 메일이 가요. 생성형 AI로 장면을 만들고 사람이 보정해 완성하는 서비스예요. <a href="{u('/refund/')}">환불 정책</a></p>
</div></li>
</ol>
</form>
</div></section>
'''


def hero_inputs():
    return (f'<div class="inputs"><button type="button" class="in-card" data-pick="person"><span class="ph">{I_PERSON}</span>내 사진</button>'
            f'<span class="plus" aria-hidden="true">+</span>'
            f'<button type="button" class="in-card" data-pick="pet"><span class="ph">{I_PAW}</span>우리 아이 사진</button></div>')


def facts(quiet=False):
    return ('<ul class="facts"><li><b>24시간</b> 안에 이메일로</li><li>무료 수정 <b>2회</b></li><li>첫 장 <b>19,000원</b></li></ul>'
            if not quiet else '<ul class="facts"><li>결제 후 <b>24시간</b> 안에</li><li>무료 수정 <b>2회</b></li><li>추모 액자용 <b>고해상도</b></li></ul>')


def steps():
    items = [
        ('사진 두 장 올리기', '보호자와 반려동물 사진을 각각 올려요. 함께 찍은 사진은 없어도 돼요.'),
        ('스타일 고르고 결제', '원하는 스타일과 패키지를 고르고 결제하면 사진이 자동으로 접수돼요.'),
        ('사람이 만들고 다듬기', '생성형 AI로 장면을 만들고, 얼굴과 털 무늬, 빛을 사람이 원본에 맞춰요.'),
        ('이메일로 받기', '24시간 안에 결제하신 이메일로 받고, 7일 안에 2번까지 무료로 고쳐요.'),
    ]
    li = ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in items)
    return f'<ol class="steps-row">{li}</ol>'


def price_cards(btn=True):
    out = []
    for p in PACKS:
        items = ''.join(f'<li>{E(x)}</li>' for x in p['items'])
        per = f'<p class="muted">한 장에 {won(int(round(p["price"] / p["cuts"], -2)))}꼴</p>' if p['cuts'] > 1 else f'<p class="muted">{E(p["line"])}</p>'
        b = f'<a class="btn {"btn-gold" if p.get("best") else "btn-ink"}" href="{u("/?pack=" + p["id"] + "#make")}" data-pack-go="{p["id"]}">{E(p["name"])}으로 맡기기</a>' if btn else ''
        out.append(f'<div class="price-card{" best" if p.get("best") else ""}">' + ('<span class="flag">추천</span>' if p.get('best') else '') +
                   f'<h3 class="nm">{E(p["title"])}</h3><p class="pr">{p["price"]:,}<small>원</small></p>{per}<ul>{items}</ul>{b}</div>')
    return '<div class="price-grid">' + ''.join(out) + '</div>'


def faq_html(faq):
    return '<div class="faq">' + ''.join(f'<details><summary>{E(q)}</summary><div class="a"><p>{E(a)}</p></div></details>' for q, a in faq) + '</div>'


def band(title='오늘 맡기면, 내일은 액자에 넣을 수 있어요', text='사진 두 장과 스타일 하나면 시작할 수 있어요. 결제 후 24시간 안에 이메일로 보내 드려요.', href='#make', label='사진 올리고 시작하기'):
    return f'<section class="sec tight"><div class="wrap"><div class="band"><div><h2>{E(title)}</h2><p>{E(text)}</p></div><a class="btn btn-gold btn-lg" href="{href}">{E(label)}</a></div></div></section>\n'


def write(path, content):
    full = os.path.join(OUT, path.lstrip('/'), 'index.html') if path.endswith('/') else os.path.join(OUT, path.lstrip('/'))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f:
        f.write(content)
    PAGES_OUT.append(path)


PAGES_OUT = []


# ---------------------------------------------------------------- 첫 화면
I_ARROW = '<svg class="arrow" viewBox="0 0 64 40" aria-hidden="true"><path d="M4 30C16 8 40 4 56 16" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/><path d="M47 10l10 6-9 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
I_CHECK = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 10.4l3.2 3.2L15 6.8" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def snap(src, w, h, cap, cls='', alt='', srcset='', sizes='', eager=False):
    ss = f' srcset="{srcset}" sizes="{sizes}"' if srcset else ''
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<figure class="snap {cls}"><img src="{src}"{ss} width="{w}" height="{h}" alt="{E(alt)}" {load} decoding="async"><figcaption>{cap}</figcaption></figure>'


def demo(result='hug', caption='꼭 끌어안은 투샷'):
    """직접 올린 사진 두 장 -> 펫플릭스 완성 사진 (예시)"""
    a = snap(u('/assets/img/demo/in-person-320.webp'), 320, 400, '내 사진', 'in', '집에서 찍은 셀카 예시', eager=True)
    b = snap(u('/assets/img/demo/in-pet-320.webp'), 320, 400, '우리 아이 사진', 'in', '거실에서 찍은 강아지 사진 예시', eager=True)
    out = snap(u('/assets/img/hero-640.webp'), 640, 640, E(caption), 'out sq', '두 사진을 합성해 만든, 보호자가 골든 리트리버를 끌어안은 스튜디오 사진 예시',
               f'{u("/assets/img/hero-640.webp")} 640w, {u("/assets/img/hero-1024.webp")} 1024w', '(max-width:900px) 70vw, 380px', eager=True)
    return (f'<div class="demo"><div class="demo-in"><p class="demo-label">따로 찍은 사진 두 장</p>{a}{b}</div>{I_ARROW}'
            f'<div class="demo-out"><p class="demo-label">펫플릭스가 만든 사진</p>{out}</div>'
            f'<p class="demo-note">예시 이미지예요. 실제 결과물은 보내 주신 사진으로 만들어요.</p></div>')


SHOW = [
    {'out': 'hero3', 'p': 'in-person3', 'a': 'in-pet3', 'cap': '말티즈와 꼭 끌어안은 투샷', 'label': '말티즈 예시 보기',
     'alt': '거실 셀카와 말티즈 사진 두 장으로 만든, 니트를 입은 보호자가 하얀 말티즈를 꼭 끌어안고 웃는 스튜디오 사진 예시',
     'altp': '거실에서 찍은 셀카 예시', 'alta': '집에서 찍은 말티즈 사진 예시'},
    {'out': 'hero4', 'p': 'in-person4', 'a': 'in-pet4', 'cap': '골든 리트리버와 꼭 끌어안은 투샷', 'label': '골든 리트리버 예시 보기',
     'alt': '창가 셀카와 강아지 사진 두 장으로 만든, 흰 티셔츠를 입은 보호자가 골든 리트리버 강아지를 꼭 끌어안은 스튜디오 사진 예시',
     'altp': '창가에서 찍은 셀카 예시', 'alta': '거실에서 찍은 골든 리트리버 사진 예시'},
]
SHOW_SIZES = '(max-width:900px) 84vw, 440px'


def show():
    """첫 화면 홍보: 따로 찍은 사진 두 장(작은 사진) -> 크게 인화한 완성 사진. 예시가 천천히 바뀌고 단추로 고를 수 있다."""
    def im(src, w, h, alt, i, srcset='', sizes=''):
        ss = f' srcset="{srcset}" sizes="{sizes}"' if srcset else ''
        load = 'fetchpriority="high"' if i == 0 else 'loading="lazy"'
        on = ' class="on"' if i == 0 else ' aria-hidden="true"'
        return f'<img{on} src="{src}"{ss} width="{w}" height="{h}" alt="{E(alt)}" {load} decoding="async">'
    outs, caps, ps, as_, dots = [], [], [], [], []
    for i, x in enumerate(SHOW):
        a640, a1024 = u('/assets/img/' + x['out'] + '-640.webp'), u('/assets/img/' + x['out'] + '-1024.webp')
        outs.append(im(a640, 640, 640, x['alt'], i, f'{a640} 640w, {a1024} 1024w', SHOW_SIZES))
        caps.append(('<span class="on">' if i == 0 else '<span aria-hidden="true">') + E(x['cap']) + '</span>')
        ps.append(im(u('/assets/img/demo/' + x['p'] + '-320.webp'), 320, 400, x['altp'], i))
        as_.append(im(u('/assets/img/demo/' + x['a'] + '-320.webp'), 320, 400, x['alta'], i))
        dots.append(f'<button type="button" data-i="{i}" aria-pressed="{"true" if i == 0 else "false"}" aria-label="{E(x["label"])}">'
                    f'<img src="{u("/assets/img/" + x["out"] + "-96.webp")}" width="96" height="96" alt="" loading="lazy"></button>')
    return f'''<div class="show" data-show>
<div class="show-stage">
<figure class="show-print"><div class="show-frame" data-group>{''.join(outs)}</div><figcaption data-group>{''.join(caps)}</figcaption></figure>
<div class="show-in"><p class="show-label">따로 찍은 사진 두 장</p>
<figure class="snap in"><div class="sw" data-group>{''.join(ps)}</div><figcaption>내 사진</figcaption></figure><span class="plus" aria-hidden="true">+</span>
<figure class="snap in"><div class="sw" data-group>{''.join(as_)}</div><figcaption>우리 아이 사진</figcaption></figure></div>
{I_ARROW}
</div>
<div class="show-foot"><div class="show-dots" role="group" aria-label="완성 사진 예시 고르기">{''.join(dots)}</div><p class="show-note">예시 이미지예요. 실제 사진은 보내 주신 사진으로 만들어요.</p></div>
</div>'''


def filters_bar():
    return '<div class="filters" role="toolbar" aria-label="스타일 분류">' + ''.join(
        f'<button type="button" data-filter="{k}"' + (' aria-pressed="true"' if k == 'all' else ' aria-pressed="false"') + f'>{E(n)}</button>' for k, n in FILTERS) + '</div>'


def how_cards():
    t1 = ''.join(f'<img src="{u("/assets/img/looks/" + k + "-200.webp")}" width="200" height="250" alt="" loading="lazy">' for k in ('beach', 'hug', 'wedding'))
    return f"""<ol class="howcards">
<li class="hc hc1"><div class="hc-vis looks3">{t1}<span class="ok">{I_CHECK}</span></div><h3>스타일 고르기</h3><p>투샷, 바닷가, 웨딩, 증명사진까지 16가지 가운데 마음에 드는 장면을 골라요. 원하는 연출은 자유롭게 적어 주세요.</p></li>
<li class="hc hc2"><div class="hc-vis pair">{snap(u('/assets/img/demo/in-person-320.webp'), 320, 400, '내 사진 ' + I_CHECK, 'in')}{snap(u('/assets/img/demo/in-pet-320.webp'), 320, 400, '우리 아이 ' + I_CHECK, 'in')}</div><h3>사진 두 장 올리고 결제</h3><p>한 사람당 한 장, 우리 아이 한 장이면 돼요. 같이 찍은 사진은 필요 없어요. 결제하면 사진이 자동으로 접수돼요.</p></li>
<li class="hc hc3"><div class="hc-vis one">{snap(u('/assets/img/looks/white-480.webp'), 480, 600, '완성', 'out')}</div><h3>24시간 안에 받기</h3><p>사람이 얼굴과 털 무늬, 빛을 원본에 맞춰 다듬어 이메일로 보내 드려요. 마음에 들 때까지 2번 무료로 고쳐요.</p></li>
</ol>"""


def home():
    feat = ['hug', 'white', 'beach', 'cat', 'couple', 'wedding', 'classic', 'id']
    looks = ''.join(look_card(k) for k in feat)
    kwlinks = ''.join(f'<li><a href="{u("/" + slug + "/")}">{E(k)}</a></li>' for k, slug in HOME_LINKS)
    uses = ''.join(
        f'<li><a href="{u("/" + p["slug"] + "/")}"><img src="{u("/assets/img/looks/" + thumb_of(p) + "-200.webp")}" width="200" height="250" alt="" loading="lazy"><span><b>{E(p["crumb"])}</b><span>{E(p["sub"])}</span></span></a></li>'
        for p in LANDINGS)
    uses += (f'<li class="uses-all"><a href="{u("/styles/")}"><span><b>스타일 16가지 한눈에 보기</b><span>투샷부터 화보, 초상화, 추모까지 모든 스타일을 모아 두었어요</span></span>'
             '<svg class="go" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></a></li>')
    compare = """<div class="table-scroll"><table class="compare vs" role="table"><thead role="rowgroup"><tr role="row"><th scope="col" role="columnheader"><span class="sr">구분</span></th><th scope="col" role="columnheader">반려동물 사진관 촬영</th><th scope="col" role="columnheader">AI 사진 앱</th><th scope="col" class="me" role="columnheader">펫플릭스</th></tr></thead><tbody role="rowgroup">
<tr role="row"><th scope="row" role="rowheader">준비</th><td role="cell" data-l="사진관 촬영">강아지 사진관 예약, 이동, 의상</td><td role="cell" data-l="AI 사진 앱">없음</td><td role="cell" class="me" data-l="펫플릭스">사진 두 장이면 끝</td></tr>
<tr role="row"><th scope="row" role="rowheader">우리 아이 부담</th><td role="cell" data-l="사진관 촬영">낯선 공간, 긴 촬영</td><td role="cell" data-l="AI 사진 앱">없음</td><td role="cell" class="me" data-l="펫플릭스">없음, 집에서 찍은 사진으로</td></tr>
<tr role="row"><th scope="row" role="rowheader">결과 고르기</th><td role="cell" data-l="사진관 촬영">작가가 보정해 전달</td><td role="cell" data-l="AI 사진 앱">직접 여러 장 만들고 고르기</td><td role="cell" class="me" data-l="펫플릭스">사람이 다듬은 완성본만</td></tr>
<tr role="row"><th scope="row" role="rowheader">닮음 확인</th><td role="cell" data-l="사진관 촬영">실제 촬영</td><td role="cell" data-l="AI 사진 앱">직접 확인</td><td role="cell" class="me" data-l="펫플릭스">사람이 원본과 나란히 비교</td></tr>
<tr role="row"><th scope="row" role="rowheader">받는 때</th><td role="cell" data-l="사진관 촬영">촬영 후 보정본을 기다려요</td><td role="cell" data-l="AI 사진 앱">바로</td><td role="cell" class="me" data-l="펫플릭스">24시간 안에 이메일로</td></tr>
</tbody></table></div>"""
    ld = [{'@type': 'Service', '@id': au('/#service'), 'name': '반려동물 사진 합성', 'alternateName': ['강아지 사진 합성', '반려견 사진 합성', '강아지 사진 합성 사이트', 'AI 펫 사진관', '반려동물 사진관', '강아지 사진관', 'AI 반려동물 사진', '강아지 사진 만들기', '반려동물 사진 만들기', '강아지 사진 제작', '반려동물 사진 제작'],
           'serviceType': '강아지 사진 합성, 반려동물 사진 합성, AI 반려동물 사진 제작', 'provider': {'@id': au('/#org')}, 'areaServed': {'@type': 'Country', 'name': '대한민국'},
           'description': '따로 찍은 보호자 사진과 반려동물 사진을 받아, 함께 찍은 것처럼 자연스러운 합성사진으로 만들어 이메일로 보내는 서비스', 'image': [au('/assets/img/hero3-1024.webp'), au('/assets/img/hero4-1024.webp')], 'offers': offers()},
          faq_ld(HOME_FAQ)]
    m = {'path': '/', 'title': '펫플릭스 PETFLIX | 강아지 사진 합성, 반려동물 사진 합성',
         'desc': '내 사진과 강아지 사진 두 장이면, 강아지 사진관에 가지 않아도 함께 찍은 것 같은 인생샷이 돼요. 강아지 사진 합성, 반려동물 사진 합성부터 가족사진, 프로필 사진까지 사람이 다듬어 24시간 안에 보내 드려요. 첫 장 19,000원.',
         'kw': '펫플릭스, PETFLIX, 강아지 사진 합성, 반려동물 사진 합성, 강아지 사진 합성 사이트, 강아지 가족사진, 반려동물 가족사진, AI 강아지 사진, AI 펫 사진관, 강아지 사진 만들기, 강아지 사진관, 반려동물 사진관, 강아지 프로필 사진, 고양이 사진 합성',
         'og': 'home', 'ogtitle': '펫플릭스 | 우리 아이와 찍은 인생샷, 사진 두 장이면 돼요', 'ld': ld, 'hreflang': True,
         'preload': [(u('/assets/img/hero3-640.webp'), f'{u("/assets/img/hero3-640.webp")} 640w, {u("/assets/img/hero3-1024.webp")} 1024w', SHOW_SIZES)]}
    body = f"""<section class="hero" aria-labelledby="h1"><div class="wrap hero-grid split">
<div class="hero-head">
<h1 id="h1">우리 아이와 찍은 인생샷,<br>사진 두 장이면 돼요</h1>
<p class="sub">같이 찍은 사진이 없어도, 함께 찍은 것처럼</p>
</div>
{show()}
<div class="hero-body">
<p class="lead">내 사진 한 장, 우리 아이 사진 한 장을 따로 올리면 같은 조명 아래 함께 찍은 사진으로 합성해 드려요. 강아지 사진 합성도, 고양이 사진 합성도 사람이 마지막까지 다듬어 완성해요.</p>
<div class="cta-row"><a class="btn btn-gold btn-lg" href="#make">사진 올리고 시작하기</a><a class="btn btn-ghost btn-lg" href="#looks">스타일 구경하기</a></div>
{facts()}
</div>
</div></section>

<section class="sec" id="looks" aria-labelledby="looksT"><div class="wrap">
<div class="sec-head"><h2 id="looksT">어떤 사진으로 만들까요?</h2><p>우리 둘이 나오는 투샷부터 아이 혼자 주인공인 화보까지. 아래 사진은 스타일을 보여 드리려고 만든 예시이고, 실제 사진은 보내 주신 사진으로 만들어요.</p></div>
<ul class="looks-grid">{looks}</ul>
<p class="more"><a class="btn btn-ink" href="{u('/styles/')}">스타일 16가지 모두 보기</a></p>
</div></section>

<section class="sec mist" aria-labelledby="howT"><div class="wrap">
<div class="sec-head"><h2 id="howT">강아지 사진 만들기, 이렇게 간단해요</h2><p>반려동물 사진 만들기는 앨범 속 사진 두 장이면 충분해요. 액자에 넣을 사진이 되기까지 세 단계예요.</p></div>
{how_cards()}
</div></section>
{maker('hug')}
<section class="sec" aria-labelledby="priceT"><div class="wrap">
<div class="sec-head"><h2 id="priceT">첫 장 19,000원, 한 장 더할 때마다 10,000원</h2><p>강아지 사진 제작도, 반려동물 사진 제작도 스타일, 사람 수, 반려동물 수와 관계없이 장 수로만 정해요. 구독 없이 한 번만 결제하고, 모든 패키지에 무료 수정 2회가 들어 있어요.</p></div>
{price_cards()}
</div></section>

<section class="sec tight" aria-label="선물과 굿즈"><div class="wrap duo-cards">
<a class="duo gift" href="{u('/gift/')}"><span class="duo-copy"><h2>마음을 담아 선물하기</h2><p>반려인 친구에게 그 집 아이와의 사진을 선물하세요. 받는 분 이메일로 바로 보내 드리고, 전하고 싶은 메시지도 함께 넣어 드려요.</p><span class="link">선물로 맡기는 법 보기</span></span><img src="{u('/assets/img/looks/gift-480.webp')}" width="480" height="600" alt="액자에 넣은 반려동물 사진과 선물 상자 예시" loading="lazy"></a>
<a class="duo keep" href="{u('/gift/')}#keepsake"><span class="duo-copy"><h2>더 오래 곁에 두는 방법</h2><p>머그컵, 담요, 달력, 액자. 인화와 굿즈 제작에 바로 쓰는 고해상도 파일로 보내 드려요.</p><span class="link">굿즈로 만드는 법 보기</span></span><img src="{u('/assets/img/demo/keepsake-640.webp')}" width="640" height="512" alt="반려동물 사진을 인쇄한 머그컵과 담요, 달력 예시" loading="lazy"></a>
</div></section>

<section class="sec mist" aria-labelledby="cmpT"><div class="wrap">
<div class="sec-head"><h2 id="cmpT">강아지 사진관도, 앱도 아닌 세 번째 방법</h2><p>반려동물 사진관 촬영은 실제 순간을 담고, AI 앱은 빠르고 싸요. 펫플릭스는 그 사이에서 준비 없이 사람이 다듬은 완성본을 받는 방법이에요.</p></div>
{compare}
</div></section>

<section class="sec" aria-labelledby="usesT"><div class="wrap">
<div class="sec-head"><h2 id="usesT">이런 사진도 만들어요</h2></div>
<ul class="uses">{uses}</ul>
<div class="kw-links"><h3>이렇게도 찾아요</h3><ul>{kwlinks}</ul></div>
</div></section>

<section class="sec mist" aria-labelledby="faqT"><div class="wrap two">
<div class="sec-head"><h2 id="faqT">좋은 질문, 솔직한 답</h2><p>더 궁금한 점은 <a href="{u('/faq/')}">자주 묻는 질문</a>에서 찾거나 {OPERATOR['email']} 로 물어봐 주세요.</p></div>
{faq_html(HOME_FAQ)}
</div></section>
{band('이제 우리 사진을 만들어 볼까요?', '내 사진 한 장, 우리 아이 사진 한 장이면 시작할 수 있어요. 결제 후 24시간 안에 이메일로 보내 드려요.')}"""
    write('/', head(m) + header(make_here=True) + body + footer(('maker.js',), sticky=True))


def keepsake_sec():
    return f'''<section class="sec" id="keepsake" aria-labelledby="kpT"><div class="wrap two">
<div><div class="sec-head"><h2 id="kpT">머그컵, 담요, 달력, 액자로</h2><p>펫플릭스 사진은 긴 변 4,000px 고해상도 원본으로 보내 드려요. 원하는 인화, 굿즈 업체에 그대로 올리면 머그컵, 담요, 달력, 폰케이스, 키링, 액자로 만들 수 있어요. 요청사항에 만들 굿즈를 적어 주시면 그 비율로 잘라서도 보내 드려요.</p></div>
<ul class="tips"><li>액자: 4x6, 5x7, 8x10 인화 규격</li><li>머그컵, 폰케이스: 가로로 긴 비율</li><li>달력: 열두 달을 채우려면 6장 패키지를 권해요</li></ul></div>
<figure class="print" style="--ar:5/4"><img src="{u('/assets/img/demo/keepsake-640.webp')}" srcset="{u('/assets/img/demo/keepsake-640.webp')} 640w, {u('/assets/img/demo/keepsake-1280.webp')} 1280w" sizes="(max-width:900px) 90vw, 540px" width="640" height="512" alt="반려동물 사진을 인쇄한 머그컵과 담요, 달력 예시" loading="lazy" style="aspect-ratio:5/4"><figcaption>굿즈 예시 이미지예요. 실물 제작은 원하는 업체에서 해요.</figcaption></figure>
</div></section>
'''


# ---------------------------------------------------------------- 키워드 페이지
def landing(p):
    slug = p['slug']
    quiet = p.get('quiet')
    hero_img = p['hero']
    if hero_img == 'beach':
        fig = (f'<figure class="print" style="--ar:16/9"><img src="{u("/assets/img/beach-wide-800.webp")}" srcset="{u("/assets/img/beach-wide-800.webp")} 800w, {u("/assets/img/beach-wide-1536.webp")} 1536w" '
               f'sizes="(max-width:900px) 86vw, 460px" width="800" height="450" alt="해 질 녘 바닷가를 골든 리트리버와 함께 달리는 장면, 추억 영상 예시 장면" fetchpriority="high" style="aspect-ratio:16/9"><figcaption>영상 속 한 장면 예시. 이런 장면이 10초 동안 움직여요.</figcaption></figure>')
        pre = [(u('/assets/img/beach-wide-800.webp'), f'{u("/assets/img/beach-wide-800.webp")} 800w, {u("/assets/img/beach-wide-1536.webp")} 1536w', '(max-width:900px) 86vw, 460px')]
    else:
        cap = '복원 전과 후 예시. 왼쪽은 바랜 옛 사진, 오른쪽은 복원한 모습이에요.' if hero_img == 'restore' else ('선물용 액자 예시' if hero_img == 'gift' else f'{STYLE[hero_img]["name"]} 스타일 예시')
        fig = f'<figure class="print">{img_look(hero_img, "(max-width:900px) 86vw, 460px", eager=True, alt=p["h1"] + " 예시: " + (STYLE[hero_img]["desc"] if hero_img in STYLE else "액자에 넣은 반려동물 사진"))}<figcaption>{E(cap)}</figcaption></figure>'
        pre = [(u(f'/assets/img/looks/{hero_img}-480.webp'), f'{u(f"/assets/img/looks/{hero_img}-480.webp")} 480w, {u(f"/assets/img/looks/{hero_img}-960.webp")} 960w', '(max-width:900px) 86vw, 460px')]
    who = ''.join(f'<li><h3>{E(a)}</h3><p>{E(b)}</p></li>' for a, b in p['who'])
    pts = ''.join(f'<li><h3>{E(a)}</h3><p>{E(b)}</p></li>' for a, b in p['points'])
    looks = ''.join(look_card(s, slug) for s in p['looks'])
    tips = ''.join(f'<li>{E(t)}</li>' for t in p['tips'])
    rel = ''.join(f'<li><a href="{u("/" + r + "/")}"><img src="{u("/assets/img/looks/" + thumb_of(LANDING[r]) + "-480.webp")}" width="480" height="600" alt="" loading="lazy"><b>{E(LANDING[r]["crumb"])}</b><span>{E(LANDING[r]["sub"])}</span></a></li>' for r in p['related'])
    kw = ', '.join(p['kw'])
    pk = PACK[p['pack']]
    price_rows = ''.join(f'<li><b>{E(x["title"])}</b> {won(x["price"])}, {"24시간" if x["hours"] <= 24 else "48시간"} 안에</li>' for x in PACKS)
    service = {'@type': 'Service', 'name': p['h1'], 'alternateName': p['kw'][:6], 'serviceType': p['crumb'], 'provider': {'@id': au('/#org')},
               'areaServed': {'@type': 'Country', 'name': '대한민국'}, 'description': p['desc'],
               'image': au(f'/assets/img/looks/{hero_img}-960.webp') if hero_img != 'beach' else au('/assets/img/beach-wide-1536.webp'), 'offers': offers()}
    m = {'path': f'/{slug}/', 'title': p['title'], 'desc': p['desc'], 'og': slug, 'ogtitle': f'{p["h1"]} | 펫플릭스', 'kw': ', '.join([p['h1']] + p['kw'][:11]),
         'ld': [service, faq_ld(p['faq']), crumb_ld([('펫플릭스', '/'), (p['crumb'], f'/{slug}/')])], 'preload': pre}
    mk_title = '천천히, 편하실 때 맡겨 주세요' if quiet else f'{p["crumb"]}, 지금 맡기기'
    mk_lead = '사진을 올리고 원하는 모습을 적어 주세요. 결제를 마치면 사진이 자동으로 접수되고, 정성껏 만들어 이메일로 보내 드려요.' if quiet else '사진 올리기부터 결제까지 2분이면 끝나요. 결제를 마치면 사진이 자동으로 접수돼요.'
    ph = {'memorial': '예) 구름 위에서 엄마 품에 안긴 모습으로 부탁드려요. 빨간 목줄을 늘 하고 있었어요. 영정 액자용으로도 쓰고 싶어요.',
          'id-photo': '예) 하늘색 배경, 흰 셔츠 깃에 남색 넥타이. 3x4 증명사진 비율로도 잘라 주세요.',
          'video': '예) 바닷가를 함께 달리는 장면으로, 세로 영상(릴스용)으로 부탁드려요. 마지막엔 품에 안기게 해 주세요.',
          'restore': '예) 8년 전 사진이라 흐려요. 털 색은 두 번째 사진처럼 크림색이에요. 액자로 인화하고 싶어요.',
          'gift': '예) 친구네 강아지 생일선물이에요. 명화 초상화로, A4 액자 비율로 부탁드려요. 받는 분 이메일: ...',
          'wedding': '예) 이미 찍은 웨딩사진(첫 번째 사진)에 우리 아이를 넣어 주세요. 신부 발치에 앉아 있게, 나비넥타이는 흰색으로요.',
          'cat-photo': '예) 고양이 두 마리(치즈, 고등어)를 집사 둘이 하나씩 안은 모습으로. 창가 자연광 느낌이 좋아요.'}.get(slug)
    hero_cls = 'hero quiet' if quiet else 'hero'
    if slug == 'dog-photo':
        fig_block = show()
        pre = [(u('/assets/img/hero3-640.webp'), f'{u("/assets/img/hero3-640.webp")} 640w, {u("/assets/img/hero3-1024.webp")} 1024w', SHOW_SIZES)]
        m['preload'] = pre
    else:
        fig_block = f'<div class="hero-visual">{fig}</div>'
    body = f'''<section class="{hero_cls}" aria-labelledby="h1"><div class="wrap hero-grid split">
<div class="hero-head">
<nav class="crumb" aria-label="현재 위치"><a href="{u('/')}">펫플릭스</a><span>/</span>{E(p['crumb'])}</nav>
<h1 id="h1">{E(p['h1'])}</h1>
<p class="sub">{E(p['sub'])}</p>
</div>
{fig_block}
<div class="hero-body">
<p class="lead">{E(p['lead'])}</p>
<div class="cta-row"><a class="btn btn-gold btn-lg" href="#make">{'사진 올리고 맡기기' if quiet else '사진 올리고 시작하기'}</a><a class="btn btn-ghost btn-lg" href="#how">어떻게 만드나요?</a></div>
{facts(quiet)}
</div>
</div></section>

<section class="sec" aria-labelledby="whoT"><div class="wrap">
<div class="sec-head"><h2 id="whoT">이런 분들이 맡겨요</h2></div>
<ul class="who">{who}</ul>
</div></section>

<section class="sec mist" aria-labelledby="lkT"><div class="wrap">
<div class="sec-head"><h2 id="lkT">이런 장면으로 만들어요</h2><p>가장 많이 고르는 스타일이에요. 사진은 스타일을 보여 드리려고 만든 예시예요. <a href="{u('/styles/')}">스타일 16가지 모두 보기</a></p></div>
<ul class="looks-grid">{looks}</ul>
</div></section>

{keepsake_sec() if slug == 'gift' else ''}<section class="sec" id="how" aria-labelledby="howT"><div class="wrap">
<div class="sec-head"><h2 id="howT">이렇게 만들어요</h2><p>생성형 AI로 장면을 만들고, 사람이 원본 사진과 나란히 놓고 끝까지 다듬어요.</p></div>
<ul class="points">{pts}</ul>
<div style="margin-top:48px">{steps()}</div>
</div></section>
{maker(p['looks'][0], p['pack'], mk_title, mk_lead, ph)}
<section class="sec" aria-labelledby="tipT"><div class="wrap two">
<div><div class="sec-head"><h2 id="tipT">사진은 이렇게 골라 주세요</h2></div><ul class="tips" style="--x:0">{tips}</ul>
<p class="kw"><b>이렇게도 찾으세요</b>{E(kw)}</p></div>
<div><div class="sec-head"><h2>가격</h2><p>첫 장 19,000원, 한 장 더할 때마다 10,000원. 스타일과 사람 수에 관계없이 같아요. 무료 수정 2회가 들어 있어요.</p></div>
<ul class="tips">{price_rows}</ul><p style="margin-top:16px"><a href="{u('/price/')}">가격 자세히 보기</a></p></div>
</div></section>

<section class="sec mist" aria-labelledby="fqT"><div class="wrap two">
<div class="sec-head"><h2 id="fqT">{E(p['crumb'])}, 자주 묻는 질문</h2><p>다른 질문은 <a href="{u('/faq/')}">자주 묻는 질문</a>에 모아 두었어요.</p></div>
{faq_html(p['faq'])}
</div></section>

<section class="sec" aria-labelledby="rlT"><div class="wrap">
<div class="sec-head"><h2 id="rlT">함께 많이 만드는 사진</h2></div>
<ul class="related">{rel}</ul>
</div></section>
{band('함께한 시간을 한 장면으로' if quiet else '오늘 맡기면, 내일 받아요', '사진을 올리고 원하는 모습을 적어 주세요. 결제 후 24시간 안에 이메일로 보내 드려요.' if quiet else f'{pk["title"]} {won(pk["price"])}. 결제 후 {"24시간" if pk["hours"] <= 24 else "48시간"} 안에 이메일로 보내 드려요.', '#make', '사진 올리기')}'''
    write(f'/{slug}/', head(m) + header(make_here=True) + body + footer(('maker.js',), sticky=True))


# ---------------------------------------------------------------- 스타일 모음
def styles_page():
    cards = ''.join(look_card(s['id']) for s in STYLES)
    items = [{'@type': 'ListItem', 'position': i + 1, 'name': s['name'], 'url': au('/' + s['page'] + '/'), 'image': au('/assets/img/looks/' + s['id'] + '-960.webp')} for i, s in enumerate(STYLES)]
    m = {'path': '/styles/', 'title': '반려동물 합성사진 스타일 16가지 | 투샷부터 명화 초상화까지 | 펫플릭스',
         'desc': '우리 아이를 꼭 끌어안은 투샷, 화이트 스튜디오, 노을 바닷가, 웨딩 화보, 크리스마스, 증명사진, 명화 초상화, 영화 포스터까지. 펫플릭스에서 고를 수 있는 반려동물 합성사진 스타일을 모두 모았어요.',
         'og': 'styles', 'ld': [{'@type': 'ItemList', 'name': '펫플릭스 스타일', 'itemListElement': items}, crumb_ld([('펫플릭스', '/'), ('스타일 모음', '/styles/')])]}
    body = f'''<section class="sec page-head"><div class="wrap">
<nav class="crumb" aria-label="현재 위치" style="color:var(--muted)"><a href="{u('/')}" style="color:var(--ink-2)">펫플릭스</a><span>/</span>스타일 모음</nav>
<h1>반려동물 사진 스타일 16가지</h1>
<p>나와 우리 아이가 함께 나오는 투샷부터 아이 혼자 주인공인 화보와 초상화까지 골라 보세요. 마음에 드는 스타일의 '이걸로 만들기'를 누르면 의뢰 창에서 바로 골라져요. 사진은 모두 스타일을 보여 드리려고 만든 예시예요.</p>
</div></section>
<section class="sec" style="padding-top:24px"><div class="wrap">{filters_bar()}<ul class="looks-grid">{cards}</ul></div></section>
{band(href=u('/#make'))}'''
    write('/styles/', head(m) + header('/styles/') + body + footer())


# ---------------------------------------------------------------- 가격
def price_page():
    faq = [
        ('스타일을 여러 개 섞을 수 있나요?', '3장은 3개까지, 6장은 6개까지 섞을 수 있어요. 덜 고르면 고른 스타일로 나눠서 서로 다른 포즈와 구도로 만들어 드려요.'),
        ('가족이나 반려동물이 많으면 더 비싼가요?', '아니요. 사람 5명, 반려동물 4마리까지 같은 가격이에요.'),
        ('어떤 결제 수단을 쓸 수 있나요?', f'운영사 {OPERATOR["name"]}의 결제 화면(아임웹)에서 카드, 계좌이체, 간편결제, 가상계좌로 결제할 수 있어요.'),
        ('추가 수정은 얼마인가요?', '무료 수정 2회가 모든 패키지에 들어 있어요. 그 뒤에 새 장면이 필요하면 1장 패키지로 맡겨 주세요.'),
        ('환불은 어떻게 되나요?', '제작을 시작하기 전에는 전액 환불해 드려요. 자세한 기준은 환불 정책을 확인해 주세요.'),
    ]
    rows = ''.join(f'<tr role="row"><th scope="row" role="rowheader">{E(p["title"])}</th><td role="cell" data-l="가격">{won(p["price"])}</td><td role="cell" data-l="완성본">{str(p["cuts"]) + "장" if p["id"] != "video" else "영상 1편 + 사진 1장"}</td><td role="cell" data-l="스타일">{"1개" if p["cuts"] == 1 else str(p["cuts"]) + "개까지"}</td><td role="cell" data-l="받는 때">{"24시간" if p["hours"] <= 24 else "48시간"} 안에</td></tr>' for p in PACKS)
    m = {'path': '/price/', 'title': '펫플릭스 가격 | 강아지 사진 제작 첫 장 19,000원',
         'desc': '펫플릭스 강아지 사진 제작, 반려동물 사진 제작 가격은 첫 장 19,000원, 한 장 더할 때마다 10,000원이에요. 3장 39,000원, 6장 69,000원, 추억 영상 39,000원. 구독 없이 한 번 결제, 무료 수정 2회 포함.',
         'og': 'price', 'ld': [{'@type': 'Service', 'name': '반려동물 사진 제작', 'provider': {'@id': au('/#org')}, 'offers': offers()}, faq_ld(faq), crumb_ld([('펫플릭스', '/'), ('가격', '/price/')])]}
    body = f'''<section class="sec page-head"><div class="wrap">
<h1 class="fit"><span class="nb">첫 장 19,000원,</span> <span class="nb">한 장 더할 때마다 10,000원</span></h1>
<p>스타일, 사람 수, 반려동물 수와 관계없이 장 수로만 정해요. 구독 없이 한 번만 결제해요. 모든 패키지에 무료 수정 2회가 들어 있고, 긴 변 4,000px 고해상도로 보내 드려요.</p>
</div></section>
<section class="sec" style="padding-top:28px"><div class="wrap">{price_cards()}</div></section>
<section class="sec mist"><div class="wrap">
<div class="sec-head"><h2>한눈에 비교</h2></div>
<div class="table-scroll"><table class="compare packs-t" role="table"><thead role="rowgroup"><tr role="row"><th scope="col" role="columnheader">패키지</th><th scope="col" role="columnheader">가격</th><th scope="col" role="columnheader">완성본</th><th scope="col" role="columnheader">스타일</th><th scope="col" role="columnheader">받는 때(결제 확인 후)</th></tr></thead><tbody role="rowgroup">{rows}</tbody></table></div>
<p class="fine" style="margin-top:14px">모든 패키지 공통: 무료 수정 2회(받은 뒤 7일 안), 결과물 파일에 생성형 AI 이미지 표시, 개인 용도 사용. 가상계좌 결제는 입금이 확인된 때부터 시간을 세요.</p>
</div></section>
<section class="sec"><div class="wrap two">
<div class="sec-head"><h2>가격, 자주 묻는 질문</h2></div>
{faq_html(faq)}
</div></section>
{band(href=u('/#make'))}'''
    write('/price/', head(m) + header('/price/') + body + footer())


# ---------------------------------------------------------------- 사진 고르는 법
def guide_page():
    g = GUIDE
    good = ''.join(f'<h3>{E(a)}</h3><p>{E(b)}</p>' for a, b in g['good'])
    shoot = ''.join(f'<h3>{E(a)}</h3><p>{E(b)}</p>' for a, b in g['shoot'])
    avoid = ''.join(f'<li>{E(x)}</li>' for x in g['avoid'])
    ppl = ''.join(f'<li>{E(x)}</li>' for x in g['people'])
    req = ''.join(f'<h3>{E(a)}</h3><p class="note">{E(b)}</p>' for a, b in g['req'])
    faq = [
        ('사진이 한 장밖에 없어도 되나요?', '네. 얼굴이 또렷하면 한 장으로도 만들 수 있어요. 여러 장이 있으면 더 닮게 나와요.'),
        ('강아지가 계속 움직여서 사진이 다 흔들려요.', '연속 촬영으로 여러 장을 찍고 가장 또렷한 한 장을 골라 주세요. 살짝 흔들린 사진은 다듬어서 쓸 수 있어요.'),
        ('예전에 찍은 사진도 되나요?', '네. 다만 지금 모습으로 받고 싶다면 최근 사진을 함께 올려 주세요.'),
    ]
    m = {'path': '/guide/', 'title': '강아지 사진 만들기 전에 | 합성이 잘 되는 사진 고르는 법 | 펫플릭스',
         'desc': '강아지 사진 만들기, 반려동물 사진 만들기 전에 이것만 기억하세요. 결과물이 잘 나오는 사진 조건, 강아지랑 사진 찍는 요령, 피해야 할 사진과 요청사항 쓰는 법까지 정리했어요.',
         'og': 'guide', 'ld': [{'@type': 'Article', 'headline': '강아지 사진, 이렇게 고르면 잘 나와요', 'datePublished': LAUNCH, 'dateModified': TODAY, 'author': {'@id': au('/#org')}, 'publisher': {'@id': au('/#org')}, 'image': au('/assets/img/og/guide.jpg'), 'mainEntityOfPage': au('/guide/')},
                               faq_ld(faq), crumb_ld([('펫플릭스', '/'), ('사진 고르는 법', '/guide/')])]}
    body = f'''<section class="sec page-head"><div class="wrap">
<h1>강아지 사진, 이렇게 고르면 잘 나와요</h1>
<p>펫플릭스 결과물은 올려 주신 사진을 기준으로 얼굴과 털 무늬를 맞춰요. 좋은 사진 한 장이 결과를 가장 크게 바꿔요. 휴대폰 사진이면 충분해요.</p>
</div></section>
<section class="sec" style="padding-top:12px"><div class="wrap doc">
<h2>잘 나오는 사진의 조건</h2>{good}
<h2>강아지랑 사진 찍는 요령</h2>{shoot}
<h2>피해 주세요</h2><ul>{avoid}</ul>
<h2>사람 사진 고르기</h2><ul>{ppl}</ul>
<h2>요청사항은 이렇게 적어 주세요</h2><p>스타일만 골라도 되지만, 원하는 자세와 꼭 지키고 싶은 모습을 적어 주시면 한 번에 마음에 드는 결과가 나올 가능성이 높아져요.</p>{req}
<h2>자주 묻는 질문</h2>{faq_html(faq)}
</div></section>
{band('사진을 골랐다면, 이제 맡기기만 하면 돼요', '사진 두 장과 스타일 하나면 시작할 수 있어요.', u('/#make'), '사진 올리기')}'''
    write('/guide/', head(m) + header('/guide/') + body + footer())


# ---------------------------------------------------------------- 자주 묻는 질문
def faq_page():
    allq = [x for _, g in FAQ_GROUPS for x in g]
    groups = ''.join(f'<div class="faq-group"><h2>{E(t)}</h2>{faq_html(g)}</div>' for t, g in FAQ_GROUPS)
    m = {'path': '/faq/', 'title': '자주 묻는 질문 | 펫플릭스 반려동물 사진 제작',
         'desc': '펫플릭스에 맡기기 전에 궁금한 것들을 모았어요. 어떤 사진을 올려야 하는지, 결제와 접수, 받는 때와 수정, 사진과 개인정보 처리까지.',
         'og': 'faq', 'ld': [faq_ld(allq), crumb_ld([('펫플릭스', '/'), ('자주 묻는 질문', '/faq/')])]}
    body = f'''<section class="sec page-head"><div class="wrap"><h1>자주 묻는 질문</h1><p>여기 없는 질문은 {OPERATOR['email']} 또는 <a href="{OPERATOR['chat']}" rel="noopener">채팅 상담</a>으로 물어봐 주세요.</p></div></section>
<section class="sec" style="padding-top:16px"><div class="wrap doc" style="max-width:860px">{groups}</div></section>
{band(href=u('/#make'))}'''
    write('/faq/', head(m) + header('/faq/') + body + footer())


# ---------------------------------------------------------------- 영어
def en_page():
    st = ''.join(f'<li><h3>{E(a)}</h3><p>{E(b)}</p></li>' for a, b in EN['steps'])
    looks = ''.join(f'<li class="look"><figure class="print">{img_look(s, alt=a)}</figure><span class="look-name">{E(a)}</span></li>' for s, a in
                    [('white', 'White studio pet and owner portrait'), ('knit', 'Family knitwear portrait'), ('wedding', 'Wedding portrait with the dog'), ('oil', 'Oil painting pet portrait')])
    m = {'path': '/en/', 'title': EN['title'], 'desc': EN['desc'], 'og': 'en', 'htmllang': 'en', 'lang': 'en', 'hreflang': True,
         'ld': [faq_ld(EN['faq'])]}
    body = f'''<section class="hero"><div class="wrap hero-grid"><div>
<h1>{E(EN['h1'])}</h1><p class="lead">{E(EN['lead'])}</p>
<div class="cta-row"><a class="btn btn-gold btn-lg" href="{u('/#make')}" hreflang="ko">Start an order (Korean page)</a></div>
<ul class="facts"><li>Delivered within <b>24 hours</b></li><li><b>2</b> free revisions</li><li>From <b>19,000 KRW</b></li></ul></div>
<div class="hero-visual"><figure class="print sq"><img src="{u('/assets/img/hero-640.webp')}" width="640" height="640" alt="Owner hugging a golden retriever in front of a cream studio backdrop, PETFLIX sample" fetchpriority="high"><figcaption>Sample look made from one photo of a person and one photo of a dog.</figcaption></figure></div>
</div></section>
<section class="sec"><div class="wrap"><div class="sec-head"><h2>How it works</h2></div><ol class="steps-row">{st}</ol></div></section>
<section class="sec mist"><div class="wrap"><div class="sec-head"><h2>Popular looks</h2><p>AI pet portraits, pet memorial photos, dog and owner portraits and AI pet videos. Images below are style samples.</p></div><ul class="looks-grid">{looks}</ul></div></section>
<section class="sec"><div class="wrap two"><div class="sec-head"><h2>FAQ</h2><p>Questions in English are welcome at {OPERATOR['email']}.</p></div>{faq_html(EN['faq'])}</div></section>'''
    write('/en/', head(m) + header() + body + footer())


# ---------------------------------------------------------------- 접수 화면
def check_page():
    """운영자 확인 화면: 자동 제작 시안을 보고 승인하거나 보류한다(검수 메일의 주소로만 들어온다)."""
    m = {'path': '/check/', 'title': '시안 확인 | 펫플릭스', 'desc': '펫플릭스 운영자가 자동 제작 시안을 확인하는 화면이에요.', 'noindex': True, 'og': 'home'}
    body = '''<section class="sec mist" style="min-height:70vh"><div class="wrap order" id="checkPage"><div class="card">
<h1>시안 확인</h1><p id="cLead">검수 메일에 있는 주소로 들어오면 시안이 보여요.</p>
<dl class="sum" id="cSum"></dl>
<h2 id="cDraftH" hidden style="margin-top:28px">시안</h2><ul id="cDrafts" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;padding:0;margin:14px 0 0"></ul>
<h2 id="cOrigH" hidden style="margin-top:28px">원본</h2><ul id="cOrigs" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:14px;padding:0;margin:14px 0 0"></ul>
<p class="hint" style="margin-top:18px">사진을 누르면 원본 크기로 열려요. 눈과 표정, 머리카락과 털 경계, 어깨가 겹친 부분, 조명과 배경을 원본과 나란히 확인해 주세요.</p>
<div id="cAct" hidden style="margin-top:22px"><p style="display:flex;flex-wrap:wrap;gap:10px"><button class="btn btn-ink" type="button" id="cOk">승인하고 고객에게 보내기</button><button class="btn btn-ghost" type="button" id="cNo">보류하고 직접 만들기</button></p>
<p style="margin-top:12px"><label for="cNote" class="hint">보류하는 이유(선택)</label><br><input id="cNote" type="text" maxlength="200" style="width:100%;max-width:460px;padding:10px 12px;border:1px solid #cfc6ba;border-radius:10px;font:inherit"></p></div>
<p id="cMsg" role="status" hidden style="margin-top:18px;font-weight:700"></p>
</div></div></section>'''
    write('/check/', head(m) + header() + body + footer(('check.js',)))


def order_page():
    fopts = ''.join(f'<label class="opt"><input type="checkbox" name="fstyle" value="{s["id"]}"><span class="im" style="--bg:{s["bg"]}"><img src="{u("/assets/img/looks/" + s["id"] + "-200.webp")}" width="200" height="250" alt="" loading="lazy"></span><span class="nm">{E(s["name"])}</span></label>' for s in STYLES)
    fpacks = ''.join(f'<label class="pk"><input type="radio" name="fpack" value="{p["id"]}"><span class="box"><span class="nm">{E(p["name"])}</span><span class="pr">{won(p["price"])}</span></span></label>' for p in PACKS)
    m = {'path': '/order/', 'title': '접수 확인 | 펫플릭스', 'desc': '펫플릭스 결제를 마친 뒤 올려 둔 사진과 요청사항을 주문번호와 함께 접수하는 화면이에요. 접수 상태도 여기서 확인해요.', 'noindex': True, 'og': 'home'}
    body = f'''<section class="sec mist" style="min-height:70vh"><div class="wrap order" id="orderPage">
<div class="card" id="oWork" hidden>
<h1 id="oWorkH">확인하고 있어요</h1><p class="msg" id="oMsg" hidden></p>
<dl class="sum" id="oWorkSum"></dl>
<div class="bar" id="oBarBox" hidden><i id="oBar"></i></div>
<p class="mk-err" id="oErr" role="alert" hidden style="margin-top:18px"></p>
<div id="oRetryBox" hidden style="margin-top:14px"><button class="btn btn-gold" type="button" id="oRetry">다시 보내기</button></div>
<div id="oAsk" hidden><div class="field"><label for="oAskNo">아임웹 주문번호</label><input type="text" id="oAskNo" inputmode="numeric" autocomplete="off" placeholder="결제 완료 화면, 주문 확인 메일의 번호"></div>
<div class="cta-row" style="display:flex;flex-wrap:wrap;gap:10px;margin-top:16px"><button class="btn btn-gold" type="button" id="oAskSend">접수하기</button><button class="btn btn-ghost" type="button" id="oAskNew">처음부터 다시 맡기기</button></div></div>
</div>
<form class="card" id="oForm" hidden novalidate>
<h1>사진을 올려 접수해 주세요</h1>
<p class="msg">결제는 마쳤는데 이 브라우저에 사진이 남아 있지 않아요. 다른 기기에서 결제했거나 사진을 보관할 수 없는 브라우저였을 수 있어요. 여기서 한 번 더 올려 주시면 바로 접수돼요.</p>
<div class="field"><label for="oNo">아임웹 주문번호</label><input type="text" id="oNo" inputmode="numeric" autocomplete="off" placeholder="결제 완료 화면, 주문 확인 메일의 번호"></div>
<div class="field"><label>사진</label><div class="slots">
<div class="slot" data-role="person"><div class="slot-top"><span class="slot-ico">{I_PERSON}</span><div><div class="slot-label">내 사진</div><div class="slot-sub">함께 나올 사람 한 명당 한 장</div></div></div><ul class="thumbs"></ul><button type="button" class="add">내 사진 고르기</button><input type="file" accept="image/*,.heic,.heif" multiple hidden></div>
<div class="slot" data-role="pet"><div class="slot-top"><span class="slot-ico">{I_PAW}</span><div><div class="slot-label">우리 아이 사진</div><div class="slot-sub">얼굴이 잘 보이는 사진 1~4장</div></div></div><ul class="thumbs"></ul><button type="button" class="add">우리 아이 사진 고르기</button><input type="file" accept="image/*,.heic,.heif" multiple hidden></div>
</div></div>
<div class="field"><label>결제한 패키지</label><div class="packs">{fpacks}</div></div>
<div class="field"><label>스타일</label><div class="opts">{fopts}</div></div>
<div class="field"><label for="oReq">원하는 연출 <small>(선택)</small></label><textarea id="oReq" maxlength="2000"></textarea></div>
<p class="mk-err" id="oFormErr" role="alert" hidden style="margin-top:18px"></p>
<div class="pay"><button type="submit" class="btn btn-gold btn-lg">접수하기</button></div>
</form>
<div class="card" id="oDone" hidden tabindex="-1">
<h1 id="oDoneH">접수됐어요</h1><p class="msg" id="oDoneT"></p>
<div class="res" id="oRes" hidden><ul class="res-grid" id="oResGrid"></ul>
<p class="res-act"><button class="btn btn-ghost" type="button" id="oSaveAll">사진 모두 저장</button></p>
<p class="fine">휴대폰에서는 사진을 길게 눌러 사진 앱에 저장할 수도 있어요.</p>
<div class="redo" id="oRedo" hidden><h2>마음에 들지 않으면 다시 만들기</h2><p class="fine" id="oRedoT"></p>
<label class="sr" for="oNote">고칠 점</label><textarea id="oNote" rows="3" maxlength="500" placeholder="예) 털 색을 원래대로, 조금 더 밝게"></textarea>
<p class="err" id="oRedoErr" role="alert" hidden></p><button class="btn btn-ink" type="button" id="oRedoBtn">다시 만들기</button></div></div>
<dl class="sum" id="oDoneSum"></dl>
<ol class="tl" id="oTl"></ol>
<p class="fine">더 보낼 사진이나 바뀐 요청은 접수 확인 메일에 답장으로 보내 주세요. 문의 {OPERATOR['email']}</p>
<p style="margin-top:18px"><a class="btn btn-ink" href="{u('/')}">펫플릭스 처음으로</a></p>
</div>
<noscript><p class="note">접수하려면 자바스크립트를 켜 주세요. 어려우면 {OPERATOR['email']} 로 주문번호와 사진을 보내 주세요.</p></noscript>
</div></section>'''
    write('/order/', head(m) + header() + body + footer(('order.js',)))


# ---------------------------------------------------------------- 약관, 개인정보, 환불
def doc_page(path, title, desc, inner):
    m = {'path': path, 'title': f'{title} | 펫플릭스', 'desc': desc, 'og': 'home', 'ld': [crumb_ld([('펫플릭스', '/'), (title, path)])]}
    body = f'<section class="sec page-head"><div class="wrap"><h1>{E(title)}</h1><p>시행일 {LAUNCH}</p></div></section><section class="sec" style="padding-top:8px"><div class="wrap doc">{inner}</div></section>'
    write(path, head(m) + header() + body + footer())


def legal():
    o = OPERATOR
    terms = f'''
<h2>제1조 목적</h2><p>이 약관은 {o['name']}(이하 회사)이 운영하는 PETFLIX 펫플릭스(이하 서비스)에서 반려동물 사진, 영상 제작 서비스를 이용하는 조건과 절차, 회사와 이용자의 권리와 의무를 정해요.</p>
<h2>제2조 서비스 내용</h2><p>서비스는 이용자가 올린 사람과 반려동물 사진, 요청사항을 바탕으로 생성형 AI로 장면을 만들고 사람이 보정해 완성한 사진 또는 영상(이하 결과물)을 이메일로 보내는 주문 제작 서비스예요. 결과물은 실제로 촬영한 사진이 아니라 생성형 AI를 활용해 만든 이미지이며, 원본과 세부 모습이 다를 수 있어요.</p>
<h2>제3조 생성형 AI 사용 고지</h2><p>회사는 인공지능 기본법에 따라 서비스가 생성형 AI를 활용한다는 사실을 미리 알리고, 결과물 파일 정보(메타데이터)와 전달 메일에 생성형 AI로 만든 이미지라는 사실을 표시해요.</p>
<h2>제4조 주문과 결제</h2><p>이용자는 사진을 올리고 스타일과 패키지를 고른 뒤 회사의 결제 화면(아임웹)에서 결제해요. 결제가 확인되면 접수가 완료되고 결제 시 입력한 이메일로 접수 확인 메일이 가요. 가상계좌는 입금이 확인된 때 접수가 완료돼요.</p>
<h2>제5조 전달 기한</h2><p>1장과 3장은 결제 확인 후 24시간 안에, 6장과 추억 영상은 48시간 안에 보내요. 사진으로 제작하기 어렵거나 추가 자료가 필요하면 그 사실을 알리고, 이용자가 자료를 보낸 때부터 다시 시간을 세요.</p>
<h2>제6조 수정</h2><p>결과물을 받은 날부터 7일 안에 2회까지 무료로 수정을 요청할 수 있어요. 처음 고른 스타일과 다른 새 장면을 요청하는 것은 수정이 아닌 새 주문으로 봐요.</p>
<h2>제7조 이용자의 의무</h2><ul><li>본인, 가족 또는 사용 동의를 받은 사람과 반려동물의 사진만 올려야 해요.</li><li>유명인이나 동의 없는 타인의 사진, 타인을 비방하거나 속이려는 목적, 성적인 표현, 미성년자를 부적절하게 표현하는 요청, 법령을 어기는 요청은 할 수 없어요.</li><li>결과물을 실제 촬영 사진처럼 속여 다른 사람에게 피해를 주는 데 쓸 수 없어요.</li></ul><p>회사는 이런 요청을 받지 않거나 제작을 멈출 수 있고, 이때 제작을 시작하기 전이라면 결제 금액을 환불해요.</p>
<h2>제8조 결과물의 이용</h2><p>이용자는 결과물을 개인 소장, SNS, 선물, 인화, 청첩장 같은 개인 용도로 자유롭게 쓸 수 있어요. 광고, 상품 판매 같은 상업적 이용은 회사와 미리 협의해야 해요. 회사는 이용자의 동의 없이 결과물과 사진을 예시나 광고에 쓰지 않아요.</p>
<h2>제9조 청약철회와 환불</h2><p>결과물은 이용자의 주문에 따라 개별로 만드는 주문 제작 용역이에요. 청약철회와 환불 기준은 <a href="{u('/refund/')}">환불 정책</a>을 따라요.</p>
<h2>제10조 책임의 제한</h2><p>회사는 생성형 AI의 특성상 결과물이 원본과 완전히 같지 않을 수 있다는 점에 대해, 무료 수정과 환불 정책에 정한 범위 밖의 책임을 지지 않아요. 천재지변, 결제 대행사나 외부 서비스의 장애처럼 회사가 막을 수 없는 사유로 늦어진 경우에도 같아요.</p>
<h2>제11조 분쟁 해결</h2><p>서비스 이용과 관련한 분쟁은 회사 소재지를 관할하는 법원을 관할 법원으로 해요.</p>
<h2>운영사</h2><p>상호 {o['name']} | 대표 {o['ceo']} | 사업자등록번호 {o['bizNo']} | 통신판매업 신고 {o['mailOrderNo']} | 주소 {o['address']} | 이메일 {o['email']}</p>'''
    privacy = f'''
<p>{o['name']}(이하 회사)은 PETFLIX 펫플릭스(이하 서비스)를 운영하면서 이용자의 개인정보를 개인정보 보호법에 따라 처리해요.</p>
<h2>1. 처리하는 개인정보</h2>
<table><tr><th>구분</th><th>항목</th><th>목적</th><th>보유 기간</th></tr>
<tr><td>제작 의뢰</td><td>사람과 반려동물 사진, 요청사항</td><td>결과물 제작과 수정</td><td>결과물 전달 후 30일(수정 기간 포함) 뒤 삭제</td></tr>
<tr><td>결제와 주문</td><td>이름, 이메일, 휴대전화번호, 주문번호, 결제 정보</td><td>결제 확인, 결과물 전달, 문의 응대</td><td>전자상거래법에 따라 계약·결제 기록 5년, 소비자 불만·분쟁 기록 3년</td></tr>
<tr><td>접속 기록</td><td>접속 일시, 브라우저 정보</td><td>서비스 운영과 보안</td><td>3개월</td></tr></table>
<p>사진 속 얼굴은 결과물 제작에만 쓰고, 사람을 알아보거나 인증하는 데 쓰지 않아요. 사진은 결제를 마칠 때까지 이용자 기기의 브라우저에만 보관되고, 결제 후 회사로 전송돼요.</p>
<h2>2. 처리 위탁과 국외 이전</h2>
<table><tr><th>받는 곳</th><th>내용</th></tr>
<tr><td>주식회사 아임웹, NHN KCP</td><td>결제 화면 운영과 결제 처리</td></tr>
<tr><td>Google LLC (미국)</td><td>접수 서버(Google Apps Script)와 이메일 운영. 사진과 요청사항이 접수 시 전송돼요.</td></tr>
<tr><td>생성형 AI 서비스 제공사 (미국 등)</td><td>결과물 제작을 위해 사진을 전송해요. 제작이 끝나면 회사가 올린 사진을 지워요.</td></tr></table>
<p>국외로 옮기는 개인정보는 사진과 요청사항이며, 접수와 제작 때 암호화된 통신으로 전송돼요. 국외 이전을 원하지 않으면 주문 전에 문의해 주세요. 다만 이 경우 서비스 제공이 어려울 수 있어요.</p>
<h2>3. 이용자의 권리</h2><p>이용자는 언제든 자기 개인정보의 열람, 정정, 삭제, 처리 정지를 요청할 수 있어요. {o['email']} 로 요청하면 지체 없이 처리해요. 결과물을 받기 전에 사진 삭제를 요청하면 제작이 멈출 수 있어요.</p>
<h2>4. 파기</h2><p>보유 기간이 지나거나 목적을 이룬 개인정보는 지체 없이 지워요. 전자 파일은 복구할 수 없는 방법으로 지워요.</p>
<h2>5. 안전성 확보 조치</h2><p>사진과 주문 정보는 권한이 있는 담당자만 볼 수 있고, 전송 구간은 암호화돼요.</p>
<h2>6. 개인정보 보호책임자</h2><p>{o['name']} 대표 {o['ceo']} | {o['email']}</p>
<p>개인정보 침해 신고나 상담은 개인정보침해신고센터(privacy.kisa.or.kr, 국번 없이 118)에도 할 수 있어요.</p>'''
    refund = f'''
<p>펫플릭스 결과물은 이용자의 사진과 요청에 따라 하나씩 만드는 주문 제작 용역이에요. 전자상거래 등에서의 소비자보호에 관한 법률에 따라 제작이 시작된 뒤에는 청약철회가 제한될 수 있어, 아래 기준으로 환불해요.</p>
<table><tr><th>시점</th><th>환불</th></tr>
<tr><td>결제 후 제작을 시작하기 전 (접수 확인 메일을 받기 전 포함)</td><td>전액 환불</td></tr>
<tr><td>제작을 시작한 뒤, 결과물을 받기 전</td><td>결제 금액의 50% 환불</td></tr>
<tr><td>결과물을 받은 뒤</td><td>환불하지 않아요. 대신 7일 안에 2번까지 무료로 고쳐 드려요.</td></tr>
<tr><td>약속한 기한 안에 보내지 못한 경우</td><td>원하시면 전액 환불</td></tr>
<tr><td>사진 상태나 요청 내용 때문에 제작할 수 없다고 회사가 판단한 경우</td><td>전액 환불</td></tr></table>
<h2>이런 경우에는 다시 만들어 드려요</h2><ul><li>결과물이 고른 스타일과 명백히 다를 때</li><li>얼굴이나 털 무늬가 원본과 뚜렷하게 다르고, 수정으로도 고쳐지지 않을 때</li><li>손발이나 귀 같은 부분이 어색하게 만들어졌을 때</li></ul>
<h2>환불 요청</h2><p>{o['email']} 로 주문번호와 사유를 보내 주세요. 결제 수단에 따라 영업일 기준 3~7일 안에 환불돼요.</p>'''
    doc_page('/terms/', '이용약관', '펫플릭스 반려동물 합성사진 제작 서비스의 이용약관이에요. 서비스 내용, 생성형 AI 사용 고지, 주문과 결제, 전달 기한, 무료 수정, 결과물 이용 범위를 안내해요.', terms)
    doc_page('/privacy/', '개인정보처리방침', '펫플릭스가 처리하는 개인정보와 보내 주신 사진의 보관, 삭제 기준을 안내해요. 사진은 제작에만 쓰고 결과물 전달 후 30일 안에 지워요.', privacy)
    doc_page('/refund/', '환불 정책', '펫플릭스 반려동물 합성사진의 청약철회와 환불 기준이에요. 제작 시작 전 전액 환불, 기한 안에 못 보내면 원하실 때 전액 환불해 드려요.', refund)


def not_found():
    m = {'path': '/404.html', 'title': '페이지를 찾을 수 없어요 | 펫플릭스', 'desc': '찾는 페이지가 없어요. 펫플릭스 처음 화면이나 강아지 사진 합성, 반려동물 가족사진 페이지에서 다시 찾아보세요.', 'noindex': True, 'og': 'home'}
    links = ''.join(f'<li><a href="{u("/" + p["slug"] + "/")}">{E(p["crumb"])}</a></li>' for p in LANDINGS[:8])
    body = f'''<section class="sec page-head"><div class="wrap doc"><h1>페이지를 찾을 수 없어요</h1><p>주소가 바뀌었거나 없는 페이지예요. 아래에서 찾아보세요.</p>
<p style="margin-top:20px"><a class="btn btn-gold" href="{u('/')}">펫플릭스 처음으로</a></p><ul style="margin-top:28px">{links}</ul></div></section>'''
    html_ = head(m) + header() + body + footer()
    with open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8') as f:
        f.write(html_)


# ---------------------------------------------------------------- 사이트맵, robots, llms, rss, 설정
def extras():
    idx = [p for p in PAGES_OUT if p not in ('/order/', '/check/')]
    pri = {'/': '1.0'}
    for p in LANDINGS:
        pri['/' + p['slug'] + '/'] = '0.9'
    img_of = {'/': [('hero-1024.webp', '사람과 강아지 사진 합성 예시')]}
    for p in LANDINGS:
        h = p['hero']
        img_of['/' + p['slug'] + '/'] = [('beach-wide-1536.webp' if h == 'beach' else f'looks/{h}-960.webp', p['h1'] + ' 예시')] + \
            [(f'looks/{s}-960.webp', STYLE[s]['name'] + ' 스타일 예시') for s in p['looks'] if s != h]
    img_of['/styles/'] = [(f'looks/{s["id"]}-960.webp', s['name'] + ' 스타일 예시') for s in STYLES]
    urls = []
    for p in idx:
        if p.endswith('.html'):
            continue
        imgs = ''.join(f'<image:image><image:loc>{au("/assets/img/" + f)}</image:loc><image:title>{E(t)}</image:title></image:image>' for f, t in img_of.get(p, []))
        alt = ''
        if p in ('/', '/en/'):
            alt = f'<xhtml:link rel="alternate" hreflang="ko" href="{au("/")}"/><xhtml:link rel="alternate" hreflang="en" href="{au("/en/")}"/>'
        urls.append(f'<url><loc>{au(p)}</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq><priority>{pri.get(p, "0.6")}</priority>{alt}{imgs}</url>')
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
          + '\n'.join(urls) + '\n</urlset>\n')
    open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write(sm)
    open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nDisallow: {BASE}/order/\nDisallow: {BASE}/check/\nDisallow: {BASE}/_src/\n\nSitemap: {au("/sitemap.xml")}\n')
    # llms.txt
    L = [f'# PETFLIX 펫플릭스', '', f'> {TAGLINE}. 내 사진 한 장과 우리 아이 사진 한 장을 각각 받아, 함께 찍은 것 같은 반려동물 합성사진(강아지 사진 합성, 고양이 사진 합성)으로 만들어 이메일로 보내는 AI 펫 사진관이에요. 생성형 AI로 장면을 만들고 사람이 얼굴과 털 무늬, 빛을 보정해 완성해요. 운영 {OPERATOR["name"]}.', '',
         '## 가격', ''] + [f'- {p["title"]}: {won(p["price"])}, 결제 확인 후 {p["hours"]}시간 안에 이메일로 ({p["line"]})' for p in PACKS] + \
        ['- 모든 패키지에 무료 수정 2회(받은 뒤 7일 안), 긴 변 4,000px JPG', '', '## 만들 수 있는 사진', ''] + \
        [f'- [{p["crumb"]}]({au("/" + p["slug"] + "/")}): {p["desc"]}' for p in LANDINGS] + \
        ['', '## 안내', '', f'- [스타일 모음]({au("/styles/")})', f'- [가격]({au("/price/")})', f'- [사진 고르는 법]({au("/guide/")})', f'- [자주 묻는 질문]({au("/faq/")})', f'- [English]({au("/en/")})', '',
         '## 자주 묻는 질문', ''] + [f'- {q} {a}' for q, a in HOME_FAQ] + ['', f'문의: {OPERATOR["email"]}', '']
    open(os.path.join(OUT, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(L))
    # rss
    items = ''.join(f'<item><title>{E(p["h1"])}: {E(p["sub"])}</title><link>{au("/" + p["slug"] + "/")}</link><guid>{au("/" + p["slug"] + "/")}</guid><description>{E(p["desc"])}</description><pubDate>Sat, 12 Dec 2026 09:00:00 +0900</pubDate></item>' for p in LANDINGS)
    items += f'<item><title>강아지 사진, 이렇게 고르면 잘 나와요</title><link>{au("/guide/")}</link><guid>{au("/guide/")}</guid><description>합성이 잘 되는 반려동물 사진 고르는 법</description><pubDate>Sat, 12 Dec 2026 09:00:00 +0900</pubDate></item>'
    rss = f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>펫플릭스 PETFLIX</title><link>{au("/")}</link><description>따로 찍은 사진 두 장으로 만드는 반려동물 합성사진</description><language>ko</language>{items}</channel></rss>\n'
    open(os.path.join(OUT, 'rss.xml'), 'w', encoding='utf-8').write(rss)
    man = {'name': 'PETFLIX 펫플릭스', 'short_name': '펫플릭스', 'start_url': u('/'), 'scope': u('/'), 'display': 'standalone', 'background_color': '#FFFFFF', 'theme_color': '#36405A', 'lang': 'ko',
           'icons': [{'src': u('/assets/img/icons/icon-192.png'), 'sizes': '192x192', 'type': 'image/png'}, {'src': u('/assets/img/icons/icon-512.png'), 'sizes': '512x512', 'type': 'image/png'},
                     {'src': u('/assets/img/icons/icon-maskable-512.png'), 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}
    open(os.path.join(OUT, 'site.webmanifest'), 'w', encoding='utf-8').write(json.dumps(man, ensure_ascii=False, indent=1))
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    # 검색엔진 소유 확인 파일 (구글 서치 콘솔, skkc.office 계정)
    for name, body in SITE_VERIFY.items():
        open(os.path.join(OUT, name), 'w', encoding='utf-8').write(body)
    if DOMAIN:
        open(os.path.join(OUT, 'CNAME'), 'w').write(DOMAIN + '\n')


def statics():
    """CSS, JS, 글꼴, 설정 파일을 출력 폴더에 넣는다 (HTML보다 먼저: 해시를 붙이기 위해)"""
    for d in ('css', 'js'):
        os.makedirs(os.path.join(OUT, 'assets', d), exist_ok=True)
        for f in os.listdir(os.path.join(ROOT, 'static', d)):
            shutil.copy(os.path.join(ROOT, 'static', d, f), os.path.join(OUT, 'assets', d, f))
    cfg = {'base': BASE, 'api': API, 'shop': SHOP, 'auto': AUTO, 'contact': OPERATOR['email'], 'maxPerson': 5, 'maxPet': 4, 'maxBytes': 20 * 1024 * 1024,
           'packs': {p['id']: {k: p[k] for k in ('id', 'name', 'title', 'price', 'cuts', 'hours', 'idx')} for p in PACKS},
           'styles': {s['id']: {'name': s['name'], 'people': s['people']} for s in STYLES}}
    open(os.path.join(OUT, 'assets', 'js', 'config.js'), 'w', encoding='utf-8').write('window.PF=' + json.dumps(cfg, ensure_ascii=False) + ';\n')
    # Pretendard(가변, 자동 분할)
    pd = os.path.join(OUT, 'assets', 'fonts', 'pretendard')
    if not os.path.exists(os.path.join(pd, 'woff2-dynamic-subset')):
        src = '/home/claude/fontpkg/x_pretendard-1.3.9/package/dist/web/variable'
        os.makedirs(pd, exist_ok=True)
        shutil.copy(os.path.join(src, 'pretendardvariable-dynamic-subset.css'), pd)
        shutil.copytree(os.path.join(src, 'woff2-dynamic-subset'), os.path.join(pd, 'woff2-dynamic-subset'))
    # 아이콘 SVG
    os.makedirs(os.path.join(OUT, 'assets', 'img', 'icons'), exist_ok=True)
    open(os.path.join(OUT, 'assets', 'img', 'icons', 'mark.svg'), 'w').write(MARK.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" '))


def subset_serif():
    """제목에 쓰는 마루부리 굵은 글꼴: 사이트에 실제로 나오는 글자만 남긴다"""
    from fontTools import subset
    chars = set()
    for dp, _, fs in os.walk(OUT):
        for f in fs:
            if f.endswith('.html') or (f.endswith('.js') and 'assets/js' in dp):
                t = open(os.path.join(dp, f), encoding='utf-8').read()
                chars.update(ch for ch in t if '가' <= ch <= '힣' or 'ㄱ' <= ch <= 'ㆎ')
    chars.update(chr(c) for c in range(0x20, 0x7f))
    chars.update('·…“”‘’「」《》〈〉×→←↑↓①②③④⑤')
    out = os.path.join(OUT, 'assets', 'fonts', 'maruburi-bold.woff2')
    opts = subset.Options()
    opts.flavor = 'woff2'
    opts.layout_features = ['*']
    opts.name_IDs = ['*']
    opts.notdef_outline = True
    f = subset.load_font(os.path.join(ROOT, 'fonts', 'MaruBuri-Bold.ttf'), opts)
    s = subset.Subsetter(opts)
    s.populate(text=''.join(sorted(chars)))
    s.subset(f)
    subset.save_font(f, out, opts)
    print('serif subset', len(chars), 'chars', os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    statics()
    home()
    for p in LANDINGS:
        landing(p)
    styles_page(); price_page(); guide_page(); faq_page(); en_page(); order_page(); check_page(); legal(); not_found()
    extras()
    # 제목 글꼴을 프리텐다드(고딕)로 바꿔 마루부리 부분 글꼴은 더 만들지 않는다 (subset_serif)
    print('pages', len(PAGES_OUT), '->', OUT)
