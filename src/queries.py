"""MoodLog 핵심 SQL 조회·추천·감상 기록 CRUD·통계 쿼리 모듈."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from src.db import execute_query, fetch_all, fetch_one
from src.utils import validate_rating


# ============================================================================
# 1. 기분 & 장르 데이터 조회 (DB 기반)
# ============================================================================
def get_all_moods() -> list[dict[str, Any]]:
    """DB에서 모든 기분 카테고리를 조회합니다."""
    return fetch_all(
        """
        SELECT mood_id, mood_code, mood_name, emoji, description
        FROM moods
        ORDER BY mood_id ASC
        """
    )


def get_all_genres() -> list[str]:
    """movies 및 mood_genres 테이블에 존재하는 표준 장르 목록을 중복 없이 조회합니다."""
    rows = fetch_all(
        """
        SELECT DISTINCT genre
        FROM (
            SELECT genre FROM movies
            UNION
            SELECT sub_genre AS genre FROM movies WHERE sub_genre IS NOT NULL
            UNION
            SELECT genre FROM mood_genres
        ) AS all_genres
        ORDER BY genre ASC
        """
    )
    return [row["genre"] for row in rows]


# ============================================================================
# 2. 영화 검색 및 상세 정보 조회
# ============================================================================
def search_movies(
    keyword: str | None = None,
    genre: str | None = None,
    release_year: int | None = None,
) -> list[dict[str, Any]]:
    """제목·원제·감독 키워드 및 장르·연도 조건으로 영화를 검색합니다."""
    conditions: list[str] = ["1 = 1"]
    params: list[Any] = []

    if keyword and keyword.strip():
        like_kw = f"%{keyword.strip()}%"
        conditions.append("(m.title LIKE %s OR m.original_title LIKE %s OR m.director LIKE %s)")
        params.extend([like_kw, like_kw, like_kw])

    if genre and genre != "전체":
        conditions.append("(m.genre = %s OR m.sub_genre = %s)")
        params.extend([genre, genre])

    if release_year:
        conditions.append("m.release_year = %s")
        params.append(int(release_year))

    where_clause = " AND ".join(conditions)
    query = f"""
        SELECT
            m.movie_id,
            m.title,
            m.original_title,
            m.director,
            m.release_year,
            m.genre,
            m.sub_genre,
            m.runtime_minutes,
            m.country,
            m.age_rating,
            m.synopsis,
            m.poster_url,
            ROUND(AVG(wl.rating), 2) AS avg_rating,
            COUNT(wl.log_id) AS review_count
        FROM movies m
        LEFT JOIN watch_logs wl ON m.movie_id = wl.movie_id
        WHERE {where_clause}
        GROUP BY m.movie_id
        ORDER BY m.release_year DESC, m.title ASC
    """
    return fetch_all(query, params)


def get_movie_detail(movie_id: int) -> dict[str, Any] | None:
    """영화 상세 정보와 전체 평균 별점·기록 수를 조회합니다."""
    return fetch_one(
        """
        SELECT
            m.movie_id,
            m.title,
            m.original_title,
            m.director,
            m.release_year,
            m.genre,
            m.sub_genre,
            m.runtime_minutes,
            m.country,
            m.age_rating,
            m.synopsis,
            m.poster_url,
            ROUND(AVG(wl.rating), 2) AS avg_rating,
            COUNT(wl.log_id) AS review_count
        FROM movies m
        LEFT JOIN watch_logs wl ON m.movie_id = wl.movie_id
        WHERE m.movie_id = %s
        GROUP BY m.movie_id
        """,
        (int(movie_id),),
    )


def get_movie_public_reviews(movie_id: int, limit: int = 20) -> list[dict[str, Any]]:
    """영화 상세 페이지에서 보여줄 다른 회원들의 읽기 전용 별점·리뷰 목록을 조회합니다."""
    return fetch_all(
        """
        SELECT
            u.nickname,
            wl.rating,
            wl.review,
            wl.watched_date,
            md.mood_name,
            md.emoji AS mood_emoji
        FROM watch_logs wl
        INNER JOIN users u ON wl.user_id = u.user_id
        LEFT JOIN moods md ON wl.mood_id = md.mood_id
        WHERE wl.movie_id = %s
        ORDER BY wl.watched_date DESC, wl.log_id DESC
        LIMIT %s
        """,
        (int(movie_id), int(limit)),
    )


# ============================================================================
# 3. 기분 + 선호 장르 결합 영화 추천 SQL
# ============================================================================
def recommend_movies_by_mood_and_genres(
    mood_id: int,
    preferred_genres: list[str] | None = None,
    limit: int = 12,
) -> list[dict[str, Any]]:
    """현재 기분(mood_id)과 선호 장르(preferred_genres)를 결합해 추천 영화를 조회합니다."""
    clean_genres = [g.strip() for g in (preferred_genres or []) if g and g.strip()]

    if clean_genres:
        placeholders = ", ".join(["%s"] * len(clean_genres))
        pref_expr = (
            f"MAX(CASE WHEN m.genre IN ({placeholders}) "
            f"OR m.sub_genre IN ({placeholders}) THEN 1 ELSE 0 END)"
        )
        where_clause = (
            f"(mg.mood_genre_id IS NOT NULL OR m.genre IN ({placeholders}) "
            f"OR m.sub_genre IN ({placeholders}))"
        )
        # 파라미터 순서: SELECT의 pref_expr(2회), LEFT JOIN의 mood_id, WHERE의 장르(2회), LIMIT
        params: list[Any] = [
            *clean_genres,
            *clean_genres,
            int(mood_id),
            *clean_genres,
            *clean_genres,
            int(limit),
        ]
    else:
        pref_expr = "0"
        where_clause = "mg.mood_genre_id IS NOT NULL"
        params = [int(mood_id), int(limit)]

    query = f"""
        SELECT *
        FROM (
            SELECT
                m.movie_id,
                m.title,
                m.original_title,
                m.director,
                m.release_year,
                m.genre,
                m.sub_genre,
                m.runtime_minutes,
                m.country,
                m.age_rating,
                m.synopsis,
                COALESCE(MAX(mg.weight), 0) AS mood_weight,
                GROUP_CONCAT(DISTINCT mg.reason SEPARATOR ' / ') AS mood_reasons,
                {pref_expr} AS is_preferred_genre,
                ROUND(AVG(wl.rating), 2) AS avg_rating,
                COUNT(DISTINCT wl.log_id) AS review_count
            FROM movies m
            LEFT JOIN mood_genres mg
                ON mg.mood_id = %s
               AND (m.genre = mg.genre OR m.sub_genre = mg.genre)
            LEFT JOIN watch_logs wl
                ON m.movie_id = wl.movie_id
            WHERE {where_clause}
            GROUP BY m.movie_id
        ) AS rec
        ORDER BY
            (CASE WHEN rec.mood_weight > 0 AND rec.is_preferred_genre = 1 THEN 1 ELSE 0 END) DESC,
            rec.is_preferred_genre DESC,
            rec.mood_weight DESC,
            COALESCE(rec.avg_rating, 0) DESC,
            rec.release_year DESC
        LIMIT %s
    """
    return fetch_all(query, params)


# ============================================================================
# 4. 본인 감상 기록 등록 / 조회 / 수정 / 삭제 (user_id 소유권 강제)
# ============================================================================
def create_watch_log(
    user_id: int,
    movie_id: int,
    mood_id: int | None,
    watched_date: date,
    rating: float | Decimal | str,
    review: str | None = None,
    is_favorite: bool = False,
) -> int:
    """새 영화 감상 기록을 등록하고 생성된 log_id를 반환합니다."""
    validated_rating = validate_rating(rating)
    clean_review = review.strip() if review and review.strip() else None

    return execute_query(
        """
        INSERT INTO watch_logs (
            user_id, movie_id, mood_id, watched_date, rating, review, is_favorite
        ) VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (
            int(user_id),
            int(movie_id),
            int(mood_id) if mood_id is not None else None,
            watched_date,
            validated_rating,
            clean_review,
            bool(is_favorite),
        ),
        return_last_id=True,
    )


