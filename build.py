#!/usr/bin/env python3
"""기업자금센터 칼럼 블로그 빌드 스크립트.

posts/*.md 를 읽어 정적 HTML 사이트를 만든다.
사용법: python3 build.py   (필요 패키지: pip install markdown)
"""
import html
import json
import os
import re
import shutil
from datetime import datetime, timezone, timedelta
from pathlib import Path

import markdown

from site_pages import build_site_pages

ROOT = Path(__file__).parent
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
BASE = SITE["base"].rstrip("/")
FULL = SITE["url"].rstrip("/") + BASE
KST = timezone(timedelta(hours=9))

CATEGORIES = {
    "현장 사례": "cases",
    "정책자금": "policy",
    "기술개발자금": "rnd",
    "창업지원금": "startup",
    "세금·구조": "tax",
    "공고 체크": "notice",
}
WEEKDAYS = ["월", "화", "수", "목", "금", "토", "일"]
GENERATED_DIRS = ["p", "c", "info", "about", "funding", "support", "privacy", "contact"]


def esc(s):
    return html.escape(str(s), quote=True)


def parse_post(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise SystemExit(f"{path.name}: 맨 위에 --- 로 감싼 머리말이 없습니다")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    for key in ("title", "date", "category", "description"):
        if not meta.get(key):
            raise SystemExit(f"{path.name}: 머리말에 {key} 가 없습니다")
    if meta["category"] not in CATEGORIES:
        raise SystemExit(f"{path.name}: category 는 {list(CATEGORIES)} 중 하나여야 합니다")
    fm = re.match(r"(\d{4}-\d{2}-\d{2})-(.+)\.md$", path.name)
    if not fm:
        raise SystemExit(f"{path.name}: 파일명은 YYYY-MM-DD-slug.md 형식이어야 합니다")
    date = datetime.strptime(meta["date"], "%Y-%m-%d").replace(hour=7, tzinfo=KST)
    body_md = m.group(2).strip()
    body_html = markdown.markdown(body_md, extensions=["extra", "sane_lists"])
    chars = len(re.sub(r"\s", "", re.sub(r"<[^>]+>", "", body_html)))
    return {
        "title": meta["title"],
        "date": date,
        "category": meta["category"],
        "description": meta["description"],
        "slug": fm.group(2),
        "url": f"{BASE}/p/{fm.group(2)}/",
        "body": body_html,
        "minutes": max(1, round(chars / 500)),
    }


def fmt_date(d):
    return f"{d.year}. {d.month}. {d.day}. ({WEEKDAYS[d.weekday()]})"


HEAD = """<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="naver-site-verification" content="d2a2f0fcdc7f80510ab42e256d2caefc279a14d4" />
<meta name="google-site-verification" content="44HQXpzdSIIOnvWg4qA-urNnDeNAu5dnSopqffZYgrE" />
<script>!function(f,b,e,v,n,t,s){{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)}};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','{pixel}');fbq('init','{pixel2}');fbq('track','PageView');</script>
<noscript><img height="1" width="1" style="display:none" alt="" src="https://www.facebook.com/tr?id={pixel}&ev=PageView&noscript=1"></noscript>
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="{ogtype}">
<meta property="og:site_name" content="{site}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<link rel="alternate" type="application/rss+xml" title="{site}" href="{full}/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@600;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<link rel="stylesheet" href="{base}/assets/style.css?v={cssv}">
</head>
<body>
<header class="masthead site-head">
  <div class="wrap wide masthead-row">
    <a class="brand" href="{base}/"><b>기업</b>자금센터</a>
    <input type="checkbox" id="navToggle" class="nav-toggle" aria-label="메뉴 열기">
    <label for="navToggle" class="nav-burger" aria-hidden="true"><span></span></label>
    <nav class="nav">
      <div class="nav-item"><a href="{base}/about/">회사소개</a><div class="nav-sub"><a href="{base}/about/">인사말</a><a href="{base}/about/location/">오시는 길</a></div></div>
      <div class="nav-item"><a href="{base}/funding/working/">자금지원</a><div class="nav-sub"><a href="{base}/funding/working/">운전자금</a><a href="{base}/funding/facility/">시설자금</a></div></div>
      <div class="nav-item"><a href="{base}/support/">경영지원</a><div class="nav-sub"><a href="{base}/support/#certification">인증지원</a><a href="{base}/support/#finance">경영·재무지원</a><a href="{base}/tax/">인증·절세 진단</a></div></div>
      <div class="nav-item"><a href="{base}/info/">자금정보</a></div>
      <div class="nav-item"><a href="{base}/results/">지원사례</a></div>
      <div class="nav-item"><a href="{base}/limit/">무료진단</a><div class="nav-sub"><a href="{base}/limit/">자금 한도 산출</a><a href="{base}/tax/">인증·절세 진단</a></div></div>
      <div class="nav-item"><a href="{base}/careers/">입사지원</a></div>
      <a class="nav-cta" href="{base}/apply/">상담 신청</a>
    </nav>
  </div>
</header>
<main>
"""

FOOT = """</main>
<footer class="foot">
  <div class="wrap wide foot-row">
    <div>
      <p class="foot-brand">기업자금센터</p>
      <p>{address}<br>T. {phone} · {email}</p>
      <p>대표 {ceo} · 사업자등록번호 {bizno}</p>
      <p>2013년부터 운전자금·시설자금·정책자금 컨설팅</p>
    </div>
    <div class="foot-links">
      <a href="{base}/about/">회사소개</a>
      <a href="{base}/info/">자금정보</a>
      <a href="{base}/results/">지원사례</a>
      <a href="{base}/apply/">상담 신청</a>
      <a href="{base}/privacy/">개인정보처리방침</a>
    </div>
  </div>
  <div class="wrap wide"><p class="foot-note">자금정보의 글은 일반적인 정보 제공을 위한 것입니다. 실제 자금 신청 요건과 한도는 기관 공고와 회사 상황에 따라 달라집니다.</p></div>
</footer>
</body>
</html>
"""


BURGER = """    <input type="checkbox" id="navToggle" class="nav-toggle" aria-label="메뉴 열기">
    <label for="navToggle" class="nav-burger" aria-hidden="true"><span></span></label>
"""


import hashlib
CSS_VER = hashlib.md5((Path(__file__).parent / "assets" / "style.css").read_bytes()).hexdigest()[:8]


def page(title, desc, canonical, content, ogtype="website"):
    ctx = dict(
        title=esc(title), desc=esc(desc), canonical=esc(canonical), ogtype=ogtype,
        site=esc(SITE["title"]), full=FULL, base=BASE, home=esc(SITE["homepage"]),
        address=esc(SITE["address"]), phone=esc(SITE["phone"]), email=esc(SITE["email"]),
        ceo=esc(SITE["ceo"]), bizno=esc(SITE["bizno"]), pixel=esc(SITE.get("meta_pixel", "")), pixel2=esc(SITE.get("meta_pixel_2", "")),
        cssv=CSS_VER,
    )
    return HEAD.format(**ctx) + content + FOOT.format(**ctx)


def chip(cat):
    return f'<a class="chip chip-{CATEGORIES[cat]}" href="{BASE}/c/{CATEGORIES[cat]}/">{esc(cat)}</a>'


def row(p):
    return f"""<li class="row">
  <div>
    {chip(p['category'])}
    <h3><a href="{p['url']}">{esc(p['title'])}</a></h3>
    <p>{esc(p['description'])}</p>
  </div>
</li>"""


CTA = """<aside class="cta">
  <p class="cta-q">우리 회사는 어떤 자금이 맞을까요?</p>
  <p>업력, 매출, 부채 상황을 보고 받을 수 있는 자금과 순서를 정리해 드립니다. 상담은 무료입니다.</p>
  <a class="btn" href="{base}/apply/">무료 상담 신청하기</a>
</aside>
"""


def topic_strip():
    plan = [("사례", "현장 사례", "사례"), ("정책", "정책자금", "정책"), ("R&D", "기술개발자금", "R&D"), ("창업", "창업지원금", "창업"), ("세무", "세금·구조", "세무"), ("공고", "공고 체크", "공고")]
    cells = "".join(
        f'<li><b>{esc(d)}</b><a href="{BASE}/c/{CATEGORIES[c]}/" aria-label="{esc(c)}"><span class="long">{esc(c)}</span><span class="short" aria-hidden="true">{esc(s)}</span></a></li>'
        for d, c, s in plan
    )
    return f'<ol class="strip" aria-label="칼럼 주제">{cells}</ol>'


def build_list_page(posts, heading, lead, canonical, out):
    if posts:
        first, rest = posts[0], posts[1:]
        feature = f"""<article class="feature">
  <div class="feature-meta">{chip(first['category'])}</div>
  <h2><a href="{first['url']}">{esc(first['title'])}</a></h2>
  <p>{esc(first['description'])}</p>
  <a class="more" href="{first['url']}">읽기 · {first['minutes']}분</a>
</article>"""
        items = "\n".join(row(p) for p in rest)
        listing = f'<ul class="ledger">{items}</ul>' if rest else ""
    else:
        feature = '<p class="empty">아직 이 주제의 글이 없습니다. 다른 주제의 칼럼을 먼저 읽어보세요.</p>'
        listing = ""
    content = f"""<section class="hero">
  <div class="wrap">
    <h1>{esc(heading)}</h1>
    <p class="lead">{esc(lead)}</p>
    {topic_strip()}
  </div>
</section>
<section class="wrap list">
{feature}
{listing}
</section>
<div class="wrap">{CTA.format(base=BASE)}</div>
"""
    write(out, page(heading if heading != SITE["title"] else SITE["title"], lead, canonical, content))


def build_post(p, posts):
    same = [q for q in posts if q["category"] == p["category"] and q["slug"] != p["slug"]][:3]
    related = ""
    if same:
        related = '<section class="related"><h2>같은 주제의 글</h2><ul class="ledger">' + "".join(row(q) for q in same) + "</ul></section>"
    content = f"""<article class="post wrap">
  <header class="post-head">
    <div class="feature-meta">{chip(p['category'])}<time datetime="{p['date']:%Y-%m-%d}">{fmt_date(p['date'])}</time><span>{p['minutes']}분 읽기</span></div>
    <h1>{esc(p['title'])}</h1>
    <p class="lead">{esc(p['description'])}</p>
  </header>
  <div class="prose">
{p['body']}
  </div>
  {CTA.format(base=BASE)}
  {related}
</article>
"""
    write(f"p/{p['slug']}/index.html", page(f"{p['title']} | {SITE['title']}", p["description"], FULL + f"/p/{p['slug']}/", content, "article"))


def send_js():
    """Shared client-side sender: Google Apps Script when gas_url is set, Formspree otherwise."""
    gas = SITE.get("gas_url", "")
    return ("var GAS_URL = " + json.dumps(gas) + ";\n"
            "  var BF_SRC = (function () {\n"
            "    var m = location.search.match(/[?&]utm_source=([^&]+)/), s = m ? decodeURIComponent(m[1]) : '';\n"
            "    try { if (s) sessionStorage.setItem('bfSrc', s); else s = sessionStorage.getItem('bfSrc') || ''; } catch (e) {}\n"
            "    if (!s && document.referrer && document.referrer.indexOf(location.host) < 0) { try { s = new URL(document.referrer).hostname; } catch (e) {} }\n"
            "    try { if (s) sessionStorage.setItem('bfSrc', s); } catch (e) {}\n"
            "    return s;\n"
            "  })();\n"
            "  function srcLabel(s) {\n"
            "    if (!s) return '직접 방문 (알 수 없음)';\n"
            "    var M = { meta: '메타 광고', daangn: '당근 광고', naver: '네이버', google: '구글' };\n"
            "    if (M[s]) return M[s];\n"
            "    if (/facebook|instagram/.test(s)) return '메타 (페이스북·인스타 링크)';\n"
            "    if (/daangn|karrot/.test(s)) return '당근';\n"
            "    if (/naver/.test(s)) return '네이버 (검색·블로그)';\n"
            "    if (/google/.test(s)) return '구글 검색';\n"
            "    if (/bizfunding/.test(s)) return '기업자금센터 홈페이지';\n"
            "    return s;\n"
            "  }\n"
            "  function sendForm(fd, type) {\n"
            "    if (!fd.has('유입 경로')) fd.append('유입 경로', srcLabel(BF_SRC));\n"
            "    try { if (window.fbq) { if (type === '입사지원') fbq('track', 'SubmitApplication'); else fbq('track', 'Lead', { content_name: type }); } } catch (e) {}\n"
            "    if (!GAS_URL) return Promise.reject(new Error('no form endpoint'));\n"
            "    var pairs = [], subj = '';\n"
            "    fd.forEach(function (v, k) { if (k === '_subject') subj = v; else if (k.charAt(0) !== '_') pairs.push([k, String(v)]); });\n"
            "    var body = new URLSearchParams({ type: type, subject: subj, payload: JSON.stringify(pairs) });\n"
            "    return fetch(GAS_URL, { method: 'POST', mode: 'no-cors', body: body }).then(function () { return { ok: true }; });\n"
            "  }\n")


def build_apply():
    content = f"""<section class="wrap apply">
  <h1>무료 상담 신청</h1>
  <p class="lead">아래 내용을 남겨주시면 담당자가 확인 후 연락드립니다. 회사 상황에 맞는 자금 종류와 신청 순서를 함께 정리해 드립니다.</p>
  <form id="fundForm" action="#" method="POST">
    <label>성함<input type="text" name="name" autocomplete="name" required></label>
    <label>회사명<input type="text" name="company" autocomplete="organization" required></label>
    <label>연락처<input type="tel" name="phone" autocomplete="tel" required></label>
    <label>이메일<input type="email" name="email" autocomplete="email" required></label>
    <label>관심 있는 자금
      <select name="type">
        <option>운전자금</option>
        <option>시설자금</option>
        <option>창업자금</option>
        <option>기술개발(R&amp;D)자금</option>
        <option>잘 모르겠어요</option>
      </select>
    </label>
    <label>필요 금액 (백만원)<input type="number" name="amount" min="0" inputmode="numeric"></label>
    <label>사업 개요<textarea name="desc" rows="5" placeholder="업종, 업력, 최근 매출, 자금이 필요한 이유를 적어주시면 더 정확히 안내드릴 수 있습니다."></textarea></label>
    <input type="hidden" name="_source" value="칼럼 블로그">
    <button class="btn" type="submit">상담 신청하기</button>
    <p class="form-note" id="formNote" role="status"></p>
  </form>
  <div id="thanks" class="thanks" hidden>
    <h2>상담 신청이 접수되었습니다</h2>
    <p>담당자가 확인 후 영업일 기준 1~2일 안에 연락드립니다.</p>
    <a class="more" href="{BASE}/info/">자금정보 읽기</a>
  </div>
</section>
<script>
(function () {{
  var FORM_URL = '';
  {send_js()}  var form = document.getElementById('fundForm');
  var note = document.getElementById('formNote');
  form.addEventListener('submit', function (e) {{
    e.preventDefault();
    var btn = form.querySelector('button');
    btn.disabled = true; note.textContent = '보내는 중입니다...';
    var fd = new FormData(form); fd.append('_subject', '[상담 신청] ' + (fd.get('company') || fd.get('name') || ''));
    sendForm(fd, '상담신청')
      .then(function (r) {{
        if (!r.ok) throw new Error();
        form.hidden = true; document.getElementById('thanks').hidden = false;
      }})
      .catch(function () {{
        btn.disabled = false;
        note.textContent = '신청이 전송되지 않았습니다. 잠시 후 다시 눌러주시거나 전화로 문의해 주세요.';
      }});
  }});
}})();
</script>
"""
    write("apply/index.html", page("무료 상담 신청 | 기업자금센터", "회사 상황에 맞는 정책자금과 신청 순서를 무료로 상담해 드립니다.", FULL + "/apply/", content))


def build_limit():
    _d = json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))
    def _eok(v):
        return float(v.replace("억", "")) if "억" in v else float(v.replace("천만", "").replace("천", "")) * 0.1
    n_cases = len(_d)
    sum_eok = int(sum(_eok(f[1]) for x in _d for f in x["fund"]))
    years = datetime.now(KST).year - 2013
    content = f"""<script>
(function () {{
  /* 메타 광고로 들어온 사람은 30초 버전으로 보냅니다 (광고 URL을 바꾸지 않아도 됨) */
  var q = location.search;
  if (/[?&]utm_source=meta/.test(q) && !/[?&]full=1/.test(q)) location.replace('{BASE}/check/' + q);
}})();
</script>
<section class="lim-hero">
  <div class="lim-hero-in">
    <div class="lim-copy">
      <p class="lim-badge">무료 한도 점검</p>
      <h1>기업자금,<br>우리 회사는 <em>얼마까지</em> 될까요?</h1>
      <p class="lim-sub">매출과 업종, 지금 쓰고 있는 자금만 넣으면 <br>받을 수 있는 운전자금의 <b>예상 범위</b>를 바로 보여드립니다. <br>결산이 바뀌기 전에 미리 확인해 두세요.</p>
      <ul class="lim-stats">
        <li><span>상반기 진행 사례</span><b>120<small>건</small></b></li>
        <li><span>상반기 자금 합계</span><b>1,170<small>억 원</small></b></li>
        <li><span>기업자금 현장</span><b class="lim-since">SINCE 2013</b></li>
      </ul>
      <p class="lim-statnote">2026년 상반기 기업자금센터 진행 기준</p>
    </div>

    <div class="lim-card" id="calcCard">
      <div class="lim-card-head">
        <p class="lim-chip-dark">예상 운전자금 계산</p>
        <ol class="lim-prog" aria-label="진행 단계"><li class="on">회사</li><li>자금 이용</li><li>연락처</li></ol>
      </div>
      <form id="calcForm" novalidate>
        <div class="lim-page" data-page="1">
          <div class="lim-field"><p class="lim-q">업종</p>
            <div class="lim-chips" role="radiogroup">
              <label><input type="radio" name="ind" value="mfg" checked><span>제조</span></label>
              <label><input type="radio" name="ind" value="tech"><span>IT·지식서비스</span></label>
              <label><input type="radio" name="ind" value="whole"><span>도소매·유통</span></label>
              <label><input type="radio" name="ind" value="cons"><span>건설·공사</span></label>
              <label><input type="radio" name="ind" value="svc"><span>음식·기타 서비스</span></label>
            </div>
          </div>
          <div class="lim-field"><p class="lim-q">업력</p>
            <div class="lim-chips c3" role="radiogroup">
              <label><input type="radio" name="age" value="1"><span>3년 미만</span></label>
              <label><input type="radio" name="age" value="2" checked><span>3~7년</span></label>
              <label><input type="radio" name="age" value="3"><span>7년 이상</span></label>
            </div>
          </div>
          <div class="lim-field"><p class="lim-q">소재지</p>
            <div class="lim-chips c2" role="radiogroup">
              <label><input type="radio" name="region" value="cap" checked><span>수도권</span></label>
              <label><input type="radio" name="region" value="local"><span>지방</span></label>
            </div>
          </div>
          <div class="q-slide">
            <div class="q-slide-top"><label for="rev" class="lim-q">최근 1년 매출</label><output id="revOut" for="rev">15억 원</output></div>
            <div class="q-range-row">
              <button type="button" class="q-step" data-t="rev" data-d="-1" aria-label="매출 1억 줄이기">−</button>
              <input type="range" id="rev" min="1" max="300" step="1" value="15">
              <button type="button" class="q-step" data-t="rev" data-d="1" aria-label="매출 1억 늘리기">+</button>
            </div>
            <div class="q-ticks" aria-hidden="true"><span style="left:0%">1억</span><span style="left:33.1%">100억</span><span style="left:66.6%">200억</span><span style="left:100%">300억+</span></div>
          </div>
          <div class="q-slide">
            <div class="q-slide-top"><label for="emp" class="lim-q">상시 직원 수 <small>(대표 제외)</small></label><output id="empOut" for="emp">5명</output></div>
            <div class="q-range-row">
              <button type="button" class="q-step" data-t="emp" data-d="-1" aria-label="직원 1명 줄이기">−</button>
              <input type="range" id="emp" min="0" max="100" step="1" value="5">
              <button type="button" class="q-step" data-t="emp" data-d="1" aria-label="직원 1명 늘리기">+</button>
            </div>
            <div class="q-ticks" aria-hidden="true"><span style="left:0%">0명</span><span style="left:50%">50명</span><span style="left:100%">100명+</span></div>
          </div>
          <div class="lim-field"><p class="lim-q">최근 결산</p>
            <div class="lim-chips c2" role="radiogroup">
              <label><input type="radio" name="profit" value="plus" checked><span>흑자</span></label>
              <label><input type="radio" name="profit" value="minus"><span>적자</span></label>
            </div>
          </div>
          <button class="lim-next" type="button" data-go="2">다음</button>
        </div>

        <div class="lim-page" data-page="2" hidden>
          <div class="lim-field"><p class="lim-q">대표님 개인 신용점수</p>
            <div class="lim-chips c2" role="radiogroup">
              <label><input type="radio" name="score" value="a"><span>840점 이상</span></label>
              <label><input type="radio" name="score" value="b" checked><span>740~839점</span></label>
              <label><input type="radio" name="score" value="c"><span>640~739점</span></label>
              <label><input type="radio" name="score" value="d"><span>640점 미만</span></label>
            </div>
          </div>
          <div class="lim-row2">
            <label class="lim-in">회사 신용등급
              <select id="grade">
                <option value="0">잘 모르겠음</option>
                <option value="0">B 이하</option>
                <option value="1">B+ ~ BB</option>
                <option value="2">BB+ 이상</option>
              </select>
            </label>
            <label class="lim-in"><span>연평균 수출액 <small>(억 원)</small></span><input id="exp" type="number" min="0" step="1" inputmode="decimal" value="0"></label>
          </div>
          <p class="lim-q">지금 쓰고 있는 정책자금 <small>(없으면 0)</small></p>
          <div class="lim-row2">
            <label class="lim-in"><span>신보·기보 합계 <small>(억)</small></span><input id="useA" type="number" min="0" step="0.1" inputmode="decimal" value="0"></label>
            <label class="lim-in"><span>지역 재단 <small>(억)</small></span><input id="useB" type="number" min="0" step="0.1" inputmode="decimal" value="0"></label>
            <label class="lim-in"><span>중진공 운전자금 <small>(억)</small></span><input id="useCamt" type="number" min="0" step="0.1" inputmode="decimal" value="0"></label>
            <label class="lim-in"><span>소진공 직접대출 <small>(억)</small></span><input id="useD" type="number" min="0" step="0.1" inputmode="decimal" value="0"></label>
          </div>
          <p class="lim-q">해당하는 것 모두</p>
          <div class="lim-tags">
            <label><input type="checkbox" name="cert"><span>벤처기업</span></label>
            <label><input type="checkbox" name="cert"><span>이노비즈·메인비즈</span></label>
            <label><input type="checkbox" name="cert"><span>기업부설연구소</span></label>
            <label><input type="checkbox" name="cert"><span>특허</span></label>
            <label><input type="checkbox" id="ipsales"><span>매출 비중이 큰 특허</span></label>
            <label><input type="checkbox" id="lead"><span>유망·선도 업종</span></label>
            <label><input type="checkbox" id="agri"><span>농수산물 원료 제조</span></label>
            <label><input type="checkbox" id="land"><span>부동산 보유</span></label>
            <label><input type="checkbox" id="tax"><span>밀린 세금 있음</span></label>
          </div>
          <div class="lim-nav"><button class="lim-back" type="button" data-go="1">이전</button><button class="lim-next" type="button" data-go="3">다음</button></div>
        </div>

        <div class="lim-page" data-page="3" hidden>
          <p class="lim-q">결과 받으실 연락처</p>
          <div class="lim-row2">
            <label class="lim-in">성함<input id="cName" type="text" autocomplete="name" placeholder="대표자 성함"></label>
            <label class="lim-in">회사명<input id="cCompany" type="text" autocomplete="organization"></label>
            <label class="lim-in">연락처<input id="cPhone" type="tel" autocomplete="tel" inputmode="tel" placeholder="010-0000-0000"></label>
          </div>
          <div class="lim-consent">
            <label><input type="checkbox" id="cAgree"> 개인정보 수집·이용에 동의합니다 (필수)</label>
            <details>
              <summary>내용 보기</summary>
              <ul>
                <li>수집 항목: 성함, 회사명, 연락처, 이 화면에 입력한 회사 정보</li>
                <li>수집 목적: 예상 한도 안내 및 자금 상담 연락</li>
                <li>보유 기간: 수집일로부터 1년. 기간이 지나거나 삭제를 요청하시면 지체 없이 파기합니다.</li>
                <li>처리 위탁: 접수 내용은 양식 전송 서비스(Google, 미국)를 거쳐 기업자금센터 담당자 메일과 접수 시트로 전달됩니다.</li>
                <li>동의를 거부할 수 있으며, 거부하시면 예상 한도 결과를 보실 수 없습니다.</li>
              </ul>
            </details>
          </div>
          <div class="lim-nav"><button class="lim-back" type="button" data-go="2">이전</button><button class="btn lim-submit" type="submit">예상 한도 보기</button></div>
        </div>
        <p class="form-note" id="calcNote" role="status"></p>
      </form>
      <p class="lim-foot">상담 비용 0원 · 입력하신 정보는 상담 목적으로만 사용됩니다</p>
    </div>
  </div>
</section>

<section class="wrap lim-after">
  <div id="result" class="lim-result" hidden>
    <p class="lim-eyebrow">예상 운전자금 한도</p>
    <p class="lim-range" id="range"></p>
    <p class="lim-doors" id="doors"></p>
    <ul class="lim-notes" id="notes"></ul>
    <p class="lim-disc">입력하신 정보로 계산한 참고용 범위입니다. 실제 금액은 재무제표, 기존 거래, 신청 시기와 기관 판단에 따라 달라집니다. 공장·설비 같은 시설자금은 따로 봐야 합니다.</p>
  </div>

  <div id="detail" class="lim-detail" hidden>
    <h2>어느 문부터, 어떤 순서로?</h2>
    <p>같은 한도라도 어디에 먼저 들어가느냐, 결산 전후 언제 신청하느냐에 따라 결과가 크게 달라집니다. 순서를 잘못 잡으면 뒤의 문이 닫히기도 합니다. 우리 회사에 맞는 순서가 궁금하시면 상담을 신청해 주세요.</p>
    <div class="lim-ask" id="askBox">
      <label>편한 연락 시간
        <select id="askTime">
          <option>언제든 괜찮음</option>
          <option>오전 (9~12시)</option>
          <option>오후 (1~6시)</option>
        </select>
      </label>
      <label>궁금한 점 (선택)<textarea id="askMsg" rows="3" placeholder="예: 다음 달까지 운전자금이 필요합니다"></textarea></label>
      <button class="btn" type="button" id="askBtn">무료 상담 신청하기</button>
      <p class="form-note" id="askNote" role="status"></p>
    </div>
    <div id="thanks" class="thanks" hidden>
      <h2>상담 신청이 접수되었습니다</h2>
      <p>담당자가 확인 후 영업일 기준 1~2일 안에 연락드립니다.</p>
      <a class="more" href="{BASE}/results/">지원 사례 보기</a>
    </div>
  </div>
</section>

<section class="lim-svc">
  <div class="wrap lim-svc-in">
    <p class="lim-eyebrow2">ONE-STOP</p>
    <h2>한 번의 상담으로 자금·세금·구조까지</h2>
    <p class="lim-svc-lead">필요한 자금을 마련하는 데서 끝나지 않습니다. 회사 구조와 세금까지 함께 보고, 맞는 순서로 진행합니다.</p>
    <ul class="lim-svc-grid">
      <li><b>운전자금</b><span>원자재·인건비처럼 회사가 돌아가는 데 필요한 자금</span></li>
      <li><b>시설자금</b><span>공장·기계설비 구입과 증설 자금</span></li>
      <li><b>기술·특허자금</b><span>특허와 기술력을 평가받아 연결하는 자금</span></li>
      <li><b>수출자금</b><span>수출 실적이 있는 기업을 위한 별도 자금</span></li>
      <li><b>기업인증</b><span>벤처·이노비즈·메인비즈·연구소 설립</span></li>
      <li><b>세금·구조</b><span>가지급금, 법인전환, 재무구조 개선</span></li>
    </ul>
    <a class="lim-svc-btn" href="{BASE}/results/">진행 사례 보기</a>
  </div>
</section>

<section class="lim-band">
  <div class="wrap">
    <h2>같은 회사라도,<br>결과가 달라집니다</h2>
    <p>어느 기관에 먼저 들어가느냐, 결산 전후 언제 신청하느냐. <br>우리 회사에 맞는 순서를 무료로 점검해 드립니다.</p>
    <a class="btn" href="#calcCard">지금 무료로 계산하기</a>
  </div>
</section>
<script>
(function () {{
  /* 산식 설정 — 숫자만 고치면 계산이 바뀝니다. 금액 단위: 억 원 */
  var R = {{
    A: {{ rate: {{ mfg: 1/4, tech: 1/6, whole: 1/6, cons: 1/6, svc: 1/6 }},
         ageCap: {{ 1: 3, 2: 10, 3: 15 }}, startupFloor: 1, branchCap: 15 }},  // 지점 한도 15억 (신·기보 중복 안 됨)
    B: {{ totalCap: 8, max: 2 }},
    C: {{ low: 1, high: 2, times: 3,
         total: {{ cap: [2, 3], local: [3, 5] }} }},  // 1년 1회 1~2억, 누적 수도권 2~3억 / 지방 3~5억
    D: {{ empMax: {{ mfg: 10, cons: 10, tech: 5, whole: 5, svc: 5 }}, low: 0.5,
         totalMfgExport: 2, totalOther: 1, region: {{ cap: 0.8, local: 1.0 }} }},  // 누적 상한: 제조+수출 2억, 그 외 1억
    H: {{ revMin: 100, useMin: 15, low: 7, high: 10 }},  // 매출 100억 이상 + 신기보 15억 사용 시 추가 (유동화)
    E: {{ rate: 1/4, max: 5 }},
    G: {{ low: 1, high: 3 }},                      // 매출 비중이 큰 특허 활용
    leadRate: 1/4,                                // 유망·선도 업종은 제조와 같은 비율
    F: {{ fx: 0.000014, directMin: 1, directMax: 100, directRevMax: 100,
         direct: {{ 0: 0, 1: 0.5, 2: 1 }}, low: 0.10, high: 0.20 }},
    score: {{ a: 1.0, b: 0.85, c: 0.6, d: 0.3 }},
    loss: 0.7, certBonus: 0.1, certMax: 0.3, rangeLow: 0.7
  }};

  var FORM_URL = '';
  {send_js()}  var last = null;
  function $(id) {{ return document.getElementById(id); }}
  function num(id) {{ var v = parseFloat($(id).value); return v > 0 ? v : 0; }}
  function eok(v) {{
    if (v < 1) return Math.round(v * 10) * 1000 + '만 원';
    return (Math.round(v * 10) / 10).toString().replace(/\\.0$/, '') + '억 원';
  }}
  function val(n) {{ var r = document.querySelector('input[name="' + n + '"]:checked'); return r ? r.value : $(n).value; }}
  function txt(n) {{ var r = document.querySelector('input[name="' + n + '"]:checked'); return r ? r.nextElementSibling.textContent : $(n).selectedOptions[0].text; }}

  var calc = $('calcForm');
  (function prefill() {{
    var d = null;
    try {{ d = JSON.parse(sessionStorage.getItem('bfCheck') || 'null'); }} catch (err) {{}}
    if (!d) return;
    if (d.name) $('cName').value = d.name;
    if (d.phone) $('cPhone').value = d.phone;
    function pick(n, v) {{ var r = document.querySelector('input[name="' + n + '"][value="' + v + '"]'); if (r) r.checked = true; }}
    if (d.ind === 'mfg' || d.ind === 'whole') pick('ind', d.ind);
    if (d.age) pick('age', d.age);
    if (d.region) pick('region', d.region);
    if (d.rev) $('rev').value = d.rev;
    if (d.emp) $('emp').value = d.emp;
    if (d.agree) $('cAgree').checked = true;
  }})();
  function showSl() {{
    $('revOut').textContent = $('rev').value + (Number($('rev').value) >= 300 ? '억 원 이상' : '억 원');
    $('empOut').textContent = $('emp').value + (Number($('emp').value) >= 100 ? '명 이상' : '명');
  }}
  ['rev', 'emp'].forEach(function (id) {{ $(id).addEventListener('input', showSl); }});
  calc.querySelectorAll('.q-step[data-t]').forEach(function (b) {{
    b.addEventListener('click', function () {{
      var r = $(b.dataset.t);
      r.value = Math.min(Number(r.max), Math.max(Number(r.min), Number(r.value) + Number(b.dataset.d)));
      showSl();
    }});
  }});
  showSl();
  function go(n) {{
    calc.querySelectorAll('.lim-page').forEach(function (pg) {{ pg.hidden = pg.dataset.page !== String(n); }});
    document.querySelectorAll('.lim-prog li').forEach(function (li, i) {{ li.classList.toggle('on', i < n); }});
    $('calcNote').textContent = '';
  }}
  calc.querySelectorAll('[data-go]').forEach(function (b) {{
    b.addEventListener('click', function () {{
      var n = Number(b.dataset.go);
      if (n === 2 && !(parseFloat($('rev').value) >= 0)) {{ $('calcNote').textContent = '최근 1년 매출을 숫자로 넣어 주세요.'; $('rev').focus(); return; }}
      go(n);
      $('calcCard').scrollIntoView({{ behavior: 'smooth', block: 'start' }});
    }});
  }});
  calc.addEventListener('submit', function (e) {{
    e.preventDefault();
    var rev = parseFloat($('rev').value);
    if (!(rev >= 0)) {{ go(1); $('calcNote').textContent = '최근 1년 매출을 숫자로 넣어 주세요.'; $('rev').focus(); return; }}
    var phoneDigits = $('cPhone').value.replace(/\\D/g, '');
    if (!$('cName').value.trim()) {{ $('calcNote').textContent = '성함을 넣어 주세요.'; $('cName').focus(); return; }}
    if (!$('cCompany').value.trim()) {{ $('calcNote').textContent = '회사명을 넣어 주세요.'; $('cCompany').focus(); return; }}
    if (phoneDigits.length < 9) {{ $('calcNote').textContent = '연락 가능한 번호를 넣어 주세요.'; $('cPhone').focus(); return; }}
    if (!$('cAgree').checked) {{ $('calcNote').textContent = '개인정보 수집·이용에 동의하셔야 결과를 보실 수 있습니다.'; $('cAgree').focus(); return; }}
    $('calcNote').textContent = '';

    var ind = val('ind'), age = val('age'), sc = val('score'), grade = $('grade').value;
    var emp = num('emp'), expWon = num('exp'), useA = num('useA'), useB = num('useB');
    var exp = expWon / (10000 * R.F.fx);  // 억 원 → 만 달러
    var useD = num('useD'), region = val('region');
    var certs = calc.querySelectorAll('input[name=cert]:checked').length;
    var loss = val('profit') === 'minus';
    var adj = R.score[sc] * (loss ? R.loss : 1);

    // 갈래 A
    var rate = R.A.rate[ind];
    if ($('lead').checked) rate = Math.max(rate, R.leadRate);
    var a = rev * rate;
    if (age !== '3' && (sc === 'a' || sc === 'b')) a = Math.max(a, R.A.startupFloor);
    a = Math.min(a, R.A.ageCap[age]) * adj * (1 + Math.min(certs * R.certBonus, R.certMax));
    a = Math.max(0, Math.min(a, R.A.branchCap) - useA);

    // 갈래 B: 전체 합계 상한 안에서만
    var room = R.B.totalCap - (useA + a + useB);
    var b = Math.max(0, Math.min(R.B.max - useB, room)) * R.score[sc];

    // 갈래 C: 누적 상한 안에서
    var cOk = true;
    var useCamt = num('useCamt');
    var ct = R.C.total[region];
    var cLow = cOk ? Math.min(R.C.low, Math.max(0, ct[0] - useCamt)) * adj : 0;
    var cHigh = cOk ? Math.min(R.C.high, Math.max(0, ct[1] - useCamt)) * adj : 0;

    // 갈래 D: 소규모 사업장, 횟수 제한
    var dTotal = (ind === 'mfg' && exp > 0) ? R.D.totalMfgExport : R.D.totalOther;
    var dRoom = Math.max(0, dTotal - useD);
    var dOk = emp < R.D.empMax[ind] && sc !== 'd' && dRoom > 0;
    var dHigh = dOk ? dRoom * R.D.region[region] : 0;
    var dLow = dOk ? Math.min(R.D.low, dHigh) : 0;

    // 갈래 H: 대형 기업 추가
    var hOk = rev >= R.H.revMin && useA >= R.H.useMin;
    var hLow = hOk ? R.H.low : 0, hHigh = hOk ? R.H.high : 0;

    // 갈래 E: 농수산물 원료 제조
    var eAmt = 0;
    if ($('agri').checked && ind === 'mfg') eAmt = Math.min(R.E.max, Math.max(0, rev * R.E.rate - (useA + a + useB + b))) * adj;

    // 갈래 F: 수출 실적
    var fLow = 0, fHigh = 0, fWay = '';
    if (exp > 0) {{
      var gen = exp * 10000 * R.F.fx;
      var gLow = gen * R.F.low, gHigh = gen * R.F.high;
      var direct = (exp >= R.F.directMin && exp < R.F.directMax && rev < R.F.directRevMax) ? R.F.direct[grade] : 0;
      fLow = Math.max(direct, gLow); fHigh = Math.max(direct, gHigh);
      fWay = direct >= gHigh ? 'F간편' : (direct > 0 ? 'F간편/일반 비교' : 'F일반');
    }}

    var gAmt = $('ipsales').checked ? R.G.high * R.score[sc] : 0;
    var gLow = $('ipsales').checked ? R.G.low * R.score[sc] : 0;

    var parts = [
      ['A', a * R.rangeLow, a], ['B', b * R.rangeLow, b], ['C', cLow, cHigh],
      ['D', dLow, dHigh], ['E', eAmt * R.rangeLow, eAmt], ['F', fLow, fHigh], ['G', gLow, gAmt], ['H', hLow, hHigh]
    ];
    var low = 0, high = 0, doors = 0;
    parts.forEach(function (p) {{ low += p[1]; high += p[2]; if (p[2] >= 0.1) doors++; }});

    var notes = [];
    if ($('tax').checked) notes.push('밀린 세금이 있으면 대부분의 심사가 그 단계에서 멈춥니다. 세금 정리가 먼저입니다.');
    if (sc === 'c' || sc === 'd') notes.push('대표님 신용점수가 한도를 누르고 있습니다. 점수를 올리면 같은 회사라도 범위가 달라집니다.');
    if (loss) notes.push('적자 결산은 한도를 줄입니다. 흑자로 돌아선 결산이 나온 뒤가 유리할 수 있습니다.');
    if (age === '1') notes.push('결산이 3년치 쌓이기 전에는 한도가 작게 묶이는 경우가 많습니다.');
    if (exp > 0) notes.push('수출 실적이 있으면 일반 운영자금과 별도로 열리는 문이 있습니다. 수출 규모에 따라 유리한 방식이 다릅니다.');
    if ($('ipsales').checked) notes.push('매출로 이어지는 특허는 그 자체로 자금을 끌어오는 자산이 될 수 있습니다.');
    if ($('land').checked) notes.push('부동산이 있다면 위 범위와 별도로 담보를 활용한 자금도 가능합니다.');
    if (certs === 0 && (ind === 'mfg' || ind === 'tech')) notes.push('제조·기술 업종은 인증을 갖추면 범위가 넓어지는 경우가 많습니다.');

    $('range').textContent = high < 0.3 ? '추가 여력 확인 필요' : eok(low) + ' ~ ' + eok(high);
    $('doors').textContent = doors > 0 ? '우리 회사가 두드릴 수 있는 문: ' + doors + '곳' : '';
    var ul = $('notes'); ul.innerHTML = '';
    notes.forEach(function (t) {{ var li = document.createElement('li'); li.textContent = t; ul.appendChild(li); }});
    ul.hidden = notes.length === 0;

    var r1 = function (v) {{ return Math.round(v * 10) / 10; }};
    var extras = [$('lead').checked ? '유망·선도 업종' : '', $('ipsales').checked ? '매출 비중 큰 특허' : '', $('agri').checked ? '농수산물 원료 제조' : '', $('land').checked ? '부동산 보유' : '', $('tax').checked ? '세금 체납 있음' : ''].filter(Boolean);
    var calcLines = parts.filter(function (p) {{ return p[2] > 0; }}).map(function (p) {{ return p[0] + ' ' + r1(p[1]) + '~' + r1(p[2]) + '억'; }}).join(' / ') + (fWay ? ' (' + fWay + ')' : '');
    var info = [
      ['회사명', $('cCompany').value.trim()],
      ['대표자', $('cName').value.trim()],
      ['연락처', $('cPhone').value.trim()],
      ['예상 한도', $('range').textContent],
      ['회사 개요', txt('ind') + ' · 업력 ' + txt('age') + ' · ' + txt('region') + ' · 직원 ' + emp + '명'],
      ['매출·결산', '매출 ' + rev + '억 · ' + (loss ? '적자' : '흑자') + (expWon > 0 ? ' · 수출 ' + expWon + '억' : '')],
      ['신용', '대표 ' + txt('score') + ' · 회사 등급 ' + txt('grade')],
      ['기존 자금', 'A ' + useA + '억 · B ' + useB + '억 · C ' + useCamt + '억 · D ' + useD + '억'],
      ['인증·특이사항', '인증 ' + certs + '개' + (extras.length ? ' · ' + extras.join(' · ') : '')],
      ['기관별 계산', calcLines || '없음']
    ];

    $('result').hidden = false; $('detail').hidden = false;
    var fd = new FormData();
    info.forEach(function (x) {{ fd.append(x[0], x[1]); }});
    fd.append('개인정보 동의', '동의함 (' + new Date().toLocaleString('ko-KR') + ')');
    last = {{ info: info, consent: fd.get('개인정보 동의'), company: $('cCompany').value.trim(), phone: $('cPhone').value.trim() }};
    fd.append('_subject', '[예상 한도] ' + $('cCompany').value.trim() + ' / ' + $('range').textContent);
    var btn = calc.querySelector('button[type=submit]');
    btn.disabled = true;
    sendForm(fd, '한도계산')
      .then(function (r) {{ if (!r.ok) throw new Error(); }})
      .catch(function () {{}})
      .then(function () {{ btn.disabled = false; }});
    $('result').scrollIntoView({{ behavior: 'smooth', block: 'start' }});
  }});

  $('askBtn').addEventListener('click', function () {{
    if (!last) return;
    var btn = $('askBtn');
    btn.disabled = true; $('askNote').textContent = '보내는 중입니다...';
    var fd = new FormData();
    fd.append('연락 희망 시간', $('askTime').value);
    fd.append('궁금한 점', $('askMsg').value.trim() || '(없음)');
    last.info.forEach(function (x) {{ fd.append(x[0], x[1]); }});
    fd.append('개인정보 동의', last.consent);
    fd.append('_subject', '[상담 신청] ' + last.company + ' / ' + last.phone);
    sendForm(fd, '상담신청')
      .then(function (r) {{ if (!r.ok) throw new Error(); $('askBox').hidden = true; $('thanks').hidden = false; }})
      .catch(function () {{ btn.disabled = false; $('askNote').textContent = '신청이 전송되지 않았습니다. 잠시 후 다시 눌러 주세요.'; }});
  }});
}})();
</script>
"""
    write("limit/index.html", page("예상 운전자금 한도 계산 | 기업자금센터", "업종, 매출, 신용, 지금 쓰는 정책자금을 넣으면 받을 수 있는 운전자금의 대략적인 범위를 보여드립니다.", FULL + "/limit/", content))


