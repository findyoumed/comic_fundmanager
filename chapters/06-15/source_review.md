# 06-15 frozen-art source and visual audit

- Source PDF: `책_투자자산운용사_p1195.pdf` (SHA-256 `b383ed7cb1ab8347c785b1d2a981b24c0b1ad200bb95c21cf32b542e11459bcd`).
- Printed pages: 349–350; physical pages: 997–998.
- Source page scans and SHA-256 are recorded in webtoon_review.json.
- All current PNG, exported JPG, and 390px preview hashes are bound per cut.
- Review is post-hoc; it does not claim preproduction approval.

- `06-15-001` ? printed p.349 / p1195 PDF physical p.997; claims: 포트폴리오보험의 의미; 만기 자산가치=max(S_T,K); Floor: 모형상 만기 하한K; 프리미엄·초기비용 차감 후 순수익과 구별
- `06-15-002` ? printed p.349 / p1195 PDF physical p.997; claims: 보호적 풋; 보호적 풋: 현물+풋 매수; S_T+max(K−S_T,0)=max(S_T,K); 풋 프리미엄 비용 고려
- `06-15-003` ? printed p.349 / p1195 PDF physical p.997; claims: 채권과 콜로 만드는 구조; 이자추출전략: 채권+콜 매수; 현재 채권가치B=PV(K); 만기: K+max(S_T−K,0)=max(S_T,K)
- `06-15-004` ? printed p.349 / p1195 PDF physical p.997; claims: 구조 비유의 범위; 교재의 구조 비유; 상품 조건과 신용위험은 별도; 모든 ELS·전환사채의 원금 보장 뜻 아님
- `06-15-005` ? printed p.349 / p1195 PDF physical p.997; claims: 동적으로 비중 조절; 상승: 주식비중↑ / 채권비중↓; 하락: 주식비중↓ / 채권비중↑; 현물 비중합: w_S+w_B=1
- `06-15-006` ? printed p.349 / p1195 PDF physical p.997; claims: 프리미엄이 없다고 비용도 없을까; 별도 옵션 프리미엄과 전체 비용은 다름; 반복 재조정·거래비용·유동성; 공짜 보험이 아님
- `06-15-007` ? printed p.349 / p1195 PDF physical p.997; claims: 동적 헤징의 선물 사용; 주식 보유+선물 매도; 동일 기초자산·수량·만기 등 조건 확인; 증거금·일일정산·롤 위험은 별도
- `06-15-008` ? printed p.349 / p1195 PDF physical p.997; claims: 교재60·40 예제 읽기; 교재 예제: 채권60%+주식40%; 모형적 변환: 주식100%+선물매도 명목60%; 순 주식방향 노출: 100−60=40; 현물 자금배분과 선물 명목노출을 구별
- `06-15-009` ? printed p.349 / p1195 PDF physical p.997; claims: 모형과 실행의 차이; 가격 점프·재조정 간격·실행 위험; 하한은 조건부 모형 결과; 다음: 이항모형

## Release blockers

Visible source-reference wording is retained in the following frozen PNGs: `06-15-004`, `06-15-007`. These cuts remain pending under the no-new-art constraint.
