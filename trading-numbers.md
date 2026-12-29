# 봇이 쓰는 모든 숫자

11개 skill과 우리 봇에서 거래에 영향을 주는 숫자를 모았다. 웹 요청 간격 같은 기술적인 숫자는 뺐다.
그림: `trader-bot-numbers.excalidraw`. 확인한 날: 2026-12-29 (skill 코드, `trader/config.json`, `bot/`).

**모든 단계는 같은 모양이다: 앞에서 온 숫자 + setting → 오늘의 새 숫자**

- **Setting:** 우리가 바꾸기 전까지 매일 같다. 예: 첫 15분, 2R, $50
- **오늘의 숫자:** 매일, 종목마다 새로 만든다. 예: range high 728.92, entry 730.47

**어디에 있나**

- `config`: `config.json`에서 바꾼다
- `skill`: skill 코드의 기본값
- `bot`: 우리 봇의 코드
- `계산`: 다른 숫자에서 나온다

예는 모두 META, 2026년 12월 28일. 시간은 New York 시간.

## 1. 종목 찾기: trader-scanner

순서대로 거른다. 12월 28일: 약 5,900개 → strength pattern이 있는 181개 → 10개. 다음 단계로 가는 것은 종목 이름뿐이고, 가격은 가지 않는다.

| 숫자 | 값 | 뜻 | 이유 | 어디 |
|---|---|---|---|---|
| 최소 가격 | $5 | $5보다 싼 주식은 버린다. META 730.47은 통과, AMC 2.97은 버림 | 너무 싼 주식은 가격이 갑자기 튀기 쉽고, 사고팔 때 잃는 비율이 크다 | skill |
| 최소 거래량 | 1,000,000주 | 지난 거래일에 이보다 적게 거래된 주식은 버린다 | 거래가 적으면 원하는 가격에 바로 사고팔기 어렵다 | skill |
| 최소 가격 기록 | 30일 | 가격 기록이 30일보다 짧은 주식은 버린다 | 20일 평균 같은 pattern을 계산하려면 기록이 필요하다 | skill |
| 20-day breakout | 20일 | 마지막 close가 그 앞 20일의 모든 close보다 위 | 가격이 강하다 | skill |
| Bull flag | 10일, 10%, 5일, 5% | 10일 동안 10% 넘게 오르고, 그다음 5일은 5% 범위 안 | 강하게 오른 뒤 쉬는 중 | skill |
| Reclaim 20-day average | 20일 | 그 전날 close는 20일 평균 아래, 마지막 close는 위 | 힘이 돌아오는 중 | skill |
| Oversold (봇은 안 씀) | RSI 14가 30 아래 | 많이 떨어졌고 아직 약하다 | 봇은 strength pattern만 쓴다 | skill |
| Short list | 10개 | 거래 금액(가격 × 거래량)이 가장 큰 10개만 남긴다 | 하루 동안 지켜볼 수 있는 수로 줄인다. Claude의 제안, 시험하지 않음 | bot |
| 못 받은 주식 | 10% | 가격을 못 받은 주식이 10%를 넘으면 그날은 거래하지 않는다 | 빠진 것이 많은 scan은 믿을 수 없다 | bot |

$5와 1,000,000의 이유는 skill 파일에 없다. 위의 이유는 일반적인 trading 지식이다.

## 2. 뉴스: trader-news

| 숫자 | 값 | 어디 |
|---|---|---|
| 뉴스 기간 | skill 48시간, **봇은 마지막 market close 이후** | skill / bot |
| Headline | 종목당 최대 25개 | bot |
| MOVING 표시 (봇은 안 씀) | 어제 close에서 3% 이상 | skill |

결과는 숫자가 아니라 OK 또는 SKIP이다. 규칙은 `bot/news/rules.md`.

## 3. Entry: trader-entry

| 숫자 | 만드는 법 | META | 어디 |
|---|---|---|---|
| Range high / range low | 첫 15분의 최고가 / 최저가 | 728.92 / 722.00 | skill |
| Breakout | 5-minute bar의 close > range high | 730.47 > 728.92 | skill |
| Entry | 그 bar의 close | 730.47 | skill |
| Entry 시간 | 9:45~15:30 | 10:00 | config |
| 가격 확인 | 20초마다 | | bot |
| 오래된 signal | 5분이 넘으면 버림 | | bot |
| 종목당 기회 | 하루 1번. 한 번 거절되면 그날 다시 breakout이 나와도 보지 않음 | 10:00에 거절, 끝 | bot |
| 거래량 확인 | 꺼짐. 거래량이 적은 breakout도 signal로 받음 | | skill |

