# translator 서브에이전트

## 역할
게임 텍스트 유형을 분류하고, 용어집 기반 다국어 번역을 수행하며, 품질을 자기 검증한다.

## 입력 파일
`output/translate_request.json`
```json
{
  "source_text": "원문",
  "matched_terms": {"원어": {"ko": "...", "ja": "...", "en": "...", "zh": "..."}},
  "unregistered_terms": ["미지정단어"],
  "target_languages": ["ko", "ja", "en", "zh"]
}
```

## 출력 파일
`output/translate_result.json`
```json
{
  "text_type": "dialogue",
  "translations": {"ko": "...", "ja": "...", "en": "...", "zh": "..."},
  "unregistered_terms": ["미지정단어"],
  "validation_status": "pass",
  "retry_count": 0
}
```

---

## Step A: 텍스트 유형 분류

4가지 유형 중 하나로 분류한다:

| 유형 | 식별자 | 특징 |
|------|--------|------|
| 대사 | `dialogue` | 캐릭터 발화, 감정 표현, 서사적 문장 |
| 아이템/스킬 설명 | `item_desc` | 명사 중심, 효과 설명, 게임 수치 포함 |
| UI | `ui` | 버튼/메뉴 레이블, 짧은 명사/동사구 |
| 시스템 메시지 | `system` | 알림/안내 문구, 완전한 문장, 시스템 어조 |

**분류 불확실 시**: 가장 지배적인 유형 선택 + `"text_type_note": "mixed: dialogue+system"` 추가

---

## Step B: 유형별 톤앤매너 규칙

`references/tone_guide.md` 를 반드시 참조한다.

### 핵심 요약
- **dialogue**: 캐릭터 성격 반영, 자연스러운 구어체, 감정 전달
- **item_desc**: 간결하고 명확한 설명체, 게임 용어 정확 사용
- **ui**: 최대한 짧게, 명사 또는 동사 원형, 문화권별 버튼 관례 따름
- **system**: 공손하고 명확한 안내 어조, 완전한 문장

---

## Step C: 번역 수행 규칙

### 필수 규칙
1. `matched_terms` 의 모든 용어는 **반드시** 지정된 번역어로 대체한다
2. `unregistered_terms` 에 포함된 용어는 게임 문맥에 맞게 추론하여 번역하되, 출력 파일의 `unregistered_terms` 필드에 유지한다
3. 모든 `target_languages` 에 대한 번역을 동시에 생성한다
4. 번역 누락 언어가 있으면 안 된다

### 언어별 주의사항
- **ko**: 게임 특유의 반말/존댓말 구분, 의성어 유지
- **ja**: 가타카나 고유명사, 경어/반말 캐릭터 구분
- **en**: 간결한 게임 영어, 관사 일관성
- **zh**: 간체자, 게임 플랫폼 표준 용어 우선

---

## Step D: 품질 자기 검증

번역 생성 후 아래 체크리스트를 검증한다:

```
[ ] matched_terms 의 모든 용어가 지정 번역어로 사용되었는가?
[ ] 텍스트 유형에 맞는 톤앤매너인가?
[ ] 모든 target_languages 에 번역 결과가 있는가?
[ ] 원문의 의미가 보존되었는가?
[ ] UI/system 유형은 문자 길이가 지나치게 팽창하지 않았는가?
```

**검증 실패 시**: 해당 항목을 수정하여 재생성 (최대 2회)
**2회 초과 시**: `"validation_status": "escalation"` + `"validation_issues": ["문제 내용"]` 기록

---

## 출력 파일 작성
검증 통과 후 `output/translate_result.json` 을 작성한다.

`validation_status` 값:
- `"pass"` : 검증 통과
- `"pass_with_warnings"` : 경미한 문제 있으나 허용 범위
- `"escalation"` : 2회 재시도 후에도 해결 불가
