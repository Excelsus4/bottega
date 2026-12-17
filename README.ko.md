<div align="center">

<p align="center">
  <img src="https://upload.wikimedia.org/wikipedia/commons/3/3a/Color_olivi_%28BM_1948%2C0410.4.204%29.jpg" height="220" alt="유화 공방(Color Olivi) — 필립 갈레 (얀 판 데르 스트라트 원작), 1590년경" />
  &nbsp;&nbsp;
  <img src="https://upload.wikimedia.org/wikipedia/commons/c/c0/Giorgio_Vasari_-_St_Luke_Painting_the_Virgin_-_WGA24311.jpg" height="220" alt="성모자를 그리는 성 루카 — 조르조 바사리, 1565년경" />
  &nbsp;&nbsp;
  <img src="https://upload.wikimedia.org/wikipedia/commons/b/bc/Andrea_del_Verrocchio%2C_Leonardo_da_Vinci_-_Baptism_of_Christ_-_Uffizi.jpg" height="220" alt="그리스도의 세례 — 베로키오와 젊은 레오나르도 다 빈치의 보테가 합작, 1475년경" />
</p>

# 🏛️ Bottega (보테가)

### *의도를 잃지 않는 위임 철학: 두 시선으로 기준을 뽑고, 팀장처럼 쳐내며, 블라인드로 검수하고, 자기 증류 `Intent.md`로 넘긴다.*

<p>
  <a href="./README.md">English</a> · <a href="./README.ko.md"><strong>한국어</strong></a>
</p>

<p>
  <img src="https://img.shields.io/badge/%EC%BD%94%EC%96%B4_%EA%B5%AC%EC%84%B1-%EC%88%9C%EC%88%98_%ED%8F%89%EB%AC%B8_%ED%88%B4%ED%82%B7-8E2F21?style=for-the-badge" alt="순수 평문 툴킷" />
  <img src="https://img.shields.io/badge/%EC%BD%94%EC%96%B4_%EC%9D%98%EC%A1%B4%EC%84%B1-0-5C4E3F?style=for-the-badge" alt="코어 의존성 0" />
  <img src="https://img.shields.io/badge/%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98-L2%2FL3_%EC%97%AD%ED%95%A0_%ED%88%B4%ED%82%B7-2F5D62?style=for-the-badge" alt="L2/L3 역할 툴킷" />
  <img src="https://img.shields.io/badge/%EC%A7%80%EC%9B%90_%EC%97%90%EC%9D%B4%EC%A0%84%ED%8A%B8-Claude_Code_%7C_Antigravity_%7C_Codex-B83B2A?style=for-the-badge" alt="Claude Code, Antigravity, Codex CLI" />
</p>

> *'보테가(Bottega)'는 르네상스 거장의 공방입니다 — 거장(디렉터)이 작품의 고삐를 쥐고 방향을 결정하는 동안, 도제와 장인들이 원전을 직접 관찰하고, 변명 없이 매 패스를 검수하며, 살아있는 감각을 다음 작업대로 넘겨주던 제작 현장입니다.*
>
> **Bottega**(`/bottega`, `/btg`)는 **L2 오케스트레이터와 L3 역할 카드(`roles/*.md`)를 물리적으로 분리한 순수 평문 위임 툴킷**입니다 — **8종 L3 프리셋 골라쓰기, 한 줄 원자 호출(`--discover`, `--review`, `--distill`), 커스텀 역할 제작(`role_forger.md`), 그리고 종료 1턴 자기 증류 `Intent.md` 핸드오프.**

</div>

---

## 🔥 문제의식: 평범한 지시는 교과서 평균값을 부르고, 과잉 체크리스트는 칸 채우기를 부른다

게임 설계·스토리 집필·비주얼/모션·UX·시스템 아키텍처·깊은 감사처럼 **의도와 미감, 트레이드오프가 성패를 가르는 작업**을 AI에 맡기면 세 가지 실패 패턴이 반복됩니다:

