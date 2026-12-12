# -*- coding: utf-8 -*-
"""아임웹(성균관컨설팅) 펫플릭스 상품 자료: 상품명, 요약, SEO, 상세 설명 HTML(products.json), 주문 안내 이미지(guide.png), 결제 완료 연결 코드
사용: python3 imweb.py [출력 폴더]   (기본 dist)"""
import os, sys, json, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import PACKS, SITE, OPERATOR, REVISIONS, REVISE_DAYS, KEEP_DAYS

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'dist'))
SHOPDIR = os.path.join(OUT, 'assets', 'img', 'shop')
os.makedirs(SHOPDIR, exist_ok=True)
E = lambda s: html.escape(str(s), quote=True)
F = "font-family:'Pretendard','Apple SD Gothic Neo','Malgun Gothic',sans-serif;"
INK, SLATE, GOLD, SOFT, MUTED = '#1E2430', '#36405A', '#F2B544', '#FFF6E2', '#5D6677'

LEAD = {
    'one': ('내 사진 한 장, 우리 아이 사진 한 장이면 함께 찍은 사진이 돼요',
            '같이 찍은 사진이 없어도 괜찮아요. 펫플릭스에서 내 사진과 우리 아이 사진을 따로 올리고 스타일을 고르면, 같은 조명 아래 나란히 찍은 것처럼 한 장으로 합성해 드려요. 생성형 AI로 장면을 만들고 사람이 얼굴과 털 무늬, 빛을 원본 사진에 맞춰 마지막까지 다듬어요.'),
    'three': ('스타일 세 가지로, 우리 둘의 사진 세 장',
              '꼭 끌어안은 투샷, 화이트 스튜디오, 노을 바닷가처럼 서로 다른 스타일 세 가지를 골라 완성 사진 세 장으로 받아요. 한 스타일만 고르면 포즈와 구도를 바꿔 세 장을 만들어 드려요. 가장 많이 고르는 패키지예요.'),
    'six': ('여섯 장면으로 남기는 우리 아이와의 사진',
            '투샷부터 생일 파티, 웨딩 화보, 명화 초상화까지 스타일을 여섯 가지까지 섞어 완성 사진 여섯 장으로 받아요. 액자와 달력으로 만들기 좋게 인화 규격(4x6, 5x7, 8x10)으로도 잘라 드려요.'),
    'video': ('사진 속 우리 아이가 움직이는 10초 영상',
              '사진 몇 장으로 우리 아이가 뛰고, 꼬리를 흔들고, 품에 안기는 10초 영상을 만들어 드려요. 바닷가를 함께 달리는 장면처럼 원하는 장면을 적어 주세요. 영상 속 대표 장면 사진 1장도 함께 보내 드려요.'),
}


def won(n):
    return f'{n:,}원'


def h2(t):
    return f'<h3 style="margin:36px 0 12px;font-size:21px;line-height:1.45;font-weight:800;color:{INK};letter-spacing:-.03em;">{E(t)}</h3>'


def p(t, extra=''):
    return f'<p style="margin:0 0 10px;font-size:16px;line-height:1.75;color:#39425A;{extra}">{t}</p>'


