# 06-18 frozen-art source and visual audit

- Source PDF: `책_투자자산운용사_p1195.pdf` (SHA-256 `b383ed7cb1ab8347c785b1d2a981b24c0b1ad200bb95c21cf32b542e11459bcd`).
- Printed pages: 356–357; physical pages: 1004–1005.
- Source page scans and SHA-256 are recorded in webtoon_review.json.
- All current PNG, exported JPG, and 390px preview hashes are bound per cut.
- Review is post-hoc; it does not claim preproduction approval.

- `06-18-001` ? printed p.356 / p1195 PDF physical p.1004; claims: 기초자산의 변동성; 과거변동성: 과거 관측자료로 측정; 내재변동성: 현재 옵션가격에서 모형으로 역산
- `06-18-002` ? printed p.356 / p1195 PDF physical p.1004; claims: 가격에서σ를 거꾸로; 다른 입력·모형을 정함; 현재 옵션가격 → 내재변동성σ_IV; 미래 실현값을 미리 아는 뜻 아님
- `06-18-003` ? printed p.356 / p1195 PDF physical p.1004; claims: 그래프의 가로축부터; 가로: K/S / 세로: 내재변동성σ_IV; 콜 기준: K/S<1 내가격 / =1 등가격 / >1 외가격; 같은 기초자산·만기 비교
- `06-18-004` ? printed p.357 / p1195 PDF physical p.1005; claims: 교재 스마일 개념도; 교재 개념도: 변동성 스마일; 가로K/S / 세로σ_IV; 등가격 부근 낮음·양끝 높음
- `06-18-005` ? printed p.356 / p1195 PDF physical p.1004; claims: 교재 스머크 개념도; 교재 개념도: 변동성 스머크; 콜 기준·가로K/S / 세로σ_IV; 이 교재 예시의 방향
- `06-18-006` ? printed p.356 / p1195 PDF physical p.1004; claims: 같은 축에서 모양 비교; 스마일: 가운데 낮고 양쪽 높음; 스머크/스큐: 한쪽으로 비대칭; 기울기는 주가 상승 전망 확률 아님
- `06-18-007` ? printed p.356 / p1195 PDF physical p.1004; claims: 교재 역사 설명의 범위; 교재의 역사적 맥락: 1987년 전후; 실제 형태는 시장·만기·시점에 따라 다름; 다른 시장에서는 기울기 방향도 달라질 수 있음
- `06-18-008` ? printed p.356 / p1195 PDF physical p.1004; claims: 입력의 의미와 민감도; 모형·추정·관측을 구별; 교재 개념도는 실제 IV 수치가 아님; 다음: 옵션의 민감도 지표

## Release blockers

Visible source-reference wording is retained in the following frozen PNGs: `06-18-005`, `06-18-007`. These cuts remain pending under the no-new-art constraint.
