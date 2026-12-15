---
category:
status:
tags:
  - 
---
### 논리 연산자(Logical Operators)

| 연산자    | 의미  | 설명               |
| ------ | --- | ---------------- |
| `&&`   | AND | 양쪽 조건이 모두 참이어야 참 |
| `\|\|` | OR  | 하나 이상의 조건이 참이면 참 |
| `!`    | NOT | 참과 거짓을 반전        |

### 단락 평가(Short-Circuit Evaluation)

단락 평가는 논리 연산의 최종 결과가 이미 결정되었다면 나머지 피연산자를 평가하지 않는 방식이다.

`&&`와 `||`는 단락 평가를 수행한다.

```java
boolean result = false && (10 > 5);
```
- 첫 번째 조건이 이미 `false`이므로 전체 AND 결과는 무조건 `false`다.


### 삼항 연산자 (Conditional Operator)
```java
조건식 ? 참 : 거짓

int score = 85;

String result = score >= 60 ? "Pass" : "Fail";

System.out.println(result);
```

### Switch문
```java
int day = 2;

switch (day) {
    case 1:
        System.out.println("월요일");
        break;

    case 2:
        System.out.println("화요일");
        break;

    case 3:
        System.out.println("수요일");
        break;

    default:
        System.out.println("잘못된 요일");
}
```


### 향상된 for문(Enhanced for)
```java
for (자료형 변수 : 배열 또는 컬렉션) {
    // 원소를 이용한 처리
}

int[] numbers = {10, 20, 30};

for (int number : numbers) {
    System.out.println(number);
}
```