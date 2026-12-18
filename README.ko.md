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

conf2journal은 LLM에게 규칙, 저널별 관례, 어휘 목록을 줘요. 이걸로 처음부터 저널 문체로 **쓰거나(draft)**, 학회 문체로 쓰인 글을 **고쳐 쓰게(rewrite)** 해요. 결과물에 남은 학회식 표현을 잡아내는 규칙 기반 **린터**도 들어 있어요.

예시: [`examples/battery-intro.conference.md`](examples/battery-intro.conference.md) → [`examples/battery-intro.journal.md`](examples/battery-intro.journal.md)

린터 결과는 원문이 오류 3개, 경고 18개, 참고 8개이고, 고쳐 쓴 글은 0개예요.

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
| `ieee`, `acm` | active | CS 저널 관례, contribution 목록 허용 |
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

### 명령줄

```bash
pip install git+https://github.com/pjmbatman/conf2journal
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
