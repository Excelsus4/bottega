<div align="center">

<p align="center">
  <img src="https://upload.wikimedia.org/wikipedia/commons/3/3a/Color_olivi_%28BM_1948%2C0410.4.204%29.jpg" height="220" alt="유화 공방(Color Olivi) — 얀 판 데르 스트라트(스트라다누스), 1590년경" />
  &nbsp;&nbsp;
  <img src="https://upload.wikimedia.org/wikipedia/commons/c/c0/Giorgio_Vasari_-_St_Luke_Painting_the_Virgin_-_WGA24311.jpg" height="220" alt="성모자를 그리는 성 루카 — 조르조 바사리, 1565년경" />
  &nbsp;&nbsp;
  <img src="https://upload.wikimedia.org/wikipedia/commons/b/bc/Andrea_del_Verrocchio%2C_Leonardo_da_Vinci_-_Baptism_of_Christ_-_Uffizi.jpg" height="220" alt="그리스도의 세례 — 베로키오와 젊은 레오나르도 다 빈치의 보테가 합작, 1475년경" />
</p>

# 🏛️ Bottega (보테가)

### *기준을 스스로 도출하고, 팀장처럼 과감히 쳐내며, 실제 매체로 공부하고, 블라인드로 검수하는 공방 스킬*

<p>
  <a href="./README.md">English</a> · <a href="./README.ko.md"><strong>한국어</strong></a>
</p>

<p>
  <img src="https://img.shields.io/badge/%EC%BD%94%EC%96%B4_%EA%B5%AC%EC%84%B1-%ED%8F%89%EB%AC%B8_%ED%8C%8C%EC%9D%BC_2%EA%B0%9C-8E2F21?style=for-the-badge" alt="평문 파일 2개" />
  <img src="https://img.shields.io/badge/%EC%BD%94%EC%96%B4_%EC%9D%98%EC%A1%B4%EC%84%B1-0-5C4E3F?style=for-the-badge" alt="코어 의존성 0" />
  <img src="https://img.shields.io/badge/%EC%9B%8C%ED%81%AC%ED%94%8C%EB%A1%9C%EC%9A%B0-%EC%9E%90%EA%B8%B0%EC%83%9D%EC%84%B1_%EA%B3%B5%EB%B0%A9-2F5D62?style=for-the-badge" alt="자기생성 공방" />
  <img src="https://img.shields.io/badge/%EC%A7%80%EC%9B%90_%EC%97%90%EC%9D%B4%EC%A0%84%ED%8A%B8-Claude_Code_%7C_Antigravity_%7C_Codex-B83B2A?style=for-the-badge" alt="Claude Code, Antigravity, Codex CLI" />
</p>

> *'보테가(Bottega)'는 르네상스 거장의 공방입니다 — 거장(디렉터)이 작품의 고삐를 쥐고 방향을 결정하는 동안, 도제와 장인들이 자연을 직접 관찰해 습작을 쌓고, 밑층이 잠기기 전엔 채색으로 넘어가지 않으며, 완성 전 서로 냉정하게 검수하던 제작 현장입니다.*
>
> **Bottega**(`/bottega`, `/btg`)는 **평문 코어 파일 2개**로 동작하는 자기생성(Self-Deriving) 크래프트 워크플로우 스킬입니다 — **하드코딩된 도메인 체크리스트 0개, 포크 가능한 레퍼런스 기준점, 이중 블라인드 검수.**

</div>

---

## 🔥 문제의식: AI 결과물이 어딘가 설득력 없는 이유는 기법이 아니라 '누락된 중간 절차'다

AI 에이전트에게 지형·3D 에셋·캐릭터 애니메이션·VFX·UI·룩뎁처럼 높은 완성도가 필요한 작업을 맡기면 거의 예외 없이 양극단 중 하나로 무너집니다:

1. **균질한 슬롭 (과소 지시):** 실제 레퍼런스 공부와 저해상도 구조 잠금 없이 곧바로 최종 디테일로 직행해, 화면 전체를 고르게 채우는 '노이즈 수프'를 만들거나, 정적 사진 몇 장으로 움직임의 타이밍을 교과서처럼 추정합니다.
2. **체크리스트 연극 (과잉 지시):** 이를 막겠다고 괄호 예시 목록과 100줄짜리 절차 매뉴얼을 프롬프트에 쏟아부으면, 플래그십 모델이 깊이 생각하는 대신 *"적힌 예시만 채우고 끝내자"* 모드로 굳어 버리며 정작 실제 카메라 거리·척도·물리 설득력은 놓칩니다.