def product(pk):
    hours = '24시간' if pk['hours'] <= 24 else '48시간'
    head, lead = LEAD[pk['id']]
    img = f'{SITE}/assets/img/shop/{pk["id"]}.jpg?v=1212'
    items = ''.join(f'<li style="margin:0 0 8px;">{E(x)}</li>' for x in pk['items'])
    steps = [
        ('펫플릭스에서 사진 올리기', f'<a href="{SITE}/#make" style="color:{SLATE};font-weight:700;">펫플릭스</a>에서 내 사진과 우리 아이 사진을 올리고, 스타일과 원하는 연출을 골라요. 같이 찍은 사진은 필요 없어요.'),
        ('이 화면에서 결제', '이름과 이메일은 주문서에서 한 번만 적어요. 카드, 계좌이체, 간편결제를 쓸 수 있어요.'),
        ('자동 접수', '결제가 끝나면 펫플릭스로 돌아가 올려 둔 사진이 주문번호와 함께 자동으로 접수되고, 접수 확인 메일이 가요.'),
        ('사람이 다듬어 완성', '생성형 AI로 장면을 만들고, 사람이 원본 사진과 나란히 놓고 얼굴, 눈 색, 털 무늬, 빛과 그림자를 맞춰요.'),
        (f'{hours} 안에 이메일로', f'결제 확인 후 {hours} 안에 주문서의 이메일로 보내 드려요. 받은 뒤 {REVISE_DAYS}일 안에 {REVISIONS}번까지 무료로 고쳐 드려요.'),
    ]
    step_html = ''.join(
        f'<li style="margin:0 0 14px;padding:16px 18px;background:#F6F7F9;border-radius:14px;list-style:none;">'
        f'<b style="display:block;font-size:16.5px;color:{INK};margin-bottom:4px;">{i + 1}. {E(a)}</b><span style="font-size:15.5px;line-height:1.7;color:#39425A;">{b}</span></li>'
        for i, (a, b) in enumerate(steps))
    notes = [
        ('가격', f'{won(pk["price"])}(부가세 포함). 사람 수, 반려동물 수와 관계없이 같은 가격이에요. 한 번에 사람 사진 5장, 반려동물 사진 4장까지 올릴 수 있어요.'),
        ('전달', f'결제가 확인된 때부터 {hours} 안에 이메일로 보내 드려요. 가상계좌는 입금이 확인된 때부터 셉니다. 사진 상태 때문에 추가 사진이 필요하면 먼저 연락드려요.'),
        ('수정', f'받은 날부터 {REVISE_DAYS}일 안에 {REVISIONS}번까지 무료로 고쳐 드려요. 받은 메일에 답장으로 고칠 곳을 적어 주세요.'),
        ('환불', f'제작 시작 전에는 전액, 제작 시작 후 전달 전에는 결제 금액의 50%를 환불해 드리고, 결과물을 보낸 뒤에는 환불되지 않아요. 고객 사진과 요청에 맞춰 개별 제작하는 용역이라 「전자상거래법」 제17조 제2항 제5호에 따라 청약철회가 제한돼요(<a href="{SITE}/refund/" style="color:{SLATE};">환불 정책</a>).'),
        ('결과물', '생성형 AI로 장면을 만들고 사람이 보정한 이미지예요. 실제로 촬영한 사진이 아니어서 세부 모습이 원본과 조금 다를 수 있고, 파일 정보에 AI 생성 표시가 들어가요. 개인 소장, SNS, 선물, 인화에 자유롭게 쓰실 수 있어요.'),
        ('사진 보호', f'보내 주신 사진은 제작에만 쓰고 결과물을 보낸 뒤 {KEEP_DAYS}일 안에 지워요. 동의 없이 예시나 광고에 쓰지 않아요(<a href="{SITE}/privacy/" style="color:{SLATE};">개인정보처리방침</a>). 본인과 가족, 동의를 받은 분의 사진만 올려 주세요.'),
    ]
    note_html = ''.join(f'<li style="margin:0 0 10px;"><b style="color:{INK};">{E(a)}:</b> {b}</li>' for a, b in notes)
    body = (
        f'<div style="max-width:780px;margin:0 auto;padding:8px 4px 28px;{F}font-size:16px;line-height:1.75;color:#39425A;word-break:keep-all;">'
        f'<img src="{img}" alt="{E(pk["title"])} {won(pk["price"])}" style="display:block;width:100%;max-width:560px;height:auto;margin:0 auto 30px;border-radius:20px;">'
        f'<h2 style="margin:0 0 12px;font-size:27px;line-height:1.4;font-weight:800;color:{INK};letter-spacing:-.035em;">{E(head)}</h2>'
        + p(E(lead))
        + h2('이렇게 받아요')
        + f'<ul style="margin:0;padding-left:20px;font-size:16px;line-height:1.7;color:#39425A;">{items}</ul>'
        + h2('이렇게 진행돼요')
        + f'<ol style="margin:0;padding:0;">{step_html}</ol>'
        + f'<div style="margin:26px 0 0;padding:20px 22px;background:{SLATE};border-radius:16px;color:#fff;">'
          f'<b style="display:block;font-size:17px;color:{GOLD};margin-bottom:6px;">사진을 아직 올리지 않았다면</b>'
          f'<span style="font-size:15.5px;line-height:1.7;color:#E4E8F0;">먼저 <a href="{SITE}/#make" style="color:#fff;font-weight:700;">펫플릭스에서 사진 올리기</a>를 눌러 사진과 스타일을 골라 주세요. 이 화면에서 바로 결제했다면 결제 뒤 <a href="{SITE}/order/" style="color:#fff;font-weight:700;">펫플릭스 접수 화면</a>에서 주문번호와 사진을 보내 주시면 돼요.</span></div>'
        + h2('알아 두세요')
        + f'<ul style="margin:0;padding-left:20px;font-size:15.5px;line-height:1.75;color:#39425A;">{note_html}</ul>'
        + p('결제하면 펫플릭스 <a href="' + SITE + '/terms/" style="color:' + SLATE + ';">이용약관</a>과 환불 정책에 동의한 것으로 봅니다.', 'margin-top:14px;font-size:14.5px;')
        + h2('결제 페이지가 성균관컨설팅인 까닭')
        + p(f'펫플릭스 PETFLIX({SITE.replace("https://", "")})는 {OPERATOR["name"]}이 운영하는 서비스예요. 결제, 영수증, 카드 명세서에는 {OPERATOR["name"]} 이름이 표시돼요.')
        + p(f'{OPERATOR["name"]} | 사업자등록번호 {OPERATOR["bizNo"]} | 통신판매업 신고 {OPERATOR["mailOrderNo"].replace(" ", "")} | {OPERATOR["email"]}', f'font-size:13.5px;color:{MUTED};')
        + '</div>')
    hours_txt = f'결제 후 {hours} 안에 이메일 전달'
    summary = f'{pk["title"]} | {won(pk["price"])} | 내 사진 + 우리 아이 사진, 함께 찍은 것처럼 | 사람이 직접 보정 | {hours_txt} | 무료 수정 {REVISIONS}회'
    if pk['id'] == 'video':
        summary = f'{pk["title"]} | {won(pk["price"])} | 사진 몇 장으로 만드는 10초 영상 + 대표 사진 1장 | 사람이 직접 보정 | {hours_txt} | 무료 수정 {REVISIONS}회'
    seo_title = f'펫플릭스 {pk["title"]} {won(pk["price"])} | 강아지 사진 합성, {hours} 안에 이메일로'
    if pk['id'] == 'video':
        seo_title = f'펫플릭스 {pk["title"]} {won(pk["price"])} | 강아지 AI 영상, {hours} 안에 이메일로'
    seo_desc = (f'따로 찍은 보호자 사진과 강아지, 고양이 사진을 함께 찍은 것처럼 합성해 드려요. {pk["line"]}. 생성형 AI로 장면을 만들고 사람이 얼굴과 털 무늬를 보정해 결제 후 {hours} 안에 이메일로 보내 드려요. 무료 수정 {REVISIONS}회.'
                if pk['id'] != 'video' else
                f'사진 몇 장으로 우리 아이가 움직이는 10초 영상을 만들어 드려요. 영상 속 대표 사진 1장 포함. 생성형 AI로 만들고 사람이 다듬어 결제 후 {hours} 안에 이메일로 보내 드려요. 무료 수정 {REVISIONS}회.')
    return {'id': pk['id'], 'idx': pk['idx'], 'name': f'[펫플릭스] {pk["title"]}', 'price': pk['price'], 'brand': '펫플릭스',
            'summary': summary, 'seoTitle': seo_title, 'seoDesc': seo_desc, 'img': f'{SITE}/assets/img/shop/{pk["id"]}.jpg', 'guide': f'{SITE}/assets/img/shop/guide.png', 'html': body}


