---
category: Java
status: reference
tags:
  - Java
  - Collection
  - Coding Test
---

# Java Collection API 빠른 참조

이 문서는 학습 중 API 이름과 기본 사용법을 빠르게 확인하기 위한 참조표다. 각 API의 원리·적용 조건·복잡도는 [학습 로드맵](01_학습_로드맵.md)의 해당 Stage에서 자세히 학습한다.

## 1. 인터페이스와 구현체

| 필요한 동작 | 인터페이스 | 대표 구현체 |
|---|---|---|
| 순서와 인덱스 | List | ArrayList |
| 중복 없는 집합 | Set | HashSet, TreeSet |
| 키와 값의 대응 | Map | HashMap, TreeMap |
| FIFO | Queue | ArrayDeque |
| 양쪽 끝 삽입·삭제 | Deque | ArrayDeque |
| 우선순위에 따른 꺼내기 | Queue | PriorityQueue |

`Map`은 `Collection`을 상속하지 않는 별도의 계층이다.

## 2. 기본 선언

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

필요한 import는 다음과 같다.

```java
import java.util.*;
```

## 3. List — ArrayList

| 메서드 | 의미 | 예시 |
|---|---|---|
| `add(value)` | 끝에 추가 | `list.add(10)` |
| `add(index, value)` | 지정 위치에 추가 | `list.add(0, 10)` |
| `get(index)` | 인덱스 조회 | `list.get(0)` |
| `set(index, value)` | 값 교체 | `list.set(0, 20)` |
| `remove(index)` | 인덱스 삭제 | `list.remove(0)` |
| `remove(Object)` | 값 삭제 | `list.remove(Integer.valueOf(10))` |
| `contains(value)` | 포함 여부 | `list.contains(10)` |
| `size()` | 원소 개수 | `list.size()` |
| `isEmpty()` | 비어 있는지 확인 | `list.isEmpty()` |
| `clear()` | 전체 삭제 | `list.clear()` |

**주의:** `List<Integer>`에서 `remove(1)`은 값 1이 아니라 인덱스 1을 삭제한다. 값을 삭제하려면 `remove(Integer.valueOf(1))`을 사용한다.

## 4. Set — HashSet

| 메서드 | 의미 |
|---|---|
| `add(value)` | 추가. 이미 존재하면 추가되지 않음 |
| `contains(value)` | 존재 여부 |
| `remove(value)` | 삭제 |
| `size()` | 원소 개수 |
| `isEmpty()` | 비어 있는지 확인 |
| `clear()` | 전체 삭제 |

```java
Set<Integer> set = new HashSet<>();

set.add(10);
set.add(20);
set.add(10); // 중복 원소는 추가되지 않는다.

boolean exists = set.contains(20);
```

HashSet은 삽입 순서나 정렬 순서를 보장하지 않는다. 정렬된 상태가 필요하면 TreeSet을 검토한다.

## 5. Map — HashMap

| 메서드 | 의미 |
|---|---|
| `put(key, value)` | 키에 값 저장·갱신 |
| `get(key)` | 키에 대응하는 값 조회 |
| `getOrDefault(key, default)` | 키가 없을 때 기본값 반환 |
| `putIfAbsent(key, value)` | 매핑이 없거나 null인 경우 값 설정 |
| `containsKey(key)` | 키 존재 여부 |
| `containsValue(value)` | 값 존재 여부 |
| `remove(key)` | 키 삭제 |
| `merge(key, value, function)` | 기존 값과 새 값을 결합 |
| `computeIfAbsent(key, function)` | 키가 없거나 null일 때 값을 계산해 저장 |
| `keySet()` | 키 집합 |
| `values()` | 값 컬렉션 |
| `entrySet()` | 키·값 Entry 집합 |

### 빈도수 계산

```java
Map<String, Integer> count = new HashMap<>();

for (String word : words) {
    count.put(word, count.getOrDefault(word, 0) + 1);
}
```

### Map 순회

```java
for (Map.Entry<String, Integer> entry : count.entrySet()) {
    String key = entry.getKey();
    Integer value = entry.getValue();
}
```

Map의 순회 순서는 구현체에 따라 다르다. HashMap은 특정 순서를 보장하지 않는다.

## 6. Queue — ArrayDeque

| 메서드 | 의미 |
|---|---|
| `offer(value)` | 뒤에 추가 |
| `poll()` | 앞 원소 제거 후 반환 |
| `peek()` | 앞 원소 조회, 제거하지 않음 |
| `add(value)` | 추가. 실패 시 예외 |
| `remove()` | 제거 후 반환. 비어 있으면 예외 |
| `element()` | 조회. 비어 있으면 예외 |

```java
Queue<Integer> queue = new ArrayDeque<>();

queue.offer(10);
queue.offer(20);

int first = queue.poll(); // 10
int next = queue.peek();  // 20
```

코딩테스트에서는 빈 큐에서 예외를 던지지 않는 `poll()`, `peek()`을 자주 사용한다. 빈 큐의 `poll()`과 `peek()`은 null을 반환하므로 결과를 확인해야 한다.

