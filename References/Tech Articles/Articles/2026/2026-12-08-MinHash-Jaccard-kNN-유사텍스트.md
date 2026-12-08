---
type: tech-article
title: "수동 모니터링을 줄이는 유사 텍스트 필터: MinHash 기반 검색부터 k-NN 분류까지"
aliases: []
summary: "기존 검수 사례를 MinHash로 검색하고 정확한 Jaccard 유사도와 k-NN 정책 분류로 재사용하는 방법."
source: "LY Corporation 기술 블로그"
published: 2026-11-30
collected: 2026-12-08
url: "https://techblog.lycorp.co.jp/ko/similar-text-filter-minhash-knn"
topic: "DB·데이터"
categories: ["DB·데이터","성능"]
projects: []
status: inbox
tags: ["tech-article","tech/DB-데이터","tech/성능"]
---
# 수동 모니터링을 줄이는 유사 텍스트 필터: MinHash 기반 검색부터 k-NN 분류까지

> [!abstract] 한 줄 정리
> 기존 검수 사례를 MinHash로 검색하고 정확한 Jaccard 유사도와 k-NN 정책 분류로 재사용하는 방법.

## 핵심 내용

완전 일치 필터는 표현을 조금 바꾼 중복 콘텐츠를 놓칩니다. LINE Plus는 의미 임베딩 대신 표면적인 토큰 중복으로 기존 검수 결과를 활용하는 필터를 구현했습니다. ICU 토큰화와 bigram shingle 집합을 이용해 다국어 입력을 공통 형태로 표현합니다. OpenSearch의 MinHash 필터로 40개 해시의 시그니처를 만들고 근사 유사도로 검색합니다. 해시 수가 40이면 점수의 이론적 간격은 2.5%입니다.

전체 데이터를 정확 비교하는 대신 예시 쿼리에서 근사 점수 0.5 이상인 최대 30개를 반환해 정확한 Jaccard 점수로 재정렬합니다. 유사도 자체는 다음과 같이 이해할 수 있습니다(자체 단순화 예시).

```python
def similarity(a: set, b: set) -> float:
    union = a | b
    return len(a & b) / len(union) if union else 0.0
```

상위 사례 중 기준을 넘는 최대 k개를 정책별 유사도 합으로 분류하고, 근거가 부족하면 후속 필터 또는 수동 검수로 넘깁니다.

| 평가 | 결과 |
| --- | --- |
| 상위 30개 재정렬 후 R@10 | 데이터셋별 +2.43~8.09%p |
| 정확 Jaccard 5-NN vs 1-NN | +0.0~5.7%p |

첫 평가의 추가 레퍼런스에는 미라벨링 유사쌍이 존재합니다. 운영 중 반복 패턴의 거짓 양성을 발견해 빈도에 로그 가중치를 적용하고 정책상 반복 임계치를 다르게 넘는 쌍은 비교에서 제외했습니다.

## 왜 읽을까

근사 검색과 정밀 판정의 책임 분리, 역색인 활용, 평가 데이터의 한계를 이해하기 좋습니다. 의미가 비슷하더라도 표면 표현이 다르면 놓칠 수 있는 방식이므로 벡터 검색과 동일한 기능으로 간주하지 않습니다.

---

**원문:** [수동 모니터링을 줄이는 유사 텍스트 필터: MinHash 기반 검색부터 k-NN 분류까지](https://techblog.lycorp.co.jp/ko/similar-text-filter-minhash-knn)
