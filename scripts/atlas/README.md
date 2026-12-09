# Knowledge Atlas 사용법

Knowledge Atlas는 기존 학습 노트, 개인 기술 블로그와 선별한 외부 자료를 기술 주제별로 연결하는 경량 인덱스다. 평소에는 Obsidian에서 그대로 공부하고 기록하면 된다. 인덱스에 올릴 자료만 명시적으로 등록한다.

## 1. 언제 무엇을 사용하는가

| 상황 | 작성 위치 | Atlas 등록 |
| --- | --- | --- |
| 새로운 개념을 공부한다 | Study/ | 처음에는 불필요 |
| 기존 노트를 GitHub README에 소개한다 | 해당 원본 문서의 Frontmatter | 등록 |
| 외부 공식 문서·기술 글·연구 저장소를 선별한다 | References/Curated/ | 링크 추가 |
| 개인 기술 블로그 글을 발행한다 | 별도 블로그 저장소 | nav.json 연동 |
| 프로젝트의 결정·근거·진행 상태를 남긴다 | Wiki/ | 기존 Wiki 계약 |
| 일일 기술 글을 수집한다 | References/Tech Articles/ | 기존 Daily Tech 계약 |

저장소는 공개되어 있다. `atlas_include: false`는 README 편입 여부일 뿐 접근 제어가 아니다. 비공개 자료, 공유 채팅 URL, 만료되는 비공개 이미지 링크, 인증 정보 등은 등록 여부와 무관하게 공개 저장소에 커밋하지 않는다.

## 2. Obsidian 노트를 등록하는 방법

예를 들어 Java의 새로운 학습 노트를 작성했다면 먼저 기존 방식으로 본문을 작성한다. 충분히 정리된 글을 공개 목차에 편입하려면 파일 시작의 기존 YAML Frontmatter에 다음 필드를 병합한다. Obsidian Properties에서도 같은 속성을 수정할 수 있다.

```yaml
---
atlas_id: KN-0007
atlas_include: true
atlas_category: java
atlas_topic: classes-objects
title: 예시 제목
---
```

| 속성 | 역할 |
| --- | --- |
| atlas_id | 저장소 내 고유한 고정 ID |
| atlas_include | YAML 불리언 true일 때 인덱스에 포함 |
| atlas_category | 기술 대분류 ID |
| atlas_topic | 해당 대분류의 하위 주제 ID |
| title | README와 관계 JSON에 표시할 제목 |

위 ID는 예시이며 예약되지 않았다. 기존 ID를 먼저 확인하고 사용하지 않은 번호를 선택한다. 제목이나 파일 경로가 변경되어도 ID를 유지하고 폐기한 ID를 재사용하지 않는다. 기존 `category`, `status`, `tags` 등 메타데이터와 본문을 그대로 보존한다. 새 분류·주제는 [config.yml](config.yml)에서 실제 자료와 함께 추가한다. 현재 분류를 확인하지 않고 임의의 ID를 만들지 않는다.

```powershell
git grep -n "^atlas_id:" -- Study Book Project Research
```

실제 Vault에서 브랜치를 전환하지 않는다. 일반 노트는 평소대로 작성·동기화하고, 인덱스 등록 작업은 최신 main의 별도 개발 clone/worktree에서 생성물과 함께 검토 PR로 처리한다. 동기화가 완료되기 전 같은 원본을 두 곳에서 동시에 수정하지 않는다.

## 3. 외부 자료 추가

[References/Curated](../../References/Curated/)의 해당 대분류 파일을 열고 등록된 주제 ID 아래에 제목·HTTPS 원문 URL·선정 이유를 한 줄로 작성한다.

```markdown
# Java

## classes-objects

- [Java Language Specification §8 — 클래스](https://docs.oracle.com/javase/specs/jls/se25/html/jls-8.html) — Java 클래스의 명세 원문.
```

위 링크는 이미 등록되어 있으므로 실제로 다시 추가하지 않는다. 같은 URL을 중복 등록하지 않고 새로운 자료에 대해서만 추가한다. 링크당 별도 Markdown을 만들 필요가 없다. Daily Tech의 모든 글을 자동 편입하지 않는다.

## 4. README와 관계 인덱스 갱신

Python 3.12 환경을 별도 개발 clone/worktree에서 준비한다. 가상환경은 Vault 외부에 둔다. 아래 패키지 설치는 환경당 한 번이면 된다.

```powershell
python -m pip install PyYAML==6.0.3 markdown-it-py==3.0.0 mdurl==0.1.2
```

저장소 루트에서 다음 두 명령으로 생성물을 갱신한다.

```powershell
python scripts/atlas/build.py
python scripts/atlas/validate.py
```

검증:

```powershell
python scripts/atlas/build.py --check
python scripts/atlas/validate.py --check
python -m unittest discover -s scripts -p 'test_atlas.py' -v
git diff --stat
```

