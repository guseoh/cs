# Notes 저장소 에이전트 공통 규칙

이 저장소(`guseoh/notes`)는 Obsidian 학습 Vault다. `Study/`, `Project/`, `Book/`, `Attachments/`, `Excalidraw/`, `References/` 및 `.obsidian/` 설정은 원본이므로 임의로 재구성·삭제·일괄 수정하지 않는다.

## Wiki 분리 경계
- AI 공통 장기 기억(프로젝트 결정, 대안, 설계 근거, 교훈, 현황)은 별도 공개 저장소 [`guseoh/llm-wiki`](https://github.com/guseoh/llm-wiki)가 정본이다.
- 이전 결정이나 프로젝트 맥락이 필요하면 `guseoh/llm-wiki`의 `Wiki/index.md`와 관련 기록만 조회하고, 일반 문법 질문·인사에는 강제하지 않는다.
- 공개 저장소에 비공개 대화, 개인정보, 인증 정보, 백업 파일을 기록하지 않는다.

## Git 및 멀티기기 동기화
- 평상시 원격 브랜치는 `main`만 유지한다. 작업은 최신 `main`에서 분리하고 검토 PR로 제출한다. 승인 없는 병합·강제 push·미반영 작업 삭제를 금지한다.
- [멀티기기 동기화](.github/OBSIDIAN_SYNC.md)와 [백업 절차](.github/OBSIDIAN_BACKUP.md)를 준수한다. 원격 변경만으로 로컬 기기 동기화를 완료 판정하지 않는다.

## Daily Tech
기술 아티클은 Wiki가 아니라 [전용 아카이브 계약](References/Tech%20Articles/README.md)을 따른다.
- 매 실행 최신 `main`에서 `daily-tech` 임시 브랜치를 생성한다. 기존 브랜치가 남아 있으면 미반영 작업 여부를 확인하고 덮어쓰지 않는다.
- 새 공개 아티클만 추가하고 전체 아카이브 중복 및 추가 전용 검증을 수행한다. 마지막 스테이징 SHA의 CI 성공과 `main` 불변을 확인한 경우에만 PR 없이 non-force fast-forward한다.
- `main` 반영과 임시 브랜치 삭제를 검증한다. 실패·권한 부족·CI 미완료면 중단하고 실제 상태를 보고한다.
