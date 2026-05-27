"""
tm_manager.py
번역 메모리(Translation Memory) + 뉘앙스 학습 관리

번역할 때마다 결과를 누적하여:
  1. 유사 원문이 들어오면 → 과거 번역을 참조 예시로 주입 (일관성 유지)
  2. 미지정 용어가 반복되면 → learned_terms.json 에 누적 (용어집 등록 후보)

Commands:
    python tm_manager.py lookup  # 번역 전: 유사 세그먼트 조회 → translate_request.json 업데이트
    python tm_manager.py save    # 번역 후: 결과를 TM 저장 + 용어 학습
    python tm_manager.py stats   # TM/학습 용어 통계
    python tm_manager.py clear   # TM + 학습 용어 초기화
"""

import json
import sys
from pathlib import Path
from datetime import datetime, timezone, timedelta
from difflib import SequenceMatcher

# Windows 콘솔 UTF-8 출력 설정
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

ROOT = Path(__file__).resolve().parents[4]
TM_PATH            = ROOT / "output" / "translation_memory.json"
LEARNED_TERMS_PATH = ROOT / "output" / "learned_terms.json"
REQUEST_PATH       = ROOT / "output" / "translate_request.json"
RESULT_PATH        = ROOT / "output" / "translate_result.json"
OUTPUT_DIR         = ROOT / "output"
KST = timezone(timedelta(hours=9))

# 유사도 임계값
THRESHOLD_HIGH = 0.90   # 사실상 동일 → 과거 번역 강력 참조
THRESHOLD_LOW  = 0.65   # 뉘앙스 참고용
MAX_REFS       = 3      # 주입할 최대 참조 수
GLOSSARY_CANDIDATE_THRESHOLD = 3  # 미지정 용어가 N회 이상 반복되면 용어집 등록 후보로 표시


# ──────────────────────────────────────────────
# 파일 I/O 헬퍼
# ──────────────────────────────────────────────

def load_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return default
    with open(path, encoding="utf-8-sig") as f:   # BOM 자동 제거
        return json.load(f)


def save_json(path: Path, data: dict):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def now_kst() -> str:
    return datetime.now(KST).isoformat()


# ──────────────────────────────────────────────
# 유사도 계산
# ──────────────────────────────────────────────

def similarity(a: str, b: str) -> float:
    """두 문자열 유사도 (0.0 ~ 1.0)"""
    return SequenceMatcher(None, a.strip(), b.strip()).ratio()


# ──────────────────────────────────────────────
# Command: lookup
# ──────────────────────────────────────────────

def cmd_lookup():
    """
    translate_request.json 의 source_text 와 TM 세그먼트를 비교.
    유사도 THRESHOLD_LOW 이상인 세그먼트를 tm_references 로 주입.
    번역 서브에이전트가 이를 참조해 일관된 뉘앙스를 유지한다.
    """
    if not REQUEST_PATH.exists():
        print("translate_request.json 없음. TM 조회 건너뜀.")
        return

    request = load_json(REQUEST_PATH, {})
    source_text = request.get("source_text", "").strip()
    if not source_text:
        print("source_text 없음. TM 조회 건너뜀.")
        return

    tm = load_json(TM_PATH, {"segments": []})
    segments = tm.get("segments", [])

    if not segments:
        print("TM 비어 있음 (첫 번역). 참조 없이 진행.")
        request.pop("tm_references", None)
        save_json(REQUEST_PATH, request)
        return

    # 유사도 계산 및 필터링
    scored = [
        (similarity(source_text, seg["source_text"]), seg)
        for seg in segments
        if seg["source_text"] != source_text  # 동일 원문 제외 (중복 방지)
    ]
    scored = [(s, seg) for s, seg in scored if s >= THRESHOLD_LOW]
    scored.sort(key=lambda x: x[0], reverse=True)
    top = scored[:MAX_REFS]

    if not top:
        print("TM 유사 세그먼트 없음. 참조 없이 진행.")
        request.pop("tm_references", None)
    else:
        refs = []
        for score, seg in top:
            label = "강력참조" if score >= THRESHOLD_HIGH else "참고"
            refs.append({
                "similarity": round(score, 3),
                "label": label,
                "source_text": seg["source_text"],
                "text_type": seg.get("text_type", "unknown"),
                "translations": seg.get("translations", {}),
                "matched_terms": seg.get("matched_terms", {})
            })
        request["tm_references"] = refs
        print(f"TM 참조 주입: {len(refs)}개 세그먼트 (최고 유사도: {top[0][0]:.1%})")
        for score, seg in top:
            flag = "★강력참조" if score >= THRESHOLD_HIGH else "  참고"
            print(f"  {flag} [{score:.1%}] {seg['source_text'][:45]}...")

    save_json(REQUEST_PATH, request)


# ──────────────────────────────────────────────
# Command: save
# ──────────────────────────────────────────────