원본 Frontmatter 또는 Curated 변경과 생성된 README·관계 JSON을 같은 검토 PR에 포함한다. CI의 `--check`는 읽기 전용 검사이며 일반 PR이나 main push에서 생성 파일을 자동으로 커밋하지 않는다. README의 Atlas 마커 안과 [knowledge-graph.json](knowledge-graph.json)은 손으로 고치지 않는다. 마커 밖 소개·운영 안내만 수동 관리한다.

## 5. 개인 기술 블로그 연동

기존 [블로그](https://guseoh.github.io/)에 글을 발행하면 공개 nav.json에 글이 노출된다. Atlas maintenance는 매일 07:00 KST에 스냅샷을 갱신하고 변화가 있으면 검토 PR을 생성하도록 구성되어 있다. 글 원문을 이 저장소에 복제하지 않는다.

즉시 갱신할 때는 다음 순서로 실행한다.

```powershell
python scripts/atlas/blog.py
python scripts/atlas/build.py
python scripts/atlas/validate.py
```

오류·빈 응답·잘못된 응답이나 검토되지 않은 URL 삭제에서는 마지막 정상 스냅샷을 보존한다. 실제 글 삭제/URL 변경을 검토한 경우에만 `--allow-removals`를 사용한다. 새 글의 블로그 대분류에 대응하는 하위 주제가 맞는지 config.yml에서 확인한다. 미매핑 대분류는 경고하고 목차에서 제외한다.

## 6. GitHub Actions 사용

[Atlas maintenance](https://github.com/guseoh/cs/actions/workflows/atlas-maintenance.yml)에서 Run workflow를 선택할 수 있다. main을 선택한다.

| 입력 | 값 및 의미 |
| --- | --- |
| task | all(전체), refresh(블로그), links(외부 링크) |
| publish | false(기본: 읽기 전용 보고), true(검토 PR·Issue 갱신 허용) |

일요일 09:00 KST에 외부 링크 검사도 예약되어 있다. 열린 갱신 PR이 있으면 덮어쓰지 않고 기다린다. 변경 없음·실패·main 변경 시 발행하지 않는다. GITHUB_TOKEN이 만든 PR에는 일반 PR 검증 이벤트가 생략될 수 있어 별도 read-only workflow_dispatch를 요청한다. 실제 운영 권한과 예약 쓰기 경로는 [Issue #142](https://github.com/guseoh/cs/issues/142)에서 검증 상태를 확인한다. 자동 병합하지 않는다.

[Atlas validation](https://github.com/guseoh/cs/actions/workflows/atlas-validation.yml)은 관련 PR·main 변경에서 오프라인 검사하고, 수동 실행 시 기존 시스템 회귀 검사도 선택할 수 있다. 정확한 PR HEAD의 성공 결과를 확인한 뒤 병합한다.

외부 링크 검사 결과는 실행 상세의 artifact에서 확인한다. 404/410 재확인 결과만 깨짐으로 분류한다. 제한·일시 오류는 검토 대상으로 구분한다. 원본 링크를 자동 수정하거나 삭제하지 않는다. 사설 주소, 인증 관련 query, 비표준 포트 및 안전하지 않은 리다이렉트는 검사 대상에서 거부하며 DNS 검사 후 해당 IP로 직접 연결한다. query/fragment 값은 보고서에서 제거한다.

## 7. 관계 인덱스와 검증 범위

[knowledge-graph.json](knowledge-graph.json)은 분류와 실제 원문 링크를 기록한다. 노드의 ID·종류·제목과 간선의 근거 위치를 이용해 필요할 때 조회한다. 추천·선행 학습 관계를 추론하지 않는다. 일반 Obsidian Backlinks/Graph View와 독립적이며 새 플러그인이 필요하지 않다.

내부 링크 검사는 편입 노트의 CommonMark/Obsidian Wikilink/이미지·Image Grid를 대상으로 한다. 제목·본문 정확 중복은 검토 경고, 중복 ID·깨진 경로·모호한 참조는 오류다. GitHub 앵커와 Obsidian 제목/블록 규칙은 다르며 Markdown 파서 근거 위치는 해당 블록의 시작 줄이다. 비편입 문서 전체의 무결성을 보장하지 않는다. Wiki·Daily Tech는 기존 검증 책임을 유지한다.

## 8. 성능 및 동기화

최적화 후 시작 기준선 4,096ms(5회), 제안 성능 예산 +5%(약 4,301ms). 생성은 CLI/CI에서만 실행하고 신규 Obsidian 플러그인, Bases, 시작/저장 훅, 상주 작업을 도입하지 않는다. 실제 기기 시작 시간과 동기화는 원격 CI로 검증할 수 없다. 기존 동기화 설정을 유지하고 [동기화 계약](../../.github/OBSIDIAN_SYNC.md)을 따른다.
