#!/usr/bin/env python3
"""파이업.com(맘스크루) 부업 가이드를 만든다.

2026-12-25 사용자 지시: "사이트마다 블로그 글과 이미지를 다른 내용으로".
- 새 글은 맘스크루 전용 글(tools/mc_posts.py, 사진 media/guide/)만 올린다. pie-up.kr 새 글은 더 이상 가져오지 않는다.
- config.json 의 frozen_slugs(2026-12-24까지 옮겨 실은 글)만 예전처럼 pie-up.kr 원본과 같은 내용으로 유지한다.
- 규칙: tools/MC_BLOG_RULES.md

아래는 예전부터 있던 옮겨 싣기 설명이다.

사용법: python3 sync_guides.py <pie-up-kr 저장소 폴더> <파이업.com 사이트 폴더>
- 원본: <src>/guide/index.html 과 <src>/guide/<slug>/index.html (pie-up.kr 빌드 결과)
- 틀: <site>/.github/scripts/shell.html (맘스크루 헤더·푸터·스타일), config.json
- 결과: <site>/guide/index.html, <site>/guide/<slug>/index.html
- 본문 글자는 원본 그대로 두고, 제목(h1~h3)의 쉼표·마침표·따옴표만 사이트 규칙대로 뺀다.
- 같은 글이 두 사이트에 있으므로 글 페이지의 canonical은 원본(pie-up.kr)을 가리킨다.
"""
import html
import json
import os
import re
import shutil
import sys

SRC_DOMAIN = 'https://pie-up.kr'


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(s)


PUNCT = re.compile(r"(?<!\d)[,.](?!\d)|[,.](?=\s|$)|['\"‘’“”]")


def clean_text(t):
    return re.sub(r'\s{2,}', ' ', PUNCT.sub('', t))


def clean_inner(inner):
    return re.sub(r'(^|>)([^<]+)', lambda m: m.group(1) + clean_text(m.group(2)), inner)


def depunct(c):
    return re.sub(r'(<(h[1-3])\b[^>]*>)(.*?)(</\2>)', lambda m: m.group(1) + clean_inner(m.group(3)) + m.group(4), c, flags=re.S)


def meta(c, name, attr='name'):
    m = re.search(r'<meta %s="%s" content="([^"]*)"' % (attr, re.escape(name)), c)
    return html.unescape(m.group(1)) if m else ''


def fix_links(s, slugs, cfg):
    own = set(cfg['own_paths']) | {f'/guide/{x}/' for x in slugs} | {'/guide/'}
    remap = cfg.get('remap', {})

    def href(m):
        q, url = m.group(1), m.group(2)
        if not url.startswith('/') or url.startswith('//'):
            return m.group(0)
        path, _, frag = url.partition('#')
        if path in remap:
            new = remap[path] + (('#' + frag) if frag and '#' not in remap[path] else '')
        elif path in own:
            new = url
        else:
            new = SRC_DOMAIN + url
        return f'href={q}{new}{q}'

    s = re.sub(r'href=(["\'])([^"\']*)\1', href, s)
    s = re.sub(r'src=(["\'])(/[^"\']*)\1', lambda m: f'src={m.group(1)}{SRC_DOMAIN}{m.group(2)}{m.group(1)}', s)
    return s


def kakao_to_ours(s, cfg):
    s = re.sub(r'<a class="btn[^"]*kakao[^"]*"[^>]*>.*?</a>', cfg['kbtn'], s, flags=re.S)
    return s


def page(shell, cfg, *, title, desc, path, canonical, og, keywords, ld, main, robots='index,follow,max-image-preview:large'):
    out = shell
    out = out.replace('@@TITLE@@', html.escape(title)).replace('@@DESC@@', html.escape(desc))
    out = out.replace(cfg['domain'] + '@@PATH@@', cfg['domain'] + path)
    out = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{canonical}">', out, count=1)
    out = out.replace(cfg['og_default'], og)
    out = out.replace('<meta name="robots" content="index,follow,max-image-preview:large">', f'<meta name="robots" content="{robots}">', 1)
    kw = f'<meta name="keywords" content="{html.escape(keywords)}">' if keywords else ''
    out = out.replace('<!--@@KEYWORDS@@-->', kw)
    out = out.replace('"@@LD@@"', json.dumps(ld, ensure_ascii=False))
    out = out.replace('<!--@@MAIN@@-->', main)
    return depunct(out)


