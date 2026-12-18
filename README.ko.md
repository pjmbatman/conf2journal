# conf2journal

**LLM이 ML 학회 문체 대신 전통 과학 저널 문체로 원고를 쓰고 고쳐 쓰게 하는 도구예요.**

[English README](README.md)

## 왜 만들었나요

Claude, Gemini, ChatGPT 같은 LLM에게 논문을 써 달라고 하면 대부분 NeurIPS나 ICML 같은 ML 학회 문체로 써요. 이런 특징이 있어요.

- "We propose…" 같은 1인칭 능동태
- 짧은 두괄식 문장
- "Crucially", "Remarkably" 같은 강조 부사
- leverage, unlock, bridge 같은 역동적인 동사
- 서론 끝의 contribution bullet 목록
- 은유와 신조어

이 문체는 Elsevier, RSC, ACS, Wiley, Nature, Science, Cell Press 저널에는 맞지 않아요. 그래서 연구자가 결국 손으로 문체를 다시 고쳐야 해요.

conf2journal은 어떤 LLM과도 함께 쓸 수 있는 **하네스(harness)**예요. 네 부분으로 이루어져 있어요.

1. **요소 카탈로그** ([`docs/features.md`](docs/features.md)): 14개 차원, 62개 요소를 세 계열로 나눴어요. 가능한 요소마다 실제 논문에서 측정한 빈도를 근거로 달았어요 ([근거](#근거-실제-논문-코퍼스)).
   - **문체(register):** 학회체와 저널체를 가르는 요소예요.
     - 수사적 태도, 행위 주체, 문장 구조, 어휘
     - 구문 템플릿 (not A but B, not only… but also)
     - 구동사 (find out → determine)
     - 기호와 타이포그래피, 섹션 구성, 소제목·논문 제목 스타일, 증거 보고
   - **글쓰기 기본기(quality):** 문체와 상관없이 지켜야 하는 요소예요.
     - 문단 간·섹션 간 연결성
     - 중복 구문과 거의 같은 문장, 간결성
     - 용어·약어·철자·단위의 일관성, 명확성
   - **무결성(integrity):** 숫자·인용·그림 참조를 그대로 두고, 아무것도 지어내지 않아요.
   - 요소마다 학회식, 저널식, 규칙, 예시, 저널·분야별 차이, 검사 방법을 적어 뒀어요.
2. **카탈로그에서 생성한 프롬프트:** 처음부터 저널 문체로 쓰게 하거나(draft), 기존 글을 고쳐 쓰게 해요(rewrite).
3. **카탈로그에 연결된 검사:** 결과는 요소별 점수표로 나와요.
   - 결정론적 규칙 145개 (어휘 항목 94개 + 구조·품질·무결성 규칙 51개)
   - 원문과 결과를 대조하는 무결성 검사
   - 기계로 판정하기 어려운 요소를 위한 LLM 채점표
4. **실행 루프:** 생성 → 검사 → 지적 사항 피드백 → 재작성을 반복해요. 어떤 LLM이든 붙일 수 있어요 (`conf2journal run --llm-cmd "claude -p"`). 분야별 평가 세트도 들어 있어요.

예시: [`examples/battery-intro.conference.md`](examples/battery-intro.conference.md) → [`examples/battery-intro.journal.md`](examples/battery-intro.journal.md)

린터 결과는 원문이 오류 4개, 경고 15개, 참고 13개이고, 고쳐 쓴 글은 0개예요.

## 원칙

- **수동태로 바꾸는 도구가 아니에요.** 목표는 ML 학회 특유의 과장되고 세일즈하는 듯한 말투를 걷어내는 거예요.
  - Nature Portfolio는 능동태("we performed the experiment…")가 독자의 이해를 돕는다고 안내해요.
  - ACS Style Guide도 능동태가 더 간결하고 직접적일 때는 능동태를 쓰라고 해요.
  - 반대로 Wiley Advanced 계열은 초록에서 "we"를 쓰지 말라고 해요.
  - 그래서 태(voice)는 `active` / `balanced` / `passive` 중에서 고르는 옵션이고, 저널마다 기본값이 정해져 있어요.
- **연구 내용은 바꾸지 않아요.** 데이터, 숫자, 단위, 통계, 인용, 주장의 범위는 그대로 둬요.
  - 원고에 없는 정보는 지어내지 않고 `[CITATION NEEDED]`, `[AUTHOR: 조건 명시]` 같은 자리표시자로 남겨요.
  - 과장된 주장은 근거에 맞게 약하게 고칠 수 있어요. 하지만 주장을 더 강하게 만들지는 않아요.
- 레퍼런스 형식이나 템플릿 같은 저널별 포맷팅은 다루지 않아요.

## 바꾸는 것

- 저자보다 현상, 재료, 데이터를 문장의 주어로 세워요.
- 인과관계와 조건을 접속사(because, whereas, provided that…)로 명시한 복문을 써요.
- 근거의 강도에 맞춰 동사를 골라요.
  - 직접 증거가 있으면 demonstrate
  - 추론이면 indicate나 suggest
  - 가능성이면 may
- 서론은 넓은 배경에서 연구 공백으로 좁혀 가는 깔때기 구조로 쓰고, 기여는 bullet가 아니라 문단으로 써요.
- 표준 학술 용어(IUPAC, SI 단위, 유전자 명명법)를 쓰고, 비유와 신조어는 피해요.
- "significant"는 통계 검정이 있을 때만 써요.
- "first", "novel", "unprecedented" 같은 우선권 주장은 빼요.

## 근거: 실제 논문 코퍼스

규칙은 저널 스타일 가이드와 LLM의 글쓰기 습관에서 출발했어요. 그다음 사람이 쓴 논문과 대조해 검증했어요.

- **학회 논문:** NeurIPS·ICML·ICLR 2023–2025 본 트랙 63편 (26만 5천 단어)
- **저널 논문:** 2019–2022년 화학·재료·에너지·생명과학·의학·CS 저널 17종의 오픈액세스 논문 74편 (36만 7천 단어)

방법, 문서 목록, 전체 표는 [`research/corpus_study/`](research/corpus_study/)에 있어요. 아래 수치는 1만 단어당 빈도예요.

- **가장 크게 다른 점**
  - 시제: was/were가 학회 6.9회, 저널 157회예요. "we" 뒤 동사 중 과거형 비율은 학회 6%, 저널 63%예요.
  - 자기 지칭: *our method/approach/framework*가 18.0회 대 0.95회예요.
  - 참조: *Appendix*가 15.7회 대 0.06회이고, *Supplementary*는 0.9회 대 18.2회예요.
  - 서식: 굵은 글씨로 문단을 시작하는 논문이 71% 대 3%, Related Work 섹션이 있는 논문이 73% 대 0%, Title Case 소제목 비율이 69% 대 17%예요.
  - 길이: 평균 문장 길이가 21단어 대 26단어, 문단이 93단어 대 144단어예요.
- **코퍼스 결과로 바꾼 것**
  - 새 규칙: 시제, our method·this paper·propose, Appendix·Section 번호 참조, Let·Consider·Specifically 문두 표현, Title Case 소제목.
  - 기호: 저널이 `~`, `×`, `%`, `±`, 범위 표기 대시를 오히려 더 많이 써요. 그래서 이 기호들은 허용하고, w.r.t. 같은 약식 표기와 "2x faster" 같은 비교 표현만 잡아요.
  - "not A but B", "not only … but also": 사람이 쓴 학회·저널 논문 모두 드물게 써서 차이가 없어요. 한 번 쓰는 건 괜찮고, 여러 번 반복될 때(LLM 습관)만 경고해요.
  - em dash, 문두 This/These, However, may: 두 코퍼스 간 차이가 없어서 고치지 않아요.
  - "we": 저널 논문의 95%가 써요. 없애지 않고, 대략 일곱 문장에 한 번 정도로만 줄여요.
- **검사기 검증:** 모든 규칙을 같은 코퍼스에 돌렸어요 ([`linter_validation.md`](research/corpus_study/linter_validation.md)).
  - 1만 단어당 문체 지적 수(중앙값)가 학회 논문 236개, 저널 논문 70개로 두 분포가 겹치지 않아요 (AUC 1.00).
  - 저널 논문에서 자주 걸린 규칙은 하나씩 확인했어요. 오탐(VO2 is, Fig. 4h, 0.2 V vs SCE, 5% (w/v), super P, clearly visible 등)은 고치고 회귀 테스트로 막았어요.

## 대상: 저널 프로필 + 분야 프로필

| 저널 프로필 | 기본 태 | 반영된 관례 (출처는 [`docs/conventions.md`](docs/conventions.md)) |
| --- | --- | --- |
| `nature` | active | 비전공자도 읽을 수 있게 쓰기, 전문용어 최소화, "Here we show" 요약 문단, 옥스퍼드 철자 |
| `science` | balanced | 100–125단어 초록, 짧은 서론 다음 연구 범위 진술, 우선권 주장과 향후 연구 언급 금지 |
| `cell` (Joule, Chem, Matter…) | balanced | "new/novel"을 우선권 주장으로 쓰지 않기, Highlights, eTOC, Context & Scale, *Limitations of the study* |
| `elsevier` | balanced | Highlights(3–5개, 각 85자 이내), 인용 없는 초록, 그래픽 초록 |
| `acs` (JACS, ACS Nano, ACS Energy Lett.) | active | "first/novel/facile" 금지, 시제 관례, TOC 그래픽 |
| `rsc` (EES, Chem. Sci., JMCA…) | balanced | Broader context, 영국식과 미국식 철자 중 하나로 일관되게 |
| `wiley` (Adv. Mater., Angew.…) | passive | 비인칭 초록, 3인칭 ToC 문구 |
| `pnas` | balanced | 비전공자를 위한 Significance Statement |
| `ieee`, `acm` | active | CS 저널 관례. contribution 목록을 목록 형태 그대로 유지하고 표현만 사실 위주로 다듬음 (cs-ai 분야도 동일) |
| `generic` | balanced | 공통 관례 |

분야 프로필은 `chemistry`, `materials`, `energy`, `life-sciences`, `biomedical`, `physics`, `environmental`, `engineering`, `cs-ai`, `generic`이에요. 분야마다 이런 관례를 담고 있어요.

- 배터리와 태양전지 성능 지표를 보고할 때 밝혀야 하는 조건
- 연구 설계에 따른 인과 표현 (관찰 연구에서는 "associated with")
- IUPAC 명명법
- IPCC 가능성 표현

해당 분야에서는 정상적인 기술 용어도 구분해요. 예를 들어 의학의 *ablation*, 에너지 분야의 *harness solar energy*, 물리의 *energy landscape*, CS 저널의 ML 용어는 문제 삼지 않아요.

별칭으로도 찾을 수 있어요. 예를 들어 `joule`은 `cell`, `jacs`는 `acs`, `batteries`는 `energy`로 연결돼요. 전체 목록은 `conf2journal list`로 볼 수 있어요.

## 사용 방법

### Claude Code 플러그인

```
/plugin marketplace add pjmbatman/conf2journal
/plugin install conf2journal@conf2journal
```

설치한 뒤에 이렇게 요청하면 돼요.

- "이 서론을 Joule(에너지 분야)에 맞게 고쳐 줘"
- "이 메모로 JACS용 Results를 써 줘"

### Claude.ai / Claude 데스크톱 앱 (Skill)

```bash
cd skills && zip -r conf2journal.zip conf2journal
```

만든 zip 파일을 Settings → Capabilities → Skills에서 업로드하세요.

### MCP 서버 (Claude Desktop, Cursor 등)

```bash
pip install "conf2journal[mcp] @ git+https://github.com/pjmbatman/conf2journal"
```

```json
{ "mcpServers": { "conf2journal": { "command": "conf2journal-mcp" } } }
```

제공하는 기능은 이래요.

- 도구: `list_targets`, `get_style_guide`, `lint_manuscript`
- 프롬프트: `rewrite_to_journal`, `draft_manuscript`

### ChatGPT, Gemini 등 (system prompt)

- **웹 프롬프트 빌더:** [`dist/web/index.html`](dist/web/index.html)을 브라우저로 여세요. 작업, 저널, 분야, 태를 고르고 복사하면 돼요. 파일 하나라서 오프라인에서도 동작해요.
- **바로 쓰는 프롬프트:** [`dist/prompts/rewrite.md`](dist/prompts/rewrite.md), [`dist/prompts/draft.md`](dist/prompts/draft.md)가 있어요. 특정 저널이나 분야에 맞추려면 `dist/prompts/journals/*.md`, `dist/prompts/fields/*.md`를 뒤에 덧붙이세요.
- **Custom GPT, Gemini Gem, Claude Project:** [`custom-instructions.md`](dist/prompts/custom-instructions.md)를 지침에 넣고, [`knowledge.md`](dist/prompts/knowledge.md)를 지식 파일로 올리세요.

### 명령줄과 하네스

```bash
pip install git+https://github.com/pjmbatman/conf2journal
```

문체, 글쓰기 기본기, 무결성(원문 대조)을 한꺼번에 검사하고 요소별 점수표를 보여 줘요.

```bash
conf2journal check rewritten.md --source original.md --journal cell --field energy
```

LLM으로 생성 → 검사 → 재작성 루프를 돌려요. 프롬프트를 stdin으로 받는 CLI면 무엇이든 돼요 (claude -p, llm, gemini, ollama 등).

```bash
conf2journal run intro.md --journal acs --field chemistry --llm-cmd "claude -p" --review -o intro.journal.md
```

평가 세트를 돌려요.

```bash
conf2journal eval --llm-cmd "claude -p" --review
```

```bash
conf2journal lint --journal cell --field energy manuscript.md
```

```bash
conf2journal prompt --mode rewrite --journal acs --field chemistry > prompt.md
```

린터는 Python 표준 라이브러리만 써요(Python 3.11 이상). LaTeX 수식, `\cite{}`, 코드, URL은 검사하지 않아요.

## 구조와 기여

모든 문체 지식은 [`src/conf2journal/data/`](src/conf2journal/data/)에 Markdown과 TOML로 들어 있어요. [`scripts/build.py`](scripts/build.py)가 이 한 곳에서 Skill, 프롬프트, 지식 파일, 웹 빌더를 생성해요. 생성된 파일이 원본과 어긋나면 테스트가 실패해요. 설계 설명은 [`docs/design.md`](docs/design.md)에 있어요.

저널 관례를 바로잡는 기여가 가장 반가워요. 공식 저자 안내를 출처로 달아 주세요. 수정한 뒤에는 `python scripts/build.py`, `pytest` 순서로 실행하면 돼요.
