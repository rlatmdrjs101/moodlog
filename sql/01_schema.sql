-- ============================================================================
-- MoodLog 데이터베이스 테이블 생성 스크립트 (DDL)
-- 대상 DBMS: TiDB Cloud (MySQL 8.0 호환)
-- 문자셋: utf8mb4 (한글 및 이모지 완벽 지원)
-- ============================================================================

-- 1. 데이터베이스 생성 및 선택
CREATE DATABASE IF NOT EXISTS moodlog
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE moodlog;

-- 2. 기존 테이블 초기화 (외래키 참조 역순으로 삭제)
-- ※ 주의: 재실행 시 기존 테이블과 데이터가 모두 삭제됩니다.
DROP TABLE IF EXISTS watch_logs;
DROP TABLE IF EXISTS mood_genres;
DROP TABLE IF EXISTS moods;
DROP TABLE IF EXISTS movies;
DROP TABLE IF EXISTS users;

-- ============================================================================
-- [1] users: 회원 정보 테이블
-- - 비밀번호는 평문이 아닌 bcrypt 등 안전한 해시 문자열만 저장합니다.
-- ============================================================================
CREATE TABLE users (
    user_id       INT          AUTO_INCREMENT PRIMARY KEY COMMENT '회원 고유 번호 (PK)',
    username      VARCHAR(50)  NOT NULL UNIQUE            COMMENT '로그인 아이디 (중복 불가)',
    email         VARCHAR(100) NOT NULL UNIQUE            COMMENT '이메일 주소 (중복 불가)',
    password_hash VARCHAR(255) NOT NULL                   COMMENT '암호화된 비밀번호 해시',
    nickname      VARCHAR(50)  NOT NULL                   COMMENT '서비스 표시용 닉네임',
    created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '가입 일시',
    updated_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '수정 일시'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='회원 정보';

-- ============================================================================
-- [2] movies: 영화 정보 테이블
-- - 영화 검색, 상세 정보 조회, 추천 결과에 사용됩니다.
-- ============================================================================
CREATE TABLE movies (
    movie_id        INT               AUTO_INCREMENT PRIMARY KEY COMMENT '영화 고유 번호 (PK)',
    title           VARCHAR(200)      NOT NULL                   COMMENT '영화 제목 (한국어)',
    original_title  VARCHAR(200)      NULL                       COMMENT '원제 (영문 등)',
    director        VARCHAR(100)      NOT NULL                   COMMENT '감독',
    release_year    SMALLINT UNSIGNED NOT NULL                   COMMENT '개봉 연도',
    genre           VARCHAR(50)       NOT NULL                   COMMENT '대표 장르',
    sub_genre       VARCHAR(50)       NULL                       COMMENT '보조 장르 (선택)',
    runtime_minutes SMALLINT UNSIGNED NOT NULL                   COMMENT '상영 시간(분)',
    country         VARCHAR(50)       NULL                       COMMENT '제작 국가',
    age_rating      VARCHAR(30)       NULL                       COMMENT '관람 등급',
    synopsis        TEXT              NOT NULL                   COMMENT '영화 줄거리',
    poster_url      VARCHAR(500)      NULL                       COMMENT '포스터 이미지 URL',
    created_at      TIMESTAMP         NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '등록 일시',

    INDEX idx_movies_title (title),
    INDEX idx_movies_genre (genre),
    INDEX idx_movies_sub_genre (sub_genre),
    INDEX idx_movies_release_year (release_year)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='영화 정보';

-- ============================================================================
-- [3] moods: 기분 카테고리 테이블
-- - 사용자가 선택할 수 있는 현재 기분 목록을 저장합니다.
-- ============================================================================
CREATE TABLE moods (
    mood_id     INT          AUTO_INCREMENT PRIMARY KEY COMMENT '기분 고유 번호 (PK)',
    mood_code   VARCHAR(30)  NOT NULL UNIQUE            COMMENT '기분 식별 코드 (예: HAPPY)',
    mood_name   VARCHAR(50)  NOT NULL UNIQUE            COMMENT '기분 이름 (예: 행복해요)',
    emoji       VARCHAR(16)  NOT NULL                   COMMENT '기분 표현 이모지',
    description VARCHAR(255) NOT NULL                   COMMENT '기분 상태 및 추천 안내 설명'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='기분 카테고리';

-- ============================================================================
-- [4] mood_genres: 기분별 추천 장르 매핑 테이블
-- - 특정 기분(mood_id)에 어울리는 장르(genre)와 추천 가중치(weight)를 연결합니다.
-- ============================================================================
CREATE TABLE mood_genres (
    mood_genre_id INT              AUTO_INCREMENT PRIMARY KEY COMMENT '매핑 고유 번호 (PK)',
    mood_id       INT              NOT NULL                   COMMENT '기분 번호 (FK -> moods)',
    genre         VARCHAR(50)      NOT NULL                   COMMENT '추천 장르명',
    weight        TINYINT UNSIGNED NOT NULL DEFAULT 3         COMMENT '추천 적합도 가중치 (1~5)',
    reason        VARCHAR(255)     NULL                       COMMENT '해당 기분에 이 장르를 추천하는 이유',

    UNIQUE KEY uq_mood_genres_pair (mood_id, genre),
    INDEX idx_mood_genres_genre (genre),
    CONSTRAINT fk_mood_genres_mood
        FOREIGN KEY (mood_id) REFERENCES moods(mood_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT chk_mood_genres_weight
        CHECK (weight BETWEEN 1 AND 5)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='기분-장르 추천 매핑';

-- ============================================================================
-- [5] watch_logs: 영화 감상 기록 테이블
-- - 로그인한 사용자별 영화 감상 날짜, 당시 기분, 별점(0.5~5.0), 리뷰를 저장합니다.
-- ============================================================================
CREATE TABLE watch_logs (
    log_id       INT          AUTO_INCREMENT PRIMARY KEY COMMENT '감상 기록 고유 번호 (PK)',
    user_id      INT          NOT NULL                   COMMENT '작성 회원 번호 (FK -> users)',
    movie_id     INT          NOT NULL                   COMMENT '감상 영화 번호 (FK -> movies)',
    mood_id      INT          NULL                       COMMENT '감상 당시 기분 번호 (FK -> moods)',
    watched_date DATE         NOT NULL                   COMMENT '영화 감상 날짜',
    rating       DECIMAL(2,1) NOT NULL                   COMMENT '별점 (0.5 ~ 5.0, 0.5 단위)',
    review       TEXT         NULL                       COMMENT '한줄평 또는 상세 리뷰',
    is_favorite  BOOLEAN      NOT NULL DEFAULT FALSE     COMMENT '인생 영화(즐겨찾기) 여부',
    created_at   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '작성 일시',
    updated_at   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '수정 일시',

    INDEX idx_watch_logs_user_date (user_id, watched_date),
    INDEX idx_watch_logs_movie (movie_id),
    INDEX idx_watch_logs_mood (mood_id),
    CONSTRAINT fk_watch_logs_user
        FOREIGN KEY (user_id) REFERENCES users(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_watch_logs_movie
        FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_watch_logs_mood
        FOREIGN KEY (mood_id) REFERENCES moods(mood_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE,
    CONSTRAINT chk_watch_logs_rating
        CHECK (rating IN (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='영화 감상 기록';

-- 생성된 테이블 확인
SHOW TABLES;