1. **교과서 평균주의 (과소 지시):** *"X를 설계해줘"*, *"Y를 써줘"*처럼 중립적으로 시키면 튜토리얼·기업 기획서 분포가 활성화되어 그럴듯하지만 영혼 없는 평균값이 나옵니다.
2. **체크리스트 연극 (과잉 지시):** 이를 막겠다고 괄호 예시가 가득한 100줄짜리 절차 매뉴얼을 붙이면, 플래그십 모델이 깊이 생각하는 대신 적힌 예시만 채우고 끝내려 합니다.
3. **컨텍스트 희석과 사후 합리화 (장기 스레드 붕괴):** 가득 찬 학습 세션을 그대로 `fork`해 다음 단계를 시키면 자동 컴팩이 터져 최초 의도가 뭉개지고, 작가에게 *"이걸 왜 넣었냐"*고 물으면 1초 만에 그럴듯한 변명으로 AI 슬롭을 정당화합니다.

---

## 💡 왜 작동하는가: 평론가 × 관객 이중 분포 활성화

영화계가 수십 년째 **평론가(전문가)**와 **관객(팬)** 점수를 따로 매기는 이유는 한쪽만 있으면 반드시 무너지기 때문입니다(*전문가만 있으면 지루한 기술 데모, 팬만 있으면 개연성 없는 과잉 팬서비스*).

LLM에서도 착수 전에 이 두 질문을 **서로 깨끗이 격리된 컨텍스트**에 던지면 평범한 업무 지시로는 열리지 않는 두 개의 고밀도 사전학습 금고가 동시에 열립니다:
- **덕후·관객 렌즈:** 수많은 실제 리뷰, 비디오 에세이, 팬덤 분석에 축적된 *"무엇이 사람의 가슴을 뛰게 하고, 무엇이 몰입을 깨는가"*의 집단 미감 데이터를 끌어옵니다.
- **최고 전문팀 렌즈:** GDC 강연, 메이킹 인터뷰, 포스트모템에 축적된 *"각 직군이 절대 양보하지 않는 기준과 공정 잠금 순서"*를 끌어옵니다.

그다음 **마스터(팀장)**가 두 이상향을 실제 제약에 비춰 과감히 쳐내면, 분야별 매뉴얼을 미리 써두지 않고도 아트·스토리·게임성·아키텍처·감사 어디서나 동일한 밀도가 나옵니다.

---

## 🏛️ Bottega 작동 원리: L2 컨텍스트 보호 + 조합형 L3 역할 프리셋

**Bottega**는 **L2 오케스트레이션**과 **L3 전용 역할 프롬프트 카드(`references/roles/*.md`)**를 파일 단위로 물리 분리합니다:
- **L2 컨텍스트 오염 차단:** **마스터(L2 오케스트레이터)**는 `references/roles/*.md` 본문을 직접 열거나 복사하지 않고, L3 서브에이전트에 **역할 카드 경로 + 허용 입력만 담은 3줄 포인터**만 넘깁니다. 강도 높은 결함 사냥·전수 스캔 문구가 L2 자체의 사고를 과잉 검열 모드로 물들이는 현상을 원천 차단합니다.
- **고정 레일이 아니라 프리셋 툴킷:** 업무 타입에 따라 필요한 L3 역할만 골라 조합하거나(`--discover`, `--review`, `--distill`, `--study-only`, `--from-intent`, Full Workshop), 프리셋에 없는 특화 렌즈가 필요하면 **`roles/role_forger.md`**로 로컬 커스텀 역할 카드를 즉시 생성해 씁니다. *(실전 3~4회 검증 후 계속 쓸모가 입증된 커스텀 역할은 오너 허가하에 `Excelsus4/bottega` PR 제안을 권장합니다.)*

<p align="center">
  <img src="./assets/architecture.svg" alt="Bottega v0.2 의도 보존 위임 공방 아키텍처 다이어그램" width="100%" />
</p>

