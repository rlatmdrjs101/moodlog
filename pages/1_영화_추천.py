"""기분과 선호 장르를 결합한 영화 추천 페이지."""

from __future__ import annotations

import streamlit as st

from src.queries import (
    get_all_genres,
    get_all_moods,
    recommend_movies_by_mood_and_genres,
)
from src.ui import (
    get_current_user,
    init_page,
    render_movie_card,
    render_sidebar_auth,
    render_watch_log_form,
)

init_page("영화 추천", page_icon="🎭")
render_sidebar_auth()

st.title("🎭 기분 & 선호 장르 기반 영화 추천")
st.write("지금 느끼는 기분과 평소 좋아하는 장르를 선택하면 데이터베이스에서 가장 잘 어울리는 영화를 찾아드립니다.")

try:
    moods = get_all_moods()
    genres = get_all_genres()
except Exception as err:
    st.error(f"기분 및 장르 데이터를 불러오는 데 실패했습니다: {err}")
    st.stop()

if not moods:
    st.warning("등록된 기분 데이터가 없습니다. SQL 시드 스크립트를 먼저 실행해 주세요.")
    st.stop()

mood_map = {f"{m['emoji']} {m['mood_name']}": m for m in moods}

col_mood, col_genre = st.columns(2)
with col_mood:
    selected_mood_label = st.selectbox(
        "1. 지금 기분이 어떠신가요?",
        options=list(mood_map.keys()),
    )
    selected_mood = mood_map[selected_mood_label]
    st.caption(selected_mood["description"])

with col_genre:
    preferred_genres = st.multiselect(
        "2. 선호하는 장르를 선택하세요 (복수 선택 가능, 미선택 시 기분 맞춤 전체 추천)",
        options=genres,
        placeholder="장르를 선택하세요",
    )

result_limit = st.slider("추천 결과 최대 개수", min_value=3, max_value=20, value=10, step=1)

st.divider()

try:
    recommendations = recommend_movies_by_mood_and_genres(
        mood_id=int(selected_mood["mood_id"]),
        preferred_genres=preferred_genres,
        limit=result_limit,
    )
except Exception as err:
    st.error(f"추천 영화를 조회하는 중 오류가 발생했습니다: {err}")
    st.stop()

st.subheader(f"{selected_mood['emoji']} '{selected_mood['mood_name']}' 추천 영화 ({len(recommendations)}편)")

if not recommendations:
    st.info("조건에 맞는 영화를 찾지 못했습니다. 다른 기분이나 장르를 선택해 보세요.")
else:
    user = get_current_user()
    for movie in recommendations:
        render_movie_card(movie, show_recommendation_info=True)
        if user:
            with st.expander(f"📝 '{movie['title']}' 감상 기록 등록하기"):
                render_watch_log_form(
                    user_id=int(user["user_id"]),
                    movie=movie,
                    moods=moods,
                    key_prefix="rec",
                )
