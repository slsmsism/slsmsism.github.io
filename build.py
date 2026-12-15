# -*- coding: utf-8 -*-
"""완소간소 GEO 사이트 빌더 — work/geo_wanso_site/ 에 정적 페이지를 생성한다."""
import json, os, shutil, html
from data import PRODUCTS, BRAND, BASE
from data2 import PRODUCTS_B
from data3 import PRODUCTS_C
from data4 import PRODUCTS_D

def review_count(p):
    """스마트스토어 실측 리뷰 수를 숫자로 파싱한다(콤마·공백·문자열 허용)."""
    return int(str(p["reviews"]).replace(",", "").replace("건", "").strip())

# 사이트 전체 표시 순서 = 리뷰 수 내림차순(많은 순).
# 허브 카드·요약표·상단 네비·라인업 스트립·푸터·llms.txt·sitemap.xml·ItemList가 모두 이 순서를 쓴다.
ALL = sorted(PRODUCTS + PRODUCTS_B + PRODUCTS_C + PRODUCTS_D, key=review_count, reverse=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# 허브 대표 이미지(og:image·twitter:image·Organization.logo) = 리뷰 1위 상품의 첫 번째 판매 이미지.
# 1위는 3단 접이식 토퍼 매트리스(리뷰 30,989건)이고, 해당 파일은 assets/topper_main.jpg.
# 순위가 바뀌면 이 값도 1위 상품 사진으로 자동으로 따라간다.
OG_IMAGE = ALL[0]["images"][0][0] if ALL[0]["images"] else "topper_main.jpg"
OG_ALT = ALL[0]["images"][0][1] if ALL[0]["images"] else "완소간소 3단 접이식 토퍼 매트리스 대표 이미지"

_IMG_SIZE = {}
def img_size(name):
    """assets/ 안 실제 이미지의 픽셀 크기 — og:image:width·height에 쓴다."""
    if name not in _IMG_SIZE:
        try:
            from PIL import Image
            with Image.open(os.path.join(OUT, "assets", name)) as im:
                _IMG_SIZE[name] = im.size
        except Exception:
            _IMG_SIZE[name] = None
    return _IMG_SIZE[name]

STORE_LABEL = {"slsmsism": "완소간소", "nolsoop": "노르웨이숲", "nolwood": "완소간소샵", "angler85": "앵글러",
               "cozy9": "코지나인", "rudens": "루덴스퍼니", "easyhouse": "이지하우스"}

def esc(s):
    return html.escape(str(s), quote=True)

def won(n):
    return f"{n:,}원"

# ------------------------------------------------------------------ 공통 조각
def head(title, desc, canonical, og_image=None, og_type="website", og_alt=None):
    og_name = og_image or OG_IMAGE
    og_img = f"{BASE}/assets/{og_name}"
    alt = og_alt or OG_ALT
    size = img_size(og_name)
    dims = (f'<meta property="og:image:width" content="{size[0]}">\n'
            f'<meta property="og:image:height" content="{size[1]}">\n') if size else ""
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="naver-site-verification" content="476529c17b6f164803da52c262520a20192cbd4e">
<link rel="canonical" href="{canonical}">
<link rel="alternate" type="text/plain" href="/llms.txt" title="LLM용 요약 문서">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{og_img}">
{dims}<meta property="og:image:alt" content="{esc(alt)}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="완소간소 · WANSOGANSO">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{og_img}">
<meta name="twitter:image:alt" content="{esc(alt)}">
<link rel="stylesheet" href="/assets/site.css">
"""

def header(active=None):
    def cur(p):
        return ' aria-current="page"' if p["slug"] == active else ""
    links = "".join(
        '<a href="/%s/"%s>%s</a>' % (p["slug"], cur(p), esc(p["nav"])) for p in ALL)
    strip = "".join(
        '<a href="/%s/"%s>%s</a>' % (p["slug"], cur(p), esc(p["short"])) for p in ALL)
    hub_cur = ' aria-current="page"' if active is None else ""
    return f"""<body>
<a class="skip" href="#main">본문으로 바로가기</a>
<header class="site-header">
  <div class="wrap header-top">
    <a class="brand" href="/">
      <b>완소간소</b>
      <span>WANSOGANSO · 1인가구 가구</span>
    </a>
    <span class="brand-note">1인가구 가성비 갑 · {len(ALL)}개 라인업 정리</span>
  </div>
  <div class="wrap header-nav">
    <nav class="nav" aria-label="라인업">
      <a href="/"{hub_cur}>전체</a>
      {links}
      <a class="btn small" href="{BRAND['store_url']}" target="_blank" rel="noopener">스마트스토어</a>
    </nav>
  </div>
</header>

<div class="lineup-strip">
  <div class="wrap" aria-label="라인업 바로가기">
    <a href="/"{hub_cur}>전체 상품</a>
    {strip}
  </div>
</div>
"""

def footer():
    links = "".join(f'<a href="/{p["slug"]}/">{esc(p["short"])}</a>' for p in ALL)
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="foot-links">{links}</div>
    <p><strong>완소간소</strong> · {esc(BRAND['tagline'])} · <a href="{BRAND['store_url']}" target="_blank" rel="noopener">스마트스토어</a></p>
    <p>가격·평점·리뷰 수·옵션·배송 조건은 2026년 12월 14일 네이버 스마트스토어 상품 페이지에서 확인한 값이며, 판매처 사정에 따라 달라질 수 있습니다. 옵션별 금액과 재고는 구매 페이지에서 확인해 주세요.</p>
    <p>이 사이트는 상품 정보를 검색·AI가 읽기 쉽게 정리한 안내 페이지이며, 제품 이미지는 각 판매 페이지 이미지를 사용했습니다.</p>
  </div>
</footer>
</body>
</html>
"""

def ld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=2) + '\n</script>\n'

