# 04-12 개념 해설

CPPI(고정비율 포트폴리오 보험)는 Floor와 포트폴리오 평가액의 차이인 Cushion에 Multiplier를 곱해 위험자산 Exposure를 정하는 전략이다.

- Cushion = 포트폴리오 평가액 − Floor의 현재가치
- 위험자산 Exposure = Cushion × Multiplier
- 채권투자액 = 전체 포트폴리오 금액 − 위험자산 Exposure

교재 예시는 최초 투자금액 100억 원, 만기 보장수준 85억 원, 무위험이자율 연 4%, 만기 1년, Multiplier 1을 사용한다. Floor의 현재가치는 85 ÷ (1+0.04) = 81.73억 원, Cushion은 100−81.73 = 18.27억 원, 위험자산 Exposure는 18.27×1 = 18.27억 원, 채권투자액은 81.73억 원이다. 이 수치는 교재의 계산 예시다.

CPPI는 OBPI보다 직관적인 공식을 사용하며 내재변동성 추정이 필요하지 않고 투자기간을 옵션 만기에 맞춰 미리 고정하지 않아도 된다는 장점이 있다. 각 시점 Floor는 만기 최소보장가치의 현재가치로서 무위험이자만큼 매일 증가하는 것으로 설명된다. 다만 잦은 자산배분 조정은 거래비용을 만들 수 있으며, 선물매도 동적헤징으로 이를 완화하려 할 때 롤오버·베이시스 위험이 생길 수 있다. 교재의 Floor 및 수익구조 관련 결론은 이론적 가정에 따른 것으로 실제 수익이나 원금 보장이 아니다.

## 출처

- 인쇄 p.226: CPPI의 단순성·유연성·공식 및 계산 예시
- 인쇄 p.227: Floor의 현재가치·이론적 속성·동적헤징과 위험
- PDF 물리 pp.1078–1079

## Source pagination note

Source pagination correction (2026-11-28): Older p1476 physical-page references in this document are historical; the active edition is the available p1195 PDF. Use ../../docs/CHAPTER_04_SOURCE_CROSSWALK.md for the verified printed-to-physical mapping.