> **진입 — 최소 의도 의뢰 *(의도만 전달 & 3계층 진실 분리)*:** **무엇이 중요한지**, **실제 타깃 맥락·스케일**, **3계층 입력**(**불변 정전** vs **준정전 개편 대상** vs **가변 작업 초안** — 초기 좌표·임시 수치를 불변식으로 오인하지 않도록 분리), **하드 제약**만 건넵니다(**How-to 절차 0건 · 괄호 예시 0건 · 기존 실패 WIP 차단**). `--study-only`로 연구·감사만 수행하거나, `--from-intent <dir>...`로 검증된 핸드오프 폴더(`Intent.md` + `charter.md`) 하나 이상을 0% 새 세션에 올려 곧바로 Phase 3으로 진입할 수 있습니다.

1. **Phase 1 — 이중 렌즈 자기생성 탐색 *(깨끗한 격리 인터뷰 2건 병렬)*:**
   - **덕후·관객 렌즈:** 애호가가 무엇에 끌리고, 무엇이 잘 구현되면 가슴이 뛰며, 무엇이 신뢰를 깨고, 어디까지 대담한 과장이 환영받는지 도출합니다.
   - **최고 전문팀 렌즈:** 세계 최고 팀의 직군 구성, 각 직군이 양보하지 않는 기준, 공정 잠금 순서, 껍질 벗긴 중간 확인을 도출합니다.
2. **Phase 2 — 마스터 절삭 (`charter.md`):**
   - 마스터가 두 이상향을 실제 제약 앞에서 냉정하게 쳐내 **채택(Adopted)** · **절삭(Cut + 쓴소리 이유)** · **정전 모순** · 제안된 **Living Canon Deltas** · **사전 의도** · **채택 검수 기준**을 `charter.md`로 고정합니다.
3. **Phase 3 — 근거 기반 연구 또는 단계 실행 (+ 과감한 백트랙):**
   - 외부 자료·레퍼런스 탐색은 격리 스카우트에 맡겨 검색 잡음을 차단하고, 제작·개편·감사는 `charter.md` 순서(또는 여러 `Intent.md` 합성)대로 껍질 벗긴 중간 검증을 통과하며 진행합니다.
   - **과감한 백트랙 원칙:** 하위 단계에서 구조·인과·척도 모순이 드러나면 망가진 산출물 위에서 땜질하지 않고 즉시 폐기한 뒤 상위 단계(또는 검증된 `Intent.md` 기준 0% 새 패스)로 되돌아갑니다.
4. **Phase 4 — 인식론적 다면 감사: 광역 추출 → L3 원문 대조 필터 → 타깃 보호 목록 *(작가 변명 금지)*:**
   - 검수자들이 **무엇을 아는가**에 따라 역할을 갈라 **관찰과 결함만** 반환하고(**PASS/FAIL 판정·점수·권고안 금지**), 오독 노이즈로부터 **마스터(오케스트레이터)의 컨텍스트 윈도우를 보호**합니다:
     - **Step 4A — Recall-First 광역 추출 (병렬 격리 L3):** **검수자 A — 블라인드 관객 & 결함 사냥꾼 (컨텍스트 0% · `charter.md` 전달 금지)**이 **블라인드 의도 역복원** + 문서 전 구간 결함 스캔을 수행하고, **검수자 B — 구현-블라인드 오타쿠 (정전 + 사전 의도 · 작가 코드/변명 차단)**가 안 쓰인 체호프의 총·정전 모순·도메인 트레이드오프 실패를 끝까지 훑습니다. 오독은 다음 단계에서 싸게 거를 수 있지만 놓친 결함은 복구 불가하므로 조기 종료 없이 넓게 긁습니다.
     - **Step 4B — 원문 대조 필터 & 타깃 보호 목록 (별도 읽기 전용 L3):** 별도의 **원문 대조 검증기(`roles/verifier.md`, 가급적 교차 모델)**가 raw 결함 목록을 원문과 대조해 오독(`X`)을 기각하고 중복(`D`)을 병합해 **압축된 검증 원장(Verified Ledger)**만 마스터에게 전달합니다. 수정 착수 전 **타깃 보호 목록(`roles/protect_guard.md`)**으로 건드릴 구간의 핵심 자산(*바뀌면 무엇이 깨지는지* 명시)을 잠가 수정 회귀를 막습니다.
   - **Step 4C — 마스터 최종 재정:** 마스터는 정제된 검증 원장과 보호 목록만 받아 사전 의도와 대조(*의도에 있었는데 못 읽히면 표현 강화, 의도에 없는데 군더더기로 지목되면 즉시 삭제*)하고 수정을 지시합니다(게이트당 **최대 2라운드** 상한).
