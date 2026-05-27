# glossary-loader 스킬

## 역할
Google Sheets(마스터)와 Excel(보조) 두 소스에서 용어집을 읽어 우선순위 기반으로 병합한 후 `output/glossary_cache.json`에 저장한다.

## 트리거 조건
- 세션 최초 번역 요청 시 (캐시 없음)
- 사용자가 `reload glossary` 명령 입력 시

## 실행 방법

```bash
# 1. Google Sheets + Excel 모두 로드
python .claude/skills/glossary-loader/scripts/merge_glossary.py

# 2. Google Sheets만 (Excel 없을 때)
python .claude/skills/glossary-loader/scripts/merge_glossary.py --skip-excel

# 3. Excel만 (Google Sheets 접근 불가 시)
python .claude/skills/glossary-loader/scripts/merge_glossary.py --skip-gsheet
```

## 설정 파일
`output/glossary_config.json` (없으면 최초 실행 시 생성 안내)
```json
{
  "gsheet_url": "https://docs.google.com/spreadsheets/d/...",
  "gsheet_worksheet": "Sheet1",
  "excel_path": "docs/glossary.xlsx",
  "credentials_path": "docs/gsheet_credentials.json",
  "source_lang": "ko",
  "target_langs": ["ja", "en", "zh"]
}
```

## 성공 기준
- `output/glossary_cache.json` 생성 완료
- 최소 1개 소스 로드 성공
- `terms` 객체에 최소 1개 이상의 용어 존재

## 실패 처리
| 상황 | 처리 |
|------|------|
| Google Sheets 접근 불가 | `--skip-gsheet` 모드로 전환 + 경고 출력 |
| Excel 파일 없음 | `--skip-excel` 모드로 전환 + 경고 출력 |
| 둘 다 실패 | 에스컬레이션: 빈 용어집으로 번역 진행 여부 사용자에게 확인 |
| 설정 파일 없음 | 설정 파일 생성 가이드 출력 후 중단 |

## 출력 형식 (`output/glossary_cache.json`)
```json
{
  "generated_at": "2025-05-20T10:00:00+09:00",
  "source_priority": ["gsheet", "excel"],
  "term_count": 42,
  "terms": {
    "드래곤": {
      "ko": "드래곤",
      "ja": "ドラゴン",
      "en": "Dragon",
      "zh": "龙",
      "_source": "gsheet"
    }
  },
  "conflicts_log": [
    {
      "key": "마법사",
      "gsheet_val": {"en": "Mage"},
      "excel_val": {"en": "Wizard"},
      "applied": "gsheet"
    }
  ]
}
```

## 참조
- `references/gsheet_api_guide.md` : Google Sheets API 인증 설정 가이드
