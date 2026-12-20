<div align="center">

<p align="center">
  <img src="https://upload.wikimedia.org/wikipedia/commons/3/3a/Color_olivi_%28BM_1948%2C0410.4.204%29.jpg" height="220" alt="유화 공방(Color Olivi) — 필립 갈레 출판, 얀 판 데르 스트라트 원작, 1590년경" />
  &nbsp;&nbsp;
  <img src="https://upload.wikimedia.org/wikipedia/commons/c/c0/Giorgio_Vasari_-_St_Luke_Painting_the_Virgin_-_WGA24311.jpg" height="220" alt="성모자를 그리는 성 루카 — 조르조 바사리, 1565년경" />
  &nbsp;&nbsp;
  <img src="https://upload.wikimedia.org/wikipedia/commons/b/bc/Andrea_del_Verrocchio%2C_Leonardo_da_Vinci_-_Baptism_of_Christ_-_Uffizi.jpg" height="220" alt="그리스도의 세례 — 베로키오와 젊은 레오나르도 다 빈치의 보테가 합작, 1475년경" />
</p>

# 🏛️ Bottega (보테가)

### *의도를 잃지 않는 위임 철학: 절차 대신 의도를 넘기고, L3 역할 카드로 L2 컨텍스트를 보호하며, 능동 검증 도구로 블라인드 감사하고, 자기 증류 `Intent.md`로 넘긴다.*

<p>
  <a href="./README.md">English</a> · <a href="./README.ko.md"><strong>한국어</strong></a>
</p>

<p>
  <img src="https://img.shields.io/badge/%EC%BD%94%EC%96%B4_%EA%B5%AC%EC%84%B1-%EC%88%9C%EC%88%98_%ED%8F%89%EB%AC%B8_%ED%88%B4%ED%82%B7-8E2F21?style=for-the-badge" alt="순수 평문 툴킷" />
  <img src="https://img.shields.io/badge/%EC%BD%94%EC%96%B4_%EC%9D%98%EC%A1%B4%EC%84%B1-0-5C4E3F?style=for-the-badge" alt="코어 의존성 0" />
  <img src="https://img.shields.io/badge/%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98-L2%2FL3_%EC%97%AD%ED%95%A0_%ED%88%B4%ED%82%B7-2F5D62?style=for-the-badge" alt="L2/L3 역할 툴킷" />
  <img src="https://img.shields.io/badge/%EC%A7%80%EC%9B%90_%EC%97%90%EC%9D%B4%EC%A0%84%ED%8A%B8-Claude_Code_%7C_Antigravity_%7C_Codex-B83B2A?style=for-the-badge" alt="Claude Code, Antigravity, Codex CLI" />
</p>

> *'보테가(Bottega)'는 르네상스 거장의 공방입니다 — 디렉터가 의도의 고삐를 쥐는 동안 도제와 장인들이 원전을 직접 관찰하고, 변명 없이 매 패스를 검증하며, 살아있는 감각을 다음 작업대로 넘겨주던 현장입니다.*
>
> **Bottega**(`/bottega`, `/btg`)는 긴 다중 에이전트 작업에서도 최초의 의도와 미감을 잃지 않도록 돕는 순수 평문·무의존성 위임 툴킷입니다 — L2 오케스트레이션과 독립 L3 역할 카드(`references/roles/*.md`)를 분리하되, 빈칸 채우기 고정 서식과 임의 라운드 상한을 없애고 검수자에게 진실 검증에 필요한 능동 도구를 열어 둡니다.

</div>

---

## 🔥 문제의식: 중립 지시는 평균값으로, 과잉 절차는 칸 채우기로 무너진다

게임 설계·스토리·비주얼/모션·UX·아키텍처·깊은 감사처럼 **의도와 미감, 실전 트레이드오프가 성패를 가르는 작업**에서는 네 가지 실패가 반복됩니다:

