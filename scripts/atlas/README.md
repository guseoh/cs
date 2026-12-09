# Knowledge Atlas 운영

개인 지식 인덱스는 기존 학습 문서·블로그·선별 링크를 읽어 루트 README와 단일 관계 JSON을 만든다. Obsidian 플러그인, 시작/저장 훅, 신규 Bases, 상주 작업은 없다.

## 등록 및 검증

기존 문서에 다음 다섯 필드를 추가한다. ID는 전체 Atlas 등록 범위에서 고유하며 제목이나 경로가 바뀌어도 재사용하지 않는다. 공개 저장소이므로 비공개 자료는 편입 여부와 무관하게 커밋하지 않는다.

```yaml
atlas_id: KN-0007
atlas_include: true
atlas_category: java
atlas_topic: classes-objects
title: 예시 제목
```

예시 ID는 예약된 것이 아니다. 실제 등록 전 기존 ID를 검사한다. 새 주제는 config.yml에 실제 자료와 함께 추가하고 빈 분류는 만들지 않는다. Curated는 References/Curated/<category>.md에 주제 ID와 원문 HTTPS 링크, 선정 이유를 사람이 작성한다. Daily Tech 전체를 자동 편입하지 않는다.

Python 3.12 환경(가상환경은 Vault 밖)을 사용한다. CI와 동일한 버전:

```bash
python -m pip install PyYAML==6.0.3 markdown-it-py==3.0.0 mdurl==0.1.2
python scripts/atlas/build.py
python scripts/atlas/validate.py
python scripts/atlas/build.py --check
python scripts/atlas/validate.py --check
python -m unittest discover -s scripts -p 'test_atlas.py' -v
```

README 마커 외 영역은 수동 관리한다. 관계 JSON은 분류와 명시 링크만 나타내며 추천·선행 학습 관계를 추론하지 않는다. 내부 링크 검사는 편입 노트의 CommonMark/Obsidian Wikilink/이미지·Image Grid를 대상으로 한다. 제목·본문 정확 중복은 검토 경고, 중복 ID·깨진 경로·모호한 참조는 오류다. GitHub 앵커와 Obsidian 제목/블록 규칙이 다르며, Markdown 파서 근거 위치는 해당 블록의 시작 줄이다. 비편입 문서 전체의 무결성을 보장하지 않는다. Wiki·Daily Tech는 기존 검증 책임을 유지한다.

## 블로그와 외부 링크

`python scripts/atlas/blog.py`는 공개 nav.json을 검증하고 마지막 정상 스냅샷을 보존한다. URL 제거는 실제 발행 상태를 검토한 후에만 --allow-removals를 사용한다. 새로운 글의 분류가 기존 하위 주제와 다르면 config 매핑을 검토한다. 카테고리 매핑으로 분류되지 않는 글은 경고한다.

Atlas maintenance 워크플로는 매일 07:00 KST 블로그 갱신, 일요일 09:00 KST 외부 링크 검사를 예약한다. 수동 실행의 publish=false(기본)는 보고서만 생성하며 publish=true는 main에서만 검토 PR 또는 단일 링크 Issue를 갱신한다. 자동 PR 생성 조건은 실제 저장소 Actions 권한에 의존한다. 열린 갱신 PR이 있으면 덮어쓰지 않고 검토를 기다린다. 변경 없음/실패/main 변경 시 발행하지 않는다. GITHUB_TOKEN PR 생성 시 자동 PR 이벤트 검증이 생략될 수 있어 별도 read-only workflow_dispatch를 요청한다. 검토자는 정확한 HEAD의 성공 여부를 확인하고 병합한다.

외부 링크 검사는 일반 PR의 차단 조건이 아니다. 사설 주소, 인증 관련 query, 비표준 포트 및 안전하지 않은 리다이렉트를 거부하며, DNS 검사 후 해당 IP에 직접 연결한다. 상태별 리포트는 CI artifact로 보관하고 404/410 재확인 결과만 깨짐으로 분류한다. 제한·일시 오류는 검토 대상으로 구분한다. query/fragment 값은 보고서에서 제거한다. 원본 링크를 자동 수정하거나 삭제하지 않는다.

## 성능 및 동기화

최적화 후 시작 기준선 4,096ms (5회), 제안 성능 예산 +5% (약 4,301ms). 생성은 CLI/CI에서만 실행한다. 로컬 성능과 다른 기기 반영은 원격 CI로 검증할 수 없다. 실제 Vault의 브랜치를 바꾸거나 자동 동기화 설정을 변경하지 말고 별도 clone/worktree에서 작업한다.
