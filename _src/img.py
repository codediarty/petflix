# -*- coding: utf-8 -*-
"""이미지 만들기: 스타일 예시(webp), 대표 이미지, 공유용 OG 이미지, 아임웹 상품 이미지, 아이콘.
사용: python3 img.py [출력 폴더]   (기본 dist)"""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import STYLES, PACKS, STYLE
from pages import LANDINGS

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'dist'))
SRC = os.path.join(ROOT, 'img-src')
FONT = os.path.join(ROOT, 'fonts')
IMG = os.path.join(OUT, 'assets', 'img')
for d in ['looks', 'og', 'shop', 'icons', 'demo']:
    os.makedirs(os.path.join(IMG, d), exist_ok=True)

INK = (30, 36, 48)
SLATE = (54, 64, 90)
SLATE_D = (34, 40, 58)
MARIGOLD = (242, 181, 68)
MIST = (238, 240, 243)
WHITE = (255, 255, 255)


def font(name, size):
    p = {'serif': 'Pretendard-ExtraBold.otf', 'serif-r': 'Pretendard-Medium.otf', 'sans': 'Pretendard-Medium.otf',
         'sans-b': 'Pretendard-Bold.otf', 'sans-x': 'Pretendard-ExtraBold.otf', 'sans-r': 'Pretendard-Regular.otf'}[name]
    return ImageFont.truetype(os.path.join(FONT, p), size)


def src(name):
    return Image.open(os.path.join(SRC, name + '.jpg')).convert('RGB')


def crop_ratio(im, rw, rh, cx=0.5, cy=0.5):
    w, h = im.size
    tw = min(w, int(h * rw / rh))
    th = min(h, int(w * rh / rw))
    x = int((w - tw) * cx)
    y = int((h - th) * cy)
    return im.crop((x, y, x + tw, y + th))


# 스타일마다 4:5 자르기 기준(가로 위치)
CX = {'hug': 0.45, 'beach': 0.56}