1. **교과서 평균주의:** 중립적으로 시키면(*"X를 설계해줘"*) 강한 모델도 설득력 약한 교과서 평균값으로 기웁니다.
2. **체크리스트 연극:** 절차 매뉴얼, 고정 서식, 임의 수치를 잔뜩 넣으면 모델이 본질을 고민하는 대신 빈칸을 채우고(멀쩡한 요소를 억지로 잘라내면서까지) 끝내려 합니다.
3. **손발 묶인 검수자:** *작성자 편향 차단*을 *검수 도구 차단*으로 오해하면 검수자가 작성자가 골라준 정지 스크린샷만 보게 되어, 전체 스케일이나 런타임 결함을 수십 라운드 동안 못 잡습니다.
4. **컨텍스트 희석:** 무거운 세션을 그대로 `fork`하면 자동 컴팩이 터지며 어렵게 쌓은 미감과 반례가 증발합니다.

---

## 💡 핵심 원리

1. **절차 대신 의도:** 강한 모델에는 **무엇이 중요한지**, **실제 타깃 맥락·스케일**, **하드 제약**, **장인의 판단을 끌어내는 질문**만 넘깁니다. 단계별 How-to 절차, 임의 수치, 괄호 예시 나열은 금지하며, 실제 의도가 없는 항목이나 억지 삭감은 아예 넣지 않습니다.
2. **L2 컨텍스트 보호:** 독립 L3 역할 카드는 [`skill/bottega/references/roles/`](./skill/bottega/references/roles/)에 분리해 둡니다. 마스터(L2)는 각 카드 맨 위의 **3줄 YAML 헤더(`role`, `inputs`, `withheld`)만** 읽고 파일 경로 포인터로 격리된 L3를 호출해, 광역 결함 추출 지시가 L2의 사고에 번지지 않게 합니다. 작업에 필요한 렌즈만 골라 쓰거나 `role_forger.md`로 맞춤 카드를 즉시 만들 수 있습니다.
3. **제작 전 두 시선 탐색:** **덕후·관객**(`enthusiast.md`: 무엇이 팬의 가슴을 뛰게 하고 무엇이 신뢰를 깨는가)과 **최고 전문팀**(`guild.md`: 어떤 직군이 들어오고 무엇을 양보하지 않으며 어떤 순서와 저밀도 러프로 잠그는가)을 서로 격리된 새 컨텍스트에서 돌린 뒤, 마스터가 실제 타깃 스케일과 제약에 비춰 종합합니다.
4. **원전 레퍼런스, 저밀도 러프 우선, 과감한 백트랙 & 전제 타격(Attack the Premise):** 광범위한 자료 조사는 격리된 `scout.md`에 맡겨 검색 잡음을 L2에서 떼어 놓습니다. 레퍼런스는 **본래 매체**로 직접 공부합니다(정지 비주얼은 실제 사진·거장 작품, 움직임은 **원본 영상 직접 시청** — 섬네일·정지 프레임·콘택트 시트로 모션 타이밍·부드러움·접촉을 추론하는 행위 금지). 세부 장식 전에 실제 타깃 환경·스케일에서 저밀도 러프로 거시 구조·체급·실루엣을 먼저 검증하며, 상위 구조나 스케일이 틀렸으면 땜질하지 않고 해당 패스를 폐기한 뒤 되돌아갑니다. **전제 타격:** 같은 전제를 공유한 두 번의 수정 패스가 동일한 검증에서 실패하면 땜질을 멈추고, 그 공유 전제를 한 문장으로 적은 뒤 세 번째 수정을 시도하기 전에 직접 반증 점검부터 수행합니다.
5. **인식론적 감사 — 작성자 편향만 가리고 검증 도구는 전부 열어 둔다:**
   - **가리는 것은 오염원뿐:** 작성자 코드·작업 로그·사후 변명만 차단합니다(`blind_critic.md`에는 기준 문서(캐논)·의도·체크리스트·주변 메타데이터도 차단).
   - **능동 검증 도구는 전면 제공:** 검수자를 작성자가 고른 정지 컷에 가두지 않습니다. 실기 엔진 실행, 자유 카메라·상태 캡처, 실제 프로젝트 규격·스케일·데이터(도메인 검수자), 원본 동영상, 외부 상용작 벤치마크까지 진실 확인에 필요한 모든 도구를 열어 둡니다. 프로덕션 파일을 편집하지 않는다는 규칙이 능동 검증을 막아서는 안 됩니다.
   - **Recall-First 추출 → 별도 L3 원문 대조 → 마스터 재정:** 병렬 격리 검수자(`blind_critic.md`, `connoisseur.md`, `protect_guard.md`, 맞춤 도메인 렌즈)가 결함 추출과 강점 보호를 서로 오염시키지 않은 채 관찰 근거만 보고합니다(판정·점수·칭찬·임의 수정안 금지). 별도 L3 `verifier.md`(교차 모델 권장)가 결함 주장, 블라인드 의도 역복원의 군더더기 지적, 핵심 강점 주장까지 원문·실기 근거와 대조해 오독과 뻔한 칭찬을 버리고 중복을 합친 **압축 검증 원장(검증된 결함 + 보존할 강점)**만 L2에 넘깁니다.
   - **품질 수렴:** 임의의 라운드 상한을 미리 박지 않으며, 실제 결함이 줄어 수렴하는 동안은 계속 다듬고(수정 후 재검수에서 보호 강점 생존 여부 재확인) 같은 구조 결함이 반복되거나 정체될 때는 백트랙·상향 보고합니다.
