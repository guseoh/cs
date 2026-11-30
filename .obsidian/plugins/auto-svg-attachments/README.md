# Auto SVG Attachments

Vault 전용 데스크톱 Obsidian 플러그인. 외부 의존성·네트워크 호출 없음.

- Markdown 이미지의 SVG Data URI(percent encoding 또는 base64), 꺾쇠 괄호 목적지 및 독립된 줄의 Data URI를 감지한다. HTML 클립보드는 Obsidian의 htmlToMarkdown 결과가 지원 형식일 때 처리한다. 파일이 없는 SVG MIME 클립보드는 일반 텍스트가 비어 있거나 SVG 원문과 같을 때 Data URI로 변환하여 처리한다. 일반 PNG/외부 URL/파일 붙여넣기는 기존 처리에 맡긴다.
- `Attachments/diagrams/pasted/diagram-<SHA256>.svg`에 저장하고 기본 350px 내부 이미지 링크로 전환한다. 같은 정규화 SVG의 반복 붙여넣기는 동일 파일을 재사용한다. 기존 이름 있는 SVG를 검색하거나 삭제하지 않는다.
- XML DOM의 허용된 정적 SVG 요소와 속성을 검사한다. 스크립트, 외부 참조, 이벤트, 임의 CSS, 지원하지 않는 SVG는 원문 유지. v1.1.0에서는 명시적인 camelCase 별칭을 표준 속성으로 정규화하고 (예: textDecoration → text-decoration), 제한된 표시용 인라인 스타일을 SVG 속성으로 변환한다. 충돌하는 별칭, 외부 URL, CSS 이스케이프 및 주석은 거부한다. currentColor는 명시적 밝은 색으로 변경하고 해당 도식에 어두운 배경을 삽입한다. 기존 명시적 색상만 사용한 도식은 유지한다.
- 원문을 먼저 붙여넣고 첨부 저장 후 편집기와 내용이 동일할 때만 교체한다. 입력/탭 전환/저장 실패 시 원문 보존. 중간에 생성된 첨부는 삭제하지 않는다. 실패 알림은 인코딩/검증/저장/개수 제한을 구분하고 최대 3종의 원인을 표시한다. 나중에 명령 팔레트의 '현재 노트의 인라인 SVG를 첨부 파일로 변환'을 실행할 수 있다.
- 자동 처리는 최대 20개/회, SVG 512 KiB, 클립보드 2 MiB 제한. 코드 펜스, 인라인 코드, YAML, 들여쓴 코드 및 다중 선택은 보수적으로 제외한다. 완전한 Markdown 파서는 아니며 복잡한 중첩 구문은 로컬 검증 필요.
- 비활성화: 설정 → 커뮤니티 플러그인 → Auto SVG Attachments. 기존 파일은 남는다.

## 로컬 QA
1. ChatGPT 설명·코드·SVG를 함께 복사 후 붙여넣기. 텍스트/코드 보존, 이미지 렌더링 및 350px 링크 확인.
2. 동일 SVG 반복 붙여넣기, 동일 해시 재사용 확인.
3. 크기 수정, 읽기/Live Preview 비교, 코드 펜스/PNG/외부 이미지/카드 링크 기존 동작 확인.
4. 변환 중 입력·탭 이동, 지원하지 않는 SVG, 첨부 폴더 오류에서 원문 보존 확인.
5. 현재 노트 변환 명령 및 Obsidian 재시작 확인.

스캐너/저장 모의 검증과 실제 Obsidian 화면 QA는 별개다. DOM 정규화, base64, HTML 클립보드 및 타 플러그인 이벤트 순서는 실제 앱에서 검증해야 한다.

## v1.1.0 회귀 검증

기존 v1.0.0은 `textDecoration`과 `text-decoration`을 모두 거부하여 일부 ChatGPT 도식에서 변환이 실패했다. 보안 허용 목록을 폐기하지 않고 속성 별칭을 정규화하는 방식으로 수정한다. 기존 첨부 파일과 노트는 일괄 변경하지 않는다.

- 구문 검사: `node --check .obsidian/plugins/auto-svg-attachments/main.js`
- 브라우저 회귀 검사: `scripts/test_auto_svg_attachments.html`을 Chromium/Chrome에서 열어 PASS 여부 확인. PR의 Auto SVG Attachments validation 워크플로에서도 실행한다. Obsidian API와 Buffer는 테스트 대역이며 XML DOM은 실제 브라우저 구현이다.
- 로컬에서는 플러그인을 다시 로드한 후 문제 SVG를 다시 붙여넣거나 현재 노트 변환 명령을 실행한다. 실제 앱의 클립보드/편집기 이벤트 순서와 렌더링은 별도로 확인해야 한다.