def build_results():
    data = json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))
    groups = {"mfg": "제조", "trade": "도소매·유통", "svc": "서비스·기타"}
    icon = {
        "mfg": '<path d="M14 100V56l26 16V56l26 16V56l26 16V24h14v76z"/><path d="M34 86h10M58 86h10M82 86h10"/>',
        "trade": '<path d="M18 40l42-20 42 20v44l-42 20-42-20z"/><path d="M18 40l42 20 42-20M60 60v44"/>',
        "svc": '<rect x="16" y="38" width="88" height="62" rx="6"/><path d="M44 38V26h32v12M16 64h88"/>',
    }
    cards = []
    for d in data:
        rows = "".join(f'<div class="rs-row"><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in d["fund"])
        cards.append(f'''<li class="rs-card" data-grp="{d['grp']}">
  <div class="rs-top"><img src="{BASE}/assets/results/{d['img']}.jpg" alt="{esc(d['ind'])} 참고 이미지" loading="lazy" width="1024" height="560" style="object-position:{d['pos']} center{';transform:scaleX(-1)' if d['flip'] else ''}"><span class="rs-tag rs-{d['grp']}">{groups[d['grp']]}</span></div>
  <div class="rs-body">
    <h2>{esc(d['ind'])}</h2>
    <dl>
      <div class="rs-row"><dt>위치</dt><dd>{esc(d['loc'])}</dd></div>
      <div class="rs-row"><dt>매출규모</dt><dd>{esc(d['rev'])}</dd></div>
      {rows}
    </dl>
  </div>
</li>''')
    chips = '<button type="button" class="rs-chip" aria-pressed="true" data-f="all">전체</button>' + "".join(
        f'<button type="button" class="rs-chip" aria-pressed="false" data-f="{k}">{v}</button>' for k, v in groups.items())
    content = f"""<section class="wrap results">
  <p class="rs-eyebrow">기업자금센터 진행 사례</p>
  <h1>이런 회사들이 자금을 마련했습니다</h1>
  <p class="lead">2026년 상반기 지점에서 진행한 사례 {len(data)}건을 업종과 매출 규모로 정리했습니다. 우리 회사와 비슷한 곳을 찾아보세요.</p>
  <div class="rs-chips" role="group" aria-label="업종으로 보기">{chips}</div>
  <ul class="rs-grid" id="rsGrid">
{''.join(cards)}
  </ul>
  <p class="rs-note">업체명과 자세한 진행 내역은 개인정보 보호를 위해 공개하지 않습니다. 같은 조건이라도 결과는 회사 상황, 시기, 기관 판단에 따라 달라집니다.<br>사진은 이해를 돕기 위해 AI로 만든 참고 이미지이며, 실제 고객사와 관련이 없습니다.</p>
  <div class="rs-cta">
    <div>
      <h2>우리 회사는 얼마나 가능할까요?</h2>
      <p>회사 정보 몇 가지로 예상 운전자금 범위를 바로 확인해 보세요.</p>
    </div>
    <div class="rs-cta-btns">
      <a class="btn" href="{BASE}/limit/">예상 한도 계산하기</a>
      <a class="more" href="{BASE}/c/cases/">사례 이야기 읽기</a>
    </div>
  </div>
</section>
<script>
(function () {{
  var chips = document.querySelectorAll('.rs-chip');
  var cards = document.querySelectorAll('.rs-card');
  chips.forEach(function (c) {{
    c.addEventListener('click', function () {{
      chips.forEach(function (x) {{ x.setAttribute('aria-pressed', x === c ? 'true' : 'false'); }});
      var f = c.dataset.f;
      cards.forEach(function (k) {{ k.hidden = !(f === 'all' || k.dataset.grp === f); }});
    }});
  }});
}})();
</script>
"""
    write("results/index.html", page("지원 사례 모음 | 기업자금센터", f"기업자금센터가 2026년 상반기에 진행한 자금 사례 {len(data)}건. 업종, 지역, 매출 규모별로 어떤 자금을 얼마나 마련했는지 확인해 보세요.", FULL + "/results/", content))


def build_check():
    content = f"""<section class="lim-hero">
  <div class="lim-hero-in">
    <div class="lim-copy">
      <p class="lim-badge">30초 한도 점검</p>
      <h1>우리 회사 운전자금,<br><em>얼마까지</em> 될까요?</h1>
      <p class="lim-sub">매출과 직원 수를 움직여 보세요. <br>받을 수 있는 운전자금의 예상 범위가 바로 바뀝니다.</p>
      <ul class="lim-stats">
        <li><span>상반기 진행 사례</span><b>120<small>건</small></b></li>
        <li><span>상반기 자금 합계</span><b>1,170<small>억 원</small></b></li>
        <li><span>기업자금 현장</span><b class="lim-since">SINCE 2013</b></li>
      </ul>
      <p class="lim-statnote">2026년 상반기 기업자금센터 진행 기준</p>
    </div>

    <div class="lim-card" id="calcCard">
      <div class="lim-card-head">
        <p class="lim-chip-dark">1단계 · 예상 한도</p>
        <ol class="lim-prog" aria-label="진행 단계"><li class="on">예상 한도</li><li>최종 한도</li></ol>
      </div>
      <div class="lim-page" id="qStep1">
        <div class="lim-field"><p class="lim-q">업종</p>
          <div class="lim-chips c3" role="radiogroup">
            <label><input type="radio" name="ind" value="mfg" checked><span>제조</span></label>
            <label><input type="radio" name="ind" value="whole"><span>도소매·유통</span></label>
            <label><input type="radio" name="ind" value="svc"><span>IT·건설·서비스</span></label>
          </div>
        </div>
        <div class="q-slide">
          <div class="q-slide-top"><label for="revR" class="lim-q">최근 1년 매출</label><output id="revOut" for="revR">15억 원</output></div>
          <div class="q-range-row">
            <button type="button" class="q-step" id="revMinus" aria-label="매출 1억 줄이기">−</button>
            <input type="range" id="revR" min="1" max="300" step="1" value="15">
            <button type="button" class="q-step" id="revPlus" aria-label="매출 1억 늘리기">+</button>
          </div>
          <div class="q-ticks" aria-hidden="true"><span style="left:0%">1억</span><span style="left:33.1%">100억</span><span style="left:66.6%">200억</span><span style="left:100%">300억</span></div>
        </div>
        <div class="q-slide">
          <div class="q-slide-top"><label for="empR" class="lim-q">상시 직원 수 <small>(대표 제외)</small></label><output id="empOut" for="empR">5명</output></div>
          <input type="range" id="empR" min="0" max="11" step="1" value="4">
          <div class="q-ticks" aria-hidden="true"><span style="left:0%">1명</span><span style="left:54.5%">10명</span><span style="left:81.8%">30명</span><span style="left:100%">100명+</span></div>
        </div>
        <div class="lim-field"><p class="lim-q">업력</p>
          <div class="lim-chips c3" role="radiogroup">
            <label><input type="radio" name="age" value="1"><span>3년 미만</span></label>
            <label><input type="radio" name="age" value="2" checked><span>3~7년</span></label>
            <label><input type="radio" name="age" value="3"><span>7년 이상</span></label>
          </div>
        </div>
        <div class="lim-field"><p class="lim-q">소재지</p>
          <div class="lim-chips c2" role="radiogroup">
            <label><input type="radio" name="region" value="cap" checked><span>수도권</span></label>
            <label><input type="radio" name="region" value="local"><span>지방</span></label>
          </div>
        </div>
        <div class="q-live" aria-live="polite">
          <p class="q-live-k">예상 운전자금 한도</p>
          <p class="q-live-v" id="range">-</p>
          <p class="q-live-d" id="doors"></p>
        </div>
        <button class="lim-next" type="button" id="qNext">최종 한도 자세히 보기 →</button>
        <p class="q-hint">기존 자금·신용·인증까지 넣으면 우리 회사 최종 한도와 기관별 순서가 나옵니다.</p>
      </div>

      <form class="lim-page" id="qStep2" novalidate hidden>
        <p class="lim-q">최종 한도를 받아 보실 연락처</p>
        <label class="lim-in">성함<input id="cName" type="text" autocomplete="name" placeholder="대표자 성함"></label>
        <label class="lim-in">연락처<input id="cPhone" type="tel" autocomplete="tel" inputmode="tel" placeholder="010-0000-0000"></label>
        <div class="lim-consent">
          <label><input type="checkbox" id="cAgree"> 개인정보 수집·이용에 동의합니다 (필수)</label>
          <details>
            <summary>내용 보기</summary>
            <ul>
              <li>수집 항목: 성함, 연락처, 이 화면에서 고른 회사 정보</li>
              <li>수집 목적: 예상 한도 안내 및 자금 상담 연락</li>
              <li>보유 기간: 수집일로부터 1년. 기간이 지나거나 삭제를 요청하시면 지체 없이 파기합니다.</li>
              <li>처리: 접수 내용은 기업자금센터 담당자에게만 전달됩니다.</li>
              <li>동의를 거부할 수 있으며, 거부하시면 최종 한도 계산으로 넘어갈 수 없습니다.</li>
            </ul>
          </details>
        </div>
        <div class="lim-nav"><button class="lim-back" type="button" id="qBack">이전</button><button class="btn lim-submit" type="submit">2단계 최종 한도 계산</button></div>
      </form>
      <p class="form-note" id="calcNote" role="status"></p>
      <p class="lim-foot">상담 비용 0원 · 입력하신 정보는 상담 목적으로만 사용됩니다</p>
    </div>
  </div>
</section>
<script>
(function () {{
  var FORM_URL = '';
  {send_js()}  function $(id) {{ return document.getElementById(id); }}
  function val(n) {{ return document.querySelector('input[name="' + n + '"]:checked').value; }}
  function txt(n) {{ return document.querySelector('input[name="' + n + '"]:checked').nextElementSibling.textContent; }}
  function eok(v) {{ if (v < 1) return Math.round(v * 10) * 1000 + '만 원'; return (Math.round(v * 10) / 10).toString().replace(/\\.0$/, '') + '억 원'; }}
  function r1(v) {{ return Math.round(v * 10) / 10; }}
  var EMPS = [1, 2, 3, 4, 5, 7, 10, 15, 20, 30, 50, 100];
  function rev() {{ return Number($('revR').value); }}
  function emp() {{ return EMPS[Number($('empR').value)]; }}
  /* 보통 기준값(신용 740~839점, 기존 자금 없음)으로 계산하는 간단 산식 */
  var RATE = {{ mfg: 1/4, whole: 1/6, svc: 1/6 }}, CAP = {{ 1: 3, 2: 10, 3: 15 }}, SC = 0.85;
  function calc() {{
    var ind = val('ind'), rv = rev(), em = emp(), age = val('age'), region = val('region');
    var a = Math.min(Math.max(rv * RATE[ind], age !== '3' ? 1 : 0), CAP[age]) * SC;
    var b = Math.max(0, Math.min(2, 8 - a)) * SC;
    var cLow = 1 * SC, cHigh = 2 * SC;
    var dOk = em < (ind === 'mfg' ? 10 : 5), dTotal = ind === 'mfg' ? 2 : 1;
    var dHigh = dOk ? dTotal * (region === 'local' ? 1 : 0.8) : 0, dLow = dOk ? Math.min(0.5, dHigh) : 0;
    var parts = [['A', a * 0.7, a], ['B', b * 0.7, b], ['C', cLow, cHigh], ['D', dLow, dHigh]];
    var low = 0, high = 0, doors = 0;
    parts.forEach(function (p) {{ low += p[1]; high += p[2]; if (p[2] >= 0.1) doors++; }});
    var cap = Math.max(rv * 0.5, 1); /* 합계는 매출의 절반을 넘지 않게 */
    if (high > cap) {{ low = Math.min(low, cap * 0.7); high = cap; }}
    return {{ low: low, high: high, doors: doors, parts: parts }};
  }}
  var lastCalc = null;
  function update() {{
    $('revOut').textContent = (rev() >= 300 ? '300억 원 이상' : rev() + '억 원');
    $('empOut').textContent = (emp() >= 100 ? '100명 이상' : emp() + '명');
    var r = lastCalc = calc();
    $('range').textContent = eok(r.low) + ' ~ ' + eok(r.high);
    $('doors').textContent = '두드릴 수 있는 문 ' + r.doors + '곳 · 기존 자금·신용에 따라 달라집니다';
  }}
  ['revR', 'empR'].forEach(function (id) {{ $(id).addEventListener('input', update); }});
  function nudge(d) {{ var r = $('revR'); r.value = Math.min(300, Math.max(1, Number(r.value) + d)); update(); }}
  $('revMinus').addEventListener('click', function () {{ nudge(-1); }});
  $('revPlus').addEventListener('click', function () {{ nudge(1); }});
  document.querySelectorAll('#qStep1 input[type=radio]').forEach(function (x) {{ x.addEventListener('change', update); }});
  update();

  function step(n) {{
    $('qStep1').hidden = n !== 1; $('qStep2').hidden = n !== 2;
    document.querySelectorAll('.lim-prog li').forEach(function (li, i) {{ li.classList.toggle('on', i < n); }});
    $('calcNote').textContent = '';
    $('calcCard').scrollIntoView({{ behavior: 'smooth', block: 'start' }});
  }}
  $('qNext').addEventListener('click', function () {{ try {{ if (window.fbq) fbq('trackCustom', 'QuickCalcNext', {{ range: $('range').textContent }}); }} catch (e) {{}} step(2); }});
  $('qBack').addEventListener('click', function () {{ step(1); }});
  $('qStep2').addEventListener('submit', function (e) {{
    e.preventDefault();
    if (!$('cName').value.trim()) {{ $('calcNote').textContent = '성함을 넣어 주세요.'; $('cName').focus(); return; }}
    if ($('cPhone').value.replace(/\\D/g, '').length < 9) {{ $('calcNote').textContent = '연락 가능한 번호를 넣어 주세요.'; $('cPhone').focus(); return; }}
    if (!$('cAgree').checked) {{ $('calcNote').textContent = '개인정보 수집·이용에 동의하셔야 다음 단계로 넘어갈 수 있습니다.'; $('cAgree').focus(); return; }}
    var r = lastCalc;
    var info = [
      ['대표자', $('cName').value.trim()],
      ['연락처', $('cPhone').value.trim()],
      ['예상 한도', $('range').textContent],
      ['회사 개요', txt('ind') + ' · 매출 ' + $('revOut').textContent + ' · 직원 ' + $('empOut').textContent + ' · 업력 ' + txt('age') + ' · ' + txt('region')],
      ['기관별 계산', r.parts.filter(function (p) {{ return p[2] > 0; }}).map(function (p) {{ return p[0] + ' ' + r1(p[1]) + '~' + r1(p[2]) + '억'; }}).join(' / ')],
      ['참고', '30초 계산(1단계) 후 최종 한도 계산으로 이동 · 신용·기존 자금 미입력']
    ];
    var fd = new FormData();
    info.forEach(function (x) {{ fd.append(x[0], x[1]); }});
    fd.append('개인정보 동의', '동의함 (' + new Date().toLocaleString('ko-KR') + ')');
    fd.append('_subject', '[30초 한도] ' + $('cName').value.trim() + ' / ' + $('cPhone').value.trim() + ' / ' + $('range').textContent);
    try {{ sessionStorage.setItem('bfCheck', JSON.stringify({{ name: $('cName').value.trim(), phone: $('cPhone').value.trim(), ind: val('ind'), age: val('age'), region: val('region'), rev: rev(), emp: emp(), agree: true }})); }} catch (err) {{}}
    var btn = $('qStep2').querySelector('button[type=submit]');
    btn.disabled = true; $('calcNote').textContent = '최종 한도 계산으로 이동합니다...';
    var go = function () {{ location.href = '{BASE}/limit/'; }};
    var t = setTimeout(go, 2500);
    sendForm(fd, '빠른계산').then(function () {{ clearTimeout(t); go(); }}, function () {{ clearTimeout(t); go(); }});
  }});
}})();
</script>
"""
    html = page("30초 예상 한도 | 기업자금센터", "매출과 직원 수만 움직이면 받을 수 있는 운전자금의 예상 범위를 30초 만에 보여드립니다.", FULL + "/check/", content)
    nav_old = html[html.index('<nav class="nav">'):html.index('</nav>') + 6]
    html = html.replace(BURGER, "", 1).replace('class="masthead site-head"', 'class="masthead"', 1)
    html = html.replace(nav_old, f'<nav class="nav">\n      <a class="nav-home" href="{SITE["homepage"]}">홈페이지</a>\n      <a class="nav-cta" href="#calcCard">30초 계산</a>\n    </nav>', 1)
    write("check/index.html", html)


def build_tax():
    """인증·절세 1분 진단 랜딩 (/tax/). 결과는 '가능성' 수준으로만 보여 주고 금액은 약속하지 않는다."""
    content = f"""<section class="lim-hero tx-hero">
  <div class="lim-hero-in">
    <div class="lim-copy">
      <figure class="tx-photo"><img src="{BASE}/assets/results/04.jpg" alt="연구소에서 일하는 연구원들" width="1024" height="559" loading="eager">
        <figcaption><span>✓ 기업부설연구소</span><span>✓ 벤처·이노비즈</span><span>✓ 절세 점검</span></figcaption></figure>
      <p class="lim-badge">1분 인증·절세 진단</p>
      <h1>우리 회사가<br><em>놓치고 있는</em><br>인증과 세금 혜택은?</h1>
      <p class="lim-sub">몇 가지만 눌러 보세요. <br>받을 수 있는 인증과 확인해 볼 절세 항목이 바로 나옵니다.</p>
      <ul class="lim-stats">
        <li><span>진단 대상</span><b>전체<small> 사업자</small></b></li>
        <li><span>진단 항목</span><b>14<small>가지</small></b></li>
        <li><span>기업 컨설팅 현장</span><b class="lim-since">SINCE 2013</b></li>
      </ul>
      <p class="lim-statnote">결과는 가능성 안내이며, 실제 적용은 회사 자료 확인 후 정해집니다.</p>
    </div>

    <div class="lim-card" id="calcCard">
      <div class="lim-card-head">
        <p class="lim-chip-dark">1단계 · 무료 진단</p>
        <ol class="lim-prog" aria-label="진행 단계"><li class="on">진단</li><li>상담 신청</li></ol>
      </div>
      <div class="lim-page" id="qStep1">
        <div class="lim-field"><p class="lim-q">사업자 형태</p>
          <div class="lim-chips c2" role="radiogroup">
            <label><input type="radio" name="biz" value="corp" checked><span>법인</span></label>
            <label><input type="radio" name="biz" value="indiv"><span>개인사업자</span></label>
          </div>
        </div>
        <div class="lim-field"><p class="lim-q">업종</p>
          <div class="lim-chips c2" role="radiogroup">
            <label><input type="radio" name="ind" value="mfg" checked><span>제조</span></label>
            <label><input type="radio" name="ind" value="it"><span>IT·지식서비스</span></label>
            <label><input type="radio" name="ind" value="whole"><span>도소매·유통</span></label>
            <label><input type="radio" name="ind" value="etc"><span>건설·기타 서비스</span></label>
          </div>
        </div>
        <div class="lim-field"><p class="lim-q">업력</p>
          <div class="lim-chips c3" role="radiogroup">
            <label><input type="radio" name="age" value="1"><span>3년 미만</span></label>
            <label><input type="radio" name="age" value="2" checked><span>3~7년</span></label>
            <label><input type="radio" name="age" value="3"><span>7년 이상</span></label>
          </div>
        </div>
        <div class="lim-field"><p class="lim-q">최근 1년 매출</p>
          <div class="lim-chips c3" role="radiogroup">
            <label><input type="radio" name="rev" value="1"><span>10억 미만</span></label>
            <label><input type="radio" name="rev" value="2" checked><span>10~50억</span></label>
            <label><input type="radio" name="rev" value="3"><span>50억 이상</span></label>
          </div>
        </div>
        <div class="lim-field"><p class="lim-q">연구·기술 담당 직원 <small>(이공계 전공 또는 관련 경력)</small></p>
          <div class="lim-chips c3" role="radiogroup">
            <label><input type="radio" name="rnd" value="0" checked><span>없음</span></label>
            <label><input type="radio" name="rnd" value="1"><span>1명</span></label>
            <label><input type="radio" name="rnd" value="2"><span>2명 이상</span></label>
          </div>
        </div>
        <div class="lim-field"><p class="lim-q">이미 가진 것 <small>(모두 선택)</small></p>
          <div class="lim-chips c2">
            <label><input type="checkbox" name="has" value="lab"><span>기업부설연구소</span></label>
            <label><input type="checkbox" name="has" value="dept"><span>연구개발전담부서</span></label>
            <label><input type="checkbox" name="has" value="venture"><span>벤처기업</span></label>
            <label><input type="checkbox" name="has" value="inno"><span>이노비즈</span></label>
            <label><input type="checkbox" name="has" value="main"><span>메인비즈</span></label>
            <label><input type="checkbox" name="has" value="patent"><span>특허</span></label>
          </div>
        </div>
        <div class="lim-field"><p class="lim-q">요즘 고민 <small>(모두 선택)</small></p>
          <div class="lim-chips c2" id="worryCorp">
            <label><input type="checkbox" name="worry" value="loan"><span>가지급금이 있다</span></label>
            <label><input type="checkbox" name="worry" value="surplus"><span>이익잉여금이 많이 쌓였다</span></label>
            <label><input type="checkbox" name="worry" value="pay"><span>대표 급여·배당 설계</span></label>
            <label><input type="checkbox" name="worry" value="succ"><span>가업승계·지분 정리</span></label>
          </div>
          <div class="lim-chips c2" id="worryIndiv" hidden>
            <label><input type="checkbox" name="worryI" value="convert"><span>소득세가 너무 많다</span></label>
            <label><input type="checkbox" name="worryI" value="hire"><span>직원을 늘렸다</span></label>
          </div>
        </div>
        <div class="q-live tx-live" aria-live="polite">
          <p class="q-live-k">진단 결과</p>
          <p class="q-live-v" id="txHead">-</p>
          <div class="tx-res">
            <p class="tx-k">받을 수 있는 인증</p><ul id="txCert"></ul>
            <p class="tx-k">확인해 볼 절세 항목</p><ul id="txTax"></ul>
          </div>
        </div>
        <button class="lim-next" type="button" id="qNext">우리 회사 맞춤 진단 받기 →</button>
        <p class="q-hint">조건·서류·순서와 예상 효과는 회사 자료를 보고 상담에서 정리해 드립니다.</p>
      </div>

      <form class="lim-page" id="qStep2" novalidate hidden>
        <p class="lim-q">맞춤 진단을 받아 보실 연락처</p>
        <label class="lim-in">성함<input id="cName" type="text" autocomplete="name" placeholder="대표자 성함"></label>
        <label class="lim-in">연락처<input id="cPhone" type="tel" autocomplete="tel" inputmode="tel" placeholder="010-0000-0000"></label>
        <label class="lim-in">회사명 <small>(선택)</small><input id="cCo" type="text" autocomplete="organization" placeholder="회사명"></label>
        <div class="lim-consent">
          <label><input type="checkbox" id="cAgree"> 개인정보 수집·이용에 동의합니다 (필수)</label>
          <details>
            <summary>내용 보기</summary>
            <ul>
              <li>수집 항목: 성함, 연락처, 회사명, 이 화면에서 고른 회사 정보</li>
              <li>수집 목적: 인증·절세 진단 안내 및 상담 연락</li>
              <li>보유 기간: 수집일로부터 1년. 기간이 지나거나 삭제를 요청하시면 지체 없이 파기합니다.</li>
              <li>처리: 접수 내용은 기업자금센터 담당자에게만 전달됩니다.</li>
              <li>동의를 거부할 수 있으며, 거부하시면 상담 신청을 할 수 없습니다.</li>
            </ul>
          </details>
        </div>
        <div class="lim-nav"><button class="lim-back" type="button" id="qBack">이전</button><button class="btn lim-submit" type="submit">무료 진단 신청</button></div>
      </form>
      <div class="lim-page tx-done" id="qDone" hidden>
        <p class="tx-done-t">신청이 접수되었습니다</p>
        <p>담당자가 영업일 기준 1일 안에 연락드립니다. <br>사업자등록증과 최근 재무제표가 있으면 더 정확하게 봐 드릴 수 있어요.</p>
        <a class="lim-next" href="{SITE["homepage"]}">홈페이지 둘러보기</a>
      </div>
      <p class="form-note" id="calcNote" role="status"></p>
      <p class="lim-foot">상담 비용 0원 · 구체적인 세무 판단은 세무 전문가 검토를 거칩니다</p>
    </div>
  </div>
</section>
<script>
(function () {{
  var FORM_URL = '';
  {send_js()}  function $(id) {{ return document.getElementById(id); }}
  function val(n) {{ return document.querySelector('input[name="' + n + '"]:checked').value; }}
  function txt(n) {{ return document.querySelector('input[name="' + n + '"]:checked').nextElementSibling.textContent; }}
  function many(n) {{ return Array.prototype.map.call(document.querySelectorAll('input[name="' + n + '"]:checked'), function (x) {{ return x.value; }}); }}
  function manyTxt(n) {{ return Array.prototype.map.call(document.querySelectorAll('input[name="' + n + '"]:checked'), function (x) {{ return x.nextElementSibling.textContent; }}); }}
  var last = null;
  function diagnose() {{
    var biz = val('biz'), ind = val('ind'), age = val('age'), rev = val('rev'), rnd = Number(val('rnd'));
    var has = many('has'), H = function (k) {{ return has.indexOf(k) >= 0; }};
    var w = biz === 'corp' ? many('worry') : many('worryI'), W = function (k) {{ return w.indexOf(k) >= 0; }};
    var tech = ind === 'mfg' || ind === 'it';
    var lab = H('lab') || H('dept');
    var cert = [], tax = [];
    if (!lab) {{
      if (rnd >= 2) cert.push(['기업부설연구소', '연구 인력 요건에 가까워요']);
      else if (rnd === 1) cert.push(['연구개발전담부서', '연구 인력 1명으로 시작할 수 있어요']);
      else if (tech) cert.push(['연구개발전담부서', '기술 담당 1명을 지정하면 검토할 수 있어요']);
    }}
    if (!H('venture') && (tech || lab || H('patent'))) cert.push(['벤처기업', lab ? '연구소·전담부서가 있으면 유리해요' : '기술·특허가 있으면 검토할 수 있어요']);
    if (!H('inno') && age !== '1' && (tech || lab || H('patent'))) cert.push(['이노비즈', '업력 3년 이상 기술 기업 대상']);
    if (!H('main') && age !== '1') cert.push(['메인비즈', '업력 3년 이상 경영 혁신 기업 대상']);
    if (!H('patent') && tech) cert.push(['특허 출원', '인증 평가와 기술 점수에 가점']);
    if (lab || rnd >= 1) tax.push(['연구·인력개발비 세액공제', lab ? '연구원 인건비 등을 공제받고 있는지 확인' : '연구소·전담부서가 있어야 공제 대상']);
    if (age === '1') tax.push(['창업 중소기업 세액감면', '업종·지역에 따라 감면 대상인지 확인']);
    if (biz === 'indiv' && W('hire') || biz === 'corp') tax.push(['고용 관련 세액공제', '직원이 늘었다면 공제 여부 확인']);
    if (biz === 'corp') {{
      if (W('loan')) tax.push(['가지급금 정리', '인정이자·세무조사 위험을 줄이는 순서']);
      if (W('surplus')) tax.push(['이익잉여금 관리', '주식 가치·향후 세금 부담 점검']);
      if (W('pay')) tax.push(['대표 급여·배당 설계', '법인세와 개인 소득세의 균형']);
      if (W('succ')) tax.push(['가업승계 준비', '지분 이전 시기와 방법 검토']);
    }} else {{
      if (W('convert') || rev !== '1') tax.push(['법인 전환 검토', '소득세와 법인세 부담 비교']);
    }}
    return {{ cert: cert, tax: tax }};
  }}
  function fill(ul, items, empty) {{
    ul.innerHTML = '';
    if (!items.length) {{ var li = document.createElement('li'); li.className = 'tx-none'; li.textContent = empty; ul.appendChild(li); return; }}
    items.forEach(function (x) {{ var li = document.createElement('li'); var b = document.createElement('b'); b.textContent = x[0]; var s = document.createElement('span'); s.textContent = x[1]; li.appendChild(b); li.appendChild(s); ul.appendChild(li); }});
  }}
  function update() {{
    var corp = val('biz') === 'corp';
    $('worryCorp').hidden = !corp; $('worryIndiv').hidden = corp;
    var r = last = diagnose();
    $('txHead').textContent = '인증 ' + r.cert.length + '개 · 절세 항목 ' + r.tax.length + '개';
    fill($('txCert'), r.cert, '지금 가진 인증 외에 더 볼 것이 적어요. 유지·갱신 관리를 확인해 보세요.');
    fill($('txTax'), r.tax, '고민을 골라 주시면 항목이 나옵니다.');
  }}
  document.querySelectorAll('#qStep1 input').forEach(function (x) {{ x.addEventListener('change', update); }});
  update();
  function step(n) {{
    $('qStep1').hidden = n !== 1; $('qStep2').hidden = n !== 2; $('qDone').hidden = n !== 3;
    document.querySelectorAll('.lim-prog li').forEach(function (li, i) {{ li.classList.toggle('on', i < Math.min(n, 2)); }});
    $('calcNote').textContent = '';
    $('calcCard').scrollIntoView({{ behavior: 'smooth', block: 'start' }});
  }}
  $('qNext').addEventListener('click', function () {{ try {{ if (window.fbq) fbq('trackCustom', 'TaxCheckNext', {{ result: $('txHead').textContent }}); }} catch (e) {{}} step(2); }});
  $('qBack').addEventListener('click', function () {{ step(1); }});
  $('qStep2').addEventListener('submit', function (e) {{
    e.preventDefault();
    if (!$('cName').value.trim()) {{ $('calcNote').textContent = '성함을 넣어 주세요.'; $('cName').focus(); return; }}
    if ($('cPhone').value.replace(/\\D/g, '').length < 9) {{ $('calcNote').textContent = '연락 가능한 번호를 넣어 주세요.'; $('cPhone').focus(); return; }}
    if (!$('cAgree').checked) {{ $('calcNote').textContent = '개인정보 수집·이용에 동의하셔야 신청할 수 있습니다.'; $('cAgree').focus(); return; }}
    var r = last, corp = val('biz') === 'corp';
    var worries = corp ? manyTxt('worry') : manyTxt('worryI');
    var info = [
      ['대표자', $('cName').value.trim()],
      ['연락처', $('cPhone').value.trim()],
      ['회사명', $('cCo').value.trim() || '-'],
      ['문의 분야', '인증·절세 진단'],
      ['회사 개요', txt('biz') + ' · ' + txt('ind') + ' · 업력 ' + txt('age') + ' · 매출 ' + txt('rev') + ' · 연구 인력 ' + txt('rnd')],
      ['보유 인증', manyTxt('has').join(', ') || '없음'],
      ['고민', worries.join(', ') || '-'],
      ['진단 인증', r.cert.map(function (x) {{ return x[0]; }}).join(', ') || '-'],
      ['진단 절세', r.tax.map(function (x) {{ return x[0]; }}).join(', ') || '-']
    ];
    var fd = new FormData();
    info.forEach(function (x) {{ fd.append(x[0], x[1]); }});
    fd.append('개인정보 동의', '동의함 (' + new Date().toLocaleString('ko-KR') + ')');
    fd.append('_subject', '[인증·절세 진단] ' + $('cName').value.trim() + ' / ' + $('cPhone').value.trim() + ' / ' + txt('biz') + ' ' + txt('ind'));
    var btn = $('qStep2').querySelector('button[type=submit]');
    btn.disabled = true; $('calcNote').textContent = '접수 중입니다...';
    var done = function () {{ step(3); }};
    var fail = function () {{ btn.disabled = false; $('calcNote').textContent = '접수가 안 됐어요. 잠시 후 다시 눌러 주시거나 {SITE["phone"]}로 전화 주세요.'; }};
    sendForm(fd, '상담신청').then(done, fail);
  }});
}})();
</script>
"""
    html = page("1분 인증·절세 진단 | 기업자금센터", "법인·개인사업자 모두. 몇 가지만 누르면 받을 수 있는 인증(연구소·벤처·이노비즈·메인비즈)과 확인해 볼 절세 항목을 바로 보여드립니다.", FULL + "/tax/", content)
    nav_old = html[html.index('<nav class="nav">'):html.index('</nav>') + 6]
    html = html.replace(BURGER, "", 1).replace('class="masthead site-head"', 'class="masthead"', 1)
    html = html.replace(nav_old, f'<nav class="nav">\n      <a class="nav-home" href="{SITE["homepage"]}">홈페이지</a>\n      <a class="nav-cta" href="#calcCard">1분 진단</a>\n    </nav>', 1)
    write("tax/index.html", html)


def build_careers():
    years = datetime.now(KST).year - 2013
    content = f"""<section class="lim-hero cr-hero">
  <div class="lim-hero-in">
    <div class="lim-copy">
      <p class="lim-badge">경력 무관 · 1분 지원</p>
      <h1>기업을 살리는<br>평생 금융 기술,<br><em>그리고 억대 연봉</em></h1>
      <p class="lim-sub">비싼 교육비 내지 말고, 일하면서 배우세요. <br>중소기업 대표님과 자금·세금·구조를 함께 설계하는 일입니다. <br>경력이 없어도 처음부터 가르치고, 퇴근은 자유롭게 합니다.</p>
      <ul class="lim-stats">
        <li><span>평균 월 소득<br><small>(세후)</small></span><b>900<small>만 원~</small></b></li>
        <li><span>상반기 자금 진행</span><b>1,170<small>억 원</small></b></li>
        <li><span>기업자금 현장</span><b class="lim-since">SINCE 2013</b></li>
      </ul>
      <p class="lim-statnote">평균 소득·진행 금액은 기업자금센터 내부 집계 기준이며, 개인 성과에 따라 달라집니다.</p>
      <figure class="cr-photo"><img src="{BASE}/assets/careers/hero.jpg" alt="기업을 살리는 평생 금융 기술, 그리고 억대 연봉 - 기업자금센터 채용" width="1024" height="1024"></figure>
    </div>

    <div class="lim-card" id="applyCard">
      <div class="lim-card-head">
        <p class="lim-chip-dark">1분 입사 지원</p>
      </div>
      <form id="crForm" novalidate>
        <div class="lim-page">
          <label class="lim-in">성함<input id="crName" type="text" autocomplete="name"></label>
          <label class="lim-in">연락처<input id="crPhone" type="tel" autocomplete="tel" inputmode="tel" placeholder="010-0000-0000"></label>
          <label class="lim-in">생년월일<input id="crBirth" type="text" inputmode="numeric" placeholder="예: 1985-03-12" maxlength="10"></label>
          <label class="lim-in">거주 지역<input id="crRegion" type="text" placeholder="예: 서울 마포구, 경기 고양시"></label>
          <p class="lim-q">관련 경력 <small>(해당하는 것 모두)</small></p>
          <div class="lim-tags">
            <label><input type="checkbox" name="crExp" value="금융·은행"><span>금융·은행</span></label>
            <label><input type="checkbox" name="crExp" value="보험"><span>보험</span></label>
            <label><input type="checkbox" name="crExp" value="영업"><span>영업</span></label>
            <label><input type="checkbox" name="crExp" value="세무·회계"><span>세무·회계</span></label>
            <label><input type="checkbox" name="crExp" value="컨설팅"><span>컨설팅</span></label>
            <label><input type="checkbox" name="crExp" value="관련 경력 없음"><span>관련 경력 없음</span></label>
          </div>
          <label class="lim-in"><span>지원 동기 <small>(선택)</small></span><textarea id="crMsg" rows="3" placeholder="간단히 적어 주세요"></textarea></label>
          <div class="lim-consent">
            <label><input type="checkbox" id="crAgree"> 개인정보 수집·이용에 동의합니다 (필수)</label>
            <details>
              <summary>내용 보기</summary>
              <ul>
                <li>수집 항목: 성함, 연락처, 생년월일, 거주 지역, 경력, 지원 동기</li>
                <li>수집 목적: 입사 지원 검토 및 면접 안내 연락</li>
                <li>보유 기간: 수집일로부터 1년. 기간이 지나거나 삭제를 요청하시면 지체 없이 파기합니다.</li>
                <li>처리 위탁: 접수 내용은 양식 전송 서비스(Google, 미국)를 거쳐 기업자금센터 담당자 메일과 접수 시트로 전달됩니다.</li>
                <li>동의를 거부할 수 있으며, 거부하시면 지원서를 접수할 수 없습니다.</li>
              </ul>
            </details>
          </div>
          <button class="btn lim-submit" type="submit">지원서 보내기</button>
        </div>
        <p class="form-note" id="crNote" role="status"></p>
      </form>
      <div id="crThanks" class="cr-thanks" hidden>
        <p class="cr-check" aria-hidden="true">✓</p>
        <h2>지원서가 접수되었습니다</h2>
        <p>검토 후 남겨 주신 연락처로 연락드리겠습니다.</p>
      </div>
      <p class="lim-foot">입력하신 정보는 채용 검토 목적으로만 사용됩니다</p>
    </div>
  </div>
</section>

<section class="cr-sec alt" id="income">
  <div class="wrap cr-in">
    <p class="lim-eyebrow2">INCOME</p>
    <h2>컨설턴트 소득 수준</h2>
    <p class="cr-lead">기업자금센터 컨설턴트의 평균 월 소득은 900만 원부터 시작합니다. 성과에 따라 그 이상도 가능합니다.</p>
    <div class="cr-bars" role="img" aria-label="월 소득: 평균 900만 원, 상위 20% 1,300만 원, 상위 10% 1,700만 원, 상위 5% 2,500만 원">
      <div class="cr-bar" style="--h:36%"><b>900<small>만 원</small></b><span>평균</span></div>
      <div class="cr-bar" style="--h:52%"><b>1,300<small>만 원</small></b><span>상위 20%</span></div>
      <div class="cr-bar" style="--h:68%"><b>1,700<small>만 원</small></b><span>상위 10%</span></div>
      <div class="cr-bar top" style="--h:100%"><b>2,500<small>만 원</small></b><span>상위 5%</span></div>
    </div>
    <p class="cr-note">월 소득은 기업자금센터 내부 집계 기준이며, 개인 성과에 따라 달라집니다.</p>
  </div>
</section>

<section class="cr-sec" id="worktime">
  <div class="wrap cr-in">
    <p class="lim-eyebrow2">WORK STYLE</p>
    <h2>출근은 함께, 퇴근은 자유롭게</h2>
    <p class="cr-lead">아침은 팀과 함께 배우며 시작하고, 이후 일정은 스스로 관리합니다.</p>
    <div class="cr-quote"><b>소득은 일한 시간이 아니라, 진행하는 업체 수에서 나옵니다.</b><span>진행 업체가 쌓이면 적게 일해도 소득은 유지되고, 남는 시간은 내 것이 됩니다.</span></div>
    <ul class="cr-cards c3">
      <li><b>오전 8시, 함께 여는 하루</b><span>매일 아침 진행 사례와 정보를 나누고, 강의식 교육으로 실력을 쌓습니다.</span></li>
      <li><b>정해진 퇴근 시간 없음</b><span>하루 일정을 마치면 자유롭게 퇴근합니다. 시간보다 성과로 일합니다.</span></li>
      <li><b>미팅 있는 날은 현장으로 바로</b><span>아침에 고객 미팅이 있으면 사무실에 들르지 않고 바로 현장으로 갑니다.</span></li>
    </ul>
  </div>
</section>

<section class="cr-sec alt" id="training">
  <div class="wrap cr-in">
    <p class="lim-eyebrow2">TRAINING</p>
    <h2>컨설턴트 육성 과정</h2>
    <p class="cr-lead"><b>돈 내고 배우던 기업자금 실무, 여기서는 일하면서 배웁니다.</b><br>경력이 없어도 괜찮습니다. 세 단계로 기업 금융 전문가가 됩니다.</p>
    <ol class="cr-path">
      <li><b>기초</b><span>기업대출, 운전·시설·정책자금, 재무제표 읽는 법</span></li>
      <li><b>실무</b><span>선배와 함께 실제 업체 진행 · 담보대출, 설비자금, 기술금융</span></li>
      <li><b>심화</b><span>대환 설계, 재무 분석, 기업인증, 등급 진단, 경영 자문</span></li>
    </ol>
  </div>
</section>

<section class="lim-svc cr-why">
  <div class="wrap lim-svc-in">
    <p class="lim-eyebrow2">WHY 기업자금센터</p>
    <h2>체계적인 교육과 보상 체계</h2>
    <p class="lim-svc-lead">처음부터 혼자 하지 않습니다. 현장 {years}년의 경험을 가진 선배 전문가와 함께 배우고, 성과만큼 보상받습니다.</p>
    <div class="cr-split">
      <figure class="cr-photo2"><img src="{BASE}/assets/careers/2.jpg" alt="기업자금센터 팀 교육 모습 참고 이미지" width="1024" height="1024" loading="lazy"></figure>
      <ul class="lim-svc-grid cr-grid">
        <li><b>현장 중심 교육</b><span>실제 진행 사례로 기업 자금 구조와 기관별 특징을 배웁니다</span></li>
        <li><b>선배와 함께 진행</b><span>첫 상담부터 계약까지 경험 많은 전문가가 함께합니다</span></li>
        <li><b>성과에 맞는 보상</b><span>진행한 만큼 보상받는 구조입니다</span></li>
        <li><b>전문가로 성장</b><span>자금·세금·구조를 함께 보는 기업 금융 전문가로 커 갑니다</span></li>
      </ul>
    </div>
    <p class="cr-note">사진은 이해를 돕기 위해 AI로 만든 참고 이미지입니다.</p>
  </div>
</section>

<section class="cr-sec">
  <div class="wrap cr-in">
    <p class="lim-eyebrow2">SUPPORT</p>
    <h2>영업 지원 프로그램</h2>
    <ul class="cr-cards c3">
      <li><b>중소기업 DB 제공</b><span>전국 중소기업 100만여 개 DB를 열람할 수 있는 시스템을 제공합니다.</span></li>
      <li><b>금융권 업무 제휴</b><span>1금융권을 비롯한 금융기관 300여 개 RM 점포와 업무 제휴를 맺고 있습니다.</span></li>
      <li><b>분야별 전문가 협업</b><span>변호사, 법무사, 노무사, 변리사, 세무사, 회계사, 감정평가사와 함께 일합니다.</span></li>
    </ul>
  </div>
</section>

<section class="cr-sec alt">
  <div class="wrap cr-in">
    <p class="lim-eyebrow2">VISION</p>
    <h2>기업 금융 컨설턴트의 비전</h2>
    <ul class="cr-cards c4">
      <li><b>평생 직업</b><span>정년 없이, 나이와 상관없이 열정과 실력만큼 대우받으며 일할 수 있습니다.</span></li>
      <li><b>금융 전문가</b><span>중소기업을 분석해 정책자금, 운전자금, 시설자금, 공장 매입자금까지 설계합니다.</span></li>
      <li><b>고소득</b><span>평균 월 900만 원부터, 상위 5%는 월 2,500만 원 수준입니다.</span></li>
      <li><b>전문 직종</b><span>재무 분석, 인증, 경영 자문으로 기업의 사각지대를 채우는 전문가로 인정받습니다.</span></li>
    </ul>
  </div>
</section>

<section class="cr-sec" id="req">
  <div class="wrap cr-in">
    <p class="lim-eyebrow2">REQUIREMENTS</p>
    <h2>지원 자격</h2>
    <div class="cr-req">
      <div class="cr-box"><p class="cr-bt">기본 조건</p><ul><li>학력: 고등학교 졸업 이상</li><li>신용 상태에 이상이 없는 분 (신용불량자 지원 불가)</li></ul></div>
      <div class="cr-box pref"><p class="cr-bt">우대 조건</p><ul><li>개인 신용대출 상담 경력</li><li>부동산 담보대출 경력</li><li>보험 설계사 경력</li><li>카드·자동차 등 영업 경력</li><li>부동산 관련 경력</li><li>자동차 소유</li></ul></div>
    </div>
  </div>
</section>

<section class="lim-band">
  <div class="wrap">
    <h2>성장을 함께할<br>인재를 찾습니다</h2>
    <p>지원서는 1분이면 충분합니다. <br>남겨 주시면 검토 후 연락드리겠습니다.</p>
    <a class="btn" href="#applyCard">지금 지원하기</a>
  </div>
</section>
<script>
(function () {{
  var FORM_URL = '';
  {send_js()}
  function $(id) {{ return document.getElementById(id); }}
  function val(n) {{ var r = document.querySelector('input[name="' + n + '"]:checked'); return r ? r.value : ''; }}
  var form = $('crForm');
  function check() {{
    if (!$('crName').value.trim()) {{ $('crNote').textContent = '성함을 넣어 주세요.'; $('crName').focus(); return false; }}
    if ($('crPhone').value.replace(/\\D/g, '').length < 9) {{ $('crNote').textContent = '연락 가능한 번호를 넣어 주세요.'; $('crPhone').focus(); return false; }}
    if ($('crBirth').value.replace(/\\D/g, '').length !== 8) {{ $('crNote').textContent = '생년월일 8자리를 넣어 주세요. 예: 1985-03-12'; $('crBirth').focus(); return false; }}
    return true;
  }}
  form.addEventListener('submit', function (e) {{
    e.preventDefault();
    if (!check()) return;
    if (!$('crAgree').checked) {{ $('crNote').textContent = '개인정보 수집·이용에 동의하셔야 지원서를 보낼 수 있습니다.'; $('crAgree').focus(); return; }}
    var exp = Array.prototype.map.call(form.querySelectorAll('input[name=crExp]:checked'), function (x) {{ return x.value; }}).join(', ') || '선택 안 함';
    var fd = new FormData();
    fd.append('성함', $('crName').value.trim());
    fd.append('연락처', $('crPhone').value.trim());
    var bd = $('crBirth').value.replace(/\\D/g, ''); bd = bd.slice(0, 4) + '-' + bd.slice(4, 6) + '-' + bd.slice(6, 8);
    fd.append('생년월일', bd);
    fd.append('거주 지역', $('crRegion').value.trim());
    fd.append('관련 경력', exp);
    fd.append('지원 동기', $('crMsg').value.trim() || '(없음)');
    fd.append('개인정보 동의', '동의함 (' + new Date().toLocaleString('ko-KR') + ')');
    fd.append('_subject', '[입사 지원] ' + $('crName').value.trim() + ' / ' + bd + ' / ' + $('crPhone').value.trim());
    var btn = form.querySelector('button[type=submit]');
    btn.disabled = true; $('crNote').textContent = '보내는 중입니다...';
    sendForm(fd, '입사지원')
      .then(function (r) {{ if (!r.ok) throw new Error(); form.hidden = true; $('crThanks').hidden = false; }})
      .catch(function () {{ btn.disabled = false; $('crNote').textContent = '전송되지 않았습니다. 잠시 후 다시 눌러 주세요.'; }});
  }});
}})();
</script>
"""
    html = page("입사 지원 | 기업자금센터", "기업자금센터에서 중소기업 대표님과 함께 자금·세금·구조 전략을 설계할 인재를 찾습니다. 체계적인 교육과 성과에 맞는 보상.", FULL + "/careers/", content)
    html = html.replace(f'<a class="brand" href="{BASE}/"><b>기업</b>자금센터</a>', f'<div class="mh-brand"><a class="brand" href="{BASE}/careers/"><b>기업</b>자금센터 <span>인재 채용</span></a><a class="mh-home" href="{SITE["homepage"]}">홈페이지</a></div>', 1)
    nav_old = html[html.index('<nav class="nav">'):html.index('</nav>') + 6]
    nav_new = (f'<nav class="nav">\n      <a href="#income">소득 수준</a>\n      <a href="#training">육성 과정</a>\n'
               f'      <a href="#req">지원 자격</a>\n      <a class="nav-home" href="{SITE["homepage"]}">홈페이지</a>\n      <a class="nav-cta" href="#applyCard">지원하기</a>\n    </nav>')
    html = html.replace(BURGER, "", 1).replace('class="masthead site-head"', 'class="masthead"', 1)
    html = html.replace(nav_old, nav_new, 1)
    write("careers/index.html", html)


def build_widget(posts):
    items = "".join(
        f'<li><a href="{FULL}/p/{p["slug"]}/" target="_top"><span>{esc(p["category"])}</span>{esc(p["title"])}</a></li>'
        for p in posts[:4]
    )
    w = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>최신 자금정보</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<style>
*{{box-sizing:border-box}}
html,body{{margin:0;padding:0;overflow-x:hidden}}
body{{font-family:Pretendard,system-ui,sans-serif;background:transparent;color:#1f2430;word-break:keep-all;padding:0 20px}}
.w{{border-top:3px solid #f39200;padding:14px 0 4px;max-width:100%}}
.w-head{{display:flex;justify-content:space-between;align-items:baseline;gap:12px;margin:0 0 6px}}
.w-head b{{font-size:17px}} .w-head a{{font-size:14px;color:#b85e00;text-decoration:none;white-space:nowrap}}
ul{{list-style:none;margin:0;padding:0}}
li{{display:flex;justify-content:space-between;gap:12px;padding:11px 0;border-bottom:1px solid #e3e3de;font-size:15px}}
li a{{color:#1f2430;text-decoration:none;line-height:1.45;min-width:0}} li a:hover{{color:#b85e00}}
li span{{color:#d97f00;font-weight:600;margin-right:8px;font-size:13px}}
time{{color:#5d6270;font-size:13px;white-space:nowrap;padding-top:2px;flex:none}}
@media (max-width:520px){{
  body{{padding:0 16px}}
  li{{flex-direction:column;gap:4px}}
  li span{{display:block;margin:0 0 2px}}
  time{{padding-top:0;font-size:12px}}
  li:nth-child(n+3){{display:none}}
}}
</style></head>
<body><div class="w"><div class="w-head"><b>최신 자금정보</b><a href="{FULL}/info/" target="_top">전체 보기</a></div><ul>{items}</ul></div></body></html>
"""
    write("widget.html", w)


def build_feed(posts, extra=()):
    now = datetime.now(KST).strftime("%a, %d %b %Y %H:%M:%S +0900")
    items = "".join(
        f"""<item><title>{esc(p['title'])}</title><link>{FULL}/p/{p['slug']}/</link><guid>{FULL}/p/{p['slug']}/</guid>
<pubDate>{p['date'].strftime('%a, %d %b %Y %H:%M:%S +0900')}</pubDate><category>{esc(p['category'])}</category>
<description>{esc(p['description'])}</description></item>"""
        for p in posts[:30]
    )
    write("feed.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>{esc(SITE['title'])}</title><link>{FULL}/info/</link>
<description>{esc(SITE['description'])}</description><language>ko</language><lastBuildDate>{now}</lastBuildDate>
{items}</channel></rss>
""")
    urls = [FULL + u for u in extra] + [f"{FULL}/apply/", f"{FULL}/limit/", f"{FULL}/results/", f"{FULL}/careers/", f"{FULL}/tax/"] + [f"{FULL}/p/{p['slug']}/" for p in posts]
    urls += [f"{FULL}/c/{v}/" for v in CATEGORIES.values()]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {FULL}/sitemap.xml\n")


def write(rel, content):
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def main():
    for d in GENERATED_DIRS:
        shutil.rmtree(ROOT / d, ignore_errors=True)
    today = datetime.now(KST).date()
    posts = [parse_post(p) for p in sorted((ROOT / "posts").glob("*.md"))]
    # 날짜가 미래인 글은 그날이 오기 전까지 공개하지 않는다
    posts = [p for p in posts if p["date"].date() <= today]
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    slugs = [p["slug"] for p in posts]
    if len(slugs) != len(set(slugs)):
        raise SystemExit("같은 slug 를 쓰는 글이 두 개 있습니다")

    build_list_page(posts, SITE["title"], SITE["tagline"], FULL + "/info/", "info/index.html")
    for cat, key in CATEGORIES.items():
        sub = [p for p in posts if p["category"] == cat]
        build_list_page(sub, cat, f"{cat} 칼럼 모음", FULL + f"/c/{key}/", f"c/{key}/index.html")
    for p in posts:
        build_post(p, posts)
    build_apply()
    build_limit()
    build_results()
    build_careers()
    build_check()
    build_tax()
    extra = build_site_pages(posts, dict(page=page, write=write, esc=esc, chip=chip, BASE=BASE, FULL=FULL, SITE=SITE, ROOT=ROOT))
    build_widget(posts)
    build_feed(posts, extra)
    (ROOT / ".nojekyll").touch()
    print(f"완료: 글 {len(posts)}개")


if __name__ == "__main__":
    main()