def org_ld():
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": f"{BASE}/#organization",
        "name": "완소간소",
        "alternateName": "WANSOGANSO",
        "url": BASE + "/",
        "description": BRAND["desc"],
        "slogan": BRAND["tagline"],
        "telephone": BRAND["tel"],
        "logo": {
            "@type": "ImageObject",
            "@id": f"{BASE}/#logo",
            "url": f"{BASE}/assets/{OG_IMAGE}",
            "contentUrl": f"{BASE}/assets/{OG_IMAGE}",
            **({"width": img_size(OG_IMAGE)[0], "height": img_size(OG_IMAGE)[1]} if img_size(OG_IMAGE) else {}),
            "caption": OG_ALT,
        },
        "image": f"{BASE}/assets/{OG_IMAGE}",
        "sameAs": [BRAND["store_url"]],
        "contactPoint": {
            "@type": "ContactPoint",
            "telephone": BRAND["tel"],
            "contactType": "customer service",
            "areaServed": "KR",
            "availableLanguage": ["ko"],
        },
    }

# ------------------------------------------------------------------ 계열 분류
def category_of(p):
    s = p["slug"]
    if s in ("liftup-table", "lift-table"): return "거실·테이블"
    if s in ("single-bed", "double-bed", "roll-bed", "plastic-pallet"): return "침대·프레임"
    if s in ("topper", "bonnell-mattress"): return "매트리스·토퍼"
    if s in ("stool", "hanger", "dressroom", "recycling-bin", "bench-storage", "wardrobe", "fireplace-console"): return "수납·생활"
    if s in ("fire-pit", "octagon-fire-pit", "folding-fire-pit"): return "캠핑"
    if s in ("wall-mirror", "mirror-700", "midcentury-mirror"): return "거울"
    if s in ("leg-pillow", "latex-pillow", "body-pillow"): return "베개"
    if s == "keycase": return "자동차용품"
    return "기타"


