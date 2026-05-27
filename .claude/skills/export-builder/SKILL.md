# export-builder 스킬

## 역할
세션 버퍼(`output/session_buffer.json`)를 관리하고, 사용자 요청 시 xlsx/csv 파일로 Export한다.

## 스크립트 구성

| 스크립트 | 역할 | 사용 시점 |
|----------|------|----------|
| `buffer_manager.py` | 세션 버퍼 CRUD | 번역 완료 후 자동 실행 |
| `export_xlsx.py` | xlsx/csv 생성 | `export` 명령 시 |

## buffer_manager.py 사용법
```bash
# 번역 결과 추가
python .claude/skills/export-builder/scripts/buffer_manager.py add

# 버퍼 목록 출력
python .claude/skills/export-builder/scripts/buffer_manager.py list

# 버퍼 초기화 (확인 후)
python .claude/skills/export-builder/scripts/buffer_manager.py clear

# 버퍼 통계
python .claude/skills/export-builder/scripts/buffer_manager.py stats
```

## export_xlsx.py 사용법
```bash
# xlsx로 Export
python .claude/skills/export-builder/scripts/export_xlsx.py --format xlsx

# csv로 Export
python .claude/skills/export-builder/scripts/export_xlsx.py --format csv

# 양쪽 모두
python .claude/skills/export-builder/scripts/export_xlsx.py --format both
```

## 출력 파일
- 위치: `output/`
- 파일명: `translation_export_YYYYMMDD_HHMMSS.xlsx` (또는 `.csv`)

## 컬럼 구성
`#` | `source_text` | `text_type` | `ko` | `ja` | `en` | `zh` | `unregistered_terms` | `timestamp`

## 성공 기준
- `add`: 버퍼 항목 수 = 이전 + 1
- `export`: 파일 생성, 행 수 = 버퍼 항목 수
- `list`: 항목 목록 출력 (비어 있으면 빈 목록 안내)
