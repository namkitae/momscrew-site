"""맘스크루 공식 교육센터 페이지 생성 (2026-12-13 사용자 지시, 본사 구두 허락 기준).
- /ddbu/index.html 을 틀로 쓰고 <head> SEO 와 <main> 본문만 바꿔 /ddbu-edu/, /reelfix-edu/ 를 만든다.
- 모든 html(+ .github/scripts/shell.html)의 메뉴에 교육센터 링크를 넣는다.
- 로그인 페이지 주소가 생기면 LOGIN 에 넣고 다시 실행: python3 tools/edu_pages.py
"""
import json, re, glob, os, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = 'https://xn--5h5bv4an8u.com'
KAKAO = 'https://pf.kakao.com/_ysTeX/chat'
LOGIN = {'pieup': '', 'ddbu': '', 'reelfix': ''}

P = {
 'pieup': dict(path='/pieup-edu/', name='파이업', h1='파이업 공식 교육센터', lab='Academy · PIEUP',
   title='파이업 공식 교육센터 | 크리에이터 세트·수익 구조·홍보·등급 과정 | 맘스크루',
   desc='파이업 공식 교육센터는 맘스크루가 운영하는 파이업 교육생 학습 공간이에요. 크리에이터 세트 시작, 수익 구조와 제품 이해, 홍보 콘텐츠, 등급 성장까지 단계별 교육 과정을 안내해요.',
   kw='파이업, 파이업 공식 교육센터, 파이업 교육, 파이업 교육센터, 파이업 크리에이터 교육, 파이업 등급, 맘스크루',
   lead='파이업 교육생이 크리에이터 세트로 시작해 제품 이해와 홍보 콘텐츠, 등급 성장까지 단계별로 배우는 곳이에요. 한 명의 멘토가 아닌 맘스크루 마케팅 크루가 함께해요.',
   img=None,
   steps=[('01 크리에이터 세트로 시작', '베이직 1세트 365,000원부터 시작하고 크리에이터 신청은 선택이에요'), ('02 수익·제품 이해', '세트 소개·링크·등급·기여 장려금 구조와 제품을 익혀요'),
          ('03 홍보 콘텐츠 만들기', '블로그·인스타 등 내 채널에 제품 홍보 콘텐츠를 올려요'), ('04 등급 성장', '직접 소개 실적이 쌓이면 베이직 스타터 아마추어로 올라가요')],
   faq=[('파이업 공식 교육센터는 누가 이용하나요?', '맘스크루와 함께 파이업을 시작한 교육생이 로그인해서 이용해요. 로그인 페이지는 준비 중이며, 지금은 카톡으로 안내해요.'),
        ('본사 교육과 무엇이 다른가요?', '본사 교육(베이직 1강 수익·2강 제품·3강 홍보)은 크리에이터 세트를 구매한 분께 본사가 제공해요. 교육센터는 그 위에 맘스크루가 실행 자료와 마케팅 크루 지원을 더해요.'),
        ('가입비나 유지비가 있나요?', '파이업 공식 안내 기준으로 가입비·유지비·교육비가 없고 등급 유지를 위한 의무 구매도 없어요. 시작은 크리에이터 세트 구매로 해요.')],
   other=('/ddbu-edu/', '띄부띄부 공식 교육센터'), more='/pieup/'),
 'ddbu': dict(path='/ddbu-edu/', name='띄부띄부', h1='띄부띄부 공식 교육센터', lab='Academy · DDBU',
   title='띄부띄부 공식 교육센터 | 트레이닝·일감·지정작가 과정 | 맘스크루',
   desc='띄부띄부 공식 교육센터는 맘스크루가 운영하는 띄부띄부 교육생 학습 공간이에요. 트레이닝부터 블로그 포트폴리오, 일감, 지정작가 승급까지 단계별 교육 과정을 안내해요.',
   kw='띄부띄부, 띄부띄부 공식 교육센터, 띄부띄부 교육, 띄부띄부 교육센터, 띄부띄부 트레이닝, 띄부띄부 지정작가, 맘스크루',
   lead='띄부띄부 교육생이 트레이닝부터 일감과 지정작가 과정까지 단계별로 배우는 곳이에요. 한 명의 멘토가 아닌 맘스크루 마케팅 크루가 함께해요.',
   img=('/media/p10.webp', '집 책상에서 노트북으로 글을 쓰는 손 (AI로 만든 예시 이미지)'),
   steps=[('01 트레이닝', 'AI 원고 도구 사용법과 일감 기준을 익혀요'), ('02 블로그 포트폴리오', '내 블로그에 원고를 쌓아 실력을 보여 줘요'),
          ('03 일감 선택', '원하는 만큼 골라 하고 수행분은 매주 정산돼요'), ('04 지정작가 승급', '승급하면 건당 단가가 올라가요')],
   faq=[('띄부띄부 공식 교육센터는 누가 이용하나요?', '맘스크루와 함께 띄부띄부를 시작한 교육생이 로그인해서 이용해요. 로그인 페이지는 준비 중이며, 지금은 카톡으로 안내해요.'),
        ('교육을 받으면 바로 일감을 할 수 있나요?', '트레이닝과 블로그 포트폴리오 단계를 거친 뒤 일감을 고를 수 있어요. 일감은 선택이고 수익은 보장되지 않아요. 루키 패키지는 용역 업무를 할 수 없어요.'),
        ('띄부띄부는 어떤 부업인가요?', '키워드를 넣으면 AI 도구가 홍보글 초안을 만들어 주는 원고 제작 서비스예요. 원하면 광고주가 의뢰한 원고 일감을 골라 할 수 있어요.')],
   other=('/reelfix-edu/', '릴픽스 공식 교육센터'), more='/ddbu/'),
 'reelfix': dict(path='/reelfix-edu/', name='릴픽스', h1='릴픽스 공식 교육센터', lab='Academy · REELFIX',
   title='릴픽스 공식 교육센터 | AI 영상 제작·영상 일감·편집자 등급 과정 | 맘스크루',
   desc='릴픽스 공식 교육센터는 맘스크루가 운영하는 릴픽스 교육생 학습 공간이에요. AI 영상 제작 흐름, 트레이닝, 영상 일감, 편집자 등급까지 단계별 교육 과정을 안내해요.',
   kw='릴픽스, 릴픽스 공식 교육센터, 릴픽스 교육, 릴픽스 교육센터, 릴픽스 트레이닝, 릴픽스 편집자 등급, 맘스크루',
   lead='릴픽스 교육생이 AI 영상 제작부터 영상 일감과 편집자 등급까지 단계별로 배우는 곳이에요. 한 명의 멘토가 아닌 맘스크루 마케팅 크루가 함께해요.',
   img=None,
   steps=[('01 제작 흐름 익히기', '대본 입력부터 자동 생성 자막 다운로드까지 4단계를 배워요'), ('02 트레이닝 약 2~3일', '일감 기준에 맞춰 영상을 만들어 봐요'),
          ('03 영상 일감 선택', '원하는 만큼 영상·대본·이펙트 일감을 골라 해요'), ('04 편집자 등급 상승', '새싹 주니어 시니어 리드로 오르면 단가가 올라가요')],
   faq=[('릴픽스 공식 교육센터는 누가 이용하나요?', '맘스크루와 함께 릴픽스를 시작한 교육생이 로그인해서 이용해요. 로그인 페이지는 준비 중이며, 지금은 카톡으로 안내해요.'),
        ('교육을 받으면 언제부터 영상 일감을 할 수 있나요?', '릴픽스 공개 자료 기준으로 트레이닝 약 2~3일 뒤부터 영상 일감을 받을 수 있어요. 일감은 선택이고 수익은 보장되지 않아요.'),
        ('릴픽스는 어떤 부업인가요?', '대본을 넣으면 AI가 장면·이미지·나레이션·자막을 만들어 주는 영상 제작 플랫폼이에요. 원하면 트레이닝 뒤 영상 일감을 골라 할 수 있어요.')],
   other=('/ddbu-edu/', '띄부띄부 공식 교육센터'), more='/reelfix/'),
}