인간 최정상 스튜디오는 모든 분야에 통하는 거대한 설문지 하나로 일하지 않습니다. 작업을 시작하기 전에 **덕후가 무엇에 가슴이 뛰는지**, **세계 최고 팀은 어떤 순서로 일하고 무엇을 절대 양보하지 않는지**, **실제 카메라와 제약 앞에서 무엇을 쳐내야 하는지**, 그리고 **실제 사진·영상이 어떻게 움직이는지**부터 파고듭니다.

---

## 🏛️ Bottega 작동 원리: 의뢰 진입 + 5단계 자기생성 공방 루프

**Bottega**는 도메인별 매뉴얼을 미리 하드코딩하는 대신, **의뢰인(Patron)**(최소 의도 전달) · **마스터(Master)**(절삭·관찰·제작·중재를 맡는 메인 세션) · **격리 도제(Isolated Apprentices)**(탐색·스카우트·블라인드 검수를 맡는 새 컨텍스트 서브에이전트) 3역할로 공방을 운영합니다:

<p align="center">
  <img src="./assets/architecture.svg" alt="Bottega 5단계 자기생성 크래프트 공방 아키텍처 다이어그램" width="100%" />
</p>

> **진입 — 최소 의도 의뢰 *(의도·캐논·제약만 전달)*:** **무엇을 만들/공부할지**, **실제 타깃 맥락·스케일**, **정전(캐논)**, **하드 제약**만 짧게 전달합니다(**How-to 절차 0건 · 괄호 예시 0건 · 기존 실패 WIP/반려 스크린샷 차단**). `--study-only`로 검증된 기준점에서 깔끔하게 멈추거나, `--from-checkpoint <dir>`로 기존 기준점에서 곧바로 Phase 4 제작을 시작할 수 있습니다. 치트시트·레퍼런스 라이브러리는 같은 계열 작업을 **최소 3회 완주한 뒤**에만 외적으로 증류합니다.

1. **Phase 1 — 자기생성 탐색 *(깨끗한 격리 인터뷰 2건 병렬)*:**
   - **덕후 렌즈:** *"이것을 정말 좋아하는 덕후라면 무엇이 좋고, 무엇이 잘 구현되면 가슴이 뛰고, 무엇이 틀리면 화가 나며, 어디까지 극적·양식적 과장이 납득 가능한가?"* → **매력 훅 · 탐색 축 · 분노(탈락) 기준 · 과장 허용선**을 스스로 도출합니다.
   - **전문가 팀 렌즈:** *"이 작업을 백지에서 만드는 세계 최고 팀에는 어떤 직군이 있고, 각자 무엇을 중시하며, 어떤 순서와 껍질 벗긴 중간 확인으로 작업하는가?"* → **도메인 맞춤형 공정 순서 · 패스 게이트 · 전문가 검수 기준**을 스스로 설계합니다.
2. **Phase 2 — 팀장 고삐 잡기 *(채택·절삭 및 리빙 캐논)*:**
   - 마스터는 덕후와 전문가가 쏟아낸 이상적 요구를 그대로 다 받지 않고, 실제 카메라·해상도·예산·캐논에 비춰 **살릴 것(Adopted)**과 **쳐낼 것(Cut + 쓴소리 이유)**, 공정 순서, 껍질 벗긴 게이트, 채택된 검수 기준을 **`charter.md`**로 확정합니다.
   - 4대 보편 크래프트 불변식을 교조적 체크리스트가 아닌 원리로 적용합니다: **힘의 충돌(Tension)** · **인과 흔적 & 리빙 캐논(구식 꼼수의 설정 합리화 금지, 새로 확정된 설득력 있는 결정은 `Living Canon Deltas`로 분리해 위로 환류)** · **여백 → 명사 → 형용사 → 감산(Hierarchy)** · **껍질 벗긴 게이트(Stripped-View Gate)**.
