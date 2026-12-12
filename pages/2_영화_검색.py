"""영화 검색, 상세 정보 조회 및 감상 기록 등록 페이지."""

from __future__ import annotations

import streamlit as st

from src.queries import (
    get_all_genres,
    get_all_moods,
    get_movie_detail,
    get_movie_public_reviews,
    search_movies,
)
from src.ui import (
    get_current_user,
    init_page,
    render_movie_card,
    render_sidebar_auth,
    render_watch_log_form,
)
from src.utils import format_runtime, format_stars

init_page("영화 검색", page_icon="🔍")
render_sidebar_auth()

st.title("🔍 영화 검색 & 상세 정보")

try:
    genres = get_all_genres()
    moods = get_all_moods()
except Exception as err:
    st.error(f"기본 데이터를 불러오는 중 오류가 발생했습니다: {err}")
    st.stop()

col_kw, col_genre, col_year = st.columns([2, 1, 1])
with col_kw:
    keyword = st.text_input("검색어 (제목, 원제, 감독)", placeholder="예: 인터스텔라, 봉준호")
with col_genre:
    selected_genre = st.selectbox("장르", options=["전체", *genres])
with col_year:
    year_input = st.number_input(
        "개봉 연도 (0이면 전체)",
        min_value=0,
        max_value=2100,
        value=0,
        step=1,
    )

release_year = int(year_input) if year_input > 0 else None

try:
    movies = search_movies(
        keyword=keyword,
        genre=selected_genre,
        release_year=release_year,
    )
except Exception as err:
    st.error(f"영화 검색 중 오류가 발생했습니다: {err}")
    st.stop()

st.subheader(f"검색 결과 ({len(movies)}편)")

if not movies:
    st.info("검색 조건에 해당하는 영화가 없습니다.")
    st.stop()

# 상세 조회할 영화 선택
movie_options = {f"{m['title']} ({m['release_year']}) - {m['director']}": int(m["movie_id"]) for m in movies}
selected_label = st.selectbox(
    "상세 정보를 보거나 감상 기록을 남길 영화를 선택하세요",
    options=list(movie_options.keys()),
)
selected_movie_id = movie_options[selected_label]

detail = get_movie_detail(selected_movie_id)
if detail:
    st.markdown("### 🎞️ 선택한 영화 상세 정보")
    avg_rating = float(detail["avg_rating"]) if detail["avg_rating"] is not None else None
    sub_genre = f" / {detail['sub_genre']}" if detail.get("sub_genre") else ""

    with st.container(border=True):
        st.markdown(f"## {detail['title']} ({detail['release_year']})")
        if detail.get("original_title"):
            st.caption(f"원제: {detail['original_title']}")

        c1, c2, c3, c4 = st.columns(4)
        c1.write(f"**장르:** {detail['genre']}{sub_genre}")
        c2.write(f"**감독:** {detail['director']}")
        c3.write(f"**상영시간:** {format_runtime(detail.get('runtime_minutes'))}")
        c4.write(f"**등급:** {detail.get('age_rating') or '-'}")

        st.write(f"**제작 국가:** {detail.get('country') or '-'}")
        st.write(f"**전체 사용자 평균 별점:** {format_stars(avg_rating)} (총 {int(detail['review_count'] or 0)}건)")
        st.markdown("**줄거리**")
        st.write(detail["synopsis"])

    user = get_current_user()
    if user:
        render_watch_log_form(
            user_id=int(user["user_id"]),
            movie=detail,
            moods=moods,
            key_prefix="detail",
        )
    else:
        st.info("로그인하면 이 영화에 대한 별점과 리뷰(감상 기록)를 남길 수 있습니다.")

    st.markdown(f"### 💬 '{detail['title']}' 회원 리뷰 ({int(detail['review_count'] or 0)}건)")
    public_reviews = get_movie_public_reviews(selected_movie_id)
    if not public_reviews:
        st.info("아직 작성된 리뷰가 없습니다. 첫 번째 리뷰를 남겨보세요!")
    else:
        for rev in public_reviews:
            mood_label = (
                f"{rev['mood_emoji']} {rev['mood_name']}"
                if rev.get("mood_name")
                else "기분 미지정"
            )
            with st.container(border=True):
                r_col1, r_col2 = st.columns([3, 1])
                with r_col1:
                    st.markdown(f"**{rev['nickname']}** · {mood_label}")
                    st.write(rev.get("review") or "_별점만 등록된 감상 기록입니다._")
                with r_col2:
                    st.write(format_stars(float(rev["rating"])))
                    st.caption(f"감상일: {rev['watched_date']}")

st.divider()
st.markdown("### 📋 검색된 영화 목록")
for movie in movies:
    render_movie_card(movie)