6. **자기 증류 `Intent.md` 핸드오프:** 무거운 세션을 억지로 포크하지 않고, 다음 단계로 넘기거나 컨텍스트가 무거워졌을 때 살아있는 기억에서 체득한 미감·실전 반례·보호 강점·열린 이음새만 담은 간결한 `Intent.md`를 직접 증류해 컨텍스트 0% 새 세션에 인계합니다.
7. **침묵 폴백 금지 & 사용자 언어:** 격리된 탐색·블라인드 검수자·검증자를 L2 자체 컨텍스트 안에서 흉내 내지 않으며, 원본 영상 도구를 쓸 수 없을 때 분할 프레임이나 정지 컷으로 슬쩍 대체하지 않고 한계를 명시적으로 알린 뒤 멈춥니다. 사람이 읽는 모든 서술·인터뷰·인계 문서·보고서는 사용자 언어로 자연스럽게 작성하되 파일 경로·심볼·원문 인용은 그대로 유지합니다.

<p align="center">
  <img src="./assets/architecture.svg" alt="Bottega v0.3 의도 보존 위임 툴킷 아키텍처 다이어그램" width="640" />
</p>

---

## 🎯 언제 쓰면 좋은가 (그리고 언제 쓰지 말아야 하는가)

- **권장 대상:** 게임 설계, 스토리, 비주얼·모션, UX, 아키텍처, 다면 감사처럼 AI 평균화나 체크리스트 연극, 작성자 편향이 완성도를 깎아먹는 작업.
- **필요한 조각만 조합:** 탐색부터 자기 증류까지 전체 공방으로 돌려도 되고, 기존 산출물에 감사 렌즈(`blind_critic` + `connoisseur` + `verifier`)만 붙이거나, 조사만 먼저 끝내 `Intent.md`로 다음 세션에 넘겨도 됩니다.
- **비권장 대상:** 일상 버그 수정, 단순 수치 확인, 국소 리팩터링. 착수 전 문제 분별과 Go / Conditional Go / Pilot-First / No-Go 검토는 [Sinopia](https://github.com/Excelsus4/sinopia), 도메인 경계를 깨는 발산은 [Sfumato](https://github.com/Excelsus4/sfumato), 이해관계 트레이드오프 심의는 [Senato](https://github.com/Excelsus4/senato), 구현 후 일상어 기반 상황 QA 감사는 [Sprezzatura](https://github.com/Excelsus4/sprezzatura)가 더 적합합니다.

---

## 🚀 설치 및 사용법 (순수 평문 툴킷 · 코어 의존성 0)

Bottega 코어는 [`skill/bottega/`](./skill/bottega/) 아래 검사 가능한 순수 평문 마크다운으로만 구성됩니다 *(영상 본래 매체 조사와 모션 감사는 원본 클립을 직접 검사할 수 있는 영상 입력 지원 모델/호스트가 추가로 필요하며, 미지원 환경에서는 프레임 쪼개기로 대체하지 않고 한계를 명시합니다)*:
- [`SKILL.md`](./skill/bottega/SKILL.md) — **순수 L2 위임 철학 및 불변식** (고정 서식 0 · 임의 캡 0)
- [`references/roles/`](./skill/bottega/references/roles/) — **독립 L3 역할 카드 8종**(경로 포인터 위임으로 L2 컨텍스트 보호): `enthusiast.md`, `guild.md`, `scout.md`, `blind_critic.md`, `connoisseur.md`, `verifier.md`, `protect_guard.md`, `role_forger.md`

```bash
# Claude Code (마켓플레이스 원스텝 설치, v2.1.275+)
/plugin install bottega --marketplace Excelsus4/bottega
```

```bash
git clone https://github.com/Excelsus4/bottega.git && cd bottega

# macOS / Linux / Git Bash
bash tools/install.sh --dry-run
bash tools/install.sh --target claude                # claude | agy | codex | all | auto
bash tools/install.sh --target agy --agy-mode plugin # agy 기본값 (또는 --agy-mode skill)
```

```powershell
# Windows PowerShell 5.1+ (PowerShell 7에서는 pwsh 사용)
powershell -ExecutionPolicy Bypass -File tools\install.ps1 -DryRun
powershell -ExecutionPolicy Bypass -File tools\install.ps1 -Target all
```

<details>
<summary>수동 복사 설치 (설치 스크립트 없이)</summary>

저장소 루트에서 실행하세요(스테이징 교체(실패 시 롤백) 및 타사 명령 충돌 방지는 `tools/install.sh` / `tools/install.ps1` 사용을 권장합니다):

```bash
for f in LICENSE skill/bottega/SKILL.md \
  skill/bottega/references/roles/enthusiast.md \
  skill/bottega/references/roles/guild.md \
  skill/bottega/references/roles/scout.md \
  skill/bottega/references/roles/blind_critic.md \
  skill/bottega/references/roles/connoisseur.md \
  skill/bottega/references/roles/verifier.md \
  skill/bottega/references/roles/protect_guard.md \
  skill/bottega/references/roles/role_forger.md \
  commands/bottega.md commands/btg.md; do
  test -f "$f" || { echo "완전한 bottega 저장소 루트에서 실행하세요 (누락: $f)"; exit 1; }
done

# Claude Code (+ /bottega, /btg 슬래시 커맨드)
mkdir -p ~/.claude/skills ~/.claude/commands
rm -rf ~/.claude/skills/bottega && cp -r skill/bottega ~/.claude/skills/bottega && cp LICENSE ~/.claude/skills/bottega/LICENSE
cp -i commands/bottega.md commands/btg.md ~/.claude/commands/

# Antigravity (agy) — 스킬 모드 (네이티브 플러그인 모드는 tools/install.* 사용)
mkdir -p ~/.gemini/config/skills
rm -rf ~/.gemini/config/skills/bottega && cp -r skill/bottega ~/.gemini/config/skills/bottega && cp LICENSE ~/.gemini/config/skills/bottega/LICENSE

# Codex CLI
mkdir -p ~/.codex/skills
rm -rf ~/.codex/skills/bottega && cp -r skill/bottega ~/.codex/skills/bottega && cp LICENSE ~/.codex/skills/bottega/LICENSE
```

</details>

> **호스트별 호출 방식:** Claude Code 마켓플레이스 설치는 `/bottega:bottega`·`/bottega:btg`(로컬 `~/.claude/commands/` 설치는 `/bottega`·`/btg`)를 등록하며, Antigravity는 `/bottega`를 노출하고, Codex CLI는 `bottega` 스킬을 직접 호출합니다.

### 실행 예시

대상 워크스페이스에서 자연스럽게 의도를 전달해 호출합니다:

```text
/bottega docs/product-principles.md를 기준으로 docs/design-rfc.md와 prototypes/onboarding/을 읽기 전용 보테가 감사해줘
/btg 고밀도 텔레메트리 대시보드의 실제 레퍼런스와 상용 벤치마크를 조사하고, 레포 파일은 건드리지 않은 채 ../studies/dashboard-redesign/Intent.md로 정리해줘
/btg ../studies/dashboard-redesign/Intent.md를 바탕으로 새 세션에서 실제 앱 레이아웃 안의 저밀도 러프부터 잡아줘
```

### 로컬 개발 검증

테스트 스위트는 Python 3.9+ 표준 라이브러리(`unittest`)만 사용합니다:

```bash
python3 -m unittest tools/test_tools.py -v
```

---

## 🧩 르네상스 크래프트 스위트

Bottega는 제작과 사유의 각 단계에 깨끗한 컨텍스트 경계를 세우는 무의존성 에이전트 스킬·단독 시드 모음인 **르네상스 크래프트 스위트(Renaissance Craft Suite)**의 일원입니다:

| 도구 | 단계 | 격리 축 | 핵심 역할 |
|---|---|---|---|
| **[Sinopia](https://github.com/Excelsus4/sinopia)** (`v2.0`, `/sinopia`, `/snp`) | **착수 전** | 수직 *(레지스터 격리)* | 문제 분별, 검증된 표준 어휘(`--reframe`), 격리된 전문가 탐구, Go / Conditional Go / Pilot-First / No-Go 판정 & 실행 프롬프트 |
| **[Sfumato](https://github.com/Excelsus4/sfumato)** (`v3.0`, `/sfumato`, `/sfm`) | **발산** | 수평 *(도메인 격리)* | LLM 동질화를 깨는 이중 트랙 교차 도메인 아이디어 발산(Direct Anchor + Explicit + Blind) |
| **[Senato](https://github.com/Excelsus4/senato)** (`/senato`, `/snt`) | **중재** | 이해관계 *(증거 격리)* | 비대칭 증거 패킷과 소수의견 보존 기반 다중 의석 트레이드오프 심의 |
| **Bottega** (`/bottega`, `/btg`, *현재 저장소*) | **위임·공방** | 공방 *(L2/L3 역할 카드·단계 격리)* | 의도 보존 위임: 이중 탐색, 능동 도구 다면 감사 + 보호 목록, 전제 타격 게이트, 자기 증류 `Intent.md` 핸드오프 |
| **[Sprezzatura](https://github.com/Excelsus4/sprezzatura)** (`v2.0`, `/sprezzatura`, `/spz`) | **제작 후 QA** | 상황 *(프로브 vs. 검증자)* | 로컬 테스트를 통과하는 현실 결함을 잡는 일상어 기반 상황 QA 감사 |
| **[Studiolo](https://github.com/Excelsus4/studiolo)** *(단독 시드)* | **대화·사유** | 프롬프트 단독 *(설치 0)* | 복사해 바로 쓰는 대화형 시드, 고밀도 프롬프트, 실전 사고 도구 모음 |

[MIT 라이선스](./LICENSE)로 배포됩니다. 상단의 르네상스 공방 작품들은 모두 Wikimedia Commons 퍼블릭 도메인입니다.
