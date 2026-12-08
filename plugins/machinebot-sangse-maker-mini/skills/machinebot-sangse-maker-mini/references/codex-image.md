# 이미지 도구가 없을 때: Codex로 그리기

지금 대화의 AI에 자체 이미지 생성 도구가 없을 때(Claude Code 등)만 이 문서를 따른다. 호스트별 전체 분기(Codex·ChatGPT 자체 도구, Antigravity 자체 도구와 참조 사진 3장 규칙, Claude Code → 같은 컴퓨터의 Codex, 모두 안 될 때 프롬프트·구성표)는 [호스트별 이미지 경로](image-hosts.md)를 따른다.

사용자 컴퓨터에 설치돼 ChatGPT 계정으로 로그인된 공식 Codex(`0.167.0` 이상)가 대신 그린다. 한 장에 30초에서 1분쯤 걸리고 사용자의 ChatGPT(Codex) 사용량이 든다. Windows에서는 `scripts/codex-image.ps1`(PowerShell), macOS·Linux에서는 `scripts/codex-image.sh`(POSIX `sh`)를 실행한다. 셸 명령을 실행할 수 없는 환경이면 "이 환경에서는 로컬 Codex를 실행할 수 없어 프롬프트와 구성표로 드릴게요"라고 한 줄로 알리고 프롬프트와 구성표를 전달한다.

## 그리는 법

1. 첫 장을 그리기 전에 한 번만 알린다: "이미지는 이 컴퓨터의 Codex로 그려서 내 ChatGPT(Codex) 사용량이 들어요." 장마다 되풀이하지 않는다.
2. 이미지마다 프롬프트를 작업 폴더의 UTF-8 텍스트 파일로 저장한다. 예: `prompts/01-thumbnail.txt`.
3. 운영체제에 맞는 아래 명령을 실행한다. `<허브>`는 이 문서가 든 `references` 폴더의 상위 폴더, 곧 `machinebot-sangse-maker-mini` 스킬 폴더의 절대 경로다. 명령 시간 제한은 5분(300000ms)으로 둔다. 스크립트는 그 안에 스스로 끝난다(버전·로그인 확인 최대 30초, 그리기 최대 240초). 그리기가 240초를 넘으면 Codex를 끝내고 `ERROR TIMEOUT`을 낸다.

Windows(PowerShell):

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "<허브>/scripts/codex-image.ps1" -PromptFile "<작업 폴더>/prompts/01-thumbnail.txt" -Out "<작업 폴더>/01-thumbnail.png" -Image "<제품 사진 1>|<제품 사진 2>" -Aspect 1:1
```

macOS / Linux(POSIX `sh`):

```sh
sh "<허브>/scripts/codex-image.sh" -PromptFile "<작업 폴더>/prompts/01-thumbnail.txt" -Out "<작업 폴더>/01-thumbnail.png" -Image "<제품 사진 1>|<제품 사진 2>" -Aspect 1:1
```

- `-Out`(`--out`): 사용자가 정한 작업 폴더와 파일 이름. 정하지 않았으면 제품 사진이 있는 폴더에 `01-thumbnail.png`처럼 번호와 용도로 짓는다.
- `-Image`(`--image`): 참고 사진. 여러 장이면 세로줄(`|`)로 잇는다. 쉼표나 띄어쓰기가 든 경로도 그대로 쓴다. 사진 없이 그리면 뺀다.
- `-Aspect`(`--aspect`): 너비:높이 비율(1:1, 3:4, 2:3, 1:2, 16:9 등). 픽셀 크기는 Codex가 정한다(확인한 값: 1:1은 1254×1254, 2:3은 1024×1536, 1:2는 887×1774). 정해진 픽셀 규격이 있으면 그 비율로 그린 뒤 비율을 지켜 크기만 바꾼다.
- 한 장씩 그린다. 두 장까지는 동시에 실행해도 된다.

4. 마지막 줄이 `OK`로 시작하면 `-Out`으로 넘긴 경로의 파일을 열어 보고 [작업 흐름](workflow.md) 4단계대로 확인한다.
5. `ERROR <코드>`이면 아래 표대로 한 줄 알리고 다음 행동을 한다. 그리지 못한 이미지는 만들었다고 말하지 않는다.

| 코드 | 사용자에게 | 다음 행동 |
|---|---|---|
| `NO_CODEX` | "이 컴퓨터에 Codex가 없어 이미지를 그릴 수 없어요." | Codex 앱 설치(https://openai.com/codex/) 또는 `npm i -g @openai/codex@latest`를 안내하고, 지금은 프롬프트와 구성표를 전달한다. |
| `OLD_CODEX` | "이 컴퓨터의 Codex 버전이 오래돼(0.167.0 이상 필요) 이미지를 그릴 수 없어요." | 데스크톱 앱 업데이트 또는 `npm i -g @openai/codex@latest`를 안내하고, 지금은 프롬프트와 구성표를 전달한다. 업데이트한 뒤 다시 그린다. |
| `NOT_LOGGED_IN` | "Codex에 로그인돼 있지 않아 이미지를 그릴 수 없어요." | Codex 앱을 열어 ChatGPT 계정으로 로그인하도록 안내한다(터미널에서는 `codex login`). 로그인 전에는 프롬프트와 구성표를 전달하고, 로그인하면 다시 그린다. |
| `NOT_CHATGPT` | "Codex가 API 키로 로그인돼 있어 요금이 따로 나갈 수 있어서 그리지 않았어요." | ChatGPT 계정으로 다시 로그인하도록 안내하고, 지금은 프롬프트와 구성표를 전달한다. |
| `LIMIT` | "ChatGPT(Codex) 사용량 한도에 걸렸어요." | 남은 장은 프롬프트와 구성표로 계속 전달하고, 한도가 풀리면 다시 그리자고 한다. |
| `BAD_INPUT` | 따로 알리지 않는다. | 프롬프트 파일, 참고 사진 경로, 비율을 고쳐 한 번 다시 실행한다. 또 나면 그 이유를 한 줄로 알린다. |
| `TIMEOUT`, `FAILED`(버전·로그인 확인이 끝나지 않은 경우 포함) | "Codex가 이번 이미지를 만들지 못했어요(이유 한 줄)." | 한 번만 다시 실행한다. 또 실패하면 그 장은 프롬프트로 전달한다. |