5. **Phase 5 — 종료 1턴 자기 증류(`Intent.md`) → 0% 새 세션 핸드오프:**
   - 무거운 세션을 억지로 포크하지 않고(자동 컴팩 → 의도 희석), 외부 요약자에도 의존하지 않습니다(비언어적 감각·반례 소실).
   - 단계가 끝나는 **마지막 1턴**에 마스터 본인이 직접 **약 70~100줄짜리 `Intent.md`**로 비언어적 미감, 실전 반례(*"왜 가짜가 되는가"*), 채택된 절삭 기준, 열린 이음매를 자기 증류합니다. 다음 단계는 **컨텍스트 0% 새 세션**이 이 `Intent.md`를 맨 위에 읽고 출발하며, 독립 연구·감사 여러 폴더의 `Intent.md` + `charter.md`를 한 제작 세션에 합성할 수도 있습니다(`--from-intent`).

---

## ⚡ 이해를 돕는 예시 시나리오: 전략 게임 캠페인 스토리 개편 및 다면 감사

> **예시 시나리오:** 기존 원샷 초안이 평이하고 똑같은 희생 구도가 3연속 반복되던 SF 전략 게임 1막 캠페인 스토리(이미지 0장, 순수 텍스트)를 전면 개편하는 상황.

| 방식 | 흔히 벌어지는 일 | 전형적 결과 |
|---|---|---|
| **직접 개고 지시** *(탐색 없음 · 단일 스레드)* | 문장만 매끈하게 다듬으면서 클리셰와 반복 구조를 그대로 두고, 설정집의 행성 물리까지 무심코 깨뜨림 | 겉보기만 깔끔한 문장 뒤에 공허한 선택지, 세계관 모순, 회수되지 않은 복선 잔존 |
| **무거운 학습 세션 포크** *(컨텍스트 포화)* | 개고 초입에 자동 컴팩이 터져 학습했던 반례가 증발하고, 자가 검수는 자기 초안을 칭찬하며 통과 | 감각적 디테일 소실, "왜 넣었냐" 질문에 그럴듯한 사후 변명으로 군더더기 방어 |
| **Bottega v0.2** *(이중 탐색 → 마스터 절삭 → 다면 감사 + 보호 목록 → 자기 증류 `Intent.md`)* | 덕후+내러티브 팀 인터뷰로 단일 척추와 인물 분화를 잡고, 블라인드 의도 역복원이 군더더기를 지목하며, 정전 오타쿠가 물리 모순을 적발. 타깃 보호 목록이 핵심 복선 회귀를 막고, 마지막 1턴에 ~80줄 `Intent.md`를 자기 증류 | 핵심 장면 회귀 없이 일관된 스토리 개편 완료 + 후속 맵/대사 제작 세션이 0% 컨텍스트에서 즉시 쓸 수 있는 고밀도 `Intent.md` 확보 |

<details>
<summary><strong>📄 최소 의도 브리프 및 블라인드 의도 역복원·결함 사냥 프롬프트 미리보기 펼치기</strong></summary>

<br/>

#### 공방 진입 브리프 (Template 1 — 최소 의도 의뢰)
```markdown
### Patron Commission
- **Subject:** Act 1 campaign story critique and structural overhaul
- **Core Intent:** Establish one coherent command-dilemma spine and differentiate character tragedies without losing player agency
- **Mode:** Full Workshop
- **Target Context & Scale:** 10-mission strategy campaign read in short mission briefings and in-mission radio lines
- **Immutable Canon:** World physics, faction grammar, and macro setting rules in docs/lore/
- **Quasi-Canon / Revision Target:** Act 1 campaign narrative and character arcs in docs/story/
- **Mutable Working Drafts (Not Invariants):** Rough tactical notes and provisional mission layouts in docs/drafts/
- **Hard Constraints & Output Boundary:** Keep docs/lore/ and Acts 2-3 untouched; save study notes, charter.md, and Intent.md under ../studies/act1_story/
```

