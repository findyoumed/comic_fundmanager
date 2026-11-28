# 06-16 frozen-art source and visual audit

- Source PDF: `책_투자자산운용사_p1195.pdf` (SHA-256 `b383ed7cb1ab8347c785b1d2a981b24c0b1ad200bb95c21cf32b542e11459bcd`).
- Printed pages: 351–353; physical pages: 999–1001.
- Source page scans and SHA-256 are recorded in webtoon_review.json.
- All current PNG, exported JPG, and 390px preview hashes are bound per cut.
- Review is post-hoc; it does not claim preproduction approval.

- `06-16-001` ? printed p.351 / p1195 PDF physical p.999; claims: 두 갈래로 보는 이항모형; 교재 예제: S0=1000 / K=1000; 1년 후: 상승1400 / 하락600; 한 기간 무위험수익률10%·무배당
- `06-16-002` ? printed p.351 / p1195 PDF physical p.999; claims: 콜의 만기 지급액; 상승: max(1400−1000,0)=400; 하락: max(600−1000,0)=0; 만기 지급액·프리미엄 차감 전
- `06-16-003` ? printed p.351 / p1195 PDF physical p.999; claims: 헤지비율 구하기; Δ=(400−0)/(1400−600)=0.5; 교재 헤지 구성: 콜1매도+주식Δ매수
- `06-16-004` ? printed p.351 / p1195 PDF physical p.999; claims: 두 상태의 합계를 같게; 상승: 0.5×1400−400=300; 하락: 0.5×600−0=300; 한 기간 두 상태 모형의 헤지
- `06-16-005` ? printed p.351 / p1195 PDF physical p.999; claims: 현재 비용과 만기 금액; 현재 헤지비용=0.5×1000−c=500−c; 만기 헤지가치=300; 500−c=300/1.1
- `06-16-006` ? printed p.351 / p1195 PDF physical p.999; claims: 현재 콜 가격227.27; c=500−300/1.1≈227.27; 할인을 생략해 얻은200을 현재가격으로 쓰지 않기; 교재 중간 설명의 시점 구분
- `06-16-007` ? printed p.352 / p1195 PDF physical p.1000; claims: 위험중립 확률 구하기; 1000=[1400q+600(1−q)]/1.1; q=0.625; 만화 기호q: 위험중립 상승 가중치
- `06-16-008` ? printed p.352 / p1195 PDF physical p.1000; claims: 두 방법이 같은 값으로; 위험중립 기대지급액=400×0.625=250; c=250/1.1≈227.27; 같은 모형·같은 할인 기준
- `06-16-009` ? printed p.352 / p1195 PDF physical p.1000; claims: 실제 상승 확률과 구별; 위험중립 확률은 모형의 가격 계산 가중치; 실제 전망 확률·수익 보장과 구별
- `06-16-010` ? printed p.352 / p1195 PDF physical p.1000; claims: 별도 예제의 헤지비율; 별도 교재 예제: S0=1000 / K=1000; 만기1300 또는800 / 콜 지급액300 또는0; Δ=(300−0)/(1300−800)=0.6
- `06-16-011` ? printed p.353 / p1195 PDF physical p.1001; claims: 다른 규모의 가격 예제; 별도 교재 예제: S0=100 / K=100; 만기120 또는80 / q=0.75 / r=10%; c=20×0.75/1.1=13.63636…; 반올림13.64 / 교재 근사 표기13.63
- `06-16-012` ? printed p.351 / p1195 PDF physical p.999; claims: 계산과 모형의 범위; 현재가격·만기지급액·확률의 의미 구별; 무차익·무배당·두 상태 등 모형 조건; 다음: 블랙-숄즈모형

## Release blockers

Visible source-reference wording is retained in the following frozen PNGs: `06-16-011`. These cuts remain pending under the no-new-art constraint.
