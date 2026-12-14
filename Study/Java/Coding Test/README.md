---
category: Java
status: active
tags:
  - Java
  - Coding Test
  - Algorithm
---

# Java 코딩테스트 학습

Java로 코딩테스트 문제를 해결하는 데 필요한 문법, Collection Framework, 자료구조와 알고리즘을 단계적으로 학습한다.

이 폴더는 **코딩테스트 학습의 상세 원본**이다. 개념을 단순 요약하는 대신 문제를 해결하는 데 필요한 원리, 실행 과정, Java 코드, 복잡도, 선택 기준과 실수를 함께 기록한다.

## 학습 목표

- 문제의 입력 크기와 조건을 보고 가능한 시간·공간복잡도를 판단한다.
- 문제의 데이터와 연산에 맞는 자료구조를 선택한다.
- Java Collection Framework의 주요 인터페이스와 구현체를 능숙하게 사용한다.
- 자료구조와 알고리즘의 원리를 설명하고 Java로 구현한다.
- 정답 여부뿐 아니라 반례, 경계 조건, 오버플로와 구현 실수를 검증한다.
- 대표 문제를 스스로 다시 풀고 변형 문제에 적용한다.

## 문서 안내

| 문서 | 역할 |
|---|---|
| [01. 학습 로드맵](01_학습_로드맵.md) | 전체 Stage, 세부 목차, 선수 관계와 완료 기준 |
| [02. 진도 관리](02_진도_관리.md) | 학습 상태, 단계별 체크리스트와 진급 조건 |
| [03. 학습·기록 운영 규칙](03_학습_기록_운영_규칙.md) | 강의 형식, Obsidian 노트, 문제 풀이와 블로그 발행 기준 |
| [04. Collection API 빠른 참조](04_Collection_API_빠른_참조.md) | 주요 인터페이스·메서드·복잡도·자주 발생하는 함정 |

개념별 상세 노트는 학습을 진행하면서 다음 분류에 생성한다.

```text
Coding Test/
├── README.md
├── 01_학습_로드맵.md
├── 02_진도_관리.md
├── 03_학습_기록_운영_규칙.md
├── 01_Java_기초/
├── 02_Collection/
├── 03_자료구조/
├── 04_알고리즘/
├── 05_문제_유형/
└── 06_오답_및_복습/
```

빈 폴더와 빈 개념 문서를 미리 만들지 않는다. 실제 학습을 시작하는 주제부터 문서를 생성하고 연결한다.

## 학습 순서

1. Java 문제 풀이 기초를 짧게 점검한다.
2. 시간복잡도와 공간복잡도를 학습한다.
3. Collection Framework의 구조와 주요 API를 집중 학습한다.
4. 각 Collection이 기반으로 삼는 자료구조를 연결해 이해한다.
5. 기본 알고리즘 패턴부터 그래프·DP까지 확장한다.
6. 대표 문제를 독립적으로 해결하고 일정 시간이 지난 뒤 재풀이한다.

현재 우선순위는 **Collection Framework와 자료구조 기초**다. Java 기초가 이미 익숙한 항목은 진단 후 건너뛴다.

## Java Collection 빠른 참조

```java
List<Integer> list = new ArrayList<>();

Set<Integer> set = new HashSet<>();

Map<Integer, Integer> map = new HashMap<>();

Queue<Integer> queue = new ArrayDeque<>();

Deque<Integer> deque = new ArrayDeque<>();

PriorityQueue<Integer> minHeap = new PriorityQueue<>();

PriorityQueue<Integer> maxHeap =
        new PriorityQueue<>(Comparator.reverseOrder());
```

| 문제에서 필요한 동작 | 우선 검토할 구현체 |
|---|---|
| 순서와 인덱스 기반 접근 | ArrayList |
| 중복 제거·존재 여부 | HashSet |
| 키로 값 조회·빈도수 계산 | HashMap |
| 먼저 들어온 데이터부터 처리 | ArrayDeque를 Queue로 사용 |
| 마지막에 넣은 데이터부터 처리 | ArrayDeque를 Stack처럼 사용 |
| 양쪽 끝에서 삽입·삭제 | ArrayDeque |
| 최솟값·최댓값 우선 처리 | PriorityQueue |
| 정렬된 상태와 범위 검색 | TreeSet, TreeMap |

이 표는 첫 선택을 위한 안내다. 실제 선택은 데이터의 크기, 필요한 연산, 정렬 여부와 복잡도를 확인한 뒤 결정한다.

## 기록 위치의 역할 분리

| 저장소 | 기록할 내용 |
|---|---|
| Obsidian `guseoh/cs` | 개념 원리, Java API, 도식, 복잡도, 문제 접근, 오답과 복습 |
| GitHub `guseoh/keep-going` | 백준에 제출한 정답 코드 |
| 기술 블로그 `guseoh.github.io` | 충분히 이해하고 검증한 핵심 기술 주제 |

문제 풀이 코드를 Obsidian에 매번 복제하지 않는다. 문제 번호와 핵심 접근, 선택한 자료구조, 복잡도, 실패 원인과 재풀이 기준을 기록하고 실제 제출 코드는 `keep-going`에서 관리한다.

블로그는 학습 노트의 복사본이 아니다. 독립적인 핵심 질문을 설명할 가치가 있는 주제만 선별해 별도 글로 재구성한다.

## 학습 진입

첫 순서는 [학습 로드맵](01_학습_로드맵.md)의 Stage 00 진단이다. 기초 문법을 처음부터 전부 반복하지 않고, 코딩테스트에 필요한 입력·배열·문자열·자료형만 점검한다. 이후 Stage 01을 거쳐 Stage 02 Collection Framework로 진입한다.

각 학습 작업은 20분 이내의 작은 단위로 나눈다. 한 번에 전체 Stage를 끝내려 하지 않는다.
