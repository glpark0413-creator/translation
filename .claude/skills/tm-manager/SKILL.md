# tm-manager 스킬

## 역할
번역 메모리(TM)와 학습 용어를 관리한다.
번역할 때마다 결과를 축적하여, 이후 유사 원문이 들어왔을 때 일관된 뉘앙스를 유지한다.

## 출력 파일
| 파일 | 설명 |
|------|------|
| `output/translation_memory.json` | 누적 번역 세그먼트 (원문 + 번역 + 유형) |
| `output/learned_terms.json` | 미지정 용어 추적 + 용어집 등록 후보 |

## 학습 흐름

```
번역 전                번역 후
──────                ──────────
lookup                  save
  ↓                       ↓
TM 조회              TM 저장
  ↓                  unregistered_terms 누적
translate_request      learned_terms 업데이트
에 tm_references 주입     ↓
  ↓                  3회 이상 반복 시
번역 서브에이전트        glossary_candidate: true
뉘앙스 참조 번역         → 용어집 등록 권고
```

## Commands
```bash
# 번역 전 (Step 3.5): 유사 세그먼트 조회
python .claude/skills/tm-manager/scripts/tm_manager.py lookup

# 번역 후 (Step 6): TM 저장 + 용어 학습
python .claude/skills/tm-manager/scripts/tm_manager.py save

# 통계 확인 (show tm 커맨드)
python .claude/skills/tm-manager/scripts/tm_manager.py stats

# 초기화 (clear tm 커맨드)
python .claude/skills/tm-manager/scripts/tm_manager.py clear
```

## 유사도 기준
| 범위 | 레이블 | 동작 |
|------|--------|------|
| 0.90 이상 | 강력참조 | 사실상 동일 문장 — 번역 직접 재사용 검토 |
| 0.65 ~ 0.89 | 참고 | 유사 문장 — 뉘앙스/어조 참조 |
| 0.65 미만 | 해당 없음 | TM 참조 없이 신규 번역 |
