# Image Grid — Vault 로컬 패치 v1.1.0

여러 로컬 첨부 이미지를 그리드로 표시한다. 기존 v1.0.1 기반으로 개별 캡션을 지원한다.

~~~markdown
```image-grid
columns: 2
gap: 8
![[image1.svg|필드 직접 접근|350]]
![[image2.svg|메서드를 통한 접근|350]]
```
~~~

- `![[image.svg]]`: 기본 크기, 캡션 없음.
- `![[image.svg|350]]`: 최대 너비 350px, 캡션 없음.
- `![[image.svg|설명]]`: 캡션만 지정.
- `![[image.svg|설명|350]]`: 캡션과 최대 너비 지정. 숫자만 있는 캡션은 마지막 크기 옵션도 지정해야 한다.
- `columns`와 `gap`은 이미지 앞에 지정한다. 기본값은 3열, 4px이다.
- 캡션은 일반 텍스트이며 Markdown 및 파이프 문자는 지원하지 않는다. 이미지 클릭 확대는 유지한다.

## 호환성 및 검증

그리드가 직접 `figure`/`figcaption`을 생성하여 Image Captions의 일반 이미지 후처리와 중복되지 않도록 한다. 캡션을 생략하면 파일 경로를 노출하지 않는다. Image Captions가 비활성화되어도 그리드 캡션은 표시된다. 기존 노트와 일반 이미지 플러그인은 변경하지 않는다. 커뮤니티 플러그인 업데이트가 이 로컬 패치를 덮어쓸 수 있으므로 개별 업데이트 전 확인한다.

`node --check .obsidian/plugins/image-grid/main.js` 및 `node --test scripts/test_image_grid.cjs`로 API/DOM 대역 회귀 검증을 실행한다. 실제 Obsidian의 읽기·라이브 프리뷰, 긴 캡션 줄바꿈, 이미지 확대는 Pull 및 재시작 후 별도 확인한다.
