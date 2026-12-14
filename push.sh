#!/usr/bin/env bash
# slsmsism.github.io 저장소가 준비된 뒤 실행하는 배포 스크립트.
# 저장소가 아직 없으면 1) 이미 빈 저장소 slsmsism/slsmsism 이 있으므로 이름 변경:
#    gh api -X PATCH repos/slsmsism/slsmsism -f name=slsmsism.github.io
# 2) 새로 만드는 경우:
#    gh repo create slsmsism/slsmsism.github.io --public --description "완소간소 공식 상품 가이드"
# 그다음 이 스크립트를 실행한다.
set -euo pipefail
cd "$(dirname "$0")"

git branch -M main
git push -u origin main

# GitHub Pages 활성화 (main 브랜치 루트). 이미 켜져 있으면 409가 날 수 있다.
gh api -X POST repos/slsmsism/slsmsism.github.io/pages \
  -f 'source[branch]=main' -f 'source[path]=/' >/dev/null 2>&1 || \
gh api -X PUT repos/slsmsism/slsmsism.github.io/pages \
  -f 'source[branch]=main' -f 'source[path]=/' >/dev/null 2>&1 || true

gh api -X PUT repos/slsmsism/slsmsism.github.io/pages -F https_enforced=true >/dev/null 2>&1 || true

echo "pushed. Pages 상태:"
gh api repos/slsmsism/slsmsism.github.io/pages --jq '.status, .html_url' 2>/dev/null || true
for u in / /liftup-table/ /single-bed/ /llms.txt /sitemap.xml /robots.txt; do
  code=$(curl -s -o /dev/null -w '%{http_code}' "https://slsmsism.github.io${u}")
  echo "$code  https://slsmsism.github.io${u}"
done
