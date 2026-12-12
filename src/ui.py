"""Streamlit 화면 공통 UI 컴포넌트 및 인증 상태 관리 모듈."""

from __future__ import annotations

from datetime import date
from typing import Any

import streamlit as st

from src.queries import create_watch_log
from src.utils import VALID_RATINGS, format_runtime, format_stars


def init_page(page_title: str, page_icon: str = "🎬") -> None:
    """페이지 기본 설정과 세션 상태 키를 초기화합니다."""
    st.set_page_config(
        page_title=f"{page_title} | MoodLog",
        page_icon=page_icon,
        layout="wide",
    )
    if "user" not in st.session_state:
        st.session_state["user"] = None


def get_current_user() -> dict[str, Any] | None:
    """현재 로그인된 사용자 딕셔너리를 반환합니다."""
    return st.session_state.get("user")


def render_sidebar_auth() -> None:
    """사이드바에 현재 로그인 사용자 정보와 로그아웃 버튼을 표시합니다."""
    with st.sidebar:
        st.markdown("### 🎬 MoodLog")
        user = get_current_user()
        if user:
            st.success(f"**{user['nickname']}**님 (`@{user['username']}`)")
            if st.button("로그아웃", use_container_width=True, key="sidebar_logout"):
                st.session_state["user"] = None
                st.rerun()
        else:
            st.info("로그인하지 않은 상태입니다.")
            st.page_link("app.py", label="🏠 로그인 / 회원가입 하러 가기")
        st.divider()


def require_login() -> dict[str, Any]:
    """로그인이 필요한 페이지에서 미로그인 사용자의 접근을 차단합니다."""
    user = get_current_user()
    if not user:
        st.warning("이 기능은 로그인 후 이용할 수 있습니다.")
        st.page_link("app.py", label="🏠 홈(로그인 / 회원가입)으로 이동")
        st.stop()
    return user


def render_movie_card(
    movie: dict[str, Any],
    *,
    show_recommendation_info: bool = False,
) -> None:
    """영화 정보 카드를 화면에 렌더링합니다."""
    sub_genre_text = f" · {movie['sub_genre']}" if movie.get("sub_genre") else ""
    avg_rating = float(movie["avg_rating"]) if movie.get("avg_rating") is not None else None
    review_count = int(movie.get("review_count") or 0)

    with st.container(border=True):
        col_main, col_meta = st.columns([3, 1])
        with col_main:
            st.markdown(f"#### {movie['title']} ({movie['release_year']})")
            if movie.get("original_title"):
                st.caption(movie["original_title"])

            st.write(
                f"**장르:** {movie['genre']}{sub_genre_text} | "
                f"**감독:** {movie['director']} | "
                f"**상영시간:** {format_runtime(movie.get('runtime_minutes'))}"
            )
            if movie.get("country") or movie.get("age_rating"):
                st.caption(
                    f"국가: {movie.get('country') or '-'} | "
                    f"등급: {movie.get('age_rating') or '-'}"
                )

            if show_recommendation_info:
                badges: list[str] = []
                mood_weight = int(movie.get("mood_weight") or 0)
                is_pref = int(movie.get("is_preferred_genre") or 0)
                if mood_weight > 0 and is_pref == 1:
                    badges.append("🎯 기분 + 선호 장르 모두 일치")
                elif is_pref == 1:
                    badges.append("❤️ 선호 장르 일치")
                elif mood_weight > 0:
                    badges.append(f"✨ 기분 추천 (적합도 {mood_weight}/5)")
                if badges:
                    st.info(" | ".join(badges))
                if movie.get("mood_reasons"):
                    st.caption(f"추천 이유: {movie['mood_reasons']}")

            st.write(movie.get("synopsis") or "줄거리 정보가 없습니다.")

        with col_meta:
            st.metric(
                label="평균 별점",
                value=f"{avg_rating:.2f}" if avg_rating is not None else "-",
                delta=f"기록 {review_count}건",
            )
            if avg_rating is not None:
                st.caption(format_stars(avg_rating))


def render_watch_log_form(
    user_id: int,
    movie: dict[str, Any],
    moods: list[dict[str, Any]],
    *,
    key_prefix: str,
) -> None:
    """영화 감상 기록(별점·기분·리뷰) 등록 폼을 렌더링합니다."""
    mood_options: dict[str, int | None] = {"선택 안 함": None}
    for m in moods:
        mood_options[f"{m['emoji']} {m['mood_name']}"] = int(m["mood_id"])

    with st.form(key=f"{key_prefix}_log_form_{movie['movie_id']}"):
        st.markdown(f"**📝 '{movie['title']}' 감상 기록 남기기**")
        col1, col2 = st.columns(2)
        with col1:
            watched_date = st.date_input(
                "감상 날짜",
                value=date.today(),
                max_value=date.today(),
            )
            selected_mood_label = st.selectbox(
                "감상 당시 기분",
                options=list(mood_options.keys()),
            )
        with col2:
            rating = st.select_slider(
                "별점 (0.5 ~ 5.0)",
                options=list(VALID_RATINGS),
                value=4.0,
            )
            is_favorite = st.checkbox("⭐ 인생 영화(즐겨찾기)로 표시")

        review = st.text_area(
            "리뷰 / 한줄평",
            placeholder="영화를 보며 느낀 점이나 기억에 남는 장면을 적어보세요.",
            height=100,
        )

        submitted = st.form_submit_button("감상 기록 저장", type="primary")
        if submitted:
            try:
                log_id = create_watch_log(
                    user_id=user_id,
                    movie_id=int(movie["movie_id"]),
                    mood_id=mood_options[selected_mood_label],
                    watched_date=watched_date,
                    rating=rating,
                    review=review,
                    is_favorite=is_favorite,
                )
                st.success(f"감상 기록이 저장되었습니다! (기록 번호 #{log_id})")
            except ValueError as err:
                st.error(str(err))
            except Exception as err:
                st.error(f"감상 기록 저장 중 오류가 발생했습니다: {err}")