def main_html(c):
    url = LOGIN[c['path'].strip('/').replace('-edu', '')]
    login = (f'<a class="btn-login" href="{url}" rel="nofollow">교육생 로그인</a>' if url
             else '<span class="btn-login off" aria-disabled="true">교육생 로그인 · 준비 중</span>')
    img = f'<img class="hero-img rv" src="{c["img"][0]}" alt="{c["img"][1]}" width="1344" height="600">' if c['img'] else ''
    steps = ''.join(f'<div class="c rv"><small>{t.split(" ",1)[0]}</small><b>{t.split(" ",1)[1]}</b><span>{d}</span></div>' for t, d in c['steps'])
    faq = ''.join(f'<div style="padding:20px 0;border-top:1px solid rgba(255,255,255,.12)"><h3 style="margin:0;font-size:18px;font-weight:700;line-height:1.45">Q {html.escape(q[:-1] if q.endswith("?") else q)}</h3>'
                  f'<p class="mut" style="margin:8px 0 0;font-size:16px;line-height:1.8">{html.escape(a)}</p></div>' for q, a in c['faq'])
    return (f'<main><style>.btn-login{{display:inline-flex;align-items:center;justify-content:center;padding:20px 32px;border-radius:14px;border:1.5px solid rgba(255,255,255,.5);color:#fff;font-weight:700;font-size:18px;text-decoration:none}}'
            f'.btn-login.off{{opacity:.55;cursor:default}}.edu-btns{{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}}.edu-tabs{{display:flex;flex-wrap:wrap;gap:8px;margin-top:20px}}'
            f'.edu-tabs a{{padding:10px 18px;border-radius:999px;border:1px solid rgba(255,255,255,.25);color:#fff;text-decoration:none;font-size:15px}}.edu-tabs a[aria-current]{{background:#BEEB8C;color:#0B0F0C;border-color:#BEEB8C;font-weight:700}}</style>'
            f'<section class="sub-hero"><div class="wrap"><nav class="crumb" aria-label="현재 위치"><a href="/">홈</a> › {c["h1"]}</nav>'
            f'<p class="lab rv">{c["lab"]}</p><h1 class="rv">{c["h1"]}</h1><p class="lead rv">{c["lead"]}</p>'
            f'<nav class="edu-tabs rv" aria-label="교육센터"><a href="/pieup-edu/"{" aria-current=page" if c["path"]=="/pieup-edu/" else ""}>파이업 공식 교육센터</a><a href="/ddbu-edu/"{" aria-current=page" if c["path"]=="/ddbu-edu/" else ""}>띄부띄부 공식 교육센터</a>'
            f'<a href="/reelfix-edu/"{" aria-current=page" if c["path"]=="/reelfix-edu/" else ""}>릴픽스 공식 교육센터</a></nav>'
            f'<div class="edu-btns rv">{login}<a class="kakao-normal-btn kakao-cta" href="{KAKAO}" target="_blank" rel="noopener"><span class="kakao-btn-text">카톡으로 문의하기</span></a></div>{img}</div></section>'
            f'<section style="padding:100px 0;border-top:1px solid rgba(255,255,255,.08)"><div class="wrap"><p class="lab rv">Course</p>'
            f'<h2 class="rv" style="margin:12px 0 0;font-size:clamp(30px,3.8vw,48px);font-weight:900;letter-spacing:-.02em">{c["name"]} 교육 과정</h2>'
            f'<p class="mut rv" style="margin:18px 0 0;font-size:clamp(18px,1.8vw,21px);line-height:1.8">교육생 전용 자료는 로그인 후 볼 수 있어요.</p>'
            f'<div class="inc">{steps}</div>'
            f'<p class="fn rv" style="margin-top:18px">{c["name"]} 공식 사이트 공개 자료 기준 · 일감은 선택이며 수익을 보장하지 않아요 · 일감 수와 단가는 본사 사정에 따라 바뀔 수 있어요</p>'
            f'<h3 class="rv" style="margin:64px 0 20px;font-size:24px;font-weight:900">교육센터에서 함께하는 것</h3><div class="easy">'
            f'<div class="rv"><b>교육생 전용 자료</b><p>단계별 자료를 로그인 후 언제든 다시 볼 수 있어요.</p></div>'
            f'<div class="rv"><b>마케팅 크루 지원</b><p>콘텐츠·광고퍼널·AI 활용·케어 크루가 역할을 나눠 함께해요.</p></div>'
            f'<div class="rv"><b>{c["name"]} 부업 더 알아보기</b><p><a href="{c["more"]}" style="color:#BEEB8C">{c["name"]} 구조·패키지·환불 규정 보기 →</a></p></div></div>'
            f'<h2 class="rv" style="margin:80px 0 8px;font-size:28px;font-weight:900">자주 묻는 질문</h2><div class="rv">{faq}</div>'
            f'</div></section>')