3. **Phase 3 — 본래 매체 레퍼런스 공부 *(격리 스카우트 → 포크 가능한 기준점)*:**
   - 확정된 *'가슴 뛰는 요소'* 목록을 격리된 스카우트에게 넘겨 탐색·노이즈 제거를 처리하므로, 잡다한 검색 로그가 마스터 컨텍스트를 오염시키지 않습니다.
   - **본래 매체 & 로컬 학습 권리 원칙:** 정적 조형·지형·건축·룩뎁은 실사 사진·항공 기록·거장 작품(`10:1` 선별 깔때기 목표 + 부족한 축 갭 보충, AI 슬롭·워터마크 기각)으로, 움직임·애니메이션·VFX는 **실제 영상 클립 원본 그대로**(2단계 깔때기: 썸네일 선별 → 핵심 구간 다운로드 → 직접 관찰, 정적 사진으로 타이밍 추정 금지)로 공부합니다. 수집 자료는 **오직 로컬 관찰·학습 용도**로만 쓰며(외부 재배포·프로덕션 번들 금지), 퍼블릭 도메인·오픈 라이선스 아카이브를 우선해 모든 로컬 파일명·구간과 출처 URL·라이선스 메모를 `sources.csv`에 기록합니다.
   - 마스터가 경량 축소 프록시로 직접 육안 검증(고해상도 원본은 디스크에 보존해 인라인 미디어 예산 초과 방지)한 뒤 Phase 5 이중 블라인드 검수를 거쳐 검증된 **포크 가능한 기준점**(`charter.md`, `study.md`, `sources.csv`, 미디어, 선택적 정적 로컬 뷰어)을 잠급니다. `--study-only` 모드에서는 여기서 프로덕션 레포를 건드리지 않고 종료합니다.
4. **Phase 4 — 도메인 맞춤 단계 제작 및 과감한 백트랙 *(Full Workshop & 포크 제작)*:**
   - `charter.md`의 공정 순서대로 저해상도 골격·여백·주 앵커부터 잠그며, 매 단계 실제 타깃 거리에서 껍질 벗긴 뷰로 검증합니다.
   - **과감한 백트랙 원칙:** 하위 단계에서 구조·인과·척도 모순이 드러나면 망가진 산출물 위에서 땜질하지 않고, 바로 쳐낸 뒤 원인이 생긴 상위 단계(또는 Phase 3 기준점 재포크)로 돌아갑니다.
5. **Phase 5 — 이중 블라인드 검수 및 정직한 공백 보고 *(독립 검수자 2명 병렬)*:**
   - **검수자 A — 블라인드 결함 사냥꾼:** 오직 실제 산출물/미디어(`charter.md` 제외)와 예시·체크리스트가 0건인 결함 사냥 원칙(*"틀리고 깨지고 척도가 어긋나고 근거가 없거나 설득력이 무너지는 결함만 찾아라"*)만 받습니다. **PASS/FAIL 판정·점수·칭찬·권고안 금지** — 심각도순 결함 목록만 반환합니다.
   - **검수자 B — 전문가·덕후 다면 검수자:** 산출물과 함께 오직 `charter.md`에서 채택된 전문가 기준·덕후 분노선·과장 경계·실제 타깃 거리 제약만 받아 각 관점의 결함과 누락을 짚어냅니다.
   - 판정은 검수자가 아니라 마스터가 내리며(게이트당 **최대 2라운드** 상한), 유효 결함을 보강·재검증한 뒤 남은 소스 편중·각도 공백·매체/도구 한계·검수 독립성(교차 모델 여부)까지 숨기지 않고 사용자의 언어로 정직하게 보고합니다.

---

## ⚡ 이해를 돕는 예시 시나리오: 대구경 함포·전차 사격 외부 연출 레퍼런스 공부

> **예시 시나리오:** 35°~45° 부감 전략 게임의 주포 발사 외부 시각 연출(포신 반동, 차체 질량감, 화염, 연기, 탄피 배출)을 원경(1×)과 클로즈업(3×) 양쪽에서 묵직하게 보이도록 제작하기 전 레퍼런스를 공부하는 상황.