def get_user_watch_logs(
    user_id: int,
    keyword: str | None = None,
    mood_id: int | None = None,
    min_rating: float | None = None,
) -> list[dict[str, Any]]:
    """로그인한 본인(user_id)의 감상 기록만 조회합니다."""
    conditions: list[str] = ["wl.user_id = %s"]
    params: list[Any] = [int(user_id)]

    if keyword and keyword.strip():
        like_kw = f"%{keyword.strip()}%"
        conditions.append("(m.title LIKE %s OR wl.review LIKE %s)")
        params.extend([like_kw, like_kw])

    if mood_id is not None:
        conditions.append("wl.mood_id = %s")
        params.append(int(mood_id))

    if min_rating is not None:
        conditions.append("wl.rating >= %s")
        params.append(float(min_rating))

    where_clause = " AND ".join(conditions)
    return fetch_all(
        f"""
        SELECT
            wl.log_id,
            wl.user_id,
            wl.movie_id,
            wl.mood_id,
            wl.watched_date,
            wl.rating,
            wl.review,
            wl.is_favorite,
            wl.created_at,
            wl.updated_at,
            m.title AS movie_title,
            m.director,
            m.release_year,
            m.genre,
            m.sub_genre,
            m.runtime_minutes,
            md.mood_name,
            md.emoji AS mood_emoji
        FROM watch_logs wl
        INNER JOIN movies m ON wl.movie_id = m.movie_id
        LEFT JOIN moods md ON wl.mood_id = md.mood_id
        WHERE {where_clause}
        ORDER BY wl.watched_date DESC, wl.log_id DESC
        """,
        params,
    )