## 7. Stack·Deque — ArrayDeque

| 메서드 | 의미 |
|---|---|
| `push(value)` | 앞에 추가 |
| `pop()` | 앞 원소 제거 후 반환 |
| `peek()` | 앞 원소 조회 |
| `addFirst(value)` | 앞에 추가 |
| `addLast(value)` | 뒤에 추가 |
| `removeFirst()` | 앞 원소 제거 |
| `removeLast()` | 뒤 원소 제거 |
| `peekFirst()` | 앞 원소 조회 |
| `peekLast()` | 뒤 원소 조회 |

```java
Deque<Integer> stack = new ArrayDeque<>();

stack.push(10);
stack.push(20);

int top = stack.pop(); // 20
```

ArrayDeque는 null 원소를 허용하지 않는다. Stack 용도로 사용할 때는 `push()`, `pop()`, `peek()`의 빈 상태 동작을 확인한다.

## 8. PriorityQueue — Heap

```java
// 최소 힙: 기본 정렬 기준
PriorityQueue<Integer> minHeap = new PriorityQueue<>();

// 최대 힙
PriorityQueue<Integer> maxHeap =
        new PriorityQueue<>(Comparator.reverseOrder());

minHeap.offer(30);
minHeap.offer(10);
minHeap.offer(20);

int min = minHeap.peek(); // 10
int removed = minHeap.poll(); // 10
```

| 메서드 | 의미 |
|---|---|
| `offer(value)` | 삽입 |
| `poll()` | 우선순위가 가장 높은 원소 제거·반환 |
| `peek()` | 최상위 원소 조회 |
| `size()` | 원소 개수 |
| `isEmpty()` | 비어 있는지 확인 |

PriorityQueue를 순회한다고 정렬된 순서로 나오지 않는다. 우선순위 순서가 필요하면 `poll()`로 하나씩 꺼낸다.

## 9. 정렬

```java
int[] numbers = {3, 1, 2};
Arrays.sort(numbers);

List<Integer> list = new ArrayList<>();
list.add(3);
list.add(1);
list.add(2);

list.sort(Comparator.naturalOrder());
list.sort(Comparator.reverseOrder());
```

### 여러 조건 정렬

```java
List<int[]> points = new ArrayList<>();

points.sort(
        Comparator.comparingInt((int[] point) -> point[0])
                  .thenComparingInt(point -> point[1])
);
```

비교 결과를 단순히 `a - b`로 반환하면 정수 오버플로가 발생할 수 있다. `Integer.compare(a, b)` 또는 `Comparator.comparingInt()`를 사용한다.

## 10. 자주 발생하는 함정

| 상황 | 주의할 점 |
|---|---|
| `list.remove(1)` | Integer List에서는 인덱스 삭제 |
| `Arrays.asList(array)` | 배열에 연결된 고정 크기 List |
| `List.of(...)` | 수정할 수 없는 List |
| `new ArrayList<>(Arrays.asList(...))` | 수정 가능한 별도 ArrayList |
| HashMap·HashSet 순회 | 순서를 가정하지 않음 |
| PriorityQueue 순회 | 정렬 순서를 보장하지 않음 |
| ArrayDeque | null 원소 불가 |
| 빈 Queue에서 poll | null 반환 |
| Comparator에서 뺄셈 | 오버플로 가능 |
| `Map.get(key)` | 키가 없을 때와 null 매핑을 구분해야 할 수 있음 |

## 11. 핵심 연산 복잡도

| 구현체·연산 | 일반적인 시간복잡도 |
|---|---:|
| ArrayList 인덱스 조회 | O(1) |
| ArrayList 끝 삽입 | 분할 상환 O(1) |
| ArrayList 중간 삽입·삭제 | O(N) |
| HashSet 탐색·삽입·삭제 | 평균 O(1) |
| HashMap 조회·삽입·삭제 | 평균 O(1) |
| ArrayDeque 양 끝 연산 | 분할 상환 O(1) |
| PriorityQueue 최상위 조회 | O(1) |
| PriorityQueue 삽입·최상위 삭제 | O(log N) |
| TreeSet·TreeMap 주요 연산 | O(log N) |

위 표는 기본적인 선택을 위한 기준이다. 실제 비용은 연산 종류와 구현 세부사항에 따라 달라진다.

## 12. 공식 문서

- [Java Collections Framework Overview](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/doc-files/coll-overview.html)
- [Collection Interface](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Collection.html)
- [List Interface](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/List.html)
- [Map Interface](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Map.html)
- [ArrayList](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/ArrayList.html)
- [HashMap](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/HashMap.html)
- [ArrayDeque](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/ArrayDeque.html)
- [PriorityQueue](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/PriorityQueue.html)
- [Comparator](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Comparator.html)

공식 문서 링크는 API 확인용이다. 실제 문제 풀이에서 필요한 원리와 예제는 각 개념 노트에서 설명한다.
