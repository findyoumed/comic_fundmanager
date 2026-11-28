# Chapter 7 Topic 07 — Information Ratio, Sortino, and RAROC

Source basis: printed pp.386–388, scan pages 1034–1036. Topic 08 begins on printed p.389 / scan page 1037.

Reader-facing dialogue is transcribed from the current masters. Speaker roles: beige blazer = older sister/teacher; orange hoodie = male student; teal overalls = girlfriend/learner when she speaks.

| Cut | Speaker | Exact visible dialogue | Visible study text / labels |
|---|---|---|---|
| 07-07-001 | Teacher | “정보비율은 기준보다 얻은 평균 성과를 그 초과수익의 변동성과 비교해.” | `a = Rₚ − Rᵦ`; `IR = mean(a) / sd(a)`; `sd(a): 추적오차 TE` |
| 07-07-002 | Girlfriend / learner | “여기 분모는 시장베타가 아니라 기준 대비 성과의 흔들림이네.” | `시장베타`; `평균 활성수익 / 추적오차`; `과거 비율만으로 미래 운용능력 확정 불가` |
| 07-07-003 | Teacher | “회귀알파를 잔차 표준편차로 나누는 평가비율과 정보비율은 식을 구분해서 읽자.” | `평가비율 = α / sd(ε)`; `IR의 TE와 회귀잔차 σ는 일반적으로 다를 수 있음`; `β = 1 등 필요한 조건 확인` |
| 07-07-004 | Teacher | “베타 노출 차이가 있으면 활성수익의 변동에 그 차이도 들어가.” | `Rₚ = α + βRᵦ + ε`; `Rₚ − Rᵦ = α + (β − 1)Rᵦ + ε`; factor blocks: `α`, `(β − 1)Rᵦ`, `ε` |
| 07-07-005 | Teacher | “제곱근 스케일링은 기간이 일치하고 가정도 같은 경우에만 적용돼. 기간과 가정이 달라지면 성립하지 않을 수 있어.” | `기간·단위·자기상관 등 가정 확인`; `연 IR ≈ 월 IR × √12` |
| 07-07-005 | Girlfriend / learner | “제곱근 12도 무조건 붙이는 값은 아니네.” | — |
| 07-07-006 | Teacher | “소티노는 목표보다 얼마나 더 벌었는지를 목표 미달의 하락편차로 나눠.” | `Sortino = (평균 Rₚ − MAR) / DD`; `MAR: 최소수용수익률`; `DD: 하락편차` |
| 07-07-007 | Girlfriend / learner | “분모의 기준과 관측수 규칙을 맞춰야 다른 자료와 비교할 수 있겠네.” | `dᵢ = min(0, Rᵢ − MAR)`; `DD = √(Σdᵢ²/(n−1))`; `n은 전체 관측수`; `기간·MAR·정규화 방식 통일` |
| 07-07-008 | Student | “소티노가 높으면 큰 손실 확률도 낮은 거야?” | `평균 수익과 하락편차가 함께 영향`; `높은 비율만으로 손실확률 보장 아님`; `DD = 0 → 정의·처리 기준 확인` |
| 07-07-008 | Teacher | “그렇진 않아. 평균 수익과 DD가 모두 비율에 영향을 줘.” | — |
| 07-07-008 | Girlfriend / learner | “높은 비율만으로 큰 손실 확률을 단정할 수 없고, DD=0일 땐 정의와 처리 기준부터 확인해야겠네.” | — |
| 07-07-009 | Teacher | “단순 RAROC 식은 참고하되 실제 기관의 자본 기준 정의와 구분하자.” | `RAROC = (평균 Rₚ − 평균 Rf) / VaR`; `VaR는 절대 최대손실 보장 아님`; `간단식` |
| 07-07-010 | Student | “A는 회귀알파와 잔차위험, B는 기준 초과수익과 추적오차를 쓴 계산이구나.” | `A: α 2% / 잔차 σ 8% = 0.25`; `B: 초과수익 6% / TE 4% = 1.50`; `다른 정의의 원시 수치를 직접 순위화하지 않기` |
| 07-07-011 | Teacher | “이제 수익이 어떤 요인에서 나왔는지도 살펴보자.” | `다음: 성과요인 분석`; tabs: `분자 / 분모 / 조건` |

## Source boundaries

- Information Ratio uses average active return divided by tracking error. Appraisal Ratio uses regression alpha divided by residual standard deviation; do not equate the denominators unconditionally.
- Sortino uses mean return above MAR divided by downside deviation. The visible n−1 sample convention is retained; n is the total observation count. A high ratio does not guarantee a lower probability of a large loss.
- The simple RAROC formula is not presented as every institution’s capital definition. VaR is not an absolute maximum-loss cap.
- The A and B examples use different risk definitions and must not be ranked directly as though they shared one denominator.
