# 06-19 frozen-art source and visual audit

- Source PDF: `책_투자자산운용사_p1195.pdf` (SHA-256 `b383ed7cb1ab8347c785b1d2a981b24c0b1ad200bb95c21cf32b542e11459bcd`).
- Printed pages: 358–362; physical pages: 1006–1010.
- Source page scans and SHA-256 are recorded in webtoon_review.json.
- All current PNG, exported JPG, and 390px preview hashes are bound per cut.
- Review is post-hoc; it does not claim preproduction approval.

- `06-19-001` ? printed p.358 / p1195 PDF physical p.1006; claims: 옵션의 민감도 지표; 델타: 기초가격; 감마: 델타의 변화; 베가: 변동성 / 세타: 경과시간 / 로우: 금리
- `06-19-002` ? printed p.358 / p1195 PDF physical p.1006; claims: 델타의 뜻과 부호; Δ=∂V/∂S; 기본 콜매수: 0~+1 / 풋매수: −1~0; 매도 포지션은 부호 반대
- `06-19-003` ? printed p.358 / p1195 PDF physical p.1006; claims: 구간 변화율 예제; 예시 조건: S 100→110 / V 10→13; ΔV/ΔS=(13−10)/(110−100)=0.3; 구간 평균 변화율과 한 점의 미분값은 구별
- `06-19-004` ? printed p.358 / p1195 PDF physical p.1006; claims: ATM의0.5는 근사; 콜ATM: 약+0.5라는 학습 근사; 풋ATM: 약−0.5라는 학습 근사; 정확한 값은 모형·다른 조건 확인
- `06-19-005` ? printed p.359 / p1195 PDF physical p.1007; claims: 감마는 델타의 변화; Γ=∂Δ/∂S=∂²V/∂S²; 단순 옵션매수의 기본모형: Γ>0; 큰 가격변화에서 델타가 고정되지 않음
- `06-19-006` ? printed p.359 / p1195 PDF physical p.1007; claims: 감마와 만기 부근; 감마 개념도: 가로S / 세로Γ; 등가격 부근의 민감도 집중; 모든 위치의 감마가 함께 커지는 뜻 아님
- `06-19-007` ? printed p.359 / p1195 PDF physical p.1007; claims: 베가는 변동성 민감도; Vega=∂V/∂σ; 기본 단순옵션매수: 콜·풋 모두 양수; 다른 입력을 고정한 모형 민감도
- `06-19-008` ? printed p.360 / p1195 PDF physical p.1008; claims: 세타와 경과시간; Θ=∂V/∂t / t는 경과시간; 매수 Θ: 통상 음수·조건별 예외 존재; Γ와|Θ|가 항상 비례한다는 뜻 아님
- `06-19-009` ? printed p.360 / p1195 PDF physical p.1008; claims: 로우와 금리; Rho=∂V/∂r; 기본 콜매수: + / 풋매수: −; 매도는 각 민감도 부호 반대
- `06-19-010` ? printed p.362 / p1195 PDF physical p.1010; claims: 포지션 델타 합산; 교재 예제: 같은 기초자산·같은 단위; 콜Δ+0.6×2 / 풋Δ−0.4×1; 합계=2×0.6−0.4=+0.8; 실제 계약은 승수·단위 확인
- `06-19-011` ? printed p.360 / p1195 PDF physical p.1008; claims: 스트래들의 근사 중립; 롱 스트래들: Γ+ / Vega+ / Θ통상−; 숏 스트래들: 위 부호 반대; 델타는 각 다리 합 / 항상 정확히0 아님
- `06-19-012` ? printed p.360 / p1195 PDF physical p.1008; claims: 강세 콜 스프레드의 위치; 교재 구조: C(80) 매수+C(90) 매도; 다른 조건을 맞춘 교재 비교; S80부근: Γ+ / Θ− / Vega+; S90부근: Γ− / Θ+ / Vega−
- `06-19-013` ? printed p.358 / p1195 PDF physical p.1006; claims: 델타 중립과 남는 위험; Δc>0·동일 단위 모형; 주식1+콜(1/Δc)매도 → 국소 델타0; 감마·변동성·시간·실행 위험은 별도
- `06-19-014` ? printed p.358 / p1195 PDF physical p.1006; claims: 수익을 보장하는 숫자는 아냐; 입력·단위·포지션 부호 확인; 국소 근사와 실제 손익을 구별; 다음 장: 투자운용결과분석

## Release blocker

Visible source-reference wording is retained in frozen cut `06-19-011`. This cut remains pending under the no-new-art constraint.