GUIDE_HTML = '''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:P;src:url(file://%(font)s/Pretendard-Regular.otf);font-weight:400}
@font-face{font-family:P;src:url(file://%(font)s/Pretendard-SemiBold.otf);font-weight:600}
@font-face{font-family:P;src:url(file://%(font)s/Pretendard-ExtraBold.otf);font-weight:800}
@font-face{font-family:M;src:url(file://%(font)s/MaruBuri-Bold.ttf);font-weight:700}
*{box-sizing:border-box}body{margin:0;width:1080px;background:#EEF0F3;font-family:P;color:#1E2430;word-break:keep-all}
.w{padding:80px 84px 70px}
.logo{display:flex;align-items:center;gap:16px;font-weight:800;font-size:34px;letter-spacing:4px}.logo small{font-size:22px;letter-spacing:0;color:#5D6677;font-weight:600}
h1{font-family:M;font-size:64px;line-height:1.28;margin:64px 0 22px;letter-spacing:-1px}
.sub{font-size:26px;color:#5D6677;margin:0 0 44px}
.c{display:flex;gap:28px;background:#fff;border-radius:26px;padding:32px 34px;margin-bottom:20px}
.n{flex:none;width:68px;height:68px;border-radius:50%%;background:#F2B544;display:grid;place-items:center;font-weight:800;font-size:30px}
.c b{display:block;font-size:31px;font-weight:800;margin:4px 0 8px}.c span{font-size:24px;line-height:1.6;color:#39425A}
.box{background:#36405A;color:#E4E8F0;border-radius:26px;padding:34px 36px;margin-top:30px;font-size:24px;line-height:1.65}
.box b{display:block;color:#F2B544;font-size:28px;margin-bottom:8px}
.f{font-size:20px;color:#5D6677;margin-top:30px}
</style></head><body><div class="w">
<div class="logo">%(mark)s PETFLIX <small>펫플릭스</small></div>
<h1>결제해 주셔서 고마워요.<br>이렇게 진행돼요</h1>
<p class="sub">이 파일은 주문 안내예요. 완성 사진은 결제할 때 적은 이메일로 보내 드려요.</p>
<div class="c"><div class="n">1</div><div><b>결제 완료</b><span>결제를 마치면 펫플릭스 접수 화면으로 자동으로 돌아가요.</span></div></div>
<div class="c"><div class="n">2</div><div><b>사진 자동 접수</b><span>결제 전에 올려 둔 사진과 스타일, 요청사항이 주문번호와 함께 접수돼요. 다른 기기에서 결제했다면 접수 화면에서 사진을 한 번 더 올려 주세요.</span></div></div>
<div class="c"><div class="n">3</div><div><b>접수 확인 메일</b><span>결제할 때 적은 이메일로 접수 확인 메일이 가요. 더 보낼 사진은 그 메일에 답장으로 보내 주세요.</span></div></div>
<div class="c"><div class="n">4</div><div><b>사람이 다듬어 완성</b><span>생성형 AI로 장면을 만들고, 얼굴과 털 무늬, 빛을 사람이 원본 사진에 맞춰요.</span></div></div>
<div class="c"><div class="n">5</div><div><b>이메일로 받기</b><span>1장과 3장은 24시간, 6장과 추억 영상은 48시간 안에 받아요. 받은 뒤 7일 안에 2번까지 무료로 고쳐 드려요.</span></div></div>
<div class="box"><b>사진을 아직 보내지 않았다면</b>%(site)s/order 에서 주문번호와 사진을 보내 주세요. 문의는 contact@skkc.co.kr</div>
<p class="f">펫플릭스 PETFLIX는 성균관컨설팅이 운영합니다</p>
</div></body></html>'''


