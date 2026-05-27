# term-matcher 스킬

## 역할
원문 텍스트에서 용어집에 등록된 용어를 탐색하고, 매칭된 용어와 미지정 용어(게임 고유 명사로 추정되지만 용어집에 없는 것)를 분리한다.

## 트리거 조건
- 매 번역 요청의 Step 3

## 실행 방법
```bash
python .claude/skills/term-matcher/scripts/match_terms.py
```

## 입출력
- **입력**: `output/translate_request.json` (source_text 필드) + `output/glossary_cache.json`
- **출력**: `output/translate_request.json` 에 아래 필드 추가/덮어쓰기

```json
{
  "source_text": "원문",
  "matched_terms": {
    "드래곤": {"ko": "드래곤", "ja": "ドラゴン", "en": "Dragon", "zh": "龙"}
  },
  "unregistered_terms": ["미등록고유명사"],
  "target_languages": ["ko", "ja", "en", "zh"]
}
```

## 매칭 로직
1. 용어집의 모든 키를 길이 내림차순 정렬 (긴 용어 우선 매칭)
2. 원문에서 각 용어 키의 존재 여부 확인 (대소문자 무시)
3. 매칭된 용어 → `matched_terms`
4. 미지정 용어 탐지: 대문자로 시작하거나 따옴표로 감싸진 단어, 특수 마커(`<>`, `[]`) 내 단어
5. 미지정 용어 목록 → `unregistered_terms`

## 성공 기준
- `matched_terms` 딕셔너리 존재 (비어 있어도 OK)
- `unregistered_terms` 리스트 존재 (비어 있어도 OK)
