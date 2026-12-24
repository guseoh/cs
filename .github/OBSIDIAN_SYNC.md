# Obsidian 멀티 기기 동기화 운영 가이드

이 Vault는 **데스크탑과 노트북의 로컬 Git 저장소 ↔ GitHub `guseoh/notes`(`main`)** 구조로 관리한다. (구 저장소명 `guseoh/cs`에서 이름 변경, AI 장기 기억 Wiki는 `guseoh/llm-wiki`로 분리됨)

## 동기화 규칙

1. 다른 기기로 이동하기 전, 현재 기기에서 노트를 저장하고 Obsidian Git의 **Commit-and-sync** 실행이 성공했는지 확인한다.
2. 새 기기에서 Obsidian을 열면 시작 자동 Pull(`autoPullOnBoot=true`)이 실행된다. **Pull 완료 또는 최신 상태 알림을 확인한 뒤 편집**하고, 오류·충돌 알림이 있거나 오프라인이면 수동 Pull로 확인한다. 2026-11-25 시작 지연 진단을 위해 껐다가, 2026-11-27 사용자 요청으로 다시 켰다. 같은 날 측정에서 커뮤니티 플러그인 초기화는 약 0.9~2초였고, 시작 Pull은 네트워크 작업이라 시작 시간 보고서와 별개로 완료 여부를 확인한다. 기존 `Commit-and-sync`, 15분 자동 백업, Push 전 Pull, Git 상태 갱신 30초는 유지한다.
3. **같은 노트를 두 기기에서 동시에 편집하지 않는다.** 오프라인 작업이 있었다면 원격 변경 여부를 먼저 확인한다.
4. 플러그인이 15분 간격으로 자동 백업/동기화하지만, 기기를 바꾸기 직전에는 수동 동기화를 한 번 실행한다.
5. 동기화 오류가 발생했다면 다음 기기에서 해당 파일을 수정하지 않는다. 오류 발생 상태의 파일을 별도 위치에 복사하여 보존한다.

## 커밋 메시지 운영

- Obsidian Git 자동 동기화는 `chore(vault): sync {{date}} ({{numFiles}} files)` 형식으로 기록한다. 날짜 형식은 `YYYY-MM-DD HH:mm:ss`이다.
- 수동 동기화 시에도 기본 메시지 형식이 사용될 수 있다. 의미 있는 학습 내용 수정은 Git 소스 제어 화면에서 `docs(java): ...`, `docs(jpa): ...`, `docs(pawcycle): ...`처럼 변경 목적을 직접 작성할 수 있다.
- 기존 Git 커밋 이력은 재작성하지 않는다. 두 기기에서 사용 중인 `main`에 강제 Push하지 않는다.

## 문제 발생 시

- 먼저 `git status --short --branch`, `git fetch origin`, `git rev-list --left-right --count HEAD...origin/main`으로 상태를 확인한다.
- `git pull --ff-only origin main`은 **작업 트리가 깨끗하고**, 로컬에 원격과 갈라진 커밋이 없을 때만 사용한다.
- 충돌 발생 시 `git reset --hard`, `git clean -fd`, 강제 Push 또는 `ours`/`theirs` 일괄 선택으로 덮어쓰지 않는다.
- 노트 및 첨부파일을 백업하고 파일 단위로 차이를 검토하여 병합한다. GitHub에 Push한 사실만으로 다른 로컬 기기가 동기화되었다고 가정하지 않는다.

## 공유 설정과 기기별 설정

| 구분 | 관리 |
| --- | --- |
| 학습 노트, 템플릿, 첨부파일 | Git 공유 |
| `.obsidian/snippets/*.css`, `.obsidian/appearance.json`, `.obsidian/hotkeys.json` | Git 공유 |
| `.obsidian/community-plugins.json`, 플러그인 파일 및 설정 | Git 공유. 플러그인 업데이트는 한 기기에서 수행 후 확인 |
| `.obsidian/workspace.json`, `.obsidian/workspace-mobile.json`, `.obsidian/cache/` | 기기별 유지, Git 제외 |
| `Resources/PDF/` | Git 제외. PDF를 두는 기기에서만 로컬로 보관 |
| `.trash/` 및 기타 임시 파일 | Git 제외 |

## 플러그인·CSS 변경 절차

1. 한 기기에서 플러그인을 업데이트하거나 CSS를 수정한 다음, Obsidian에서 실제 표시와 주요 기능을 확인한다.
2. Git 변경 파일을 검토한다. 플러그인 업데이트는 `main.js`, `styles.css`, `manifest.json`, `data.json`을 함께 변경할 수 있다.
3. 변경 내용을 Push하고 다른 기기에서 Pull한 후 작동을 확인한다.
4. 기기마다 다른 UI 배치나 비밀키, 인증 파일, 절대경로가 포함된 설정은 공용 Git 이력에 올리지 않는다.

