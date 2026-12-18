<div align="center">

# conf2journal

**LLM이 ML 학회 문체 대신 과학 저널 문체로 원고를 쓰고 고쳐 쓰게 하는 도구예요.**

[![tests](https://github.com/pjmbatman/conf2journal/actions/workflows/test.yml/badge.svg)](https://github.com/pjmbatman/conf2journal/actions/workflows/test.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![No dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)](pyproject.toml)
[![MCP server](https://img.shields.io/badge/MCP-server-6E56CF)](#mcp-서버)
[![Claude Skill](https://img.shields.io/badge/Claude-Skill%20%26%20plugin-D97757)](#claude-code-플러그인)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

[빠른 시작](#빠른-시작) · [동작 방식](#동작-방식) · [무엇이 바뀌나요](#무엇이-바뀌나요) · [근거](#근거-실제-논문-코퍼스) · [대상 저널](#대상-저널-프로필--분야-프로필) · [English README](README.md)

</div>

---

Claude, ChatGPT, Gemini에게 논문을 써 달라고 하면 대부분 **NeurIPS 문체**가 나와요. *"We propose…"*, 짧게 끊어 치는 문장, *Crucially*·*Remarkably* 같은 강조 부사, *leverage*·*unlock*·*bridge the gap* 같은 동사, bullet로 나열한 contribution, 그럴듯한 방법 이름이 그 특징이에요. Elsevier, RSC, ACS, Wiley, Nature, Science, Cell Press 저널은 다른 문체를 기대해요. 그래서 연구자가 결국 손으로 문체를 다시 고쳐야 해요.

**conf2journal**은 어떤 LLM이든 저널 문체로 **처음부터 쓰거나(draft)** 기존 글을 **고쳐 쓰게(rewrite)** 하는 하네스예요. 결과를 **검사**하고, 깨끗해질 때까지 다시 고치게 해요. 데이터, 숫자, 인용은 절대 바꾸지 않아요.

| ❌ 학회 문체 | ✅ 저널 문체 |
| --- | --- |
| Lithium-metal anodes promise a dramatic leap in energy density. But there's a catch: dendrites. Dendrites short the cell. Cells fail. | Lithium-metal anodes are regarded as a route to substantially higher energy density than graphite-based anodes, because lithium metal has a high theoretical specific capacity and a low electrochemical potential [CITATION NEEDED]. Their practical use, however, is limited by the growth of lithium dendrites, which can penetrate the separator and cause internal short circuits [CITATION NEEDED]. |
| Remarkably, FluoroShield boosts Coulombic efficiency to 99.6% and enables 800 cycles at 3 mA cm−2, an unprecedented result that paves the way for next-generation batteries. | With this additive, the Coulombic efficiency reached 99.6%, and cells were cycled for 800 cycles at 3 mA cm−2 [AUTHOR: specify areal capacity, electrolyte volume, temperature and capacity retention]. |
| Our contributions are as follows: • We propose FluoroShield, the first additive that … | Here, we report an electrolyte additive, FluoroShield, that undergoes in situ fluorination to form a LiF-rich interphase … |

<sub>전체 예시는 <a href="examples/"><code>examples/</code></a>에 있어요. 검사기는 왼쪽 글에서 오류 4개, 경고 15개, 참고 13개를 찾고, 오른쪽 글에서는 하나도 찾지 않아요.</sub>

## 한눈에 보기

| 📚 요소 카탈로그 | 🔎 결정론적 검사 | 🎯 대상 | 📊 근거 |
| :---: | :---: | :---: | :---: |
| **62개 요소**<br>14개 차원 | **규칙 145개**<br>어휘 항목 94개 (패턴 305개)<br>+ 구조·품질·무결성 규칙 51개 | **저널 프로필 11개**<br>× **분야 프로필 10개** | **사람이 쓴 논문 137편**<br>학회 63편 vs 저널 74편 |

요소는 세 계열로 나뉘어요.

- **문체(register):** 학회체와 저널체를 가르는 요소예요.
- **글쓰기 기본기(quality):** 문체와 상관없이 지켜야 하는 요소예요. 문단 간·섹션 간 연결성, 중복 표현, 일관성, 명확성이 여기에 들어가요.
- **무결성(integrity):** 숫자·인용·그림 참조를 그대로 두고, 아무것도 지어내지 않아요.

전체 카탈로그는 [`docs/features.md`](docs/features.md)에 있어요. 요소마다 학회식 습관, 저널 관례, 규칙, 예시, 저널·분야별 차이, 코퍼스 측정값, 검사 방법이 적혀 있어요.

## 동작 방식

```mermaid
flowchart LR
    S["📝 원문 또는 메모"] --> P["카탈로그로 만든 프롬프트<br/>+ 저널·분야 프로필"]
    P --> L["🤖 아무 LLM<br/>작성 또는 재작성"]
    L --> C{"🔎 검사<br/>문체 · 기본기 · 무결성<br/>+ 선택: LLM 채점"}
    C -- "지적 사항" --> F["피드백 프롬프트"] --> L
    C -- "통과" --> O["✅ 저널 문체 원고<br/>+ 수정 노트 또는 저자 체크리스트"]
```

1. **프롬프트:** 규칙, 저널 관례, 분야 관례를 작업(`draft`/`rewrite`)에 맞는 시스템 프롬프트 하나로 묶어요.
2. **생성:** Claude, GPT, Gemini, 로컬 모델 중 어떤 LLM이든 글을 써요.
3. **검사**
   - 결정론적 규칙으로 학회식 어휘, 슬라이드 같은 구조, 약한 연결성, 반복을 잡아요.
   - 원문과 결과를 대조해서 바뀐 숫자·인용·참조를 찾아요.
   - 판단이 필요한 요소(서론 깔때기 구조, 주장의 강도 등)는 LLM 채점표로 평가해요.
   - 모든 지적 사항은 요소에 연결돼서 요소별 점수표로 나와요.
4. **재작성:** 지적 사항을 모델에 돌려줘서, 깨끗해질 때까지 정해진 횟수 안에서 다시 고치게 해요.

## 무엇이 바뀌나요

62개 요소 중 일부예요. 행마다 모델이 받는 규칙이 하나씩 있고, 가능한 경우에는 그 규칙을 확인하는 검사도 있어요.

| 차원 | 학회식 습관 | 저널 관례 |
| --- | --- | --- |
| **태도** | *novel*, *remarkable*, *simple yet powerful*, *for the first time* | 측정값과 인용 연구와의 비교로 가치를 보여 줌 |
| **자기 지칭** | *In this paper, we propose a novel framework. Our method …* | *In this study, a graph-based classifier was developed …* |
| **시제** | *We train the model and we observe …* | *The films were annealed at 400 °C, and the capacity decreased to …* |
| **문장 구조** | *Dendrites form. Cells short. Cells fail.* | 인과 관계(*because*, *which leads to*)를 밝힌 한 문장 |
| **구문 템플릿** | *not X, but Y* · *It's not just X — it's Y* · *The key idea is …* | 주장을 직접 진술. 한 번은 허용, 반복은 지적 |
| **구동사** | *find out*, *come up with*, *look into*, *build on* | *determine*, *develop*, *investigate*, *extend* (*carry out*은 괜찮음) |
| **강의식 문두** | *Let x denote …* · *Specifically, …* · *Note that …* | *where x is …* 또는 내용을 바로 진술 |
| **섹션 구성** | Related Work · Preliminaries · Method · Experiments · Ablations | Introduction · Results · Discussion · Methods (저널별) |
| **소제목** | *Why Does It Work?* · *Putting It All Together* | *Origin of the improved cycling stability* (sentence case) |
| **참조** | *see Appendix C*, *as discussed in Section 4* | *Supplementary Fig. S3*, *see Methods* |
| **기호** | *2x faster*, *w.r.t.*, 본문 속 화살표 | *twofold*, *with respect to*. `~`, `±`, `%`, 범위 대시는 허용 |
| **증거 보고** | *significantly improves* (검정 없음), *beats SOTA* | *increased from 62% to 91% (n = 6, P = 0.003)* |
| **연결성** *(기본기)* | 앞뒤가 이어지지 않는 문단, 반복되는 구문 | 문단·섹션 간 주제 연결, 거의 같은 문장 없음 |
| **무결성** | — | 숫자·인용·참조는 그대로. 빈 정보는 `[CITATION NEEDED]`, `[AUTHOR: …]`로 표시 |

> [!NOTE]
> **수동태로 바꾸는 도구가 아니에요.** Nature Portfolio는 능동태를 권하고, ACS Style Guide도 더 직접적일 때는 능동태를 쓰라고 해요. 반대로 Wiley Advanced 계열은 초록을 비인칭으로 쓰라고 해요. 그래서 태는 `active` · `balanced` · `passive` 중에서 고르는 옵션이고, 저널마다 기본값이 있어요. 목표는 문장을 딱딱하게 만드는 게 아니라 학회 특유의 **과장과 압축**을 걷어내는 거예요.

> [!IMPORTANT]
> **연구 내용은 바꾸지 않아요.** 데이터, 단위, 통계, 인용, 주장의 범위는 그대로 둬요. 원고에 없는 정보는 지어내지 않고 자리표시자로 남겨요. 과장된 주장은 근거에 맞게 약하게 고칠 수 있지만, 더 강하게 만들지는 않아요. 레퍼런스 형식이나 템플릿은 다루지 않아요.

## 근거: 실제 논문 코퍼스

규칙은 저널 스타일 가이드와 LLM의 글쓰기 습관에서 출발했어요. 그다음 **사람이 쓴 논문과 대조해 측정했어요.**

- **학회 코퍼스:** NeurIPS·ICML·ICLR 2023–2025 본 트랙 논문 63편 (26.5만 단어)
- **저널 코퍼스:** 2019–2022년 화학·재료·에너지·생명과학·의학·CS 저널 17종의 오픈액세스 논문 74편 (36.7만 단어)

방법과 전체 표는 [`research/corpus_study/`](research/corpus_study/)에 있어요.

| 측정한 차이 | 학회 | 저널 |
| --- | ---: | ---: |
| "we" 뒤 동사 중 과거형 비율 | 6% | **63%** |
| *was / were* (1만 단어당) | 6.9 | **157** |
| *our method / approach / framework* (1만 단어당) | **18.0** | 0.95 |
| *Appendix* vs *Supplementary* (1만 단어당) | **15.7** vs 0.9 | 0.06 vs **18.2** |
| 굵은 글씨로 문단을 시작하는 논문 | **71%** | 3% |
| Related Work 섹션이 있는 논문 | **73%** | 0% |
| Title Case 소제목 | **69%** | 17% |
| 평균 문장 / 문단 길이 (단어) | 21 / 93 | **26 / 144** |

**코퍼스로 바로잡은 것**

- **기호:** 저널이 오히려 `~`, `×`, `%`, `±`, 범위 대시를 더 많이 써요. 그래서 이 기호들은 허용해요.
- **"not A but B", "not only … but also":** 사람이 쓴 학회·저널 논문 모두 드물게 써서 차이가 없어요. 한 번은 괜찮고, 여러 번 반복될 때(LLM 습관)만 지적해요.
- **차이가 없어서 그대로 두는 것:** em dash, 문두 This/These, However, may.
- **"we":** 저널 논문의 95%가 써요. 없애지 않고 대략 일곱 문장에 한 번 정도로만 줄여요.

**검사기 검증:** 모든 규칙을 같은 137편에 돌렸어요 ([`linter_validation.md`](research/corpus_study/linter_validation.md)).

- 1만 단어당 문체 지적 수(중앙값)가 학회 논문 **236개**, 저널 논문 **70개**예요. 두 분포가 겹치지 않아요 (AUC 1.00).
- 실제 저널 문장에서 나온 오탐은 고치고 회귀 테스트로 막았어요. 예: *VO2 is*, *Fig. 4h*, *0.2 V vs SCE*, *5% (w/v)*, *super P*.

### 평가 결과

여러 분야의 9개 케이스를 `claude -p`로 돌렸어요. 재작성은 최대 2회, LLM 채점은 켰어요 ([`eval/`](eval/)). 숫자는 오류 / 경고 / 참고 순서예요.

| 케이스 | 대상 | 문체 지적 (전 → 후) | 무결성 오류 |
| --- | --- | :---: | :---: |
| energy-intro | Cell (Joule) · 에너지 | 6 / 13 / 13 → **0 / 0 / 0** | 0 |
| environmental-intro | Elsevier · 환경 | 4 / 9 / 9 → **0 / 0 / 0** | 0 |
| chemistry-abstract | ACS · 화학 | 1 / 11 / 3 → **0 / 0 / 0** | 0 |
| clinical-discussion | generic · 의학 | 1 / 5 / 0 → **0 / 0 / 0** | 0 |
| lifesci-results | Cell · 생명과학 | 0 / 7 / 12 → **0 / 0 / 0** | 0 |
| physics-intro | Nature · 물리 | 0 / 6 / 5 → **0 / 0 / 0** | 0 |
| materials-results | Wiley · 재료 | 0 / 8 / 5 → **0 / 0 / 1** | 0 |
| cs-ai-intro | IEEE · cs-ai | 0 / 5 / 7 → **0 / 0 / 3** | 0 |
| energy-draft | Nature · 에너지 (메모로 초안 작성) | — → **0 / 0 / 0** | 0 |

모든 케이스에서 꼭 남아야 할 문자열(수치, 용어)이 그대로 남았어요. 평균 문장 길이와 문장당 접속 표현은 늘었고, 반복 표현은 줄었어요.

## 대상: 저널 프로필 + 분야 프로필

대상은 **저널 프로필**과 **분야 프로필**을 합친 거예요. 별칭으로도 찾을 수 있어요. 예를 들어 `joule`은 `cell`, `jacs`는 `acs`, `batteries`는 `energy`로 연결돼요. 전체 목록은 `conf2journal list`로 볼 수 있어요.

| 저널 프로필 | 기본 태 | 반영된 관례 |
| --- | :---: | --- |
| `nature` (Nature, Nat. Commun., Nat. Energy …) | active | 비전공자도 읽을 수 있게, *Here we show* 요약 문단, 옥스퍼드 철자, 과한 수식어 금지 |
| `science` (Science, Sci. Adv.) | balanced | 100–125단어 초록, 우선권 주장과 향후 연구 언급 금지 |
| `cell` (Cell, Joule, Chem, Matter …) | balanced | *new/novel*을 우선권 주장으로 쓰지 않기, Highlights, eTOC, Context & Scale, *Limitations of the study* |
| `elsevier` (J. Power Sources, Nano Energy …) | balanced | Highlights (3–5개, 각 85자 이내), 인용 없는 초록, 그래픽 초록 |
| `acs` (JACS, ACS Nano, ACS Energy Lett. …) | active | *first/novel/facile* 금지, 시제 관례, TOC 그래픽 |
| `rsc` (Chem. Sci., EES, J. Mater. Chem. A …) | balanced | Broader context, 영국식·미국식 철자 중 하나로 일관되게 |
| `wiley` (Adv. Mater., Angew. Chem. …) | passive | 비인칭 초록, 3인칭 ToC 문구 |
| `pnas` | balanced | 비전공자를 위한 Significance Statement |
| `ieee` | active | 150–250단어 초록, Index Terms, **contribution 목록 유지** (표현만 사실 위주로) |
| `acm` | active | CCS concepts, **contribution 목록 유지**, 확장판 논문 요건 |
| `generic` | balanced | 공통 관례 |

**분야 프로필:** `chemistry` · `materials` · `energy` · `life-sciences` · `biomedical` · `physics` · `environmental` · `engineering` · `cs-ai` · `generic`

- **분야 관례:** 배터리·태양전지 성능 지표를 보고할 때 밝혀야 하는 조건, 연구 설계에 따른 인과 표현, IUPAC 명명법, IPCC 가능성 표현, 생명과학의 결과 서술형 Results 소제목 등이 들어 있어요.
- **분야의 정상적인 기술 용어는 지적하지 않아요.** 예를 들어 의학의 *ablation*, 에너지 분야의 *harness solar energy*, 물리의 *energy landscape*, CS 저널의 ML 용어가 그래요. `cs-ai` 분야도 contribution 목록을 유지해요.

프로필별 출처와 검증 상태는 [`docs/conventions.md`](docs/conventions.md)에 있어요.

## 빠른 시작

| 이런 환경이라면 | 이렇게 하세요 |
| --- | --- |
| **Claude Code** | `/plugin marketplace add pjmbatman/conf2journal` → `/plugin install conf2journal@conf2journal` |
| **Claude.ai / Claude 데스크톱 앱** | skill 폴더를 Skill로 업로드 ([자세히](#claudeai--claude-데스크톱-앱)) |
| **MCP 클라이언트** (Claude Desktop, Cursor …) | `pip install "conf2journal[mcp] @ git+https://github.com/pjmbatman/conf2journal"` |
| **ChatGPT, Gemini 등 아무 LLM** | [웹 프롬프트 빌더](dist/web/index.html)를 열거나 [바로 쓰는 프롬프트](dist/prompts/)를 복사 |
| **명령줄** | `pip install git+https://github.com/pjmbatman/conf2journal` |

### Claude Code 플러그인

```
/plugin marketplace add pjmbatman/conf2journal
/plugin install conf2journal@conf2journal
```

설치한 뒤에 이렇게 요청하면 돼요.

- *"이 서론을 Joule(에너지 분야)에 맞게 고쳐 줘"*
- *"이 메모로 JACS용 Results를 써 줘"*

skill이 맞는 프로필을 불러와 글을 쓰고, 하네스로 스스로 검사하고 고쳐요.

### Claude.ai / Claude 데스크톱 앱

skill 폴더를 압축한 뒤, *Settings → Capabilities → Skills*에서 업로드하세요.

```bash
cd skills && zip -r conf2journal.zip conf2journal
```

### MCP 서버

```bash
pip install "conf2journal[mcp] @ git+https://github.com/pjmbatman/conf2journal"
```

```json
{
  "mcpServers": {
    "conf2journal": { "command": "conf2journal-mcp" }
  }
}
```

<details>
<summary>도구, 프롬프트, 리소스</summary>

| 종류 | 이름 | 용도 |
| --- | --- | --- |
| 도구 | `get_style_guide(journal, field, mode, voice, spelling)` | 대상에 맞는 전체 시스템 프롬프트 |
| 도구 | `check_manuscript(text, source, mode, journal, field)` | 요소별 점수표가 포함된 전체 하네스 검사 |
| 도구 | `get_review_rubric` | 판단이 필요한 요소의 채점표 |
| 도구 | `lint_manuscript`, `list_targets`, `list_features` | 문체 검사만, 대상 목록, 카탈로그 |
| 프롬프트 | `rewrite_to_journal`, `draft_manuscript` | 바로 쓰는 작업 프롬프트 |
| 리소스 | `conf2journal://core-rules` | 핵심 규칙 |

MCP Python SDK 1.x와 2.x에서 모두 동작해요.
</details>

### ChatGPT, Gemini 등

- **🧰 웹 프롬프트 빌더:** [`dist/web/index.html`](dist/web/index.html)을 열고 작업, 저널, 분야, 태를 고른 뒤 복사하세요. 파일 하나라서 오프라인에서도 동작해요.
- **📄 바로 쓰는 프롬프트:** [`rewrite.md`](dist/prompts/rewrite.md), [`draft.md`](dist/prompts/draft.md)가 있어요. 특정 저널이나 분야에 맞추려면 [`journals/`](dist/prompts/journals/)나 [`fields/`](dist/prompts/fields/)의 파일을 뒤에 덧붙이세요.
- **🤖 Custom GPT, Gemini Gem, Claude Project:** [`custom-instructions.md`](dist/prompts/custom-instructions.md)(2,000자 이내)를 지침에 넣고, [`knowledge.md`](dist/prompts/knowledge.md)를 지식 파일로 올리세요.

### 명령줄

```bash
pip install git+https://github.com/pjmbatman/conf2journal
```

문체, 글쓰기 기본기, 무결성(원문 대조)을 한꺼번에 검사하고 요소별 점수표를 보여 줘요.

```bash
conf2journal check rewritten.md --source original.md --journal cell --field energy
```

생성 → 검사 → 재작성 루프를 돌려요. 프롬프트를 stdin으로 받는 CLI LLM이면 무엇이든 돼요 (claude -p, llm, gemini, ollama run 등).

```bash
conf2journal run intro.md --mode rewrite --journal acs --field chemistry --llm-cmd "claude -p" --review -o intro.journal.md
```

<details>
<summary>그 밖의 명령</summary>

```bash
# 메모로 섹션 초안 쓰기
conf2journal run notes.md --mode draft --journal nature --field energy --request "Write the Results section" --llm-cmd "claude -p"

# 판단이 필요한 요소의 채점 프롬프트, 평가 세트 실행
conf2journal review-prompt rewritten.md --source original.md
conf2journal eval --llm-cmd "claude -p" --review

# 문체 검사만. 스크립트·CI용 JSON 출력과 종료 코드
conf2journal lint --journal cell --field energy manuscript.md
conf2journal lint --format json --fail-on warning intro.tex

# 시스템 프롬프트 출력, 대상과 요소 목록
conf2journal prompt --mode rewrite --journal acs --field chemistry > prompt.md
conf2journal prompt --mode draft --journal nature --field materials --voice active --spelling british
conf2journal list
conf2journal features
```

- 검사기는 Python 표준 라이브러리만 써요 (Python 3.11 이상).
- LaTeX 수식, `\cite{}`, `\ref{}`, 코드, URL은 가린 뒤에 검사해요.
- `--fail-on`에 지정한 수준 이상의 지적이 있으면 종료 코드 1을 돌려줘요.
</details>

## 저장소 구조

모든 문체 지식은 [`src/conf2journal/data/`](src/conf2journal/data/) 한 곳에 있어요. 나머지는 모두 [`scripts/build.py`](scripts/build.py)가 여기서 생성하고, 생성된 파일이 원본과 어긋나면 테스트가 실패해요.

```
src/conf2journal/data/
├── features.toml        # 요소 카탈로그: 하네스의 중심
├── lexicon.toml         # 학회식 어휘, 구동사, 구문 템플릿, 기호 (대안 표현 포함)
├── journals/*.toml      # 저널 프로필 (관례, 태, 검사 설정, 유지할 요소)
├── fields/*.toml        # 분야 프로필
├── core.md, modes/      # 목적과 draft/rewrite 절차
│
├─→ skills/conf2journal/ # Claude Skill (참고 자료 + 검사기 사본)
├─→ dist/prompts/        # 시스템 프롬프트, 커스텀 지침, 지식 파일
├─→ dist/web/index.html  # 오프라인 프롬프트 빌더 (Python 결과와 바이트 단위로 같은지 테스트)
└─→ docs/features.md     # 사람이 읽는 카탈로그
```

설계 설명은 [`docs/design.md`](docs/design.md)에 있어요.

## 기여하기

가장 반가운 기여는 저널 관례를 바로잡는 거예요. 공식 저자 가이드를 출처로 달아 주세요.

1. `src/conf2journal/data/` 아래 TOML을 고치세요. 어휘 항목을 추가할 때는 잡아야 하는 예문과, 잡으면 안 되는 정상적인 기술 용어 예문을 테스트로 함께 넣어 주세요.
2. `python scripts/build.py`를 실행한 다음 `pytest`를 돌리세요.
3. 코퍼스가 있다면 [`validate_linter.py`](research/corpus_study/validate_linter.py)로 새 규칙이 실제 저널 논문에서 얼마나 걸리는지 확인하세요.

## 라이선스

[MIT](LICENSE)