def cmd_save():
    """
    번역 완료 후 호출.
    1) translate_result.json → translation_memory.json 저장
    2) unregistered_terms → learned_terms.json 누적 학습
    """
    if not RESULT_PATH.exists():
        print("translate_result.json 없음. TM 저장 건너뜀.")
        return

    result = load_json(RESULT_PATH, {})
    source_text = result.get("source_text", "").strip()
    if not source_text:
        print("source_text 없음. TM 저장 건너뜀.")
        return

    # ── 1) Translation Memory 저장 ──
    tm = load_json(TM_PATH, {"version": "1.0", "total_count": 0, "segments": []})

    existing = next((s for s in tm["segments"] if s["source_text"] == source_text), None)

    if existing:
        existing["usage_count"] = existing.get("usage_count", 1) + 1
        existing["translations"] = result.get("translations", existing["translations"])
        existing["updated_at"] = now_kst()
        print(f"TM 업데이트 (#{existing['id']}, 사용 {existing['usage_count']}회): {source_text[:35]}...")
    else:
        new_id = max((s["id"] for s in tm["segments"]), default=0) + 1
        tm["segments"].append({
            "id": new_id,
            "source_text": source_text,
            "text_type": result.get("text_type", "unknown"),
            "translations": result.get("translations", {}),
            "matched_terms": result.get("matched_terms", {}),
            "unregistered_terms": result.get("unregistered_terms", []),
            "timestamp": now_kst(),
            "usage_count": 1
        })
        print(f"TM 저장 완료 (#{new_id}): {source_text[:35]}...")

    tm["updated_at"] = now_kst()
    tm["total_count"] = len(tm["segments"])
    save_json(TM_PATH, tm)
    print(f"  TM 누적: {tm['total_count']}개 세그먼트")

    # ── 2) 미지정 용어 학습 ──
    unregistered = result.get("unregistered_terms", [])
    if unregistered:
        _learn_unregistered(unregistered, result.get("text_type", "unknown"))


def _learn_unregistered(terms: list, text_type: str):
    """미지정 용어를 learned_terms.json에 누적 기록"""
    lt = load_json(LEARNED_TERMS_PATH, {"version": "1.0", "total_count": 0, "terms": {}})
    newly = 0

    for raw in terms:
        key = str(raw).strip()
        if not key:
            continue
        if key in lt["terms"]:
            entry = lt["terms"][key]
            entry["usage_count"] = entry.get("usage_count", 1) + 1
            entry["last_seen"] = now_kst()
            if text_type not in entry.get("text_types", []):
                entry.setdefault("text_types", []).append(text_type)
            # 반복 횟수 기준 초과 시 용어집 등록 후보 표시
            if entry["usage_count"] >= GLOSSARY_CANDIDATE_THRESHOLD:
                entry["glossary_candidate"] = True
        else:
            lt["terms"][key] = {
                "source": key,
                "suggested_translations": {},   # 사용자가 채울 수 있음
                "text_types": [text_type],
                "first_seen": now_kst(),
                "last_seen": now_kst(),
                "usage_count": 1,
                "glossary_candidate": False,
                "origin": "auto_learned"
            }
            newly += 1

    lt["updated_at"] = now_kst()
    lt["total_count"] = len(lt["terms"])
    save_json(LEARNED_TERMS_PATH, lt)

    candidates = [k for k, v in lt["terms"].items() if v.get("glossary_candidate")]
    print(f"  학습 용어: 신규 {newly}개 | 누적 {lt['total_count']}개")
    if candidates:
        print(f"  ※ 용어집 등록 후보 ({GLOSSARY_CANDIDATE_THRESHOLD}회 이상): {', '.join(candidates)}")


# ──────────────────────────────────────────────
# Command: stats
# ──────────────────────────────────────────────

def cmd_stats():
    """TM 및 학습 용어 현황 출력"""
    tm = load_json(TM_PATH, {"segments": []})
    lt = load_json(LEARNED_TERMS_PATH, {"terms": {}})

    segs = tm.get("segments", [])
    terms = lt.get("terms", {})

    print("\n=== Translation Memory ===")
    print(f"  누적 세그먼트: {len(segs)}개")

    if segs:
        type_counts: dict = {}
        for s in segs:
            t = s.get("text_type", "unknown")
            type_counts[t] = type_counts.get(t, 0) + 1
        print("  유형별 분포:")
        for t, c in sorted(type_counts.items()):
            print(f"    {t}: {c}건")

        top3 = sorted(segs, key=lambda x: x.get("usage_count", 1), reverse=True)[:3]
        print("  재사용 TOP 3:")
        for s in top3:
            print(f"    [{s.get('usage_count',1)}회] {s['source_text'][:40]}...")

    print(f"\n=== 학습 용어 ===")
    print(f"  누적 학습 용어: {len(terms)}개")

    if terms:
        candidates = [(k, v) for k, v in terms.items() if v.get("glossary_candidate")]
        if candidates:
            print(f"  용어집 등록 후보 ({GLOSSARY_CANDIDATE_THRESHOLD}회 이상):")
            for k, v in sorted(candidates, key=lambda x: x[1].get("usage_count", 1), reverse=True):
                print(f"    [{v.get('usage_count',1)}회] {k}")
        else:
            print(f"  (아직 등록 후보 없음 — {GLOSSARY_CANDIDATE_THRESHOLD}회 이상 반복 시 후보 표시)")


# ──────────────────────────────────────────────
# Command: clear
# ──────────────────────────────────────────────

def cmd_clear():
    """TM + 학습 용어 초기화"""
    answer = input("TM과 학습 용어를 모두 초기화합니다. 계속하시겠습니까? (yes 입력): ").strip()
    if answer.lower() != "yes":
        print("취소되었습니다.")
        return
    save_json(TM_PATH, {"version": "1.0", "total_count": 0, "segments": []})
    save_json(LEARNED_TERMS_PATH, {"version": "1.0", "total_count": 0, "terms": {}})
    print("초기화 완료.")


# ──────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    dispatch = {
        "lookup": cmd_lookup,
        "save":   cmd_save,
        "stats":  cmd_stats,
        "clear":  cmd_clear,
    }
    if cmd not in dispatch:
        print("사용법: python tm_manager.py [lookup|save|stats|clear]")
        sys.exit(1)
    dispatch[cmd]()


if __name__ == "__main__":
    main()