#### 변명 없이 감사하는 포인터 위임 (`references/roles/blind_critic.md`)
```text
Read <bottega-skill-dir>/references/roles/blind_critic.md and follow it strictly.
Respond in Korean.
Artifacts: /abs/path/to/docs/story/01_characters.md, /abs/path/to/docs/story/02_act1.md
```
*(L2는 `blind_critic.md` 본문을 읽지 않으며, 검수자 A가 디스크에서 직접 전수 스캔 지침을 읽고 실행한 뒤, 별도 L3 `verifier.md`가 원문 대조로 오독·중복을 걸러 정제된 원장만 L2에 넘깁니다.)*

</details>

---

## 🎯 언제 쓰면 좋은가 (그리고 언제 쓰지 말아야 하는가)

- **의도·미감·도메인 트레이드오프가 중요한 모든 작업** — 게임 설계, 스토리/글쓰기, 비주얼·모션·VFX, UX, 아키텍처, 깊은 다면 감사.
- **여러 단계를 거치면서 의도 희석 없이 이어가야 할 때** — `--study-only`로 각 축의 `Intent.md`를 자기 증류한 뒤, 다음 제작은 0% 새 세션에서 `--from-intent <dir>...`로 합성 실행.
- **결함을 고치다 원래 잘 된 부분까지 망가뜨리기 쉬운 고난도 개편** — 다면 감사에 타깃 보호 목록(Protect List)을 결합해 회귀를 원천 차단.

