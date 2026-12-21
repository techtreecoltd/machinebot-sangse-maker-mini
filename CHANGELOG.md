# CHANGELOG

## 1.5.0 · 2026-12-22

- 구매할 때 궁금한 순서로 6장을 구성합니다. 첫 장에서 제품과 문구를 확인하고 마지막에 실제 파일 크기를 알려 줍니다.

## 1.4.1 (2026-12-21)

- 썸네일 사진을 평가하거나 구도만 제안할 때는 첨부 사진으로 바로 답합니다. 제작 요청에는 기존 제작 절차를 적용합니다.

## 1.4.0 — 2026-12-08

- 호스트별 이미지 경로 표(`references/image-hosts.md`): Codex·ChatGPT 자체 도구, Antigravity 자체 도구(참조 사진 최대 3장 한도와 3장 고르기 규칙), Claude Code 등 자체 이미지 도구가 없는 호스트에서 같은 컴퓨터의 Codex 호출, 모두 불가 시 프롬프트·구성표 전달을 한 표로 정리하고 `SKILL.md`·`workflow.md`가 이 표를 가리키게 했다.
- macOS·Linux용 `scripts/codex-image.sh`와 Codex 최소 버전(`0.167.0` 이상) 확인: Windows용 `codex-image.ps1`과 같은 계약(버전·로그인 확인 30초, 그리기 240초, 타임아웃 시 프로세스 트리 종료, 공식 앱·npm 실행 파일 검증)을 갖는 POSIX `sh` 스크립트를 더하고, 두 스크립트 모두 `0.167.0` 미만이면 `ERROR OLD_CODEX`와 업데이트 안내를 내고 멈추게 했다. `codex-image.md`의 "macOS면 프롬프트와 구성표로" 문장을 Windows·macOS·Linux 명령으로 바꿨다.
- Antigravity 지원: `scripts/build.py`가 `.antigravity-plugin/plugin.json`을 생성·검증하고, `machinebot-mini-setup`의 상시 연결이 Antigravity 전역 지침(`~/.gemini/AGENTS.md`)도 지원한다.
- `validation/test_codex_image.py`에 `OLD_CODEX`와 `codex-image.sh` 테스트를 추가했다(정식 버전 저장소와 세 파일 모두 바이트 일치).

## 1.3.0 — 2026-12-02

- Claude Code 이미지: 이미지 생성 도구가 없는 AI(Claude Code 등)에서는 Windows PC에 설치돼 ChatGPT 계정으로 로그인된 공식 Codex로 그린다(`references/codex-image.md`, `scripts/codex-image.ps1`). Codex를 읽기 전용·명령 실행 없음·플러그인 끔으로 불러 이미지 한 장만 만들게 하고, 결과 PNG를 사용자가 정한 경로로 옮긴다. 참고 사진 여러 장과 비율을 넘길 수 있다. 1.2.0까지는 Claude Code에서 프롬프트와 구성표까지만 만들었다.
- Codex 실행 파일은 세 가지만 받는다: 진단용 `MACHINEBOT_CODEX`(존재하는 .exe만), 데스크톱 앱, PATH의 npm `@openai/codex`(node로 codex.js를 직접 실행). PATH에 놓인 다른 `codex.exe`는 쓰지 않는다. 스크립트는 로그인 확인 30초, 그리기 240초 안에 스스로 끝나며(호스트 명령 제한 5분 안), 시간을 넘기면 Codex 프로세스 트리를 끝내고 `TIMEOUT`을 낸다. 출력 줄은 UTF-8이고, 참고 사진은 세로줄(`|`)로 잇는다.
- 첫 이미지 전에 한 번 "내 ChatGPT(Codex) 사용량으로 그린다"고 알린다. Codex가 없거나, 로그인돼 있지 않거나, API 키로 로그인돼 있거나, 사용량 한도에 걸리면 그 이유를 한 줄로 알리고 프롬프트와 구성표로 이어 간다. macOS 등 Windows가 아닌 환경은 지금처럼 프롬프트와 구성표까지다.
- Codex·ChatGPT처럼 이미지 도구가 있는 호스트의 동작은 바뀌지 않았다.
- 이미지를 만들지 않는 스크립트 테스트(`validation/test_codex_image.py`)를 넣었다. 스크립트와 테스트의 원본은 정식 버전 저장소다.

## 1.2.0 — 2026-12-01