| 방식 | 흔히 벌어지는 일 | 전형적 결과 |
|---|---|---|
| **직접 생성 / 정적 추정** *(탐색 없음)* | 실사 영상 없이 교과서 수치("화염 3프레임, 원형 충격파, 반짝이는 황동 궤적")로 추정 | 장난감 같은 원형 충격파, 아이템처럼 빛나는 탄피, 플라스틱처럼 통째로 들썩이는 선체 |
| **과잉 절차 프롬프트** *(긴 체크리스트 + 예시)* | 에이전트가 적힌 항목 채우기에 급급해 맞지 않는 대체 클립으로 타협하고, 자가 검수에선 "깔끔하다"며 통과 | 빗나간 대체 클립 혼입, 앞부분 역재생 편집이나 부감 각도 부재 미적발 |
| **Bottega** *(덕후 + 전문가팀 → 마스터 절삭 → 실제 영상 스카우트 → 이중 블라인드 검수)* | 덕후 렌즈가 핵심 매력(*"불이 꺼진 뒤 바닥·수면에 남는 무게"*, *"어두워지는 면이 살아있는 황동"*)을 도출하고, 마스터가 가짜 충격파·상시 궤적을 선제 절삭. 스카우트가 부감·함상 실사 기록영상을 엄선하고, 블라인드 검수자가 역재생 구간·타임스탬프 오차를 **적발**하면 마스터가 보강·수정 | **포크 가능한 기준점**(`charter.md`, `study.md`, `sources.csv`, 선별 클립) 확보: 1×/3× 거리 판독 검증, 보정된 타임스탬프, 그리고 남은 각도 공백까지 투명하게 공시 |

<details>
<summary><strong>📄 최소 의도 브리프 및 블라인드 결함 사냥 프롬프트 미리보기 펼치기</strong></summary>

<br/>

#### 공방에 들어가는 입력 (Template 1 — 최소 의도 브리프)
```markdown
### Patron Commission
- **Subject:** Exterior heavy-cannon firing visuals covering barrel recoil, hull inertia, muzzle flash, smoke drift, and casing ejection
- **Mode:** Study-Only
- **Target Context & Scale:** 35-45 deg overhead strategy camera requiring 1x zoomed-out readability and 3x close-up inspection
- **Authoritative Canon:** Project style guide silhouette and readability rules; zero legacy WIP inspected
- **Hard Constraints & Output Boundary:** Exterior visual craft only; save strictly under /abs/path/to/study/cannon_vfx/; keep production repo read-only
```

#### 산출물을 감사하는 프롬프트 (Template 5A — 예시 0건 블라인드 결함 사냥꾼)
```text
Respond in Korean.

Inspect only the artifacts below:
/abs/path/to/study/cannon_vfx/study.md, /abs/path/to/study/cannon_vfx/sources.csv, /abs/path/to/study/cannon_vfx/clips/

Find only what is wrong, broken, contradictory, out-of-scale, unsupported by evidence, or collapses believability.
List every defect ordered by severity with concrete observable evidence.
Do not write a PASS/FAIL verdict, a numeric score, praise, or next-step recommendations. Do not edit files.
```

</details>

---

## 🎯 언제 쓰면 좋은가 (그리고 언제 쓰지 말아야 하는가)

- **새로운 지형·유닛·캐릭터·애니메이션·VFX·오디오 계열의 첫 대표 원형을 잡을 때** — 먼저 `--study-only`로 깨끗하고 이중 검수된 **포크 가능한 기준점**(`charter.md`, `study.md`, `sources.csv`, 미디어)을 만들어 두면 이후 `--from-checkpoint` 제작들이 그 위에서 바로 분기할 수 있습니다.
- **AI 산출물이 "그럴듯한데 설득력이 없을 때"** — 균일한 장식 도배, 실게임 거리에서의 가독성 붕괴, 정적 사진 기반의 가짜 모션 타이밍, 세계관과 따로 노는 조형을 구조적으로 끊어낼 때.
- **익숙하지 않은 크래프트 영역에 들어갈 때** — 뻔한 체크리스트 대신 덕후의 눈과 세계 최고 전문 팀의 절차를 먼저 도출해 기준선 자체를 끌어올리고 싶을 때.