def parse_index(src):
    c = read(os.path.join(src, 'guide', 'index.html'))
    m = c[c.index('<main>'):c.index('</main>')]
    lead = re.search(r'<p class="lead">(.*?)</p>', m, re.S).group(1)
    groups = []
    for sec in re.finditer(r'<section class="sec[^"]*" id="(g-[^"]+)">(.*?)</section>', m, re.S):
        gid, body = sec.group(1), sec.group(2)
        label = re.search(r'<div class="label[^"]*">(.*?)</div>', body, re.S)
        h2 = re.search(r'<h2 class="h2">(.*?)</h2>', body, re.S)
        gl = re.search(r'<p class="lead">(.*?)</p>', body, re.S)
        cards = []
        for a in re.finditer(r'<a href="/guide/([^"/]+)/">(.*?)</a>(?=<a href="/guide/|</div>)', body, re.S):
            slug, inner = a.group(1), a.group(2)
            img = re.search(r'<img src="([^"]+)"', inner)
            small = re.search(r'<small>(.*?)</small>', inner, re.S)
            tag = re.sub(r'<em class="gdate">.*?</em>', '', small.group(1)) if small else ''
            date = re.search(r'<em class="gdate">(.*?)</em>', inner)
            cards.append({'slug': slug, 'img': img.group(1) if img else '', 'tag': html.unescape(tag.strip()),
                          'date': date.group(1) if date else '', 'title': html.unescape(re.search(r'<b>(.*?)</b>', inner, re.S).group(1)),
                          'desc': html.unescape(re.search(r'<p>(.*?)</p>', inner, re.S).group(1))})
        groups.append({'id': gid, 'label': html.unescape(re.sub('<[^>]+>', '', label.group(1))) if label else '',
                       'h2': html.unescape(h2.group(1)) if h2 else '', 'lead': html.unescape(gl.group(1)) if gl else '', 'cards': cards})
    return html.unescape(lead), groups


def article_main(c, cfg, slugs):
    m = c[c.index('<main>') + 6:c.index('</main>')]
    label = re.search(r'<div class="label acc">(.*?)</div>', m, re.S)
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', m, re.S).group(1)
    art = re.search(r'<article class="article">(.*?)</article>', m, re.S).group(1)
    faq = re.search(r'<section class="sec gray">.*?<div class="faq[^"]*">(.*?)</div></div></section>', m, re.S)
    art = fix_links(kakao_to_ours(art, cfg), slugs, cfg)
    faq_html = ''
    if faq:
        faq_html = ('<section class="gfaq"><p class="lab" style="color:%s">FAQ</p><h2>자주 묻는 질문</h2>' % cfg['fg']) + fix_links(faq.group(1), slugs, cfg) + '</section>'
    lab = html.unescape(re.sub('<[^>]+>', '', label.group(1))) if label else '부업 가이드'
    main = (f'<section class="sub-hero"><div class="wrap"><nav class="crumb" aria-label="현재 위치"><a href="/">홈</a> › <a href="/guide/">부업 가이드</a></nav>'
            f'<p class="lab rv">{html.escape(lab)}</p><h1 class="rv">{h1}</h1></div></section>'
            f'<div class="paper"><div class="art gart">{art}{faq_html}</div></div>')
    return main, h1, lab


def card_html(cd):
    img = SRC_DOMAIN + cd['img'] if cd['img'].startswith('/') else cd['img']
    date = f'<em>{html.escape(cd["date"])}</em>' if cd['date'] else ''
    return (f'<a class="gcard rv" href="/guide/{cd["slug"]}/"><span class="gi"><img src="{img}" alt="" loading="lazy" width="600" height="375"></span>'
            f'<small>{html.escape(cd["tag"])}{date}</small><b>{html.escape(cd["title"])}</b><p>{html.escape(cd["desc"])}</p></a>')


def load_own(site):
    """맘스크루 전용 글(tools/mc_posts.py 의 MC 리스트). 없으면 빈 목록."""
    import importlib.util
    fp = os.path.join(site, 'tools', 'mc_posts.py')
    if not os.path.exists(fp):
        return []
    spec = importlib.util.spec_from_file_location('mc_posts', fp)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    posts = sorted(mod.MC, key=lambda x: x['date'], reverse=True)
    seen = set()
    for x in posts:
        assert re.fullmatch(r'[a-z0-9-]+', x['slug']) and x['slug'] not in seen, 'slug 오류: ' + x['slug']
        seen.add(x['slug'])
    return posts


def strip_tags(t):
    return html.unescape(re.sub('<[^>]+>', '', t))


def own_photo(cfg, x):
    return f"/media/guide/{x['photo']}.webp"


