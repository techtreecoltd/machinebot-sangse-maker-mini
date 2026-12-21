# 머신봇 상세 메이커 mini

판매자가 강조한 내용과 지정 문구, 수치와 예외 조건을 유지합니다. 사진에서 확인되는 쓰임은 보여주고, 제품마다 필요한 설명과 비교를 고릅니다. 판매 대상과 전략을 임의로 정하지 않습니다.

제품 사진으로 썸네일, 누끼컷, 연출컷, 기능 설명 컷, 상세페이지를 만드는 ChatGPT · Codex · Claude Code · Antigravity 플러그인입니다.

사진을 만들기 전에 구도만 확인하려면 사진을 첨부하고 “대표 사진에서 어떤 글자와 색을 살려야 할까?”라고 물어보세요. 사진을 보고 바로 답합니다.

- ChatGPT: `@`를 입력하고 **머신봇 상세 메이커 mini**를 고른 뒤 "이 사진으로 메인 썸네일 만들어 줘"처럼 요청합니다.
- Codex: `$machinebot-sangse-maker-mini 이 제품으로 상세페이지 만들어 줘`
- Claude Code: "machinebot-sangse-maker-mini로 이 제품 상세페이지 만들어 줘"처럼 평소 말로 요청합니다. Claude Code에는 자체 이미지 생성 기능이 없어서, Windows(`codex-image.ps1`)와 macOS·Linux(`codex-image.sh`)에서 이 컴퓨터의 공식 Codex(`0.167.0` 이상, ChatGPT 계정 로그인)로 그립니다. 그럴 수 없으면 프롬프트와 구성표까지 드립니다.
- Antigravity: 이 폴더(`.antigravity-plugin/plugin.json` 포함)를 `~/.gemini/config/plugins/machinebot-sangse-maker-mini`(Windows `%USERPROFILE%\.gemini\config\plugins\machinebot-sangse-maker-mini`)에 통째로 복사하고 평소 말로 요청합니다(업데이트는 새 폴더로 덮어쓰기, 삭제는 Customizations 화면 또는 해당 폴더 삭제). Antigravity 자체 이미지 도구를 쓰며, 참조 사진은 3장 한도에 맞춰 꼭 필요한 3장만 골라 넣습니다.
- 상시 연결: "상시 연결 켜 줘"라고 하면 새 대화마다 판매 이미지 요청이 자동으로 연결됩니다.

## 처음이라면

설치 후 앱의 설정(Setup)을 실행하거나 mini를 선택해 “처음인데 어떻게 써?”라고 말하세요. 제품 사진 준비, 요청 예시, 구성 확인과 수정 방법을 안내합니다. Codex에서는 `$machinebot-mini-setup 처음인데 어떻게 쓰는지 알려 줘`로 시작할 수 있습니다. 상시 연결은 선택 사항이며 동의 후 설정합니다.

제품 사진 한 장 + “메인 썸네일 한 장 만들어 줘”로 시작해 보세요. 상세페이지는 구매자가 궁금한 순서로 구성표를 확인하고 첫 장부터 검수하며 만들고, 결과는 “2번 문구를 더 짧게”처럼 수정하면 됩니다. 설치만으로 자동 안내가 뜨는지는 앱에 따라 다릅니다.

## 정식 버전이 궁금하다면

완성 결과 뒤에 작업과 관련된 정식 버전 차이를 대화당 최대 한 번 소개합니다. 강의 소개를 원하지 않으면 빼 달라고 말하면 됩니다. “정식 버전은 뭐가 달라?”, “강의는 어디서 봐?”라고 물어도 돼요. mini는 강의 가입 없이 계속 사용할 수 있습니다.

정식 버전 머신봇 상세 메이커는 이커머스의 정석 수강생이 격차의 머신 이커머스 코드로 받습니다. mini는 지금 무료로 사용할 수 있어요. → [격차 · 이커머스의 정석 — 김머신](https://www.gykcha.com/html/class_detail.php?it_id=1673617370)

설치와 점검 방법: https://github.com/techtreecoltd/machinebot-sangse-maker-mini