- 격차판: 격차의 머신 이커머스 코드 1.6.0부터 상세 메이커는 본체와 같은 설치 문장으로 들어오는 플러그인 `ecommerce-sangse-maker`다. 격차 회원에게는 이 mini가, 이커머스의 정석 수강생에게는 같은 이름의 정식 버전(2.x)이 들어가고, 판은 격차 서버가 계정을 보고 고른다. 격차판 매니페스트와 아이콘을 `gykcha/`에 두었다(소개 규격: 머신 이커머스 코드 `docs/plugin-intro.md`). `scripts/build.py`가 격차판 이름·버전·소개 칸을 검사한다.
- 정식 버전 안내: "Standard·Pro 에디션에 들어 있다"를 "이커머스의 정석 수강생이 격차의 머신 이커머스 코드로 받는다", "격차에서 받은 mini는 수강을 시작하면 다음 업데이트 때 정식 버전으로 바뀐다"로 바꿨다.
- 상시 연결: 전역 지침에 정식 버전 블록이 남아 있고 지금 판이 mini이면(수강이 끝나 mini로 바뀐 경우) 동의를 받아 그 블록을 mini 블록으로 바꾼다.
- 제작 동작은 바뀌지 않았다.

## 1.1.2 — 2026-12-01

- Claude Code 설치: `scripts/build.py`가 `plugin.json`과 Codex 마켓플레이스에서 `.claude-plugin/marketplace.json`과 `plugins/machinebot-sangse-maker-mini/.claude-plugin/plugin.json`을 만든다. 같은 저장소를 Codex와 Claude Code가 같은 이름(`machinebot-sangse-maker-mini@machinebot-public`)과 버전으로 설치한다. 1.1.1까지는 Claude Code에서 "Marketplace file not found"로 설치되지 않았다.
- 상시 연결: `machinebot-mini-setup`이 지금 호스트의 전역 지침에 쓴다(Codex `AGENTS.md`, Claude Code `CLAUDE.md`). 1.1.1은 Claude Code에서도 Codex 파일에 써서 켜졌다고 알리지만 적용되지 않았다.
- README·시작 안내에 Claude Code 설치·업데이트·삭제와 호출 방법을 넣었다. 제작 동작과 연결 블록 내용은 바뀌지 않았다.

## 1.1.1 — 2026-11-14

- 이름 정리: ‘정식판’을 ‘정식 버전’으로 바꿨다.
- 정식 버전 안내: 정식 버전은 이커머스의 정석 수강생이 격차에서 받는 머신 이커머스 코드 Standard·Pro 에디션에 들어 있고, mini는 Lite에 들어 있다고 밝혔다. ‘운영자가 주는 별도 설치 자료’ 안내를 격차 머신 이커머스 코드 화면에서 받는 방법으로 바꿨다.
- 제작 동작은 바뀌지 않았다.

## 1.1.0 — 2026-10-08

- 설치 후 설정의 첫 화면을 사진 준비·요청·확인·수정의 30초 가이드로 변경하고 사용법 질문에서도 같은 안내를 사용한다.
- 상시 연결은 가이드와 분리된 선택 설정으로 유지한다. 온보딩은 호스트의 설정 실행으로 시작됨을 README에 명시했다.
- 결과 관련 정식판 소개는 대화당 최대 한 번, 직접 질문에는 요청 범위로 답하도록 정리했다. 소개 생략 요청과 작업·오류 해결 우선 흐름을 반영했다.
- 시작 가이드와 자주 묻는 사용·업그레이드 질문을 추가했다. 기존 배포 ZIP은 보존한다.

## 1.0.1 — 2026-10-08

- 격차의 김머신 「이커머스의 정석」 공식 강의 페이지를 확인해 두 README와 정식 버전 안내에 연결했다.
- 준비 중 문구를 실제 강의 링크로 바꾸고, 대화당 한 번 안내하는 기존 흐름을 유지했다.
- 1.0.0 배포 ZIP은 보존하고 1.0.1 ZIP과 체크섬을 추가했다.

## 1.0.0

- 머신봇 상세 메이커 mini 첫 공개 버전.
- 썸네일, 누끼, 연출, 기능 설명 컷, 6장 상세페이지와 FAQ, 외국어 상세페이지 재제작, 전체 패키지 지원.
- 결과 전달 후 대화당 한 번 정식 버전 안내.
- 요청 종류별 입구 스킬(상세페이지, 썸네일, 제품컷)과 시작 창구, 설치 직후 설정 스킬.
- 상시 연결: 동의 후 전역 AGENTS.md에 연결 블록 추가·제거.
- 스킬 호출률 평가 스크립트와 평가 문장 12개.
- 정식판 이력을 포함하지 않는 독립 공개 배포. 강의 주소 확정 전에는 링크 없이 준비 중 안내.