def own_article(x, cfg):
    d = x['date'].replace('-', '.')
    faq = ''.join(f'<details><summary>{html.escape(q)}</summary><p>{a}</p></details>' for q, a in x.get('faq', []))
    faq_html = (f'<section class="gfaq"><p class="lab" style="color:{cfg["fg"]}">FAQ</p><h2>자주 묻는 질문</h2>{faq}</section>') if faq else ''
    cover = (f'<figure style="margin:0 0 26px"><img src="{own_photo(cfg, x)}" alt="{html.escape(x.get("alt", x["title"]))}" width="1200" height="800" '
             f'style="width:100%;height:auto;border-radius:18px;display:block"><figcaption style="font-size:13px;color:#6B726B;margin-top:8px">이해를 돕기 위한 연출 이미지</figcaption></figure>')
    art = (f'\n<div class="meta">맘스크루 · {d} 작성 · 공식 자료 기준</div>\n{cover}\n<div class="answer">{x["answer"]}</div>\n{x["body"]}\n'
           f'<div class="src"><b>출처 · 기준일</b><br>{x["src"]}</div>\n<div class="btns mt32">{cfg["kbtn"]}</div>\n')
    main = (f'<section class="sub-hero"><div class="wrap"><nav class="crumb" aria-label="현재 위치"><a href="/">홈</a> › <a href="/guide/">부업 가이드</a></nav>'
            f'<p class="lab rv">{html.escape(x["tag"])}</p><h1 class="rv">{html.escape(x["title"])}</h1></div></section>'
            f'<div class="paper"><div class="art gart">{art}{faq_html}</div></div>')
    return main


def build_own(site, cfg, shell, org, own):
    for x in own:
        url = f'{cfg["domain"]}/guide/{x["slug"]}/'
        img = cfg['domain'] + own_photo(cfg, x)
        assert os.path.exists(os.path.join(site, 'media', 'guide', x['photo'] + '.webp')), '사진 없음: ' + x['photo']
        graph = [org, {"@type": "Article", "headline": x['title'], "description": x['desc'], "inLanguage": "ko-KR", "mainEntityOfPage": url, "image": img,
                       "author": {"@type": "Organization", "name": "맘스크루", "url": cfg['domain'] + "/"}, "publisher": {"@id": cfg['domain'] + "/#org"},
                       "datePublished": x['date'] + "T09:00:00+09:00", "dateModified": x.get('updated', x['date']) + "T09:00:00+09:00",
                       "keywords": ", ".join(x['keywords'])},
                 {"@type": "BreadcrumbList", "itemListElement": [
                     {"@type": "ListItem", "position": 1, "name": "홈", "item": cfg['domain'] + "/"},
                     {"@type": "ListItem", "position": 2, "name": "부업 가이드", "item": cfg['domain'] + "/guide/"},
                     {"@type": "ListItem", "position": 3, "name": x['title']}]}]
        if x.get('faq'):
            graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in x['faq']]})
        out = page(shell, cfg, title=x['title'] + ' | 맘스크루', desc=x['desc'], path=f'/guide/{x["slug"]}/', canonical=url, og=img,
                   keywords=', '.join(x['keywords']), ld={"@context": "https://schema.org", "@graph": graph}, main=own_article(x, cfg))
        write(os.path.join(site, 'guide', x['slug'], 'index.html'), out)


def own_card(x, cfg):
    return card_html({'slug': x['slug'], 'img': cfg['domain'] + own_photo(cfg, x), 'tag': x['tag'], 'date': x['date'].replace('-', '.'),
                      'title': x['title'], 'desc': x['desc']})


