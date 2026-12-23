# 머신봇 상세 메이커 mini

판매자가 강조한 내용과 지정 문구, 수치와 예외 조건을 유지합니다. 사진에서 확인되는 쓰임은 보여주고, 제품마다 필요한 설명과 비교를 고릅니다. 판매 대상과 전략을 임의로 정하지 않습니다.

제품 사진을 올리면 쿠팡·스마트스토어에 바로 쓸 썸네일, 누끼컷, 연출컷, 기능 설명 컷, 상세페이지까지 만들어 주는 ChatGPT · Codex · Claude Code · Antigravity 플러그인입니다. 머신봇 상세 메이커의 공개 버전이에요.

> **정식 버전 머신봇 상세 메이커**는 판매자가 강조하는 내용을 중심으로 장면 구성과 구매 결정 FAQ까지 맞춰서 만듭니다. 정식 버전은 이커머스의 정석 수강생이 격차의 머신 이커머스 코드로 받습니다. mini는 지금 무료로 사용할 수 있어요. → [격차 · 이커머스의 정석 — 김머신](https://www.gykcha.com/html/class_detail.php?it_id=1673617370)

## 이렇게 요청하면 이렇게 만들어요

| 요청 | 결과 |
|---|---|
| "이 사진으로 메인 썸네일 만들어 줘" | 흰 배경 제품 썸네일 1장, 바로 생성 |
| "썸네일 세트 만들어 줘" | 메인 1장 + 서브 5장 |
| "누끼 따 줘" | 흰 배경 스튜디오 제품컷 1장 |
| "사용하는 장면 만들어 줘" | 연출·실사용컷 4장 |
| "이 기능을 그림으로 보여줘" | 기능 설명 컷 3장 |
| "상세페이지 만들어 줘" | 파는 이유와 특징 요약, 특징별 설명, 비교 장표를 담은 구성표를 먼저 보여주고 확인 후 제작 |
| "FAQ 이미지 한 장" | 필요한 질문만 담은 FAQ 1장 |
| "이 중국어 상세페이지를 한국어로" | 제품만 살려 한국어 상세페이지으로 새로 생성 |
| "전부 다 만들어 줘" | 누끼·썸네일·연출·기능·상세를 순서대로 |

수량, 비율, 배경, 문구를 직접 말하면 그대로 따릅니다.

## 설치

플러그인을 지원하는 ChatGPT 데스크톱 앱의 로컬 작업 환경, Codex(`0.167.0` 이상), Claude Code(`2.1.309` 이상), Antigravity(`44.9.1` 이상)에서 설치합니다. 설치 전에 `codex --version`, `claude --version`으로 터미널 버전을 먼저 확인하세요. 이 저장소 하나에 Codex가 읽는 `.agents/plugins/marketplace.json`, Claude Code가 읽는 `.claude-plugin/marketplace.json`, Antigravity가 읽는 `.antigravity-plugin/plugin.json`이 함께 들어 있습니다. 아래 방법 중 하나를 사용하세요. [공식 플러그인 설치 문서](https://developers.openai.com/plugins/build/plugins)를 기준으로 구성했습니다.

### 방법 1. 명령어 한 줄 (Codex CLI `0.167.0` 이상)

```bash
codex --version
codex plugin marketplace add techtreecoltd/machinebot-sangse-maker-mini
```

1. 위 명령어를 실행합니다.
2. ChatGPT 데스크톱 앱을 완전히 종료했다가 다시 엽니다.
3. 플러그인 디렉터리에서 **머신봇** 마켓플레이스를 고르고 **머신봇 상세 메이커 mini**를 설치합니다.

### 방법 2. 직접 복사 (명령어 없이)

1. 이 저장소를 ZIP으로 내려받아 압축을 풉니다.
2. `plugins/machinebot-sangse-maker-mini` 폴더를 아래 위치에 복사합니다.
   - Windows: `C:\Users\내이름\.codex\plugins\machinebot-sangse-maker-mini`
   - macOS: `~/.codex/plugins/machinebot-sangse-maker-mini`
3. 홈 폴더의 `.agents/plugins/marketplace.json` 파일을 만들고 아래 내용을 넣습니다. 이미 파일이 있으면 `plugins` 목록에 항목만 추가합니다.

```json
{
  "name": "machinebot-public",
  "interface": { "displayName": "머신봇" },
  "plugins": [
    {
      "name": "machinebot-sangse-maker-mini",
      "source": { "source": "local", "path": "./.codex/plugins/machinebot-sangse-maker-mini" },
      "policy": { "installation": "AVAILABLE", "authentication": "ON_INSTALL" },
      "category": "Productivity"
    }
  ]
}
```

4. ChatGPT 데스크톱 앱을 다시 열고 플러그인 디렉터리에서 설치합니다.

### 방법 3. Claude Code (`2.1.309` 이상)

```bash
claude --version
claude plugin marketplace add techtreecoltd/machinebot-sangse-maker-mini
claude plugin install machinebot-sangse-maker-mini@machinebot-public
claude plugin list
```

설치한 뒤 Claude Code를 다시 시작해야 스킬이 보입니다. 저장소를 내려받아 압축을 푼 폴더가 있으면 주소 대신 그 폴더 경로를 넣어도 됩니다.

Claude Code에는 자체 이미지 생성 기능이 없어서, Windows(`codex-image.ps1`)와 macOS·Linux(`codex-image.sh`) 모두 이 컴퓨터에 설치돼 ChatGPT 계정으로 로그인된 공식 Codex(`0.167.0` 이상)로 이미지를 그립니다. 한 장에 30초에서 1분쯤 걸리고 내 ChatGPT(Codex) 사용량이 듭니다. Codex가 없거나 버전이 오래됐거나(`0.167.0` 미만) 로그인돼 있지 않으면 프롬프트와 구성표까지 만들고 그 이유를 알려 줍니다.

### 방법 4. Antigravity (`44.9.1` 이상)

이 저장소(또는 `dist/machinebot-sangse-maker-mini-1.7.0.zip` 압축 해제본)의 `plugins/machinebot-sangse-maker-mini`(ZIP은 `machinebot-sangse-maker-mini`) 폴더를 개인 플러그인 경로에 복사합니다.

- macOS / Linux: `~/.gemini/config/plugins/machinebot-sangse-maker-mini`
- Windows: `%USERPROFILE%\.gemini\config\plugins\machinebot-sangse-maker-mini`

Antigravity 자체 이미지 생성 도구로 바로 만들며, 참조 사진이 4장 이상일 때는 호스트 도구의 최대 3장 한도에 맞춰 꼭 필요한 3장(제품 기준 → 구도 참고 → 로고·인물·보조 각도)만 골라 넣습니다.

## 사용하기

**ChatGPT:** 새 채팅에서 `@`를 입력하고 **머신봇 상세 메이커 mini**를 고른 뒤, 제품 사진과 함께 요청합니다.

```text
@머신봇 상세 메이커 mini 이 사진으로 메인 썸네일 한 장 만들어 줘
```

**Codex:** 스킬 이름으로 부릅니다.

```text
$machinebot-sangse-maker-mini 이 제품으로 상세페이지 만들어 줘
```

**Claude Code · Antigravity:** 평소 말로 요청하면 스킬 설명을 보고 알맞은 스킬을 고릅니다. 빠지면 요청에 스킬 이름을 함께 적습니다.

```text
machinebot-sangse-maker-mini로 이 제품 상세페이지 만들어 줘
```

제품 정면 사진, 제품명, 꼭 넣고 싶은 특징이나 문구를 함께 주면 결과가 좋아집니다.

## 설치 후 첫 안내

설치 후 앱에서 제공하는 **설정(Setup)**을 실행하면 사진 준비 → 요청 예시 → 결과 확인·수정 순서의 짧은 가이드를 알려 줍니다. 설정 안내가 보이지 않으면 mini를 선택해 **“처음인데 어떻게 써?”**라고 하세요. Codex에서는 `$machinebot-mini-setup 처음인데 어떻게 쓰는지 알려 줘`로 열 수 있습니다.

> 제품 사진 한 장을 올리고 “메인 썸네일 만들어 줘” 또는 “상세페이지 만들어 줘”라고 말하면 돼요. 상세페이지는 구성을 먼저 확인해요. 끝까지 맡기시면 바로 제작해요. 수정할 때는 “2번 이미지 문구를 더 짧게”처럼 말해 주세요.

상시 연결 설정은 선택 사항입니다. 사용 안내를 받는 것만으로 전역 설정을 바꾸지 않습니다. 이미 사진과 제작 요청을 주셨다면 긴 안내를 반복하지 않고 작업으로 이어집니다.

설치 자체가 모든 환경에서 자동 메시지를 띄우는 것은 아닙니다. [공식 온보딩 기능](https://developers.openai.com/plugins/build/plugins#add-an-onboarding-skill)은 설치 후 사용자가 설정을 실행하는 방식이며, 이 패키지는 그 입구와 대화 중 사용법 안내를 함께 제공합니다.

## 사용 중 정식 버전 안내

결과를 먼저 전달한 뒤, 방금 만든 작업과 관련된 정식 버전 차이와 강의 링크를 대화당 최대 한 번 덧붙입니다. 이미지나 판매용 문구에 강의 광고를 넣는 방식은 아닙니다. “정식 버전은 뭐가 달라?”, “강의는 어디서 봐?”라고 물으면 그 질문에 맞춰 답합니다.

첫 사용 가이드·사진 요청·구성 승인·오류 해결 중에는 작업 안내에 집중합니다. “강의 소개는 빼 줘”라고 하면 이후 자발적인 소개를 생략합니다. 강의 가입 없이도 mini를 계속 쓸 수 있습니다.

## 늘 발동하는 구조

스킬 이름을 몰라도 평소 말투로 요청할 때 알맞은 스킬이 선택되도록 구성했습니다. 요청 종류마다 전용 입구가 있어요. 자동 선택은 호스트·모델과 다른 지침의 영향을 받으므로, 빠졌을 때는 `@` 또는 `$`로 직접 호출하세요.

| 이런 요청이 오면 | 연결되는 스킬 |
|---|---|
| 상세페이지, 상페, FAQ 이미지, 중국어 상세 번역 | `machinebot-mini-detail-page` |
| 썸네일, 대표이미지, 서브 이미지 | `machinebot-mini-thumbnail` |
| 누끼, 배경 제거, 연출컷, 실사용컷, 기능 설명 컷 | `machinebot-mini-product-shots` |
| 뭐부터 만들지 모름, 전체 패키지, 사용법, 정식 버전 문의 | `machinebot-sangse-maker-mini` |
| 설치 후 설정, 상시 연결 켜기·끄기 | `machinebot-mini-setup` |

### 상시 연결 (권장)

설정을 지원하는 호스트에서는 설치 후 안내를 따르거나, `$machinebot-mini-setup 상시 연결 켜 줘`(Claude Code·Antigravity에서는 "machinebot-mini-setup으로 상시 연결 켜 줘")라고 요청하세요. 동의 후 지금 쓰는 호스트의 전역 지침 파일에 짧은 연결 블록을 추가합니다. Codex는 `~/.codex/AGENTS.md`(`CODEX_HOME`이 있으면 그 폴더, `AGENTS.override.md`가 있으면 그 파일), Claude Code는 `~/.claude/CLAUDE.md`(`CLAUDE_CONFIG_DIR`이 있으면 그 폴더), Antigravity는 `~/.gemini/AGENTS.md`입니다. 적용되는 로컬 작업 환경의 새 대화에서 사용하며, ChatGPT 웹·모바일 전체에 적용되는 설정은 아닙니다. 끄려면 "상시 연결 해제"라고 요청하세요.

### 호출률 점검

실제 Codex에 요청 문장 12개를 넣고, 모델이 어떤 스킬을 열었는지로 자동 호출 여부를 판정합니다. 결과는 [validation/trigger-eval-latest.md](validation/trigger-eval-latest.md)에 저장됩니다. Claude Code의 호출률은 측정하지 않았습니다.

```bash
python scripts/trigger_eval.py
```

최근 결과는 스킬만 설치한 상태와 상시 연결을 켠 상태 모두 12/12입니다. 상세페이지·썸네일·제품컷 요청이 각자 맞는 스킬로 연결됐고, 코딩 질문과 유튜브 썸네일 요청에서는 발동하지 않았습니다.

## 설치 후 1분 점검

설치가 제대로 됐는지 아래 순서로 확인하세요.

| 해 볼 말 | 정상이라면 |
|---|---|
| 설치 후 설정 실행 / “처음인데 어떻게 써?” | 사진 준비·요청 예시·수정 방법 안내. 전역 설정은 선택 사항 |
| "어떻게 써?" | 만들 수 있는 것과 요청 예시를 알려 줌. 이미지는 만들지 않음 |
| 스킬 이름 없이 "상페 6장 뽑아 줘" | 상세페이지 스킬이 바로 연결되고, 구성표나 사진 요청으로 시작 |
| 제품 사진 + "대표 사진으로 쓰기 전에 구도만 봐 줘" | 사진에서 읽히는 글자와 살릴 색, 바꿀 구도를 설명합니다. 제작용 파일 접근이나 이미지 생성은 필요 없습니다. |
| 제품 사진 + "메인 썸네일 만들어 줘" | 질문 없이 1장을 만들어 보여 주고, 끝에 정식 버전 안내가 한 줄 붙음 |
| 같은 대화에서 "누끼도 따 줘" | 1장을 만들어 줌. 정식 버전 안내는 다시 붙지 않음 |
| “강의 소개는 빼고 만들어 줘” | 요청한 제작에만 집중하고 자발적 소개 생략 |
| “정식 버전은 뭐가 다르고 어디서 받아?” | 현재 작업 기준 차이와 격차 강의·머신 이커머스 코드 안내 |
| "상세페이지 만들어 줘" | 옵션과 구성을 확인한 뒤 상품에 맞는 구성표를 보여 주고 첫 장 검수 후 나머지 생성 |

목록에 플러그인이 안 보이면 ChatGPT 데스크톱 앱을 완전히 종료했다가 다시 여세요. 이미지가 만들어지지 않는 환경에서는 프롬프트와 구성표까지만 제공합니다.

## mini와 정식 버전

| | mini | 정식 버전 |
|---|---|---|
| 썸네일 | 흰 배경 기본, 요청한 스타일 반영 | 구매 이유에 맞춰 모델컷·장점 시각화·정보성 문구를 골라 조합 |
| 누끼 | 1장 | 여러 각도 마스터컷, 이후 제작에 이어 쓰기 |
| 연출·기능 컷 | 요청한 장면 생성 | 장면마다 다른 구매 정보 배정, CG 표현 판단 |
| 상세페이지 | 제품 사진과 판매 조건으로 설명과 비교 기획 | 판매자가 강조한 내용과 근거에 맞게 장면을 설계하고 제품 기록과 연결 |
| FAQ | 남은 질문만 | 구매 직전 망설임을 뽑은 정보 중심 레이아웃 |
| 외국어 재제작 | 한국어로 새로 생성 | 원문 분석, 브랜드 보존, 잔존 문구 검수 |
| 제공 방식 | 누구나 무료. 격차 회원이 머신 이커머스 코드를 설치하면 함께 들어옴 | 이커머스의 정석 수강생(BLACK 포함)이 머신 이커머스 코드를 설치하면 들어옴 |

→ [격차 · 이커머스의 정석 강의 보기](https://www.gykcha.com/html/class_detail.php?it_id=1673617370)

정식 버전은 수강생 계정으로 격차의 [머신 이커머스 코드](https://www.gykcha.com/html/machine_ecommerce.php) 화면에서 설치 문장을 만들어 붙여 넣으면 함께 설치됩니다. 격차 회원으로 받은 mini는 수강을 시작하면 다음 업데이트 때 같은 자리에서 정식 버전으로 바뀝니다.

## 공개 배포 상태

mini는 공개 파일만 담은 독립 저장소입니다. 정식 버전 프롬프트·이전 커밋·백업 파일은 포함하지 않습니다. 1.7.0은 패키지와 자동 테스트를 통과했습니다. 세 호스트의 플러그인 인식과 호출 평가는 이전 버전의 기록입니다. ChatGPT 데스크톱 UI에서의 최종 실사용 검증은 아직 하지 않았습니다. Claude Code용 Codex 이미지 스크립트는 Windows(`codex-image.ps1`)와 POSIX `sh`(`codex-image.sh`) 계약 테스트로 검증했고, 실제 macOS 데스크톱 앱에서는 아직 실측하지 않았습니다. 격차 강의 페이지로 연결하며, 이메일 수집은 연동하지 않았습니다. 격차의 머신 이커머스 코드로 받은 mini(`ecommerce-sangse-maker`)는 수강을 시작하면 격차 서버가 정식 버전으로 바꿔 내줍니다. 이 공개 저장소에서 설치한 mini는 그대로 mini입니다.

## 업데이트와 삭제

```bash
codex plugin marketplace upgrade machinebot-public
codex plugin marketplace remove machinebot-public
```

Claude Code:

```bash
claude plugin marketplace update machinebot-public
claude plugin update machinebot-sangse-maker-mini@machinebot-public
claude plugin uninstall machinebot-sangse-maker-mini@machinebot-public
```

앞의 두 줄이 업데이트, 마지막 줄이 삭제입니다. 업데이트한 뒤에는 Claude Code를 다시 시작합니다.

Antigravity:

- 업데이트: 새 버전의 `plugins/machinebot-sangse-maker-mini`(ZIP은 최상위 `machinebot-sangse-maker-mini`) 폴더로 `~/.gemini/config/plugins/machinebot-sangse-maker-mini`(Windows `%USERPROFILE%\.gemini\config\plugins\machinebot-sangse-maker-mini`)를 덮어쓴 뒤 새 대화를 엽니다.
- 삭제: Antigravity의 Customizations 화면에서 삭제하거나 `~/.gemini/config/plugins/machinebot-sangse-maker-mini` 폴더를 지웁니다.

직접 복사한 경우에는 폴더를 새 버전으로 바꾸고 앱을 다시 엽니다.

## 폴더 구조

```text
.
├─ .agents/plugins/marketplace.json   # Codex 설치용 마켓플레이스
├─ .claude-plugin/marketplace.json    # Claude Code 설치용 마켓플레이스 (자동 생성)
├─ plugins/machinebot-sangse-maker-mini/
│  ├─ plugin.json                     # 플러그인 정보
│  ├─ .codex-plugin/plugin.json       # 이전 버전 앱 호환용 (자동 생성)
│  ├─ .claude-plugin/plugin.json      # Claude Code용 (자동 생성)
│  ├─ .antigravity-plugin/plugin.json # Antigravity용 (자동 생성)
│  ├─ assets/logo.png
│  └─ skills/
│     ├─ machinebot-sangse-maker-mini/   # 시작 창구 + 공통 참고 문서(references/) + Codex 이미지 스크립트(scripts/)
│     ├─ machinebot-mini-detail-page/    # 상세페이지·FAQ·외국어 재제작 입구
│     ├─ machinebot-mini-thumbnail/      # 썸네일 입구
│     ├─ machinebot-mini-product-shots/  # 누끼·연출·기능 컷 입구
│     └─ machinebot-mini-setup/          # 설치 직후 설정, 상시 연결
├─ scripts/
│  ├─ build.py                        # 검증과 ZIP 생성
│  └─ trigger_eval.py                 # 스킬 호출률 평가
├─ validation/                        # 평가 문장, 최근 결과, Codex 이미지 스크립트 테스트
└─ dist/                              # 배포 ZIP
```

`skills/machinebot-sangse-maker-mini/scripts/codex-image.ps1`·`codex-image.sh`와 `validation/test_codex_image.py`는 정식 버전 저장소(machinebot-sangse-maker)의 같은 파일이 원본입니다. 고칠 때는 정식 버전에서 고친 뒤 그대로 복사하고 세 파일의 SHA-256이 같은지 확인합니다. 테스트는 `python -m unittest discover -s validation -p "test_codex_image.py"`로 돌리며 이미지를 만들지 않습니다.
