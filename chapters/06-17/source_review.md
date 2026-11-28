# 06-17 frozen-art source and visual audit

- Source PDF: `책_투자자산운용사_p1195.pdf` (SHA-256 `b383ed7cb1ab8347c785b1d2a981b24c0b1ad200bb95c21cf32b542e11459bcd`).
- Printed pages: 354–355; physical pages: 1002–1003.
- Source page scans and SHA-256 are recorded in webtoon_review.json.
- All current PNG, exported JPG, and 390px preview hashes are bound per cut.
- Review is post-hoc; it does not claim preproduction approval.

- `06-17-001` ? printed p.354 / p1195 PDF physical p.1002; claims: 블랙-숄즈모형; 입력: 현재S / 행사가K / 무위험금리r / 변동성σ / 잔존만기τ; τ=T−t
- `06-17-002` ? printed p.354 / p1195 PDF physical p.1002; claims: 적용하는 모형의 조건; 유럽형·무배당 기본모형; 같은 조건·일관된 할인; 실제 시장가격의 무조건적 보장 아님
- `06-17-003` ? printed p.354 / p1195 PDF physical p.1002; claims: 콜 가격식의 두 부분; c=S·N(d1)−B·N(d2); B=PV(K); 만기에서 B→K
- `06-17-004` ? printed p.354 / p1195 PDF physical p.1002; claims: N(d1)의 역할; N: 표준정규 누적분포함수; 무배당 콜 델타 Δc=N(d1); 기초자산 가격의 작은 변화에 대한 민감도
- `06-17-005` ? printed p.354 / p1195 PDF physical p.1002; claims: N(d2)는 델타가 아니야; N(d2): 모형의 위험중립 만기 내가격확률 관련; N(d1)과 역할 구별; 실제 전망·수익 보장과 구별
- `06-17-006` ? printed p.354 / p1195 PDF physical p.1002; claims: 풋 가격은 패리티로도; c+B=p+S; p=c+B−S; 풋을 계산하는 경로 중 하나
- `06-17-007` ? printed p.354 / p1195 PDF physical p.1002; claims: 풋 델타의 음수 부호; Δp=N(d1)−1=−N(−d1); 풋 델타≤0; 델타와 절댓값을 구별
- `06-17-008` ? printed p.354 / p1195 PDF physical p.1002; claims: 교재 예제: +0.70이면; 교재 예제: Δc=+0.70; Δp=0.70−1=−0.30; 0.70+|−0.30|=1
- `06-17-009` ? printed p.354 / p1195 PDF physical p.1002; claims: 항상 같은 항등식일까; Δc+|Δp|=1; 동일 기초자산·행사가·만기 / 무배당 기본모형; 매수 옵션과 매도 포지션의 부호도 구별
- `06-17-010` ? printed p.354 / p1195 PDF physical p.1002; claims: 다음은 변동성 입력; 현재가격S·잔존만기τ 확인; 모형가격·민감도·위험중립확률 구별; 다음: 기초자산의 변동성