def update_feeds(site, cfg, own):
    """sitemap.xml · rss.xml · llms.txt 에 맘스크루 전용 글을 넣는다(다시 실행해도 중복되지 않음)."""
    from email.utils import format_datetime
    from datetime import datetime, timezone, timedelta
    kst = timezone(timedelta(hours=9))
    base = cfg['domain'] + '/guide/'
    sp = os.path.join(site, 'sitemap.xml')
    sm = read(sp)
    sm = re.sub(r'<url><loc>%s[a-z0-9-]+/</loc>.*?</url>' % re.escape(base), '', sm, flags=re.S)
    add = ''.join(f'<url><loc>{base}{x["slug"]}/</loc><lastmod>{x.get("updated", x["date"])}</lastmod><changefreq>monthly</changefreq><priority>0.6</priority>'
                  f'<image:image><image:loc>{cfg["domain"]}{own_photo(cfg, x)}</image:loc></image:image></url>' for x in own)
    if own:
        sm = re.sub(r'(<url><loc>%s</loc><lastmod>)[^<]*' % re.escape(base), lambda m: m.group(1) + own[0]['date'], sm)
    write(sp, sm.replace('</urlset>', add + '</urlset>'))
    rp = os.path.join(site, 'rss.xml')
    rs = read(rp)
    rs = re.sub(r'<item><title>[^<]*</title><link>%s[a-z0-9-]+/</link>.*?</item>' % re.escape(base), '', rs, flags=re.S)
    items = ''
    for x in own[:30]:
        dt = datetime.strptime(x['date'], '%Y-%m-%d').replace(hour=9, tzinfo=kst)
        u = f'{base}{x["slug"]}/'
        items += (f'<item><title>{html.escape(x["title"])}</title><link>{u}</link><guid isPermaLink="true">{u}</guid>'
                  f'<description>{html.escape(x["desc"])}</description><pubDate>{format_datetime(dt)}</pubDate></item>')
    i = rs.index('<item>')
    if own:
        dt = datetime.strptime(own[0]['date'], '%Y-%m-%d').replace(hour=9, tzinfo=kst)
        rs = re.sub(r'<lastBuildDate>[^<]*</lastBuildDate>', f'<lastBuildDate>{format_datetime(dt)}</lastBuildDate>', rs)
        i = rs.index('<item>')
    write(rp, rs[:i] + items + rs[i:])
    lp = os.path.join(site, 'llms.txt')
    if os.path.exists(lp):
        ll = read(lp)
        head = '## 맘스크루 이야기 (맘스크루가 직접 쓴 글)'
        ll = re.sub(r'\n*' + re.escape(head) + r'\n(?:- .*\n?)*', '\n', ll).rstrip('\n') + '\n'
        if own:
            block = head + '\n' + ''.join(f'- [{x["title"]}]({base}{x["slug"]}/): {x["desc"]}\n' for x in own[:50])
            mark = '## 전체 본문'
            ll = ll.replace(mark, block + '\n' + mark) if mark in ll else ll + '\n' + block
        write(lp, ll)