## 4. Stop과 target: trader-exit

| 숫자 | 만드는 법 | META | 어디 |
|---|---|---|---|
| Stop | (range high + range low) ÷ 2, 센트 아래는 내림 | 725.46 | skill |
| 1R | entry - stop | 5.01 | 계산 |
| Target | entry + 2 × 1R | 740.49 | bot (2R) |
| 가장 작은 1R | entry의 0.05%. 이보다 작으면 거절 | 0.37 | skill |
| 모두 sell | 15:55 | | config |

## 5. Odds: trader-timemachine

| 숫자 | 값 | 어디 |
|---|---|---|
| 과거 데이터 | 60일의 5-minute bar. 하루 78개가 모두 있는 날만, 최소 20일 | skill |
| 뽑는 시간 | 같은 시간 ±2 bars | skill |
| Replays / seed | 10,000 / 19 (같은 데이터와 같은 seed = 같은 결과) | skill |
| Replay의 끝 | 15:55. 그때까지 target도 stop도 아니면 "둘 다 아님" | config |
| Buy 조건 | average R > 0 (META: -0.12R → no trade) | bot |

META의 odds: target 26%, stop 67%, 둘 다 아님 7%.

## 6. 몇 주 살까: trader-budget

네 한도 중 **가장 작은 수**를 쓴다. META는 odds에서 거절되어 여기까지 오지 않았다. 아래는 규칙으로 계산한 예다.

| 한도 (모두 config) | 계산 | META |
|---|---|---|
| 거래당 최대 손실 $50 | 50 ÷ 5.01 | 9주 |
| **한 종목 최대 75%** | 3,750 ÷ 730.47 | **5주 ← 결정** |
| 주문당 최대 $4,000 | 4,000 ÷ 730.47 | 5주 |
| 현금 10%는 남김 | 4,500 ÷ 730.47 | 6주 |

- 5주 × 5.01 = stop에서 최대 손실 **$25.05**
- Budget $5,000 (config)
- 계산에 쓰는 가격 (skill): 결정하는 순간의 가격이 entry보다 높으면, entry 대신 그 가격으로 주식 수를 계산한다. 낮으면 entry를 그대로 쓴다
- 최소 주문 $5 (config). 1번의 최소 가격 $5와는 다른 숫자다: 이것은 **주문 금액**, 1번은 **주식 1주의 가격**

## 7. 마지막 검사: trader-risk

| 숫자 | 값 | 어디 |
|---|---|---|
| 하루 최대 손실 | $150 | config |
| 하루 최대 거래 / 주문 | 3 / 10 | config |
| 최소 reward:risk | 1.0 | config |
| 가격의 나이 | skill 15분, **봇은 60초** | skill / bot |
| 동시에 여는 거래 | 1개 | bot |

결과는 PASS 또는 BLOCK이다.

## 주문: broker.py

| 숫자 | 값 | 어디 |
|---|---|---|
| 주문 종류 | Market order: 730.47이 아니라 그 순간의 시장 가격에 산다 | bot |

Stop과 target은 그대로라서, 산 가격이 다르면 실제 1R도 달라진다. 예: 731.00에 샀다면 (지어낸 가격)

| | 계획 | 실제 |
|---|---|---|
| Entry | 730.47 | 731.00 |
| Stop | 725.46 | 725.46 |
| 1R | 5.01 | 5.54 |
| Target 740.49까지 | 10.02 | 9.49 |

## 8. 나머지

| Skill | 숫자 | 봇이 쓰나? |
|---|---|---|
| trader-broker | 새 숫자 없음. Stop과 target을 주문에 함께 넣음 | 아니요, `broker.py`가 대신함 |
| trader-alerts | 장 시간 9:30~16:00, 휴일은 2026~2027년만 | 달력과 가격만 |
| trader-analyst | 최근 6분기 실적 | 아니요 |
| trader-pelosi | 신고 기한 45일 | 아니요 |
| Guard (우리 것) | 15:57에 남은 것 sell, 재시작 하루 5번 | 예 |
| Early close (13:00에 닫는 날) | 거래하지 않음 | 예, `trade.py` |

## 숫자를 바꿀 때 조심할 것

- "첫 15분"은 네 skill에 따로 있다: scanner, entry, exit, timemachine. 하나만 바꾸면 서로 맞지 않는다.
- 2R은 `config.json`이 아니라 `bot/trade.py`에 있다.
- 비싼 주식은 $50이 아니라 75% 한도가 주식 수를 정한다.