def head_fix(h, c):
    url = D + c['path']
    h = re.sub(r'<title>.*?</title>', f'<title>{c["title"]}</title>', h, count=1, flags=re.S)
    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + c['desc'], h, count=1)
    h = re.sub(r'(<meta name="keywords" content=")[^"]*', lambda m: m.group(1) + c['kw'], h, count=1)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, h, count=1)
    h = re.sub(r'(<meta property="og:type" content=")[^"]*', lambda m: m.group(1) + 'website', h, count=1)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + c['title'], h, count=1)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + c['desc'], h, count=1)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, h, count=1)
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
    g = json.loads(m.group(1))['@graph']
    g = [x for x in g if x['@type'] in ('Organization', 'WebSite')]
    g += [{'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': c['title'], 'description': c['desc'], 'isPartOf': {'@id': D + '/#site'}, 'inLanguage': 'ko-KR',
           'keywords': c['kw'], 'about': [{'@type': 'Thing', 'name': c['name']}]},
          {'@type': 'EducationalOrganization', '@id': url + '#edu', 'name': c['h1'], 'url': url, 'description': c['desc'], 'parentOrganization': {'@id': D + '/#org'},
           'knowsAbout': [k.strip() for k in c['kw'].split(',')][:6]},
          {'@type': 'Course', 'name': c['name'] + ' 교육 과정', 'description': c['desc'], 'url': url, 'inLanguage': 'ko-KR', 'provider': {'@id': url + '#edu'}},
          {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': '홈', 'item': D + '/'},
                                                          {'@type': 'ListItem', 'position': 2, 'name': c['h1'], 'item': url}]},
          {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in c['faq']]}]
    ld = json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False)
    return h[:m.start(1)] + ld + h[m.end(1):]


