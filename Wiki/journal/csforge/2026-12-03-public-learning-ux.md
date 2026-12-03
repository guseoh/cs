# CSForge 공개 학습과 문제 풀이 흐름 검토

## 2026-12-03 확인 범위

- 비로그인 데스크톱에서 [운영 홈](https://csforge-five.vercel.app/), Java 영역, [값 전달 개념](https://csforge-five.vercel.app/concepts/344)을 직접 열었다. 홈은 15개 영역과 727개 공개 개념을 안내한다. 첫 접속 때 인증 상태 문구가 먼저 보였고 공개 홈이 이후 표시되었다. 지연 원인과 반복성은 미측정이다.
- Java 영역은 18개 주제 링크를 먼저 펼치고 검색·레벨·정렬을 접어 둔다. 공개 개념에서는 본문 목차, 비교, 이전·다음 개념과 관련 문제 링크를 확인했다. [기존 타이포그래피 이슈](https://github.com/guseoh/csforge/issues/294)의 과거 CSS 수치를 현재 측정값으로 사용하지 않았다.
- [CSForge PR #350](https://github.com/guseoh/csforge/pull/350)의 병합 대상은 dev다. 모바일 메뉴, 비교, 복습 분량과 저장 상태 관련 변경은 이 기준에서 검토했다. 인증 사용자의 운영 화면과 모바일 실기기에서는 이번에 재현하지 않았다.

## 후속 제안과 판정 기준

1. 공개 읽기 화면이 인증 조회를 기다리는 경로를 계측한다. 비로그인 첫 방문과 재방문에서 첫 개념 링크를 사용할 수 있는 시점을 비교한다. 개인 데이터의 접근 경계는 유지한다.
2. 영역 목록에서는 선택 주제와 결과 수를 한 줄에 보여주고, 검색어로 0건이 되면 현재 조건을 바로 해제할 수 있도록 제안한다. 개념 페이지에서 돌아온 뒤에는 검색 조건과 목록 위치를 확인한다.
3. 공개 개념의 문제 풀이 링크에 로그인 조건을 표시한다. 학습용 본문의 문단·소제목·인라인 코드 위계는 Java 344의 같은 문단을 라이트·다크와 좁은 화면에서 대조한 뒤 조정한다.
4. 인증 흐름은 코드 검토 기준이다. [문제 결과](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/frontend/src/pages/QuizResultPage.tsx)에서 특정 주제의 오답을 열 때 필터를 계승하고, [복습](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/frontend/src/pages/ReviewPage.tsx)에서는 목록에 선택한 시점과 실제 시작할 문항 범위를 명시하는 방안을 제안한다.

우선순위는 검토 제안이다. 구현, 운영 반영, 성능 개선량은 확정되지 않았다.

## 로그인·학습 상세·왼쪽 패널 단순화 검토

인증 화면과 학습 패널은 dev의 구현을 검토했다. 아래 내용은 화면 설계 제안이며 인증 세션과 모바일 기기에서 시각 검증하기 전이다.

| 화면 | 관찰한 구조 | 후속 제안 |
| --- | --- | --- |
| 로그인 | 서비스 소개와 네 단계 학습 흐름 뒤에 Google 로그인 버튼이 나온다. | 제목, 허용 계정 안내, 로그인 버튼, 공개 학습 복귀 링크 순으로 단순화한다. 오류와 복구 동작은 해당 상태에서 표시한다. |
| 영역 상세 | 왼쪽 주제별 진도와 중앙 통계·레벨·이어 읽기·영역/주제 퀴즈·이해도 안내가 함께 있다. | 왼쪽은 주제 선택, 중앙은 현재 주제의 개념 목록으로 역할을 나눈다. 주제 진도와 이어 읽기를 한 줄에 두고 근거와 필터는 요청할 때 연다. |
| 개념 읽기 | 왼쪽 커리큘럼, 가운데 본문, 오른쪽 글 목차가 있고 하단에 기록·자료·이동 도구가 이어진다. | 본문을 기본 화면으로 삼는다. 커리큘럼은 버튼으로 열고, 긴 글의 목차는 본문 탐색에만 쓴다. 읽기 완료와 다음 개념 이동은 분리한다. |
| 패널 상태 | 영역 상세와 개념 읽기가 같은 접힘 설정을 공유한다. | 영역에서는 주제 목록을 펼치고 개념에서는 본문을 우선하도록 기본값과 사용자 선택을 화면별로 분리한다. 좁은 화면에서는 목차를 선택하면 본문으로 복귀한다. |

[로그인 구현](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/frontend/src/pages/LoginPage.tsx) · [영역 화면](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/frontend/src/pages/AreaPage.tsx) · [개념 화면](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/frontend/src/pages/ConceptPage.tsx) · [패널 접힘 설정](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/frontend/src/components/useLearningRailCollapsed.ts)