def guide_png():
    from playwright.sync_api import sync_playwright
    mark = open(os.path.join(OUT, 'assets', 'img', 'icons', 'mark.svg'), encoding='utf-8').read().replace('<svg ', '<svg width="64" height="64" ')
    page = GUIDE_HTML % {'font': os.path.join(ROOT, 'fonts'), 'mark': mark, 'site': SITE.replace('https://', '')}
    tmp = os.path.join(ROOT, '.guide.html')
    open(tmp, 'w', encoding='utf-8').write(page)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': 1080, 'height': 1000})
        pg.goto('file://' + tmp)
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(SHOPDIR, 'guide.png'), full_page=True)
        b.close()
    os.remove(tmp)


RETURN_JS = '''<script>
/* 펫플릭스(PETFLIX): 펫플릭스 상품을 결제하면 결제 완료 화면에서 펫플릭스 접수 화면(/order/)으로 돌려보낸다. 다른 상품 결제에는 아무 일도 하지 않는다. 2026.12.12 추가 */
(function () {
  var MAP = %(map)s, KEY = 'petflix_pay', SITE = '%(site)s';
  function q(k) { try { return new URLSearchParams(location.search).get(k) || ''; } catch (e) { return ''; } }
  function read() { try { return JSON.parse(sessionStorage.getItem(KEY) || 'null'); } catch (e) { return null; } }
  function start() {
    var path = location.pathname;
    if (path.indexOf('/shop_payment_complete') === 0) {
      var o = read(), code = q('order_code'), no = q('order_no');
      if (!o || Date.now() - o.t > 6 * 3600 * 1000) return;
      if (!((code && o.code === code) || (!code && no && o.no === no))) return;
      try { sessionStorage.removeItem(KEY); } catch (e) {}
      var oc = code || o.code || '', url = SITE + '/order/?no=' + encodeURIComponent(no || o.no || '') + '&p=' + o.p + (oc ? '&c=' + encodeURIComponent(oc) : '') + '&from=pay', waited = 0;
      var t = setInterval(function () {
        waited += 300;
        var txt = document.body ? document.body.innerText : '', ready = /주문번호|결제 ?금액|결제 ?완료|주문 ?완료/.test(txt);
        if (!ready && waited < 6000) return;
        clearInterval(t);
        var deposit = /가상계좌|입금 ?계좌|입금 ?기한|무통장/.test(txt);
        var bar = document.createElement('div');
        bar.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:2147483000;display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:center;padding:16px 20px calc(16px + env(safe-area-inset-bottom));background:#36405A;color:#fff;font:600 15px/1.5 Pretendard,-apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;box-shadow:0 -10px 30px rgba(30,36,48,.25)';
        bar.innerHTML = '<span>' + (deposit ? '입금 계좌를 확인한 뒤 펫플릭스에서 사진을 접수해 두세요. 입금이 확인되면 바로 작업을 시작해요.' : '결제가 끝났어요. 올려 두신 사진을 펫플릭스에서 접수합니다.') + '</span><a href="' + url + '" style="padding:10px 18px;border-radius:10px;background:#F2B544;color:#1E2430;font-weight:800;text-decoration:none">펫플릭스에서 사진 접수하기</a>';
        document.body.appendChild(bar);
        if (!deposit) setTimeout(function () { location.replace(url); }, 1500);
      }, 300);
      return;
    }
    if (path.indexOf('/shop_payment') === 0) {
      var tries = 0, timer = setInterval(function () {
        var links = document.querySelectorAll('a[href*="shop_view/?idx="]'), p = '';
        for (var i = 0; i < links.length; i++) { var m = (links[i].getAttribute('href') || '').match(/idx=(\\d+)/); if (m && MAP[m[1]]) { p = MAP[m[1]]; break; } }
        if (p) { clearInterval(timer); try { sessionStorage.setItem(KEY, JSON.stringify({ p: p, code: q('order_code'), no: q('order_no'), t: Date.now() })); } catch (e) {} }
        else if (++tries > 40) clearInterval(timer);
      }, 250);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
</script>'''


if __name__ == '__main__':
    prods = [product(pk) for pk in PACKS]
    json.dump(prods, open(os.path.join(SHOPDIR, 'products.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    mp = json.dumps({pk['idx']: 'pf-' + pk['id'] for pk in PACKS if pk['idx']})
    open(os.path.join(SHOPDIR, 'imweb-return.txt'), 'w', encoding='utf-8').write(RETURN_JS % {'map': mp, 'site': SITE})
    guide_png()
    print('imweb ->', SHOPDIR, [x['name'] for x in prods])