def nav_fix(s, cur=''):
    """메뉴에 교육센터 추가 (이미 있으면 갱신). PC 상단은 '공식 교육센터' 하나(→ /pieup-edu/), 모바일·푸터는 3개."""
    ac = ' aria-current=page' if cur else ''
    three = ''.join(f'<a href="/{k}-edu/"{" aria-current=page" if cur == k else ""}>{n} 공식 교육센터</a>'
                    for k, n in (('pieup', '파이업'), ('ddbu', '띄부띄부'), ('reelfix', '릴픽스')))
    # 예전 링크 제거 (상단 · 모바일 · 푸터 메뉴 안에서만. 교육센터 페이지의 전환 탭은 건드리지 않음)
    old = re.compile(r'<a href="/(?:pieup|ddbu|reelfix)-edu/"(?: aria-current=page)?>(?:(?:파이업|띄부띄부|릴픽스) )?공식 교육센터</a>')
    for pat in (r'<nav class="gnb"[^>]*>.*?</nav>', r'<nav class="mnav"[^>]*>.*?</nav>', r'<nav aria-label="사이트 메뉴">.*?</nav>'):
        s = re.sub(pat, lambda m: old.sub('', m.group(0)), s, count=1, flags=re.S)
    s = re.sub(r'(<nav class="gnb"[^>]*>.*?)(</nav>)', lambda m: m.group(1) + f'<a href="/pieup-edu/"{ac}>공식 교육센터</a>' + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'(<nav class="mnav"[^>]*>.*?<a href="/guide/"[^>]*>부업 가이드</a>)', lambda m: m.group(1) + three, s, count=1, flags=re.S)
    s = re.sub(r'(<nav aria-label="사이트 메뉴">.*?)(</nav>)', lambda m: m.group(1) + three.replace(' aria-current=page', '') + m.group(2), s, count=1, flags=re.S)
    return s


NAV_CSS = '<style id="edu-nav-fix">@media(max-width:1320px){.gnb{gap:20px}.gnb a{font-size:16px}}@media(max-width:1180px){.gnb{gap:14px}.gnb a{font-size:14.5px}}.mnav{overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;gap:2px;-webkit-mask-image:linear-gradient(to bottom,transparent calc(84px + var(--rb,0px)),#000 calc(104px + var(--rb,0px)));mask-image:linear-gradient(to bottom,transparent calc(84px + var(--rb,0px)),#000 calc(104px + var(--rb,0px)))}.mnav a{font-size:24px;padding:10px 0}.mnav a[href$="-edu/"]{font-size:18px;font-weight:700;color:rgba(255,255,255,.78);padding:9px 0}.mnav a[href$="-edu/"][aria-current]{color:#BEEB8C}@media(max-height:700px){.mnav a{font-size:21px;padding:8px 0}}</style>'


def css_fix(s):
    """메뉴가 9개로 늘어 좁은 PC 폭에서 간격·글자 크기를 줄인다."""
    if '<nav class="gnb"' not in s:
        return s
    if 'id="edu-nav-fix"' in s:
        return re.sub(r'<style id="edu-nav-fix">.*?</style>', lambda m: NAV_CSS, s, count=1, flags=re.S)
    return s.replace('</head>', NAV_CSS + '\n</head>', 1)


def build():
    tpl = open(os.path.join(ROOT, 'ddbu/index.html'), encoding='utf-8').read()
    for kind, c in P.items():
        i = tpl.find('</head>'); h, b = tpl[:i], tpl[i:]
        h = head_fix(h, c)
        b = re.sub(r' aria-current=page', '', b)
        ms, me = b.find('<main>'), b.find('<section class="endcta"')
        b = b[:ms] + main_html(c) + b[me:]
        out = css_fix(nav_fix(h + b, kind))
        os.makedirs(os.path.join(ROOT, c['path'].strip('/')), exist_ok=True)
        open(os.path.join(ROOT, c['path'].strip('/'), 'index.html'), 'w', encoding='utf-8').write(out)
    for f in glob.glob(os.path.join(ROOT, '**/*.html'), recursive=True) + [os.path.join(ROOT, '.github/scripts/shell.html')]:
        if '-edu/' in f or not os.path.exists(f):
            continue
        s = open(f, encoding='utf-8').read(); n = css_fix(nav_fix(s))
        if n != s:
            open(f, 'w', encoding='utf-8').write(n)


if __name__ == '__main__':
    build()
