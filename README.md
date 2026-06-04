# Calendar Planner

Python [Streamlit](https://streamlit.io/)으로 만든 월별 일정 관리 웹 앱입니다.

## 주요 기능

- **월별 캘린더** — 이전/다음 달 이동, 오늘로 바로 이동
- **날짜별 일정** — 날짜를 클릭하면 해당 날의 일정 목록 표시
- **일정 CRUD** — 제목, 시작·종료 시간, 색상, 메모 추가·수정·삭제
- **로컬 저장** — `events.json`에 자동 저장 (Git에는 포함되지 않음)

## 기술 스택

- Python 3
- Streamlit
- JSON 파일 저장 (`storage.py`)

## 실행 방법

### 1. 저장소 클론

```bash
git clone https://github.com/KookHyunyoo/calenderTest.git
cd calenderTest
```

### 2. 가상 환경 및 패키지 설치

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. 앱 실행

```bash
streamlit run app.py
```

브라우저에서 [http://localhost:8501](http://localhost:8501) 로 접속합니다.

## 프로젝트 구조

```
calenderTest/
├── app.py              # Streamlit UI
├── storage.py          # events.json 읽기/쓰기
├── requirements.txt
├── .streamlit/
│   └── config.toml     # 테마 설정
└── events.json         # 실행 시 생성 (git 제외)
```

## 사용 방법

1. 캘린더에서 날짜를 선택합니다.
2. 오른쪽 패널에서 일정 목록을 확인합니다.
3. 아래 폼에서 **일정 추가** 또는 목록의 **수정**으로 편집합니다.
4. 일정이 있는 날은 버튼에 `(개수)`가 표시됩니다.

## 라이선스

개인 학습·실습용 프로젝트입니다.
