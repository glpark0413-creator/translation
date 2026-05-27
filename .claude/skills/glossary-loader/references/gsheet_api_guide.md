# Google Sheets API 인증 설정 가이드

## 사전 요구사항
- Google Cloud Console 접근 권한
- Google Sheets 편집 권한 (또는 공유 링크)

## 방법 1: 서비스 계정 (권장 - 자동화용)

### 1단계: Google Cloud Console 설정
1. [Google Cloud Console](https://console.cloud.google.com) 접속
2. 프로젝트 생성 또는 선택
3. `API 및 서비스` → `라이브러리` → `Google Sheets API` 활성화
4. `Google Drive API` 도 활성화

### 2단계: 서비스 계정 생성
1. `IAM 및 관리자` → `서비스 계정` → `서비스 계정 만들기`
2. 이름 입력 후 생성
3. `키` 탭 → `키 추가` → `JSON` 선택 → 다운로드
4. 다운로드된 JSON을 `docs/gsheet_credentials.json` 으로 저장

### 3단계: Google Sheets 공유
1. 사용할 Google Sheets 열기
2. `공유` 버튼 클릭
3. 서비스 계정 이메일 주소 추가 (JSON 파일의 `client_email` 값)
4. 권한: 뷰어 이상 부여

### 4단계: 설정 파일 업데이트
`output/glossary_config.json` 에서:
```json
{
  "gsheet_url": "https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID/edit",
  "credentials_path": "docs/gsheet_credentials.json"
}
```

---

## 방법 2: OAuth 2.0 (개인 계정용)

gspread 라이브러리의 OAuth 인증 흐름 사용:
```python
import gspread
gc = gspread.oauth()  # 최초 실행 시 브라우저 인증 팝업
```
인증 토큰은 `~/.config/gspread/` 에 저장됨

---

## Google Sheets 용어집 형식

| 컬럼명 | 내용 | 필수 |
|--------|------|------|
| `source` | 원어 (기준 언어) | ✅ |
| `ko` | 한국어 번역 | ✅ |
| `ja` | 일본어 번역 | ✅ |
| `en` | 영어 번역 | ✅ |
| `zh` | 중국어 번역 | ✅ |
| `category` | 용어 카테고리 (선택) | - |
| `notes` | 번역 주의사항 (선택) | - |

**첫 번째 행은 반드시 컬럼 헤더여야 합니다.**

---

## Excel 용어집 형식
Google Sheets와 동일한 컬럼 구조 사용
파일은 `.xlsx` 형식 저장
시트명은 자유 (첫 번째 시트 자동 사용)

---

## 테스트
```bash
python .claude/skills/glossary-loader/scripts/fetch_gsheet.py --test
```
연결 성공 시: `✅ Google Sheets 연결 성공 (N개 용어 확인)`
실패 시: 오류 메시지 및 해결 방법 출력