def get_user_watch_log_by_id(log_id: int, user_id: int) -> dict[str, Any] | None:
    """본인의 특정 감상 기록 1건을 조회합니다."""
    return fetch_one(
        """
        SELECT
            wl.log_id,
            wl.user_id,
            wl.movie_id,
            wl.mood_id,
            wl.watched_date,
            wl.rating,
            wl.review,
            wl.is_favorite,
            m.title AS movie_title
        FROM watch_logs wl
        INNER JOIN movies m ON wl.movie_id = m.movie_id
        WHERE wl.log_id = %s AND wl.user_id = %s
        """,
        (int(log_id), int(user_id)),
    )


def update_watch_log(
    log_id: int,
    user_id: int,
    mood_id: int | None,
    watched_date: date,
    rating: float | Decimal | str,
    review: str | None,
    is_favorite: bool,
) -> bool:
    """본인(user_id)의 감상 기록만 수정합니다."""
    validated_rating = validate_rating(rating)
    clean_review = review.strip() if review and review.strip() else None

    affected = execute_query(
        """
        UPDATE watch_logs
        SET
            mood_id = %s,
            watched_date = %s,
            rating = %s,
            review = %s,
            is_favorite = %s
        WHERE log_id = %s AND user_id = %s
        """,
        (
            int(mood_id) if mood_id is not None else None,
            watched_date,
            validated_rating,
            clean_review,
            bool(is_favorite),
            int(log_id),
            int(user_id),
        ),
    )
    return affected > 0


def delete_watch_log(log_id: int, user_id: int) -> bool:
    """본인(user_id)의 감상 기록만 삭제합니다."""
    affected = execute_query(
        """
        DELETE FROM watch_logs
        WHERE log_id = %s AND user_id = %s
        """,
        (int(log_id), int(user_id)),
    )
    return affected > 0


# ============================================================================
# 5. 개인별 영화 감상 통계
# ============================================================================
def get_user_summary_stats(user_id: int) -> dict[str, Any]:
    """개인별 총 감상 편수, 평균 별점, 인생 영화 수, 누적 시청 시간을 조회합니다."""
    row = fetch_one(
        """
        SELECT
            COUNT(wl.log_id) AS total_logs,
            COUNT(DISTINCT wl.movie_id) AS unique_movies,
            ROUND(AVG(wl.rating), 2) AS avg_rating,
            SUM(CASE WHEN wl.is_favorite = TRUE THEN 1 ELSE 0 END) AS favorite_count,
            COALESCE(SUM(m.runtime_minutes), 0) AS total_minutes
        FROM watch_logs wl
        INNER JOIN movies m ON wl.movie_id = m.movie_id
        WHERE wl.user_id = %s
        """,
        (int(user_id),),
    )
    return row or {
        "total_logs": 0,
        "unique_movies": 0,
        "avg_rating": None,
        "favorite_count": 0,
        "total_minutes": 0,
    }


def get_user_genre_stats(user_id: int) -> list[dict[str, Any]]:
    """개인별 장르별 감상 편수와 평균 별점을 조회합니다."""
    return fetch_all(
        """
        SELECT
            m.genre,
            COUNT(wl.log_id) AS watch_count,
            ROUND(AVG(wl.rating), 2) AS avg_rating
        FROM watch_logs wl
        INNER JOIN movies m ON wl.movie_id = m.movie_id
        WHERE wl.user_id = %s
        GROUP BY m.genre
        ORDER BY watch_count DESC, avg_rating DESC
        """,
        (int(user_id),),
    )


def get_user_mood_stats(user_id: int) -> list[dict[str, Any]]:
    """개인별 감상 당시 기분별 감상 편수와 평균 별점을 조회합니다."""
    return fetch_all(
        """
        SELECT
            COALESCE(md.mood_name, '기분 미지정') AS mood_name,
            COALESCE(md.emoji, '🎬') AS emoji,
            COUNT(wl.log_id) AS watch_count,
            ROUND(AVG(wl.rating), 2) AS avg_rating
        FROM watch_logs wl
        LEFT JOIN moods md ON wl.mood_id = md.mood_id
        WHERE wl.user_id = %s
        GROUP BY md.mood_id, md.mood_name, md.emoji
        ORDER BY watch_count DESC, avg_rating DESC
        """,
        (int(user_id),),
    )


def get_user_monthly_stats(user_id: int) -> list[dict[str, Any]]:
    """개인별 월별 감상 편수와 평균 별점 추이를 조회합니다."""
    return fetch_all(
        """
        SELECT
            DATE_FORMAT(wl.watched_date, '%%Y-%%m') AS watch_month,
            COUNT(wl.log_id) AS watch_count,
            ROUND(AVG(wl.rating), 2) AS avg_rating
        FROM watch_logs wl
        WHERE wl.user_id = %s
        GROUP BY DATE_FORMAT(wl.watched_date, '%%Y-%%m')
        ORDER BY watch_month ASC
        """,
        (int(user_id),),
    )