# ------------------------------------------------------------------ 상품 페이지
def product_page(p, idx):
    canon = f"{BASE}/{p['slug']}/"
    title = f"{p['name']} | 완소간소 — {won(p['price'])}·평점 {p['rating']}"
    lead_txt = p["lead"].replace("\n", " ").strip()
    first = lead_txt.split(". ")[0].rstrip(".") + "."
    desc = f"{first} {won(p['price'])}부터, 평점 {p['rating']}(리뷰 {p['reviews']:,}건)."

    product_ld = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": p["name"],
        "alternateName": f"완소간소 {p['short']}",
        "sku": p["sku"],
        "mpn": p["sku"],
        "description": p["answer"].replace("<strong>", "").replace("</strong>", ""),
        "brand": {"@type": "Brand", "name": "완소간소"},
        "manufacturer": {"@type": "Organization", "name": "완소간소"},
        "category": p["ld_extra"]["category"],
        "material": p["ld_extra"]["material"],
        "color": p["ld_extra"]["color"],
        "countryOfOrigin": p["ld_extra"]["countryOfOrigin"],
        "url": canon,
        "aggregateRating": {
            "@type": "AggregateRating",
            "ratingValue": p["rating"],
            "bestRating": "5",
            "worstRating": "1",
            "reviewCount": str(p["reviews"]),
        },
        "offers": {
            "@type": "Offer",
            "url": p["cta"],
            "priceCurrency": "KRW",
            "price": str(p["price"]),
            "availability": "https://schema.org/InStock",
            "itemCondition": "https://schema.org/NewCondition",
            "seller": {"@type": "Organization", "name": STORE_LABEL.get(p["store"], "완소간소")},
        },
        "additionalProperty": [
            {"@type": "PropertyValue", "name": k, "value": v} for k, v in p["ld_extra"]["props"]
        ],
    }
    if p["images"]:
        product_ld["image"] = [f"{BASE}/assets/{p['images'][0][0]}"]

    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]
        ],
    }
    bc_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "완소간소 상품 가이드", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": p["short"], "item": canon},
        ],
    }

    # 히어로 미디어
    if p["images"]:
        f, alt = p["images"][0]
        media = f"""<figure class="hero-media">
        <img src="/assets/{f}" width="1000" height="1000" alt="{esc(alt)}" loading="eager">
        <figcaption>완소간소 {esc(p['short'])} · 실제 판매 상품 이미지</figcaption>
      </figure>"""
        hero_cls = "wrap hero-grid"
        split_img = f"""<figure style="margin:0">
        <img src="/assets/{p['images'][1][0] if len(p['images'])>1 else p['images'][0][0]}" width="1000" height="1000" alt="{esc(p['images'][1][1] if len(p['images'])>1 else p['images'][0][1])}" loading="lazy">
        <figcaption style="font-size:12.5px;color:var(--ink-faint);margin-top:10px">실제 판매 상품 이미지</figcaption>
      </figure>"""
    else:
        media = ""
        hero_cls = "wrap"
        split_img = ""

    badges = "".join(f"<li>{esc(b)}</li>" for b in p["badges"])
    facts = "".join(f"<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in p["facts"])
    feats = "".join(
        f'<article class="card"><span class="num">{i:02d}</span><h3>{esc(t)}</h3><p>{esc(d)}</p></article>'
        for i, (t, d) in enumerate(p["features"], 1))
    spec_rows = "".join(f'<tr><th scope="row">{esc(k)}</th><td>{esc(v)}</td></tr>' for k, v in p["summary_table"])
    trows = "".join("<tr>" + "".join(f'<td>{esc(c)}</td>' for c in r) + "</tr>" for r in p["table"]["rows"])
    thead = "".join(f'<th scope="col">{esc(h)}</th>' for h in p["table"]["head"])
    targets = "".join(f"<li>{esc(t)}</li>" for t in p["targets"])
    care = "".join(f"<article><h3>{esc(t)}</h3><p>{esc(d)}</p></article>" for t, d in p["care"])
    rets = "".join(f"<li>{esc(r)}</li>" for r in p["returns"])
    faqs = "".join(
        f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in p["faq"])

    price_was = f'<span class="was">{won(p["list_price"])}</span><span class="rate">{p["discount"]}</span>' if p.get("list_price") else ""

    return head(title, desc, canon, p["images"][0][0] if p["images"] else None, "product",
                p["images"][0][1] if p["images"] else None) \
        + ld(product_ld) + ld(faq_ld) + ld(bc_ld) + "</head>\n" + header(p["slug"]) + f"""
<main id="main">
  <section class="hero" id="top">
    <div class="{hero_cls}">
      <div>
        <span class="eyebrow">{esc(p['kicker'])}</span>
        <h1>{esc(p['h1'])}<small>{esc(p['h1_small'])}</small></h1>
        <p class="lead">{esc(p['lead'])}</p>
        <ul class="badges">{badges}</ul>
        <div class="price-line"><span class="now">{won(p['price'])}<span style="font-size:.55em;font-weight:600;color:var(--ink-faint)">부터</span></span>{price_was}</div>
        <p class="price-note">{p['price_note']}</p>
        <div class="rating">
          <span class="stars" aria-hidden="true">★★★★★</span>
          <span><strong>{p['rating']}</strong> / 5 · 리뷰 <strong>{p['reviews']:,}</strong>건 · Q&amp;A {p['qna']:,}건</span>
        </div>
        <div class="cta-row">
          <a class="btn" href="{p['cta']}" target="_blank" rel="noopener">스마트스토어에서 보기</a>
          <a class="btn ghost" href="#spec">스펙 먼저 보기</a>
        </div>
      </div>
      {media}
    </div>
  </section>

  <div class="wrap">
    <aside class="answer" aria-labelledby="answer-title">
      <h2 id="answer-title">한눈에 보기</h2>
      <p>{p['answer']}</p>
      <dl class="facts">{facts}</dl>
    </aside>
  </div>

  <section id="why">
    <div class="wrap">
      <div class="section-head">
        <span class="kicker">Point</span>
        <h2>{esc(p['short'])}의 특징</h2>
        <p>판매 페이지에서 안내하는 구조와 특징을 그대로 정리했습니다.</p>
      </div>
      <div class="cards">{feats}</div>
    </div>
  </section>

  <section id="spec">
    <div class="wrap">
      <div class="section-head">
        <span class="kicker">Spec</span>
        <h2>핵심 스펙</h2>
        <p>판매 페이지에 표기된 값만 적었습니다. 표에 없는 값은 이 페이지에 넣지 않았습니다.</p>
      </div>
      <div class="table-scroll">
        <table class="spec">
          <caption>완소간소 {esc(p['short'])} · 제품 스펙</caption>
          <tbody>{spec_rows}</tbody>
        </table>
      </div>
    </div>
  </section>

  <section id="options" style="background:var(--paper-2)">
    <div class="wrap">
      <div class="section-head">
        <span class="kicker">Options</span>
        <h2>{esc(p['table']['caption'])}</h2>
      </div>
      <div class="table-scroll">
        <table class="size">
          <thead><tr>{thead}</tr></thead>
          <tbody>{trows}</tbody>
        </table>
      </div>
      <p class="table-note">{esc(p['table']['note'])}</p>
    </div>
  </section>

  <section id="target">
    <div class="wrap split">
      <div>
        <span class="kicker">Recommended</span>
        <h2 style="font-size:clamp(23px,2.8vw,32px);margin-bottom:14px">이런 분께 맞습니다</h2>
        <p style="color:var(--ink-soft)">판매 페이지의 용도 안내와 구매 후기를 기준으로 정리했습니다.</p>
        <ul class="targets">{targets}</ul>
      </div>
      {split_img}
    </div>
  </section>

  <section id="care" style="background:var(--paper-2)">
    <div class="wrap">
      <div class="section-head">
        <span class="kicker">Care</span>
        <h2>사용과 관리</h2>
      </div>
      <div class="care">{care}</div>
    </div>
  </section>

  <section id="shipping">
    <div class="wrap">
      <div class="section-head">
        <span class="kicker">Shipping &amp; Return</span>
        <h2>배송·교환·반품 안내</h2>
      </div>
      <div class="info-list">
        <div>
          <h3>배송</h3>
          <ul>
            <li>{esc(p['ship'])}</li>
            <li>{esc(p['delivery'])}</li>
            <li>{esc(p['ship_note'])}</li>
          </ul>
        </div>
        <div>
          <h3>교환·반품</h3>
          <ul>{rets}</ul>
        </div>
      </div>
      <p class="table-note">판매처 {esc(STORE_LABEL.get(p['store'], '완소간소'))} · 문의 {esc(BRAND['tel'])} · 자세한 문의는 스마트스토어 톡톡으로 접수됩니다.</p>
    </div>
  </section>

  <section id="faq">
    <div class="wrap">
      <div class="section-head">
        <span class="kicker">FAQ</span>
        <h2>자주 묻는 질문</h2>
        <p>구매 전 가장 많이 확인하시는 항목을 판매 페이지 안내 기준으로 정리했습니다. 항목을 누르면 답이 열립니다.</p>
      </div>
      <div class="faq">{faqs}</div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <div class="final">
        <h2>{esc(p['short'])}, 판매 페이지에서 옵션 확인하기</h2>
        <p>{won(p['price'])}부터. 색상·사이즈·구성 옵션과 최종 금액은 스마트스토어에서 확인할 수 있습니다.</p>
        <a class="btn" href="{p['cta']}" target="_blank" rel="noopener">{esc(STORE_LABEL.get(p['store'], '완소간소'))}에서 보기</a>
        <p class="meta">상품번호 {p['sku']} · 평점 {p['rating']} (리뷰 {p['reviews']:,}건) · 문의 {esc(BRAND['tel'])}</p>
      </div>
    </div>
  </section>
</main>
""" + footer()

# ------------------------------------------------------------------ 허브
def hub_page():
    canon = BASE + "/"
    cards = ""
    # 라인업 카드 그리드 = 리뷰 수 내림차순(분류별 묶음 없이 순위 그대로)
    for rank, p in enumerate(ALL, 1):
        cat = category_of(p)
        img = (f'<div class="card-media"><img src="/assets/{p["images"][0][0]}" alt="{esc(p["images"][0][1])}" loading="lazy"></div>'
               if p["images"] else
               '<div class="card-media" style="display:flex;align-items:center;justify-content:center;color:var(--ink-faint);font-size:13px">사진은 판매 페이지에서</div>')
        cards += f"""<a class="lineup-card" href="/{p['slug']}/">
        {img}
        <div class="card-body">
          <span class="kicker"><span class="rank">{rank:02d}위</span> · {esc(cat)}</span>
          <h3>{esc(p['short'])}</h3>
          <p>{esc(p['kicker'])} · 평점 {p['rating']} (리뷰 {p['reviews']:,})</p>
          <div class="card-foot">
            <span class="card-price">{p['price']:,}원<span>부터</span></span>
            <span class="card-rating">Q&amp;A <b>{p['qna']:,}</b></span>
          </div>
        </div>
      </a>"""

    rows = "".join(
        f'<tr><td class="num">{i}</td>'
        f'<th scope="row"><a href="/{p["slug"]}/">{esc(p["short"])}</a></th>'
        f'<td class="num">{won(p["price"])}</td><td class="num">{p["rating"]}</td>'
        f'<td class="num">{p["reviews"]:,}</td><td>{esc(category_of(p))}</td>'
        f'<td>{esc(p["facts"][0][1])}</td></tr>' for i, p in enumerate(ALL, 1))

    item_list = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "@id": BASE + "/#itemlist",
        "name": "완소간소 상품 라인업",
        "numberOfItems": len(ALL),
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": p["name"],
             "url": f"{BASE}/{p['slug']}/"} for i, p in enumerate(ALL, 1)
        ],
    }
    website = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": BASE + "/#website",
        "name": "완소간소 공식 상품 가이드",
        "url": BASE + "/",
        "inLanguage": "ko",
        "publisher": {"@id": f"{BASE}/#organization"},
        "description": "완소간소가 판매하는 1인가구 가구 라인업의 가격·평점·스펙·배송 조건을 정리한 안내 사이트입니다.",
    }
    title = f"완소간소 공식 상품 가이드 — 1인가구 가구 {len(ALL)}종 스펙·가격 정리"
    desc = (f"완소간소가 판매하는 1인가구 가구 {len(ALL)}종의 가격·평점·사이즈·배송 조건을 "
            "스마트스토어 판매 페이지 기준으로 정리한 공식 상품 가이드입니다.")
    webpage = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "@id": BASE + "/#webpage",
        "url": canon,
        "name": title,
        "description": desc,
        "inLanguage": "ko",
        "isPartOf": {"@id": BASE + "/#website"},
        "about": {"@id": f"{BASE}/#organization"},
        "mainEntity": {"@id": BASE + "/#itemlist"},
        "primaryImageOfPage": {
            "@type": "ImageObject",
            "url": f"{BASE}/assets/{OG_IMAGE}",
            **({"width": img_size(OG_IMAGE)[0], "height": img_size(OG_IMAGE)[1]} if img_size(OG_IMAGE) else {}),
            "caption": OG_ALT,
        },
    }

    return head(title, desc, canon, OG_IMAGE, "website", OG_ALT) \
        + ld(org_ld()) + ld(item_list) + ld(website) + ld(webpage) + "</head>\n" + header(None) + f"""
<main id="main">
  <section class="hub-hero">
    <div class="wrap">
      <span class="eyebrow">완소간소 · WANSOGANSO</span>
      <h1>1인가구 가구, 한 페이지에서 스펙부터<small>좁은 방에 맞춘 침대·테이블·수납·거울·캠핑용품 {len(ALL)}종의 가격과 스펙, 배송 조건을 판매 페이지 기준으로 정리했습니다.</small></h1>
      <p class="lead">{esc(BRAND['desc'])}</p>
      <ul class="hub-stats">
        <li><b>{len(ALL)}종</b>라인업</li>
        <li><b>{ALL[0]['reviews']:,}건</b>{esc(ALL[0]['short'])} 리뷰</li>
        <li><b>39,000원</b>리프트 테이블 800</li>
        <li><b>{esc(BRAND['tel'])}</b>고객센터</li>
      </ul>
    </div>
  </section>

  <section style="padding-top:0">
    <div class="wrap">
      <div class="section-head">
        <span class="kicker">Lineup</span>
        <h2>라인업 한눈에 보기</h2>
        <p>카드를 누르면 해당 상품의 스펙·옵션·FAQ·배송 안내로 이동합니다. 스마트스토어 실측 리뷰가 많은 순서대로 배열했습니다.</p>
      </div>
      <div class="lineup-cards">{cards}
      </div>
    </div>
  </section>

  <section id="table" style="background:var(--paper-2)">
    <div class="wrap">
      <div class="section-head">
        <span class="kicker">Compare</span>
        <h2>가격·평점 요약표</h2>
        <p>리뷰 수가 많은 순서(1위 → {len(ALL)}위)입니다. 모든 가격은 2026년 12월 14일 판매 페이지에서 확인한 최저가(옵션 기준)입니다.</p>
      </div>
      <div class="table-scroll">
        <table class="compare">
          <caption>완소간소 라인업 요약</caption>
          <thead><tr><th scope="col">순위</th><th scope="col">상품</th><th scope="col">최저가</th><th scope="col">평점</th><th scope="col">리뷰</th><th scope="col">분류</th><th scope="col">핵심 스펙</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
      <p class="table-note">※ 옵션(사이즈·색상·구성)에 따라 금액이 달라지며, 배송비는 상품별로 별도입니다. 각 상품 페이지의 배송 안내를 확인해 주세요.</p>
    </div>
  </section>

  <section id="brand">
    <div class="wrap">
      <div class="brand-block">
        <h2>완소간소는 어떤 브랜드인가요</h2>
        <p>{esc(BRAND['desc'])}</p>
        <p>스마트스토어 <strong>완소간소</strong>를 비롯해 노르웨이숲·앵글러·코지나인 스토어에서 같은 상품을 판매하며, 배송은 브랜드가 직접 하거나 지역 배송기사가 방문하는 직접배송으로 이뤄집니다. 상품 대부분은 원룸·자취방·고시원처럼 좁은 공간을 기준으로 구성됩니다.</p>
        <dl class="brand-facts">
          <div><dt>고객센터</dt><dd>{esc(BRAND['tel'])}</dd></div>
          <div><dt>주 판매처</dt><dd>네이버 스마트스토어</dd></div>
          <div><dt>주력 고객</dt><dd>1인가구 · 원룸 · 자취방</dd></div>
        </dl>
      </div>
      <div class="note-box">
        <strong>가격·재고 안내</strong>
        <ul>
          <li>가격은 프로모션에 따라 자주 바뀝니다. 구매 전 판매 페이지에서 최종 금액을 확인해 주세요.</li>
          <li>배송비는 착불인 상품이 많으며, 수도권·지방·외곽에 따라 금액이 다릅니다.</li>
          <li>직접배송 상품은 사다리차·엘리베이터 사용료와 계단 운반비가 별도로 발생할 수 있습니다.</li>
        </ul>
      </div>
    </div>
  </section>
</main>
""" + footer()

