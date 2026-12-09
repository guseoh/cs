# Knowledge Atlas 사용법

## README는 직접 관리

현재 [루트 README](../../README.md)는 소개, 목적, 기록 방식, 기술 블로그 링크 및 기술 대분류만으로 시작한다. 각 대분류 아래에 읽을 가치가 있는 기술 글·공식 문서·연구 자료의 링크를 직접 추가하고 필요한 경우 요약이나 배운 점을 적는다. 학습 문서의 세부 개념 목차를 자동으로 나열하지 않는다.

예시(실제 등록 자료가 아닌 형식 예시):

```markdown
## Java

- [기술 글 제목](https://example.org/article)
  - 핵심 내용: 글에서 다루는 기술과 원리
  - 배운 점: 기억하거나 적용할 내용
```

README 전체는 사람이 관리한다. `scripts/atlas/config.yml`의 `readme_mode: manual`은 자동 생성기가 README를 덮어쓰지 않도록 한다. 기존 학습 문서, Curated 목록, 블로그 스냅샷과 관계 인덱스는 유지한다. 수동 README에 링크를 추가한다고 자동으로 관계 JSON의 노드가 생기지는 않는다.

## 기존 지식 관리 기능

- 일반 학습 노트는 기존처럼 Study/에 작성한다. README 편입을 위해 Frontmatter를 추가할 필요는 없다.
- 관계 인덱스에 포함할 노트는 기존 Atlas 메타데이터를 이용한다. 고유 ID와 등록된 분류를 확인한다.
- 선별 자료의 별도 인덱스는 References/Curated/의 기존 형식을 유지한다.
- 개인 블로그의 nav.json 갱신은 스냅샷과 관계 JSON에 반영되며 수동 README에 글을 추가하지 않는다.
- Wiki와 Daily Tech는 기존 운영 계약을 유지한다.

관계 인덱스 등록용 메타데이터 예시:

```yaml
atlas_id: KN-0007
atlas_include: true
atlas_category: java
atlas_topic: classes-objects
title: 예시 제목
```

ID는 예시다. 기존 ID 및 [분류 설정](config.yml)을 확인한 후 등록한다. 공개 저장소이므로 atlas_include는 접근 제어가 아니다. 비공개 자료나 인증 정보는 커밋하지 않는다.

## 명령어

Python 3.12 환경 및 가상환경은 실제 Vault 밖에서 준비한다.

```powershell
python -m pip install PyYAML==6.0.3 markdown-it-py==3.0.0 mdurl==0.1.2
python scripts/atlas/build.py --check
python scripts/atlas/validate.py --check
python -m unittest discover -s scripts -p 'test_atlas.py' -v
```

build.py는 수동 모드에서 기존 등록 자료의 ID와 URL 등을 검증하되 README의 바이트를 보존한다. validate.py는 편입 노트의 내부 참조와 수동 README의 명시 링크를 검사한다. 현재 내부 검사 범위는 파일/앵커이며 디렉터리 링크는 지원하지 않는다. 외부 링크 검사는 README의 명시 HTTP(S) 링크도 포함한다. 생성된 관계 JSON은 README를 입력으로 사용하지 않는다.

블로그 스냅샷 및 관계 인덱스를 즉시 갱신하려면:

```powershell
python scripts/atlas/blog.py
python scripts/atlas/validate.py
```

기존 글의 미검토 URL 제거, 오류 또는 빈 응답 시 마지막 정상 스냅샷을 보존한다. 생성된 JSON은 직접 편집하지 않는다.

## 예약 자동화

[Atlas maintenance](https://github.com/guseoh/cs/actions/workflows/atlas-maintenance.yml)는 매일 07:00 KST 블로그 스냅샷 갱신 및 일요일 09:00 KST 외부 링크 검사를 수행하도록 구성되어 있다. 수동 실행은 main을 선택하고 task=all/refresh/links, publish=false(기본) 또는 true(검토 PR/Issue 갱신 허용)를 지정한다. 예약 운영 쓰기 경로의 실제 검증은 [Issue #142](https://github.com/guseoh/cs/issues/142)에 남아 있다. 자동 병합하거나 원문 링크를 자동 삭제하지 않는다.

## 운영 및 성능

기존 Obsidian 및 Git 동기화 설정을 유지한다. 실제 Vault에서 브랜치를 전환하지 말고 별도 개발 clone/worktree로 등록·생성물 작업을 진행한다. [동기화 계약](../../.github/OBSIDIAN_SYNC.md), [에이전트 규칙](../../AGENTS.md), [Wiki](../../Wiki/index.md), [Daily Tech](../../References/Tech%20Articles/README.md)를 참고한다.

신규 Obsidian 플러그인, 시작 훅, Bases, 상주 프로세스는 없다. 기존 시작 시간 기준선은 4,096ms, 제안 예산은 +5%이다. 실제 기기 검증은 원격 CI와 별개다. 자동 생성 모드로 복귀할 때는 명시적으로 설정을 변경하고 마커를 복원한 뒤 검토해야 한다.
