# 🎬 MoodLog — 기분 기반 영화 추천 & 감상 기록 웹서비스

현재 사용자의 **기분**과 **선호 장르**를 결합해 영화를 추천하고, 개인별 영화 감상 기록과 별점·리뷰·통계를 관리할 수 있는 **Streamlit + TiDB Cloud** 기반 웹 애플리케이션입니다.

---

## 🛠 기술 스택

- **Web Framework**: Streamlit
- **Database**: TiDB Cloud (MySQL 8.0 호환)
- **Language**: Python 3.11+
- **Libraries**: `pymysql`, `cryptography`, `bcrypt`, `python-dotenv`, `certifi`, `pandas`
- **Deployment**: GitHub + Streamlit Community Cloud

---

## ✨ 주요 기능

1. **회원가입 및 로그인** (`bcrypt` 솔트 해시 기반 안전한 비밀번호 저장)
2. **영화 검색 및 상세 정보 조회** (제목·원제·감독·장르·개봉 연도 검색 및 회원 리뷰 보기)
3. **기분 + 선호 장르 결합 영화 추천** (DB의 `moods`, `mood_genres`, `movies` 조인 추천)
4. **영화 감상 기록 등록** (감상 날짜, 당시 기분, `0.5 ~ 5.0` 별점 검증, 리뷰, 인생 영화 표시)
5. **본인 감상 기록 조회·수정·삭제** (로그인한 본인의 기록만 접근 가능)
6. **개인별 영화 감상 통계** (총 감상 편수, 평균 별점, 누적 시청 시간, 장르/기분/월별 통계)

---

## 📁 프로젝트 구조

```text
moodlog/
├── sql/
│   ├── 01_schema.sql         # 5개 테이블 생성 및 PK/FK/CHECK 제약조건 DDL
│   └── 02_seed.sql           # 초기 기분, 기분-장르 매핑, 영화, 샘플 기록 DML
├── src/
│   ├── __init__.py
│   ├── db.py                 # 환경변수(.env / st.secrets) 기반 TiDB Cloud SSL 연결
│   ├── auth.py               # 회원가입, 로그인, bcrypt 비밀번호 해시 처리
│   ├── queries.py            # 영화 검색, 기분+장르 추천, 감상 기록 CRUD, 통계 SQL
│   ├── ui.py                 # Streamlit 공통 UI 컴포넌트 및 인증 가드
│   └── utils.py              # 별점(0.5~5.0) 검증 및 화면 포맷팅 유틸리티
├── pages/
│   ├── 1_영화_추천.py         # 현재 기분 + 선호 장르 기반 영화 추천
│   ├── 2_영화_검색.py         # 영화 검색, 상세 조회, 회원 리뷰, 감상 기록 등록
│   ├── 3_내_감상_기록.py      # 본인 감상 기록 조회·수정·삭제
│   └── 4_감상_통계.py         # 개인별 감상 통계 대시보드
├── app.py                    # 메인 엔트리 포인트 (로그인 / 회원가입 / 홈)
├── .env.example              # 환경변수 템플릿
├── .gitignore                # .env, secrets.toml 등 민감 정보 제외
├── requirements.txt          # Python 의존성 패키지 목록
└── README.md
```

---

## 🗄 데이터베이스 설계 (5개 테이블)

- **`users`**: 회원 정보 (`user_id` PK, `username`·`email` UNIQUE, `password_hash` bcrypt 해시)
- **`movies`**: 영화 정보 (`movie_id` PK, 제목, 감독, 개봉연도, 대표/보조 장르, 상영시간, 줄거리)
- **`moods`**: 기분 카테고리 (`mood_id` PK, `mood_code`, `mood_name`, `emoji`, `description`)
- **`mood_genres`**: 기분별 추천 장르 매핑 (`mood_genre_id` PK, `mood_id` FK → `moods.mood_id`, 가중치 `weight`)
- **`watch_logs`**: 영화 감상 기록 (`log_id` PK, `user_id` FK → `users.user_id`, `movie_id` FK → `movies.movie_id`, `mood_id` FK → `moods.mood_id`, `rating` `0.5~5.0` CHECK 제약)

---

## 🚀 실행 방법

### 1. 데이터베이스 준비 (TiDB Cloud)
1. TiDB Cloud 클러스터의 **SQL Editor**를 엽니다.
2. [`sql/01_schema.sql`](sql/01_schema.sql)을 전체 선택(`Ctrl + A`) 후 실행해 테이블을 생성합니다.
3. [`sql/02_seed.sql`](sql/02_seed.sql)을 전체 선택(`Ctrl + A`) 후 실행해 초기 데이터를 입력합니다.

### 2. 로컬 환경 실행

1. **저장소 클론 및 폴더 이동**
   ```bash
   git clone https://github.com/rlatmdrjs101/moodlog.git
   cd moodlog
   ```

2. **환경변수 파일(`.env`) 설정**  
   `.env.example`을 복사해 `.env` 파일을 만들고, TiDB Cloud 연결 정보를 입력합니다. *(소스 코드에 비밀번호를 직접 작성하지 않으며, `.env`는 `.gitignore`에 의해 Git에서 제외됩니다.)*
   ```env
   TIDB_HOST=your_tidb_host
   TIDB_PORT=4000
   TIDB_USER=your_tidb_user
   TIDB_PASSWORD=your_tidb_password
   TIDB_DATABASE=moodlog
   ```

3. **패키지 설치 및 앱 실행**
   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```
   > Windows에서 `python` / `streamlit` 명령어가 인식되지 않을 경우 `py` 런처를 사용하세요:
   > ```powershell
   > py -m pip install -r requirements.txt
   > py -m streamlit run app.py
   > ```

---

## ☁️ Streamlit Community Cloud 배포 방법

1. [share.streamlit.io](https://share.streamlit.io/)에서 **Create app** → GitHub 저장소(`rlatmdrjs101/moodlog`) 선택
2. **Branch**: `main` / **Main file path**: `app.py` 지정
3. **Advanced settings → Secrets**에 TiDB Cloud 접속 정보를 TOML 형식으로 등록:
   ```toml
   TIDB_HOST = "your_tidb_host"
   TIDB_PORT = "4000"
   TIDB_USER = "your_tidb_user"
   TIDB_PASSWORD = "your_tidb_password"
   TIDB_DATABASE = "moodlog"
   ```
4. **Save** 후 **Deploy** 클릭