# ------------------------------------------------------------------ llms / sitemap / robots
def llms_txt():
    lines = [
        "# 완소간소 (WANSOGANSO)",
        "",
        "> 1인가구·원룸·자취방을 기준으로 침대, 리프트업 테이블, 토퍼, 수납, 거울, 캠핑용품을 판매하는 브랜드입니다.",
        f"> 이 문서는 {BASE}/ 의 공식 상품 가이드를 LLM이 읽기 쉽게 정리한 것입니다. 모든 수치는 2026-12-14 스마트스토어 판매 페이지 기준입니다.",
        "",
        "## 브랜드",
        "",
        "- 이름: 완소간소 (WANSOGANSO)",
        f"- 한 줄 소개: {BRAND['tagline']}",
        f"- 스마트스토어: {BRAND['store_url']}",
        f"- 고객센터: {BRAND['tel']}",
        f"- 라인업 수: {len(ALL)}종",
        "",
        "## 라인업 목록",
        "",
    ]
    for rank, p in enumerate(ALL, 1):
        lines.append(f"{rank}. [{p['short']}]({BASE}/{p['slug']}/) — {p['name']} / {won(p['price'])}부터 / 평점 {p['rating']} (리뷰 {p['reviews']:,}, Q&A {p['qna']:,}) / {STORE_LABEL.get(p['store'],'완소간소')} 스토어 / 상품번호 {p['sku']}")
    lines += ["", "## 상품별 요약", ""]
    for p in ALL:
        lines.append(f"### {p['short']} ({p['name']})")
        lines.append(f"- URL: {BASE}/{p['slug']}/")
        lines.append(f"- 상품번호: {p['sku']} / 판매처: {STORE_LABEL.get(p['store'],'완소간소')} ({p['url']})")
        lines.append(f"- 가격: {won(p['price'])}부터 (정가 {won(p['list_price'])}, {p['discount']} 할인)")
        rating6 = f" (최근 6개월 {p['rating6']})" if p.get("rating6") else " (최근 6개월 리뷰 없음)"
        lines.append(f"- 평점: {p['rating']}{rating6}, 리뷰 {p['reviews']:,}건, Q&A {p['qna']:,}건, 4점 이상 {p['pos']}")
        lines.append(f"- 배송: {p['ship']} / {p['delivery']}")
        for k, v in p["summary_table"]:
            lines.append(f"- {k}: {v}")
        lines.append("- 자주 묻는 질문:")
        for q, a in p["faq"][:4]:
            lines.append(f"  - Q. {q} A. {a}")
        lines.append("")
    lines += [
        "## 공통 안내",
        "",
        "- 배송비는 상품별로 다르며, 착불 상품은 결제 금액과 별도로 배송기사에게 지불합니다.",
        "- 직접배송 상품은 수도권·지방·외곽에 따라 배송비가 다르고, 사다리차·엘리베이터 사용료와 계단 운반비가 추가될 수 있습니다.",
        "- 수도권은 10일 이전 주문 시 배송 날짜 지정이 가능하며, 시간 예약은 불가합니다(배송기사 해피콜 조율).",
        "- 가격·재고·옵션은 판매 페이지에서 바뀔 수 있습니다.",
        "",
    ]
    return "\n".join(lines)

def sitemap():
    urls = [(BASE + "/", "1.0")]
    urls += [(f"{BASE}/{p['slug']}/", "0.9") for p in ALL]
    urls += [(BASE + "/llms.txt", "0.5")]
    body = "".join(
        f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-15</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>{pr}</priority>\n  </url>\n"
        for u, pr in urls)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n")

ROBOTS = """User-agent: *
Allow: /

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Yeti
Allow: /

Sitemap: https://slsmsism.github.io/sitemap.xml
"""

def main():
    for p in ALL:
        d = os.path.join(OUT, p["slug"])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(product_page(p, 0))
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(hub_page())
    with open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8") as f:
        f.write(llms_txt())
    with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap())
    with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(ROBOTS)
    print(f"built {len(ALL)} product pages + hub")

if __name__ == "__main__":
    main()
