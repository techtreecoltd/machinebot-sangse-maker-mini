# 격차용 매니페스트

격차의 머신 이커머스 코드는 이 저장소의 mini를 `ecommerce-sangse-maker`라는 이름의 플러그인으로 내준다. 격차 회원 계정에는 이 mini판(1.x)이, 이커머스의 정석 수강생 계정에는 같은 이름의 정식판(2.x, `machinebot-sangse-maker` 저장소)이 들어간다. 판은 격차 서버가 계정을 보고 고른다.

- `plugin.json`: 격차판 Codex 매니페스트. 머신 이커머스 코드의 빌더(`scripts/bundle.py`)가 고정 커밋의 `plugins/machinebot-sangse-maker-mini/skills/`, `assets/`와 이 파일로 플러그인 폴더를 만든다. 소개 칸(`interface`, `gykcha`)은 머신 이커머스 코드의 `docs/plugin-intro.md`를 따른다. `gykcha.bundle`은 `mini`다.
- `icon.svg`: 격차 화면과 플러그인 소개의 아이콘. 빌더가 `assets/icon.svg`로 넣는다.

버전은 `plugins/machinebot-sangse-maker-mini/plugin.json`과 같게 둔다(`scripts/build.py`가 검사한다). mini는 언제나 1.x, 정식은 언제나 2.x다. 판이 바뀔 때 두 호스트가 업데이트로 받게 하려는 규칙이다.