def restore_split():
    """사진 복원 예시: 왼쪽 절반은 바랜 옛 사진, 오른쪽 절반은 원본"""
    im = crop_ratio(src('id'), 4, 5)
    w, h = im.size
    old = im.resize((w // 5, h // 5), Image.BILINEAR).resize((w, h), Image.BILINEAR)
    old = old.filter(ImageFilter.GaussianBlur(2.2))
    old = ImageOps.grayscale(old)
    old = ImageOps.colorize(old, black=(58, 44, 30), white=(236, 220, 186), mid=(160, 132, 96))
    old = ImageEnhance.Contrast(old).enhance(0.78)
    rnd = random.Random(7)
    d = ImageDraw.Draw(old)
    for _ in range(2600):   # 먼지와 얼룩
        x, y = rnd.randrange(w), rnd.randrange(h)
        c = rnd.choice([(250, 240, 220), (70, 56, 40)])
        d.point((x, y), fill=c)
    for _ in range(9):      # 긁힌 자국
        x = rnd.randrange(w); y0 = rnd.randrange(h // 2); L = rnd.randrange(h // 4, h)
        d.line([(x, y0), (x + rnd.randrange(-14, 14), min(h, y0 + L))], fill=(245, 236, 214), width=1)
    vig = Image.new('L', (w, h), 0)
    ImageDraw.Draw(vig).ellipse((-w * 0.25, -h * 0.2, w * 1.25, h * 1.2), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(min(w, h) // 6))
    old = Image.composite(old, Image.new('RGB', (w, h), (92, 70, 46)), vig)
    out = im.copy()
    out.paste(old.crop((0, 0, w // 2, h)), (0, 0))
    ImageDraw.Draw(out).rectangle((w // 2 - 2, 0, w // 2 + 2, h), fill=WHITE)
    return out


def looks():
    made = {}
    for s in STYLES:
        if s['id'] == 'restore':
            im = restore_split()
        else:
            im = crop_ratio(src(s['id']), 4, 5, CX.get(s['id'], 0.5))
        for wpx in (200, 480, 960):
            r = im.resize((wpx, int(wpx * 5 / 4)), Image.LANCZOS)
            r.save(os.path.join(IMG, 'looks', f"{s['id']}-{wpx}.webp"), 'WEBP', quality=78 if wpx == 200 else 80, method=6)
        made[s['id']] = im
    # 대표 이미지와 선물, 영상 장면(가로)
    hug = src('hug')
    for wpx in (640, 1024):
        hug.resize((wpx, wpx), Image.LANCZOS).save(os.path.join(IMG, f'hero-{wpx}.webp'), 'WEBP', quality=82, method=6)
    # 첫 화면 홍보 사진(말티즈): 큰 인화지와 고르기 단추용 작은 사진
    hug2 = src('hug2')
    for wpx in (640, 1024):
        hug2.resize((wpx, wpx), Image.LANCZOS).save(os.path.join(IMG, f'hero2-{wpx}.webp'), 'WEBP', quality=82, method=6)
    # 같은 사람, 같은 강아지로 만든 홍보 세트: 원본 두 장(in-person3/4, in-pet3/4)과 완성 사진(hug3/4)
    hug3, hug4 = src('hug3'), src('hug4')
    for name, im in (('hero3', hug3), ('hero4', hug4)):
        for wpx in (640, 1024):
            crop_ratio(im, 1, 1).resize((wpx, wpx), Image.LANCZOS).save(os.path.join(IMG, f'{name}-{wpx}.webp'), 'WEBP', quality=82, method=6)
    made['hug3'] = hug3
    for name, im in (('hero', hug), ('hero2', hug2), ('hero3', hug3), ('hero4', hug4)):
        crop_ratio(im, 1, 1).resize((96, 96), Image.LANCZOS).save(os.path.join(IMG, f'{name}-96.webp'), 'WEBP', quality=80, method=6)
    made['hug2'] = hug2
    gift = crop_ratio(src('gift'), 4, 5)
    for wpx in (200, 480, 960):
        gift.resize((wpx, int(wpx * 5 / 4)), Image.LANCZOS).save(os.path.join(IMG, 'looks', f'gift-{wpx}.webp'), 'WEBP', quality=78 if wpx == 200 else 80, method=6)
    made['gift'] = gift
    for k in ('in-person', 'in-pet', 'in-person2', 'in-pet2', 'in-person3', 'in-pet3', 'in-person4', 'in-pet4'):
        im = crop_ratio(src(k), 4, 5)
        im.resize((320, 400), Image.LANCZOS).save(os.path.join(IMG, 'demo', f'{k}-320.webp'), 'WEBP', quality=80, method=6)
        made[k] = im
    kp = src('keepsake')
    for wpx in (640, 1280):
        kp.resize((wpx, int(wpx * kp.size[1] / kp.size[0])), Image.LANCZOS).save(os.path.join(IMG, 'demo', f'keepsake-{wpx}.webp'), 'WEBP', quality=80, method=6)
    beach = src('beach')
    for wpx in (800, 1536):
        beach.resize((wpx, int(wpx * 9 / 16)), Image.LANCZOS).save(os.path.join(IMG, f'beach-wide-{wpx}.webp'), 'WEBP', quality=80, method=6)
    return made


def print_frame(im, w, border=None):
    """흰 테두리를 두른 인화지처럼"""
    border = border or max(8, w // 30)
    h = int(w * im.size[1] / im.size[0])
    p = Image.new('RGB', (w + border * 2, h + border * 2), WHITE)
    p.paste(im.resize((w, h), Image.LANCZOS), (border, border))
    return p


def shadowed(canvas, piece, xy, rot=0, blur=18, alpha=110):
    piece = piece.convert('RGBA')
    if rot:
        piece = piece.rotate(rot, resample=Image.BICUBIC, expand=True)
    sh = Image.new('RGBA', (piece.width + blur * 4, piece.height + blur * 4), (0, 0, 0, 0))
    mask = piece.split()[3].point(lambda a: alpha if a > 0 else 0)
    sh.paste((0, 0, 0, 255), (blur * 2, blur * 2), mask)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    x, y = xy
    canvas.alpha_composite(sh, (x - blur * 2 + 6, y - blur * 2 + 14))
    canvas.alpha_composite(piece, (x, y))


def backdrop(w, h):
    """페인팅 배경지처럼 가운데가 밝은 슬레이트"""
    bg = Image.new('RGB', (w, h), SLATE_D)
    glow = Image.new('L', (w, h), 0)
    ImageDraw.Draw(glow).ellipse((-w * 0.1, -h * 0.35, w * 0.9, h * 1.05), fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(min(w, h) // 3))
    bg = Image.composite(Image.new('RGB', (w, h), (70, 82, 112)), bg, glow)
    rnd = random.Random(3)
    noise = Image.effect_noise((w, h), 18).convert('L')
    bg = Image.blend(bg, Image.merge('RGB', (noise, noise, noise)), 0.035)
    return bg.convert('RGBA')


def mark(size, bg=True, fg=INK):
    s = size / 48.0
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if bg:
        d.rounded_rectangle((0, 0, size - 1, size - 1), radius=int(11 * s), fill=MARIGOLD)
    lw = max(2, int(round(3.2 * s)))

    def arc_corner(x0, y0, dx, dy):
        # 모서리 꺾쇠
        r = 3.5 * s
        L = 8 * s
        d.line([(x0, y0 + dy * L), (x0, y0 + dy * r)], fill=fg, width=lw)
        d.line([(x0 + dx * r, y0), (x0 + dx * L, y0)], fill=fg, width=lw)
        box = [x0, y0, x0 + dx * 2 * r, y0 + dy * 2 * r]
        bx = [min(box[0], box[2]), min(box[1], box[3]), max(box[0], box[2]), max(box[1], box[3])]
        start = {(1, 1): 180, (-1, 1): 270, (-1, -1): 0, (1, -1): 90}[(dx, dy)]
        d.arc(bx, start, start + 90, fill=fg, width=lw)
    arc_corner(9 * s, 9 * s, 1, 1)
    arc_corner(39 * s, 9 * s, -1, 1)
    arc_corner(39 * s, 39 * s, -1, -1)
    arc_corner(9 * s, 39 * s, 1, -1)
    d.ellipse(((24 - 6.4) * s, (29.6 - 5.1) * s, (24 + 6.4) * s, (29.6 + 5.1) * s), fill=fg)
    for cx, cy in [(16.9, 23.2), (21.0, 18.4), (27.0, 18.4), (31.1, 23.2)]:
        r = 2.6 * s
        d.ellipse((cx * s - r, cy * s - r, cx * s + r, cy * s + r), fill=fg)
    return im


def wrap(text, fnt, maxw, draw):
    lines, cur = [], ''
    for word in text.split(' '):
        t = (cur + ' ' + word).strip()
        if draw.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def og(name, title, sub, img):
    W, H = 1200, 630
    c = backdrop(W, H)
    pr = print_frame(crop_ratio(img, 4, 5), 372, 14)
    shadowed(c, pr, (86, 62), rot=-2.2)
    d = ImageDraw.Draw(c)
    x = 590
    c.alpha_composite(mark(56), (x, 92))
    d.text((x + 72, 98), 'PETFLIX', font=font('sans-x', 34), fill=WHITE)
    d.text((x + 72 + d.textlength('PETFLIX', font=font('sans-x', 34)) + 12, 106), '펫플릭스', font=font('sans-b', 24), fill=(201, 208, 221))
    size = 62
    while True:
        tf = font('serif', size)
        lines = [x for part in title.split('\n') for x in wrap(part, tf, 540, d)]
        sf = font('sans', 27)
        subl = wrap(sub, sf, 540, d)[:2]
        need = len(lines) * int(size * 1.29) + 14 + len(subl) * 40
        one = all(len(wrap(part, tf, 540, d)) == 1 for part in title.split('\n'))   # 줄바꿈한 덩어리마다 한 줄
        if (one and len(lines) <= 3 and 196 + need <= 500) or size <= 44:
            break
        size -= 4
    y = 196
    for ln in lines[:3]:
        d.text((x, y), ln, font=tf, fill=WHITE)
        y += int(size * 1.29)
    y += 14
    for ln in subl:
        d.text((x, y), ln, font=sf, fill=(205, 212, 226))
        y += 40
    py = max(y + 22, 506)
    d.rounded_rectangle((x, py, x + 372, py + 48), radius=24, fill=MARIGOLD)
    d.text((x + 24, py + 9), '사진 두 장으로, 24시간 안에', font=font('sans-b', 25), fill=INK)
    c.convert('RGB').save(os.path.join(IMG, 'og', name + '.jpg'), quality=86, optimize=False, progressive=True)


def shop(made):
    W = 1000
    titles = {
        'one': ('반려동물 합성사진 1장', '내 사진 + 우리 아이 사진, 함께 찍은 것처럼', ['hug']),
        'three': ('반려동물 합성사진 3장', '스타일 3가지로 완성 사진 3장', ['wedding', 'white', 'beach']),
        'six': ('반려동물 합성사진 6장', '스타일 6가지와 인화 규격까지', ['hug', 'couple', 'classic', 'birthday', 'cat', 'oil']),
        'video': ('반려동물 추억 영상', '사진 몇 장으로 만드는 10초 영상', ['beach']),
    }
    for pid, (t, sub, ids) in titles.items():
        c = backdrop(W, W)
        d = ImageDraw.Draw(c)
        d = ImageDraw.Draw(c)
        if pid == 'one':
            a = print_frame(made['in-person3'], 170, 9)      # 같은 사람, 같은 강아지 세트
            b = print_frame(made['in-pet3'], 170, 9)
            shadowed(c, a, (70, 120), rot=-4, blur=12)
            shadowed(c, b, (80, 400), rot=3, blur=12)
            pr = print_frame(crop_ratio(made['hug3'], 4, 5), 500, 16)
            shadowed(c, pr, (400, 110), rot=1.5)
            d.text((96, 86), '내 사진', font=font('sans-b', 24), fill=(214, 220, 232))
            d.text((100, 365), '우리 아이 사진', font=font('sans-b', 24), fill=(214, 220, 232))
            d.line([(300, 380), (370, 380)], fill=MARIGOLD, width=6)
            d.polygon([(372, 366), (392, 380), (372, 394)], fill=MARIGOLD)
        elif pid == 'three':
            for i, (k, rot, x) in enumerate([(ids[1], 6, 90), (ids[2], -6, 520), (ids[0], 0, 290)]):
                pr = print_frame(made[k], 360, 14)
                shadowed(c, pr, (x, 110 if i < 2 else 70), rot=rot)
        elif pid == 'six':
            for i, k in enumerate(ids):
                pr = print_frame(made[k], 250, 10)
                col, row = i % 3, i // 3
                shadowed(c, pr, (95 + col * 285, 64 + row * 330), rot=[-2, 1.5, -1, 2, -1.5, 1][i], blur=12)
        else:
            wide = src('beach')
            wide = crop_ratio(wide, 16, 10, 0.55)
            pr = print_frame(wide, 760, 16)
            shadowed(c, pr, ((W - pr.width) // 2, 130), rot=-1)
            cx, cy = W // 2, 130 + pr.height // 2
            d.ellipse((cx - 62, cy - 62, cx + 62, cy + 62), fill=(255, 255, 255, 230))
            d.polygon([(cx - 18, cy - 30), (cx - 18, cy + 30), (cx + 34, cy)], fill=INK)
        # 아래 띠
        d.rectangle((0, 770, W, W), fill=(250, 248, 244))
        c.alpha_composite(mark(54), (60, 808))
        d.text((128, 812), 'PETFLIX', font=font('sans-x', 30), fill=INK)
        d.text((128, 850), '펫플릭스', font=font('sans-b', 20), fill=(95, 104, 120))
        d.text((320, 800), t, font=font('serif', 54), fill=INK)
        d.text((322, 878), sub, font=font('sans', 28), fill=(80, 88, 104))
        c.convert('RGB').save(os.path.join(IMG, 'shop', pid + '.jpg'), quality=88, progressive=True)


def icons():
    big = mark(1024)
    for s in (16, 32, 48, 96, 180, 192, 512):
        im = big.resize((s, s), Image.LANCZOS)
        name = {180: 'apple-touch-icon.png', 192: 'icon-192.png', 512: 'icon-512.png'}.get(s, f'favicon-{s}.png')
        im.save(os.path.join(IMG, 'icons', name))
    big.resize((48, 48), Image.LANCZOS).save(os.path.join(OUT, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
    # 마스커블(안전 영역 여백)
    m = Image.new('RGBA', (512, 512), MARIGOLD + (255,))
    m.alpha_composite(mark(380, bg=False), (66, 66))
    m.save(os.path.join(IMG, 'icons', 'icon-maskable-512.png'))


if __name__ == '__main__':
    made = looks()
    icons()
    og('home', '우리 아이와 찍은 인생샷,\n사진 두 장이면 돼요', '같이 찍은 사진이 없어도, 함께 찍은 것처럼', made['hug2'])
    for p in LANDINGS:
        img = made.get(p['hero']) or made['knit']
        og(p['slug'], p['h1'], p['sub'], img)
    og('styles', '반려동물 사진 스타일 모음', '가족사진부터 명화 초상화, 영화 포스터까지', made['oil'])
    og('price', '펫플릭스 가격 안내', '1컷 19,000원부터. 무료 수정 2회 포함', made['white'])
    og('guide', '강아지 사진, 이렇게 고르면 잘 나와요', '합성이 잘 되는 반려동물 사진 고르는 법', made['id'])
    og('faq', '펫플릭스 자주 묻는 질문', '맡기기 전에 궁금한 것들을 모았어요', made['hug'])
    og('en', 'Pet family portraits from two snapshots', 'AI pet photo studio, retouched by hand', made['white'])
    shop(made)
    print('images done ->', IMG)
