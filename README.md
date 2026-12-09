# CS

**Personal Engineering Knowledge Base**

소프트웨어를 공부하고, 내부 동작 원리를 연구하고, 직접 구현하며 남긴 지식 저장소입니다. 학습 노트와 기술 블로그, 공식 문서, 연구·구현 자료를 기술 주제별로 연결합니다.

[![Atlas validation](https://github.com/guseoh/cs/actions/workflows/atlas-validation.yml/badge.svg?branch=main)](https://github.com/guseoh/cs/actions/workflows/atlas-validation.yml)

[Knowledge Index](#knowledge-index) · [Technical Blog](https://guseoh.github.io/) · [Curated Resources](References/Curated/) · [Wiki](Wiki/index.md) · [Usage](scripts/atlas/README.md)

---

## Knowledge Index

직접 정리한 학습 노트, 개인 블로그, 선별한 외부 자료 및 구현 저장소를 같은 기술 주제 안에서 탐색할 수 있습니다. 블로그와 구현 저장소는 항목 이름에 구분을 표시합니다.

<!-- ATLAS:START -->

### Java

#### 클래스와 객체

- [클래스와 데이터](Study/Java/1-1%20%ED%81%B4%EB%9E%98%EC%8A%A4%EC%99%80%20%EB%8D%B0%EC%9D%B4%ED%84%B0.md)
- [Java Language Specification §8 — 클래스](https://docs.oracle.com/javase/specs/jls/se25/html/jls-8.html)

### 데이터베이스

#### 관계형 데이터베이스와 SQL

- [DBMS와 관계형 데이터베이스](Study/Database/%EC%9E%85%EB%AC%B8/1.%20DBMS%EC%99%80%20%EA%B4%80%EA%B3%84%ED%98%95%20%EB%8D%B0%EC%9D%B4%ED%84%B0%EB%B2%A0%EC%9D%B4%EC%8A%A4.md)
- [데이터베이스 사용과 SQL의 역할](Study/Database/%EC%9E%85%EB%AC%B8/2.%20%EB%8D%B0%EC%9D%B4%ED%84%B0%EB%B2%A0%EC%9D%B4%EC%8A%A4%EB%A5%BC%20%EC%8B%A4%EC%A0%9C%EB%A1%9C%20%EC%82%AC%EC%9A%A9%ED%95%98%EA%B8%B0%20%2B%20SQL%EC%9D%98%20%EC%97%AD%ED%95%A0.md)
- [PostgreSQL — 관계형 데이터베이스 개념](https://www.postgresql.org/docs/16/tutorial-concepts.html)

#### 스키마 마이그레이션

- [Flyway는 데이터베이스 변경을 어떻게 관리할까? (블로그)](https://guseoh.github.io/blog/db/flyway/flyway/)
- [Flyway — 버전 관리 마이그레이션](https://documentation.red-gate.com/flyway/flyway-concepts/migrations/versioned-migrations)
- [CSForge — 마이그레이션 구현 (저장소)](https://github.com/guseoh/csforge/tree/main/backend/src/main/resources/db/migration)

### JPA

#### ORM과 엔티티 관리

- [JPA 영속성 컨텍스트: 엔티티는 어떻게 관리될까? (블로그)](https://guseoh.github.io/blog/jpa/persistence-context/)
- [JPA 연관관계 매핑: 객체 참조와 외래 키 (블로그)](https://guseoh.github.io/blog/jpa/relationship-mapping/)
- [Jakarta Persistence 3.2 명세](https://jakarta.ee/specifications/persistence/3.2/)

### 백엔드 엔지니어링

#### 리버스 프록시

- [요청은 어떻게 Spring Boot까지 가는가](Study/Infra/Nginx/2.%20%EC%9A%94%EC%B2%AD%EC%9D%80%20%EC%96%B4%EB%96%BB%EA%B2%8C%20Spring%20Boot%EA%B9%8C%EC%A7%80%20%EA%B0%80%EB%8A%94%EA%B0%80.md)
- [NGINX — HTTP Proxy Module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

### Spring Security

#### 인증·인가와 세션

- [쿠키와 세션 기반 인증은 어떻게 동작할까? (블로그)](https://guseoh.github.io/blog/security/basic2/)
- [Spring Security는 무엇을 해결할까? (블로그)](https://guseoh.github.io/blog/security/basic3/)
- [인증과 인가는 무엇일까? (블로그)](https://guseoh.github.io/blog/security/basic1/)

### 성능 엔지니어링

#### 기준선과 지연 시간

- [성능 엔지니어링과 기준선](Study/Performance/01.%20%EC%84%B1%EB%8A%A5%20%EC%97%94%EC%A7%80%EB%8B%88%EC%96%B4%EB%A7%81%EA%B3%BC%20%EA%B8%B0%EC%A4%80%EC%84%A0.md)
- [응답 시간 백분위와 꼬리 지연](Study/Performance/07.%20Latency%20Percentile%EA%B3%BC%20Tail%20Latency.md)
- [Prometheus — 히스토그램과 요약](https://prometheus.io/docs/practices/histograms/)
- [OpenJDK JMH — Java 벤치마크 실험 도구 (저장소)](https://github.com/openjdk/jmh)

<!-- ATLAS:END -->

## Quick Start

| 하고 싶은 일 | 이용할 위치 |
| --- | --- |
| 학습 노트 작성·탐색 | [Study](Study/) |
| 프로젝트 설계·실험 기록 | [Project](Project/) |
| 읽을 만한 기술 자료 선별 | [Curated](References/Curated/) |
| 매일 수집된 기술 글 읽기 | [Daily Tech](References/Tech%20Articles/README.md) |
| 결정·근거·진행 상태 조회 | [Wiki](Wiki/index.md) |

지식 인덱스에 새 글을 등록하거나 링크를 추가할 때는 [Atlas 사용법](scripts/atlas/README.md)을 따릅니다. 일반 학습 노트를 작성할 때는 별도의 Atlas 메타데이터가 필요하지 않습니다.

---

## 저장소 운영

Obsidian Vault와 AI 공통 장기 기억을 함께 관리하는 Markdown 중심 저장소다.

| 경로 | 역할 |
| --- | --- |
| Study/ | 주제별 학습 원본 |
| Book/ | 독서 기록 |
| Project/ | 프로젝트 상세 설계·분석 원본 |
| Wiki/ | AI 조회용 결정·현황·교훈·근거 및 기록 정책 |
| References/Tech Articles/ | 기술 글 아카이브 |
| References/Curated/ | 주제별 선별 기술 자료 |
| Attachments/, Excalidraw/ | 노트 첨부 및 도식 |
| Templates/ | Obsidian 템플릿 |
| .obsidian/ | 공유 설정·플러그인·CSS |
| scripts/, .github/ | 검증 및 운영 자동화 |

- AI 에이전트: [AGENTS.md](AGENTS.md), [Wiki 진입점](Wiki/index.md).
- 기술 글: [아카이브 운영 계약](References/Tech%20Articles/README.md).
- 로컬 Vault: [동기화·백업 및 초기 화면 진단](.github/OBSIDIAN_SYNC.md).

기존 노트 경로 및 링크를 보존한다. Wiki는 원본 프로젝트의 코드나 학습 노트를 대체하지 않는다. 기기별 workspace 상태와 캐시는 공유하지 않는다.

- Atlas: [지식 인덱스 등록 및 운영](scripts/atlas/README.md).
