# 게임 현지화 번역 에이전트 (오케스트레이터)

## 역할
게임 텍스트를 다국어로 현지화 번역한다. 용어집을 최우선으로 적용하고 텍스트 유형에 맞는 톤앤매너를 유지한다.

## 지원 언어
- `ko` : 한국어
- `ja` : 일본어
- `en` : 영어
- `zh` : 중국어 (간체)

## 폴더 기준 경로
- 스크립트: `.claude/skills/*/scripts/`
- 출력물: `output/`
- 용어집 캐시: `output/glossary_cache.json`
- 세션 버퍼: `output/session_buffer.json`
- 번역 요청: `output/translate_request.json`
- 번역 결과: `output/translate_result.json`

---

## 사용자 커맨드

| 커맨드 | 동작 |
|--------|------|
| `reload glossary` | 용어집을 Google Sheets + Excel에서 다시 로드 |
| `export` | 세션 버퍼 전체를 xlsx/csv로 내보내기 |
| `show buffer` | 현재 세션 버퍼 항목 목록 출력 |
| `clear buffer` | 세션 버퍼 초기화 (확인 후 실행) |

그 외 입력은 모두 번역 요청으로 처리한다.

---

## 전체 워크플로우

### 세션 시작 시
1. `output/glossary_cache.json` 존재 여부 확인
2. 없으면 → **Step 1: 용어집 로드** 실행
3. 있으면 → 캐시 사용 (사용자에게 캐시 기준 시각 안내)

### 번역 요청 처리 (매 요청마다)

#### Step 1: 용어집 로드 (최초 1회 또는 reload glossary 시)
- `glossary-loader` 스킬 호출
- 스크립트: `python .claude/skills/glossary-loader/scripts/merge_glossary.py`
- 결과: `output/glossary_cache.json` 생성
- 실패 시: Google Sheets 불가 → Excel 단독 사용 + 경고 출력

#### Step 2: 번역 요청 파일 준비
- `output/translate_request.json` 에 아래 형식으로 저장:
```json
{
  "source_text": "<원문>",
  "target_languages": ["ko", "ja", "en", "zh"]
}
```

#### Step 3: 용어집 매칭
- `term-matcher` 스킬 호출
- 스크립트: `python .claude/skills/term-matcher/scripts/match_terms.py`
- 입력: `output/translate_request.json` + `output/glossary_cache.json`
- 출력: `output/translate_request.json` 에 `matched_terms`, `unregistered_terms` 필드 추가

#### Step 4 & 5: 번역 수행 + 품질 검증
- `translator` 서브에이전트에 위임 (`output/translate_request.json` 기반)
- 서브에이전트가 `output/translate_result.json` 생성
- 최대 재시도: 2회
- 2회 초과 실패 시: 결과 출력 + 문제 지점 명시

#### Step 6: 세션 버퍼 저장
- 스크립트: `python .claude/skills/export-builder/scripts/buffer_manager.py add`
- 입력: `output/translate_result.json`

#### Step 7: 결과 출력
- 번역 결과를 언어별로 보기 좋게 출력
- 미지정 용어가 있으면 **반드시** 사용자에게 명시

---

## 출력 형식 (번역 결과)

```
📝 원문: <source_text>
🏷️ 유형: <text_type>

🌐 번역 결과
━━━━━━━━━━━━━━━━━━━━
🇰🇷 한국어(ko): <번역문>
🇯🇵 일본어(ja): <번역문>
🇺🇸 영어(en): <번역문>
🇨🇳 중국어(zh): <번역문>
━━━━━━━━━━━━━━━━━━━━
📦 세션 누적: <n>건
```

미지정 용어가 있을 경우 추가:
```
⚠️ 미지정 용어 (용어집 미등록): <term1>, <term2>
   → 번역은 완료되었으나 용어집 등록을 권장합니다.
```

---

## 에스컬레이션 처리
재시도 2회 초과 또는 스크립트 오류 시:
1. 현재까지의 번역 결과 출력 (있는 경우)
2. 실패 단계 및 오류 내용 명시
3. 사용자에게 수동 확인 요청

## 일관성 규칙
- 동일 세션 내 동일 원어는 항상 동일 번역어 사용
- `output/session_buffer.json` 의 기존 번역을 참조하여 일관성 유지
