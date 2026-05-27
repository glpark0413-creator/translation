# 게임 현지화 번역 에이전트

게임 텍스트를 용어집 기반으로 한국어·일본어·영어·중국어로 동시 현지화 번역하는 Claude Code 에이전트입니다.

---

## 빠른 시작

### 1. 패키지 설치
```bash
pip install -r requirements.txt
```

### 2. 설정 파일 생성
```bash
python .claude/skills/glossary-loader/scripts/merge_glossary.py
```
최초 실행 시 `output/glossary_config.json` 이 자동 생성됩니다.

### 3. 설정 파일 편집
`output/glossary_config.json`:
```json
{
  "gsheet_url": "https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID/edit",
  "gsheet_worksheet": "Sheet1",
  "excel_path": "docs/glossary.xlsx",
  "credentials_path": "docs/gsheet_credentials.json",
  "source_lang": "ko",
  "target_langs": ["ja", "en", "zh"]
}
```

### 4. Google Sheets 인증 설정
`.claude/skills/glossary-loader/references/gsheet_api_guide.md` 참조

### 5. Claude Code 실행
```bash
claude
```
이후 번역할 텍스트를 입력하면 자동으로 처리됩니다.

---

## 폴더 구조

```
translation_Agent/
├── CLAUDE.md                    ← 메인 에이전트 지침
├── README.md
├── requirements.txt
├── .claude/
│   ├── skills/
│   │   ├── glossary-loader/     ← 용어집 로드·병합
│   │   ├── term-matcher/        ← 원문 용어 탐색
│   │   └── export-builder/      ← 세션 버퍼 관리·Export
│   └── agents/
│       └── translator/          ← 번역 수행 서브에이전트
├── output/                      ← 런타임 데이터 (자동 생성)
│   ├── glossary_config.json
│   ├── glossary_cache.json
│   ├── session_buffer.json
│   ├── translate_request.json
│   ├── translate_result.json
│   └── translation_export_*.xlsx
└── docs/
    ├── language_codes.md
    └── glossary.xlsx            ← 보조 용어집 (선택)
```

---

## 사용자 커맨드

| 커맨드 | 설명 |
|--------|------|
| `reload glossary` | 용어집을 Google Sheets + Excel에서 다시 로드 |
| `export` | 세션 전체를 xlsx/csv로 내보내기 |
| `show buffer` | 현재 세션 번역 목록 출력 |
| `clear buffer` | 세션 초기화 |
| 그 외 | 번역 요청으로 처리 |

---

## 용어집 형식 (Google Sheets / Excel)

| source | ko | ja | en | zh | category | notes |
|--------|----|----|----|----|----------|-------|
| 드래곤 | 드래곤 | ドラゴン | Dragon | 龙 | 몬스터 | |
| 마법사 | 마법사 | 魔法使い | Mage | 法师 | 직업 | Wizard 아님 주의 |

- `source` 컬럼: 원어 (검색 기준)
- 언어 컬럼 (`ko`, `ja`, `en`, `zh`): 각 언어 번역어
- `category`, `notes`: 선택 사항

---

## 워크플로우 요약

```
사용자 입력
    ↓
① 용어집 로드 (최초 1회)
    ↓
② 번역 요청 파일 준비
    ↓
③ 용어집 매칭 (등록/미지정 분리)
    ↓
④ translator 서브에이전트 → 번역 + 품질 검증
    ↓
⑤ 세션 버퍼 저장
    ↓
⑥ 결과 출력 (미지정 용어 경고 포함)
    ↓
[export 커맨드] → xlsx/csv 생성
```