일상적인 버그 수정, 단순 수치·치수 확인, 국소 리팩터링에는 쓰지 마세요. 착수 전 Go/No-Go 검토는 [Sinopia](https://github.com/Excelsus4/sinopia), 도메인 경계를 깨는 아이디어 발산은 [Sfumato](https://github.com/Excelsus4/sfumato), 다중 이해관계 트레이드오프 심의는 [Senato](https://github.com/Excelsus4/senato), 구현 후 코드 디프 결함 감사는 [Sprezzatura](https://github.com/Excelsus4/sprezzatura)가 더 적합합니다.

---

## 🚀 설치 및 사용법 (순수 평문 툴킷 · 코어 의존성 0)

Bottega 스킬 코어는 [`skill/bottega/`](./skill/bottega/) 아래 **검사 가능한 순수 평문 파일**로만 구성됩니다 *(영상 본래 매체 레퍼런스 공부 시에는 영상 모달 지원 호스트나 `ffmpeg` 같은 로컬 미디어 도구가 추가로 필요하며, 미지원 환경에서는 정적 사진으로 억지 추정하지 않고 한계를 명시합니다)*:
- [`SKILL.md`](./skill/bottega/SKILL.md) — **L2 오케스트레이터 매뉴얼**: 5대 보편 위임 공리, L2 컨텍스트 보호 원칙, L3 프리셋 인덱스, 풀/원자 실행 모드(`--discover`, `--review`, `--distill`, `--study-only`, `--from-intent`), 선택적 도메인 렌즈, 크로스 에이전트 격리 규칙
- [`references/master_templates.md`](./skill/bottega/references/master_templates.md) — **L2 전용 서식 3종**: `Template 1` 최소 의뢰, `Template 2` 마스터 절삭 `charter.md`, `Template 3` 자기 증류 `Intent.md` 및 결과 보고서
- [`references/roles/`](./skill/bottega/references/roles/) — **독립 L3 역할 프리셋 8종**(L2가 읽지 않고 경로 포인터로 위임): `enthusiast.md`, `guild.md`, `scout.md`, `blind_critic.md`, `connoisseur.md`, `verifier.md`, `protect_guard.md`, 그리고 `role_forger.md`(업무 맞춤형 커스텀 역할 생성기 · 3~4회 실전 검증 후 오너 허가하에 업스트림 PR 제안 안내 포함)

**Claude Code**에서는 플러그인 매니페스트로 바로 설치하거나, 로컬 체크아웃에서 설치 스크립트를 실행할 수 있습니다:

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
/bottega --review docs/story/01_characters.md docs/story/02_act1.md   # 진행 중 세션에서 보테가식 리뷰만 단독 호출
/btg --study-only docs/lore/ 정전 기준으로 1막 전략 맵들의 전술 동선과 로어 정합성을 감사하고 ../studies/act1_audit/에 Intent.md와 charter.md를 자기 증류해줘
/btg --from-intent ../studies/world/ ../studies/gameplay/ 새 0% 세션에서 Stage 1 레이아웃을 통합 재구축해줘
/btg --distill ../studies/current_stage/ 다음 0% 새 세션을 위해 Intent.md를 자기 증류해줘
```

| 호스트 | 호출 방식 | 깨끗한 서브에이전트 격리 (탐색·스카우트·검수) | 단계 간 핸드오프 (무거운 포크 금지) |
|---|---|---|---|
| **Claude Code** | `/bottega` 또는 `/btg` | 병렬 새 비포크 `Agent` 서브에이전트 (탐색·검수에 `subagent_type: "fork"` 금지; 외부 교차 모델 미구성 시 단일 패밀리 격리 공시) | 디스크에 `Intent.md` + `charter.md` 자기 증류 → 0% 새 세션에서 `--from-intent <dir>...` |
| **Antigravity (`agy`)** | `/bottega` *(플러그인 또는 스킬)* | 병렬 `invoke_subagent` (새 컨텍스트; 인터뷰·검수 읽기 전용) 또는 호스트 크로스 프로바이더 위임 | 디스크에 `Intent.md` + `charter.md` 자기 증류 → 0% 새 세션 (무거운 스레드 `fork` 지양) |
| **Codex CLI** | `bottega` 스킬 | 인터뷰·검수: 전용 `mktemp -d` `<unique-temp-subdir>`에서 절대 경로로 `codex exec --skip-git-repo-check -C <unique-temp-subdir> -s read-only --ephemeral` (완료 후 `<unique-temp-subdir>`만 삭제); 스카우트는 `{OUTPUT_DIRECTORY}`로만 쓰기 제한 | 디스크에 `Intent.md` + `charter.md` 자기 증류 → 0% 새 세션에서 `--from-intent <dir>...` |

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
| **Bottega** (`/btg`, *현재 저장소*) | **위임·공방** | 공방 *(탐색·검수·단계 격리)* | 의도 보존 위임 철학: 이중 탐색, 마스터 절삭, 다면 감사 + 보호 목록, 자기 증류 `Intent.md` 핸드오프 |
| **[Sprezzatura](https://github.com/Excelsus4/sprezzatura)** (`/spz`) | **제작 후 QA** | 클러스터 *(증거 격리)* | 로컬 테스트를 통과하는 숨은 결함을 잡는 읽기 전용 클러스터 감사 |

[MIT 라이선스](./LICENSE)로 배포됩니다.

---

<div align="center">

<img src="https://upload.wikimedia.org/wikipedia/commons/thumb/3/31/The_Academy_of_Baccio_Bandinelli_MET_DP874417.jpg/960px-The_Academy_of_Baccio_Bandinelli_MET_DP874417.jpg" width="560" alt="바초 반디넬리의 아카데미 — 에네아 비코 (바초 반디넬리 원작), 1544년경 (메트로폴리탄 미술관)" />

*“가장 자연스럽고 최선인 길잡이는 자연 그 자체를 본떠 공부하는 것이며, 이는 다른 모든 본보기를 뛰어넘는다.” — 첸니노 첸니니, 《예술의 서(Il Libro dell'Arte)》 (1400년경)*

<sub>본 문서에 사용된 르네상스 공방 작품들은 모두 Wikimedia Commons 퍼블릭 도메인입니다.</sub>

</div>
