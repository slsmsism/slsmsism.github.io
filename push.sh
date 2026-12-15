#!/usr/bin/env bash
# slsmsism.github.io 배포 스크립트.
# GitHub Pages 소스 브랜치가 preview에 연결되어 있어 main·preview 두 브랜치에 모두 밀어야 실서버에 반영된다.
set -euo pipefail
cd "$(dirname "$0")"

git branch -M main
git push -u origin main
# 같은 트리를 preview에도 올린다(Pages 소스 브랜치). main과 항상 같은 커밋을 가리키게 유지.
git push origin main:preview

echo "pushed main + preview. Pages 상태:"
gh api repos/slsmsism/slsmsism.github.io/pages --jq '.status, .html_url' 2>/dev/null || true
for u in / /liftup-table/ /single-bed/ /llms.txt /sitemap.xml /robots.txt; do
  code=$(curl -s -o /dev/null -w '%{http_code}' "https://slsmsism.github.io${u}")
  echo "$code  https://slsmsism.github.io${u}"
done