def main(src, site):
    cfgdir = os.path.join(site, '.github', 'scripts')
    cfg = json.loads(read(os.path.join(cfgdir, 'config.json')))
    shell = read(os.path.join(cfgdir, 'shell.html'))
    lead, groups = parse_index(src)
    own = load_own(site)
    own_slugs = {x['slug'] for x in own}
    frozen = set(cfg['frozen_slugs'])
    assert not (own_slugs & frozen), '맘스크루 전용 글 slug 가 옮겨 실은 글과 겹침'
    src_dirs = {d for d in os.listdir(os.path.join(src, 'guide')) if os.path.isdir(os.path.join(src, 'guide', d))}
    clash = own_slugs & src_dirs
    assert not clash, 'pie-up.kr 글과 같은 slug: %s' % clash
    # pie-up.kr 새 글은 가져오지 않는다. 예전에 옮겨 실은 글(frozen_slugs)만 유지.
    slugs = sorted(frozen & src_dirs)
    for g in groups:
        g['cards'] = [cd for cd in g['cards'] if cd['slug'] in frozen]
    groups = [g for g in groups if g['id'] != 'g-new']
    gdir = os.path.join(site, 'guide')
    keep = set(cfg.get('keep_dirs', [])) | own_slugs
    # 원본에서 사라진 글은 지운다
    if os.path.isdir(gdir):
        for d in os.listdir(gdir):
            p = os.path.join(gdir, d)
            if os.path.isdir(p) and d not in slugs and d not in keep:
                shutil.rmtree(p)
    org = {"@type": "Organization", "@id": cfg['domain'] + "/#org", "name": "맘스크루", "url": cfg['domain'] + "/", "knowsAbout": ["파이업", "띄부띄부", "릴픽스", "육아맘 부업", "주부 부업"]}
    for slug in slugs:
        sp = os.path.join(src, 'guide', slug, 'index.html')
        if not os.path.exists(sp):
            continue
        c = read(sp)
        title = re.search(r'<title>(.*?)</title>', c, re.S).group(1)
        title = html.unescape(re.sub(r'\s*\|\s*가치멘토팀\s*$', '', title)) + ' | 맘스크루'
        desc = meta(c, 'description')
        kw = meta(c, 'keywords')
        og = meta(c, 'og:image', 'property') or cfg['og_default']
        mn, h1, lab = article_main(c, cfg, slugs)
        dm = re.search(r'"datePublished":\s*"([^"]+)"', c)
        dmod = re.search(r'"dateModified":\s*"([^"]+)"', c)
        faqs = [(html.unescape(re.sub('<[^>]+>', '', q)), html.unescape(re.sub('<[^>]+>', '', a)))
                for q, a in re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', c, re.S)]
        canon = f'{SRC_DOMAIN}/guide/{slug}/'
        graph = [org, {"@type": "Article", "headline": html.unescape(re.sub('<[^>]+>', '', h1)), "description": desc, "inLanguage": "ko-KR",
                       "mainEntityOfPage": canon, "image": og, "author": {"@type": "Organization", "name": "가치멘토팀", "url": SRC_DOMAIN + "/"},
                       **({"datePublished": dm.group(1)} if dm else {}), **({"dateModified": dmod.group(1)} if dmod else {})},
                 {"@type": "BreadcrumbList", "itemListElement": [
                     {"@type": "ListItem", "position": 1, "name": "홈", "item": cfg['domain'] + "/"},
                     {"@type": "ListItem", "position": 2, "name": "부업 가이드", "item": cfg['domain'] + "/guide/"},
                     {"@type": "ListItem", "position": 3, "name": html.unescape(re.sub('<[^>]+>', '', h1))}]}]
        if faqs:
            graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]})
        out = page(shell, cfg, title=title, desc=desc, path=f'/guide/{slug}/', canonical=canon, og=og, keywords=kw,
                   ld={"@context": "https://schema.org", "@graph": graph}, main=mn)
        write(os.path.join(gdir, slug, 'index.html'), out)
    build_own(site, cfg, shell, org, own)
    # 목록 페이지
    secs = ''
    if own:
        secs += ('<section class="gsec" id="g-mc"><div class="wrap"><p class="lab rv">Mom\'s Crew</p><h2 class="rv">맘스크루 이야기</h2>'
                 '<p class="mut rv">육아맘 · 주부의 하루에 맞춰 맘스크루가 직접 쓰는 부업 이야기예요.</p><div class="ggrid">'
                 + ''.join(own_card(x, cfg) for x in own) + '</div></div></section>')
    for g in groups:
        if not g['cards']:
            continue
        cards = ''.join(card_html(cd) for cd in g['cards'])
        secs += (f'<section class="gsec" id="{g["id"]}"><div class="wrap"><p class="lab rv">{html.escape(g["label"])}</p>'
                 f'<h2 class="rv">{html.escape(g["h2"])}</h2><p class="mut rv">{html.escape(g["lead"])}</p><div class="ggrid">{cards}</div></div></section>')
    chips = ('<a href="#g-mc">맘스크루 이야기</a>' if own else '') + ''.join(f'<a href="#{g["id"]}">{html.escape(g["h2"])}</a>' for g in groups if g['cards'])
    mn = (f'<section class="sub-hero"><div class="wrap"><nav class="crumb" aria-label="현재 위치"><a href="/">홈</a> › 부업 가이드</nav>'
          f'<p class="lab rv">Guide</p><h1 class="rv">부업 가이드</h1><p class="lead rv">{html.escape(lead)}</p>'
          f'<nav class="gchips rv" aria-label="가이드 분류">{chips}</nav></div></section>{secs}')
    items = [{"@type": "ListItem", "position": i + 1, "url": f'{cfg["domain"]}/guide/{cd["slug"]}/', "name": cd['title']}
             for i, cd in enumerate([{'slug': x['slug'], 'title': x['title']} for x in own] + [cd for g in groups for cd in g['cards']])]
    ld = {"@context": "https://schema.org", "@graph": [org, {"@type": "CollectionPage", "name": "부업 가이드", "url": cfg['domain'] + '/guide/',
                                                             "description": lead, "mainEntity": {"@type": "ItemList", "itemListElement": items}}]}
    out = page(shell, cfg, title='파이업·띄부띄부·릴픽스 부업 가이드 | 육아맘·주부 부업 | 맘스크루', desc=lead, path='/guide/',
               canonical=cfg['domain'] + '/guide/', og=cfg['og_default'], keywords='파이업, 띄부띄부, 릴픽스, 파이업 부업, 띄부띄부 부업, 릴픽스 부업, 육아맘 부업, 주부 부업', ld=ld, main=mn)
    write(os.path.join(gdir, 'index.html'), out)
    update_feeds(site, cfg, own)
    write(os.path.join(cfgdir, 'guides.json'), json.dumps({'slugs': slugs, 'own': [x['slug'] for x in own]}, ensure_ascii=False, indent=1))
    print('synced', len(slugs), 'frozen guides +', len(own), 'own posts')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