일상적인 버그 수정, 국소 리팩터링, 단순 조회에는 쓰지 마세요. 착수 전 Go/No-Go 리스크 검토는 [Sinopia](https://github.com/Excelsus4/sinopia), 도메인 경계를 깨는 아이디어 발산은 [Sfumato](https://github.com/Excelsus4/sfumato), 다중 이해관계 트레이드오프 심의는 [Senato](https://github.com/Excelsus4/senato), 구현 후 코드 디프 결함 감사는 [Sprezzatura](https://github.com/Excelsus4/sprezzatura)가 더 적합합니다.

---

## 🚀 설치 및 사용법 (평문 코어 파일 2개 · 코어 의존성 0)

Bottega 스킬 코어에 필요한 모든 파일은 [`skill/bottega/`](./skill/bottega/) 아래 **검사 가능한 평문 파일 2개**뿐입니다 *(참고: 영상 본래 매체 레퍼런스 공부는 영상 모달을 지원하는 호스트나 `ffmpeg` 같은 로컬 미디어 도구가 필요하며, 지원되지 않는 환경에서는 정적 사진으로 억지 추정하지 않고 한계를 명시합니다)*:
- [`SKILL.md`](./skill/bottega/SKILL.md) — 5단계 자기생성 공방 프로토콜, 실행 모드(`--study-only` / Full Workshop / `--from-checkpoint`), 마스터 절삭 불변식, 과감한 백트랙, 크로스 에이전트 격리 규칙
- [`references/prompt_templates.md`](./skill/bottega/references/prompt_templates.md) — 다국어 자동 현지화(`{USER_LANGUAGE}`) 기반 최소 브리프 · 덕후/전문가팀 인터뷰 · 마스터 절삭 헌장(`charter.md`) · 본래 매체 스카우트 · 이중 블라인드 검수 · 정직한 공백 보고 템플릿

**Claude Code**에서는 플러그인 매니페스트로 바로 설치할 수 있으며, 로컬 체크아웃에서 설치 스크립트를 실행할 수도 있습니다:

```bash
# Claude Code (마켓플레이스 원스텝 설치, v2.1.275+)
/plugin install bottega --marketplace Excelsus4/bottega
```

```bash
# macOS / Linux / Git Bash (로컬 bottega 체크아웃에서 실행)
bash tools/install.sh --dry-run
bash tools/install.sh --target claude                # claude | agy | codex | all | auto
bash tools/install.sh --target agy --agy-mode plugin # agy 기본값 (또는 --agy-mode skill)
```

```powershell
# Windows PowerShell 5.1+ / PowerShell 7
powershell -ExecutionPolicy Bypass -File tools\install.ps1 -DryRun
powershell -ExecutionPolicy Bypass -File tools\install.ps1 -Target all
```

<details>
<summary>수동 복사 설치 (설치 스크립트 없이)</summary>

`bottega/bottega` 중첩을 막기 위해 기존 폴더가 있다면 먼저 제거한 뒤 복사하세요:

```bash
# Claude Code (+ /bottega, /btg 슬래시 커맨드)
mkdir -p ~/.claude/skills ~/.claude/commands
rm -rf ~/.claude/skills/bottega
cp -r skill/bottega ~/.claude/skills/bottega
cp commands/*.md ~/.claude/commands/

# Antigravity (agy) — 스킬 모드 (네이티브 플러그인 모드는 tools/install.* 사용)
mkdir -p ~/.gemini/config/skills
rm -rf ~/.gemini/config/skills/bottega
cp -r skill/bottega ~/.gemini/config/skills/bottega

# Codex CLI
mkdir -p ~/.codex/skills
rm -rf ~/.codex/skills/bottega
cp -r skill/bottega ~/.codex/skills/bottega
```

</details>

### 실행 예시 및 크로스 에이전트 격리

대상 워크스페이스에서 에이전트를 열고 Bottega를 명시적으로 호출하세요:

```text
/bottega --study-only 45도 부감 해양 선원 캐릭터를 위해 실제 붉은여우 움직임을 영상 중심으로 공부해줘 (레포 외부 ../studies/fox_study/ 저장)
/btg --from-checkpoint ../studies/fox_study/ 저장된 charter 기준으로 갑판 대기(idle) 애니메이션 패스를 제작해줘
```

| 호스트 | 호출 방식 | 깨끗한 서브에이전트 격리 (탐색·스카우트·검수) | 포크 가능한 기준점 |
|---|---|---|---|
| **Claude Code** | `/bottega` 또는 `/btg` | 병렬 새 비포크 `Agent` 서브에이전트 (탐색·검수에 `subagent_type: "fork"` 금지; 외부 교차 모델 미구성 시 단일 패밀리 격리 공시) | 완전한 기준점 폴더(`charter.md`, `study.md`, `sources.csv`, 미디어)를 `--from-checkpoint <dir>`로 재사용 |
| **Antigravity (`agy`)** | `/bottega` *(플러그인 또는 스킬)* | 병렬 `invoke_subagent` (새 컨텍스트; 인터뷰·검수 읽기 전용) 또는 호스트 크로스 프로바이더 위임 | 디스크의 기준점 폴더 + 호스트 지원 시 네이티브 세션 `fork` |
| **Codex CLI** | `bottega` 스킬 | 인터뷰·검수: 전용 `mktemp -d` `<unique-temp-subdir>`에서 절대 경로로 `codex exec --skip-git-repo-check -C <unique-temp-subdir> -s read-only --ephemeral` (완료 후 `<unique-temp-subdir>`만 삭제); 스카우트는 `{OUTPUT_DIRECTORY}`로만 쓰기 제한 | 디스크의 기준점 폴더를 `--from-checkpoint <dir>`로 재사용 |

### 로컬 개발 검증

테스트 스위트는 Python 3.9+ 표준 라이브러리(`unittest`)만 사용합니다:

```bash
python3 -m unittest tools/test_tools.py -v
```

---

## 🧩 르네상스 크래프트 스킬 스위트

Bottega는 제작의 각 단계에 엄격한 컨텍스트 경계를 세우는 무의존성 **르네상스 크래프트 스위트**의 일원입니다:

| 도구 | 단계 | 격리 축 | 핵심 역할 |
|---|---|---|---|
| **[Sinopia](https://github.com/Excelsus4/sinopia)** (`/snp`) | **착수 전** | 수직 *(레지스터 격리)* | 일상어 상담 + 정제 브리프의 격리된 시니어 Go/Pilot/No-Go 검토 |
| **[Sfumato](https://github.com/Excelsus4/sfumato)** (`/sfm`) | **발산** | 수평 *(도메인 격리)* | LLM 동질화를 깨는 이중 트랙 교차 도메인 아이디어 발산 |
| **[Senato](https://github.com/Excelsus4/senato)** (`/snt`) | **중재** | 이해관계 *(증거 격리)* | 비대칭 증거 패킷과 소수의견 보존 기반 다중 의석 트레이드오프 심의 |
| **Bottega** (`/btg`, *현재 저장소*) | **공방·제작** | 공방 *(탐색·스카우트·검수 격리)* | 자기생성 기준 도출, 마스터 절삭, 본래 매체 레퍼런스 공부, 단계 제작 및 이중 블라인드 검수 |
| **[Sprezzatura](https://github.com/Excelsus4/sprezzatura)** (`/spz`) | **제작 후 QA** | 클러스터 *(증거 격리)* | 로컬 테스트를 통과하는 숨은 결함을 잡는 읽기 전용 클러스터 감사 |

[MIT 라이선스](./LICENSE)로 배포됩니다.

---

<div align="center">

<img src="https://upload.wikimedia.org/wikipedia/commons/thumb/3/31/The_Academy_of_Baccio_Bandinelli_MET_DP874417.jpg/960px-The_Academy_of_Baccio_Bandinelli_MET_DP874417.jpg" width="560" alt="바초 반디넬리의 아카데미 — 에네아 비코 (바초 반디넬리 원작), 1544년경 (메트로폴리탄 미술관)" />

*“가장 자연스럽고 최선인 길잡이는 자연 그 자체를 본떠 공부하는 것이며, 이는 다른 모든 본보기를 뛰어넘는다.” — 첸니노 첸니니, 《예술의 서(Il Libro dell'Arte)》 (1400년경)*

<sub>본 문서에 사용된 르네상스 공방 작품들은 모두 Wikimedia Commons 퍼블릭 도메인입니다.</sub>

</div>
