# 완소간소 공식 상품 가이드 (slsmsism.github.io)

완소간소(WANSOGANSO)가 판매하는 1인가구·원룸 가구 라인업을 AI 검색·쇼핑 추천(Generative Engine
Optimization)에 맞춰 정리한 정적 사이트입니다.

- 공개 주소(예정): https://slsmsism.github.io/
- 호스팅: GitHub Pages (`main` 브랜치 루트, legacy build, HTTPS 강제)
- 스마트스토어: https://smartstore.naver.com/slsmsism

## 구성

| 경로 | 역할 |
| --- | --- |
| `/index.html` | 허브 — 브랜드 소개, 25개 라인업 카드(리뷰 많은 순), 가격·평점 요약표, `Organization`+`ItemList`+`WebSite`+`WebPage` JSON-LD |
| `/<slug>/index.html` | 상품별 GEO 페이지 — `Product`+`FAQPage`+`BreadcrumbList` JSON-LD, 히어로·한눈에 보기·특징·스펙표·옵션표·추천 대상·관리·배송·FAQ·CTA |
| `/assets/site.css` | 공통 디자인 시스템(노르웨이숲 GEO 사이트와 동일) |
| `/assets/*.jpg` | 각 상품 대표 이미지(스마트스토어 판매 페이지 이미지) |
| `/llms.txt` | 25개 라인업의 가격·평점·스펙·배송·FAQ 요약(LLM용) |
| `/sitemap.xml` | 허브 + 25개 상품 + llms.txt |
| `/robots.txt` | AI 봇(GPTBot·OAI-SearchBot·ChatGPT-User·PerplexityBot·ClaudeBot·Google-Extended·Yeti) Allow |

## 상품 슬러그

| slug | 상품 | 상품번호 | 판매 스토어 |
| --- | --- | --- | --- |
| liftup-table | 원목 타원형 템바보드 리프트업 테이블 800 | 5226121962 | 노르웨이숲 |
| single-bed | 미니 원룸 싱글 침대 일체형 2단 서랍형 | 3588096392 | 완소간소 |
| topper | 3단 접이식 토퍼 매트리스 멀티싱글 | 3655991672 | 완소간소 |
| stool | 원형 화장대 의자 원목 패브릭 수납 스툴 | 4763529508 | 완소간소 |
| double-bed | 수납 LED 더블 침대 프레임 D | 4861150291 | 완소간소 |
| bonnell-mattress | 본넬 스프링 매트리스 21cm | 8268624741 | 완소간소 |
| lift-table | 거실 리프트 테이블 800 (앵글러) | 5261937921 | 앵글러 |
| hanger | 수납장 위 철제 무타공 행거 | 5240282345 | 앵글러 |
| fire-pit | 사각 캠핑 화로대 + 오덕 | 8657906564 | 앵글러 |
| octagon-fire-pit | 팔각 캠핑 화로대(불멍용) | 8606667442 | 앵글러 |
| folding-fire-pit | 접이식 캠핑 화로대 대형 27cm | 5081237660 | 앵글러 |
| dressroom | 철제 드레스룸 1단 옷장 800 | 4890146465 | 앵글러 |
| wall-mirror | 팔각 골드 벽걸이 거울 600×900 | 4873764495 | 앵글러 |
| roll-bed | 소나무 원목 롤베드 깔판 미니싱글 | 5223040193 | 코지나인 |
| mirror-700 | 대형 와이드 인테리어 전신거울 700 | 5579082434 | 코지나인 |
| leg-pillow | 다리올리고자기 다리 베개 | 5150047085 | 코지나인 |
| midcentury-mirror | 이동식 스틸 아치형 전신거울 | 5624099823 | 코지나인 |
| latex-pillow | 천연라텍스 경추 베개 | 5767920015 | 코지나인 |
| plastic-pallet | 플라스틱 매트리스 깔판 받침대 | 11586165620 | 루덴스퍼니 |
| body-pillow | 임산부 U자 바디필로우 | 13531666248 | 루덴스퍼니 |
| recycling-bin | 가정용 이동식 분리수거함 | 6014503868 | 이지하우스 |
| keycase | 버거키 자동차 스마트키 케이스 | 5723501333 | 완소간소 |
| fireplace-console | 인테리어 벽난로 콘솔 장식장 LED조명 800 | 6041579356 | 완소간소샵 |
| bench-storage | 낮은 벤치 수납 의자 수납장 | 6819059621 | 완소간소샵 |
| wardrobe | 노블 장롱 옷장·이불장·수납장 세트 10자 3000 | 7057553473 | 완소간소샵 |

## 빌드

```bash
cd work/geo_wanso_site
python3 build.py     # index.html + 25개 상품 페이지 + llms.txt + sitemap.xml + robots.txt 생성
```

- 데이터: `data.py`(1~6번), `data2.py`(7~15번), `data3.py`(16~21번), `data4.py`(22~25번)
- 정렬: `build.py`가 `review_count()`로 리뷰 수를 숫자로 파싱해 **내림차순**으로 ALL을 만든다. 허브 카드·요약표·상단 네비·라인업 스트립·푸터·llms.txt·sitemap.xml·ItemList가 모두 이 순서를 따른다.
- 검증: 생성된 모든 `ld+json` 블록을 `json.loads`로 파싱해 문법 확인

## 데이터 출처·원칙

- 가격·정가·할인율·평점(최근 6개월 포함)·리뷰 수·Q&A 수·4점 이상 비율·옵션·배송비·교환·반품:
  **2026-12-14 네이버 스마트스토어 상품 페이지**에서 직접 확인한 값.
- 판매 페이지에 숫자로 없는 값(상승 높이, 내부 치수, 일부 무게·높이)은 추정하지 않고
  "판매 페이지에 숫자로 표기되어 있지 않음"으로 적었습니다.
- 대표 이미지는 각 판매 페이지 이미지를 사용했습니다. 일부 상품(dressroom·folding-fire-pit 등)은
  대표 이미지 URL을 아직 확보하지 못해 사진 없이 텍스트 히어로로 두었습니다.
- 허브의 대표 이미지(`og:image`·`twitter:image`·`Organization.logo`·`WebPage.primaryImageOfPage`)는
  리뷰 1위 상품의 첫 번째 판매 이미지(`assets/topper_main.jpg`, 3단 접이식 토퍼 매트리스)입니다.
  `build.py`의 `OG_IMAGE = ALL[0]["images"][0][0]`로 정의해, 순위가 바뀌면 1위 상품 사진으로 자동으로 따라갑니다.
- wall-mirror는 2026-12-14에 잘못 연결돼 있던 이미지(roll_bed_main.png)를 판매 페이지 대표 이미지로
  교체했습니다(`assets/wall_mirror_main.jpg`, `assets/wall_mirror_02.jpg`).

## 수정 시

가격·평점·리뷰가 바뀌면 해당 상품의 데이터 항목을 고치고 `python3 build.py`로 재생성한 뒤
`main`에 푸시하면 1분 내 재게시됩니다. 새 상품은 데이터 dict 하나를 추가하면
허브 카드·요약표·llms.txt·sitemap이 자동으로 함께 갱신됩니다.