### 로컬 패치 플러그인 — Editing Toolbar 업데이트 금지 (2026-11-27)

`editing-toolbar` 4.1.12의 `main.js`·`styles.css`에는 Vault 전용 수정이 포함되어 있다([#104](https://github.com/guseoh/cs/pull/104), [#105](https://github.com/guseoh/cs/pull/105)).

- `csVaultGuardTopToolbar`와 `--cs-toolbar-css-ready`: 시작 시 스타일 없는 툴바가 노출되는 초기 화면 깨짐을 막는다.
- `csVaultRegisterPrismParity`: 편집 화면 코드 블록에 `.cs-prism-*` 토큰을 부여한다. `obsidian-readability-style-settings.css`의 편집 화면 코드 색상이 이 토큰에 의존한다.

커뮤니티 플러그인 업데이트는 위 파일을 원본으로 교체하므로 수정이 조용히 사라진다. 2026-11-27 업데이트 확인 결과 4.1.14가 대기 중이다.

1. 설정 → 커뮤니티 플러그인에서 **모두 업데이트**를 사용하지 않는다. 다른 플러그인은 개별 업데이트하고 Editing Toolbar는 건너뛴다.
2. `.\scripts\Inspect-ObsidianVault.ps1` 결과의 `Editing Toolbar local patch`가 `PASS`인지 확인한다.
3. `MISSING`이면 15분 자동 동기화가 업데이트 파일을 커밋하기 전에 `obsidian-git:pause-automatic-routines`로 자동 루틴을 멈추고, `git restore --source=origin/main -- .obsidian/plugins/editing-toolbar`로 복구한 뒤 Obsidian을 재시작한다. 이미 Push되었다면 다른 기기에서 Pull하지 말고 되돌리기 커밋을 검토 PR로 만든다.
4. 업데이트가 필요하면 새 버전에 패치를 다시 적용하고, 편집·읽기 코드 색상과 콜드 스타트 화면을 두 기기에서 확인한 다음 별도 PR로 반영한다.

## 2차 파일·플러그인 정리 점검 (2026-10-25)

- GitHub 추적 노트 83개(Markdown·Canvas)를 조사했고, 2바이트 `{}`만 포함한 미사용 `무제.canvas`를 제거했다. `테스트3.md`는 학습 상태·태그가 기록되어 있어 유지한다.
- 첨부 이미지의 동일 Git blob 그룹은 6개이며, 7개 사본이 중복된다. `Study/Infra/Nginx/2. 요청은 어떻게 Spring Boot까지 가는가.md`는 `Pasted image 20260916153258.png`를, `Study/Database/입문/1. DBMS와 관계형 데이터베이스.md`는 `Pasted image 20261007151412.png`·`Pasted image 20261007151422.png`를, `Study/Database/입문/2. 데이터베이스를 실제로 사용하기 + SQL의 역할.md`는 `Pasted image 20261007162447.png`를 참조한다.
- 2026-09-28 스크린샷 중복 그룹은 GitHub 추적 노트에서 직접 이미지 참조가 확인되지 않았다. **하지만 데스크탑 미반영 노트는 검증되지 않았으므로 중복 이미지 전체를 삭제 보류한다.** 아래의 기기별 점검 후 삭제 대상을 다시 판정한다.
- `Mermaid Lens`(보기·확대)와 `Mermaid Tools`(작성용 툴바), `Image Grid`(그리드), `Image Captions`(캡션), `Better Live Preview Image`(편집 모드 보조)는 기능이 달라 유지한다.
- 공유 CSS에서는 동작이 동일한 Mermaid 미디어 쿼리 및 필터 규칙만 중복 제거했다. 실제 Obsidian 화면의 표시 상태는 각 기기에서 Pull 후 확인해야 한다.

## 백업

Git의 버전 이력 외에도 Vault 전체를 주기적으로 독립적인 저장소나 디스크에 백업한다. 복구 연습으로 노트, 첨부 이미지 및 설정이 정상적으로 열리는지 확인한다.

노트북에서 사용하는 안전한 ZIP 백업 명령과 실제 복구 연습 절차는 [OBSIDIAN_BACKUP.md](./OBSIDIAN_BACKUP.md)에 정리한다. 백업은 사용자가 직접 실행하며 자동 삭제·원격 전송하지 않는다.

> 이 문서는 운영 가이드이며, 로컬 데스크탑·노트북의 현재 작업 상태를 자동으로 확인하거나 동기화하지 않는다.

## 3차 로컬 동기화·백업 진단 (2026-10-25)

GitHub의 `main`과 동기화 설정은 원격에서 확인했지만, **각 PC의 미커밋 변경/로컬 전용 커밋/실제 백업은 원격에서 확인할 수 없다.** 이 검사 결과를 데스크탑·노트북 동기화 완료로 해석하면 안 된다.

### 두 기기에서 각각 실행

Windows PowerShell 5.1에서 **각 기기의 Vault 루트**를 열고 다음 명령을 실행한다. 기존 노트·Git 브랜치·원격 추적 참조를 변경하지 않는다.

~~~powershell
.\scripts\Inspect-ObsidianVault.ps1
~~~

- `SYNCED_CLEAN`: 이 기기의 HEAD와 현재 원격 `main`이 같고 로컬 변경이 없음
- `LOCAL_CHANGES`: 로컬에 미커밋/미추적 파일이 존재함; 우선 별도 백업 후 파일별 검토
- `AHEAD` / `BEHIND` / `DIVERGED`: 커밋 상태에 차이가 있음; 자동 덮어쓰기 금지
- `REMOTE_COMMIT_NOT_LOCAL`: 원격 SHA가 로컬에 없어 정확한 ahead/behind 계산을 보류함
- `UNVERIFIED` / `WRONG_BRANCH`: 원격 조회 불가 또는 브랜치가 `main`이 아님

스크립트는 `git ls-remote`로 현재 원격 HEAD를 **조회만** 한다. 자동 Fetch, Pull, Commit, Push, Reset, Clean은 하지 않는다. 네트워크가 끊기거나 인증이 실패하면 동기화를 성공으로 판정하지 않는다.

### 최신 ZIP 무결성 및 복구 점검

~~~powershell
.\scripts\Inspect-ObsidianVault.ps1 -BackupDirectory (Join-Path $env:USERPROFILE 'ObsidianVaultBackups')
# 별도 임시 폴더에 실제 압축 해제까지 진행하려면:
.\scripts\Inspect-ObsidianVault.ps1 -BackupDirectory (Join-Path $env:USERPROFILE 'ObsidianVaultBackups') -RestoreTest
~~~

ZIP 파일의 SHA-256, 중요 파일 및 파일 수를 검사하고, `-RestoreTest` 지정 시에만 **새로운 TEMP 폴더**에 압축을 푼다. 실제 Vault를 덮어쓰지 않으며 복원본을 자동 삭제하지 않는다. 임시 복원본에 들어 있는 Obsidian Git은 활성화하지 않는다.

**GitHub 원격 점검만 완료한 상태에서는 양 기기의 로컬 검사 및 실제 복구 시험을 완료로 판정하지 않는다.** 검사 결과 확인 전까지 중복 이미지 삭제는 보류한다.

## 데스크탑 적용 보류 — 재개 시 체크리스트

현재 GitHub에서 실행한 변경은 **노트북 기준으로만 검토**했다. 데스크탑은 사용 가능할 때 별도로 다음 순서로 점검한다.

1. Obsidian에서 진행 중인 노트를 모두 저장하고 로컬 Vault 전체를 별도 위치에 백업한다.
2. Vault 루트에서 `git status --short --branch`, `git fetch origin`, `git rev-list --left-right --count HEAD...origin/main`, `git status --porcelain=v1 -uall`을 실행하여 커밋되지 않은 변경과 원격 divergence를 확인한다.
3. 로컬 파일을 보존하면서 미반영 커밋/노트를 순서대로 정리한다. 충돌이 있으면 파일별 수동 병합한다.
4. 깨끗하고 Fast-forward 가능한 상태에서만 `git pull --ff-only origin main` 실행, Obsidian을 다시 열어 CSS/플러그인 동작 확인.
5. **현재 단계에서 삭제 보류된 중복 이미지**가 데스크탑의 미반영 노트에서도 미사용인지 확인한다.

### 중복 이미지 정리 후보 (GitHub 추적 노트에서는 직접 참조 발견 안 됨)

다음 파일들은 동일 SHA의 다른 이미지와 내용이 겹친다. **데스크탑 미반영 노트의 참조를 아직 확인하지 않았으므로 삭제하지 않는다.**

- `Attachments/Pasted image 20260916153247.png` (보존 후보: `Pasted image 20260916153258.png`)
- `Attachments/Pasted image 20261007151056.png` (보존 후보: `Pasted image 20261007151412.png`)
- `Attachments/Pasted image 20261007151059.png` (보존 후보: `Pasted image 20261007151422.png`)
- `Attachments/Pasted image 20261007162444.png` (보존 후보: `Pasted image 20261007162447.png`)
- `Attachments/스크린샷 2026-09-28 143003.png` 및 `Attachments/스크린샷 2026-09-28 143003 1.png` (보존 후보: `스크린샷 2026-09-28 143003 2.png`)
- `Attachments/스크린샷 2026-09-28 143007.png` (보존 후보: `스크린샷 2026-09-28 143007 1.png`)

노트와 플러그인이 사용하는 첨부 파일은 보존한다. 파일명 변경/삭제 전에는 해당 파일의 Wikilink, Markdown 링크 및 기기별 미반영 노트를 함께 검사한다.

### 제거된 플러그인 (2026-12-24)

- PDF++·Code Styler는 이미 제거되었고, Dataview는 사용하지 않는 Daily Tech 대시보드와 함께 제거했다. PDF++ 전용 CSS도 정리했다.
- `.gitignore`의 `pdf-plus`·`code-styler` 항목은 다른 기기에 남은 로컬 파일이 자동 커밋되지 않도록 유지한다.
- Pull 후 각 기기에서 Obsidian을 완전히 종료했다가 다시 실행한다.

## 2026-11-24 — 복원 후 초기 화면 이상 진단

11월 18일 확장과 11월 20일 복원 이력([확장](https://github.com/guseoh/cs/commit/005af113f01e1199823a9a74ce068b08a4cc8ec4), [복원](https://github.com/guseoh/cs/commit/66d804800d4b656939f6f5e14382f5d83a8cb179))에서 Hearth·Pinax 활성화, Workspace 문서 및 전용 CSS가 추가되었다가 제거된 것을 확인했다. 현재 원격에는 해당 확장 파일이나 활성 설정이 없다. 기기별 workspace JSON은 Git 제외 대상이므로 이전 뷰 상태, 로컬 전용 플러그인 파일, 실제 초기 렌더링 및 콘솔 오류는 원격에서 확인할 수 없다. 원인을 확정하거나 전체 설정을 초기화하지 않는다.

진단 순서는 다음과 같다.
1. 문제가 있는 기기에서 화면을 캡처하고 개발자 도구 Console의 오류와 Obsidian 버전을 확인한다. 인증 정보와 개인 경로 등은 공유 전에 제거한다.
2. 진행 중 Git 동기화가 끝난 뒤 Obsidian을 완전히 종료하고 Vault의 `.obsidian` 설정을 Vault 외부에 백업한다. `workspace.json`만 백업 위치로 이동한 후 다시 실행한다. 파일·노트·공유 설정은 변경하지 않는다. 배치가 초기화되므로 필요하면 원래 파일을 복원한다.
3. 재현되면 제한 모드에서 커뮤니티 플러그인 없이 실행을 비교한다. CSS 스니펫은 별개로 비활성화해 비교한다. 테스트 중 설정 변경이 다른 기기에 자동 커밋되지 않도록 Git 플러그인의 동기화를 중지하거나 별도 진단용 복사본을 사용한다.
4. 플러그인 없이 정상일 때 하나씩 또는 그룹으로 활성화한다. 우선 후보는 그래프 자동 활성화(Extended Graph), 편집 UI(Editing Toolbar), Style Settings 및 최근 설치 Scroll Line이다. Excalidraw·Git 초기 로딩도 비교한다. 후보는 원인 확정이 아니다.
5. 원인이 확인될 때만 해당 설정·플러그인·CSS를 최소 변경한다. 기존 그래프 색상, 기능 및 사용자 설정을 무관하게 제거하지 않는다. 두 기기에서 콜드 스타트와 탭 전환을 다시 확인한다.

원격 검토에서 `extended-graph`의 전역 그래프 자동 활성화와 노드 통계, Obsidian Git의 부팅 Pull이 켜져 있다. 실제 문제와의 인과관계는 미검증이다.

### 후속 조치 — Extended Graph 제거 (2026-11-24)

사용자 요청으로 Extended Graph 2.7.6의 플러그인 코드·설정·CSS와 활성 목록 항목, 그래프 확장 시 추가한 `knowledge-network-graph.css` 및 활성 스니펫 항목을 제거한다. 기본 그래프의 `.obsidian/graph.json`과 기존 그래프 그룹 색상, 다른 플러그인 및 스니펫은 유지한다. 그래프 확장 이전의 백업은 복구 근거로 보존한다. 원격 제거와 로컬 적용은 별개이며 Obsidian을 완전히 종료한 뒤 동기화하고 재실행하여 확인한다. 초기 화면 깨짐의 원인이 Extended Graph인지는 로컬 검증 전까지 미확인이다.
