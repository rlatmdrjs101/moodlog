"""로그인한 사용자의 개인별 영화 감상 통계 대시보드 페이지."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.queries import (
    get_user_genre_stats,
    get_user_mood_stats,
    get_user_monthly_stats,
    get_user_summary_stats,
)
from src.ui import init_page, render_sidebar_auth, require_login
from src.utils import format_runtime

init_page("감상 통계", page_icon="📊")
render_sidebar_auth()

user = require_login()
user_id = int(user["user_id"])

st.title(f"📊 {user['nickname']}님의 영화 감상 통계")

try:
    summary = get_user_summary_stats(user_id)
    genre_stats = get_user_genre_stats(user_id)
    mood_stats = get_user_mood_stats(user_id)
    monthly_stats = get_user_monthly_stats(user_id)
except Exception as err:
    st.error(f"통계 데이터를 불러오는 중 오류가 발생했습니다: {err}")
    st.stop()

total_logs = int(summary["total_logs"] or 0)
unique_movies = int(summary["unique_movies"] or 0)
avg_rating = float(summary["avg_rating"]) if summary["avg_rating"] is not None else None
favorite_count = int(summary["favorite_count"] or 0)
total_minutes = int(summary["total_minutes"] or 0)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("총 감상 기록", f"{total_logs}편")
c2.metric("감상한 고유 영화", f"{unique_movies}편")
c3.metric("평균 별점", f"{avg_rating:.2f}" if avg_rating is not None else "-")
c4.metric("인생 영화", f"{favorite_count}편")
c5.metric("누적 시청 시간", format_runtime(total_minutes))

if total_logs == 0:
    st.info("아직 감상 기록이 없어 통계를 표시할 수 없습니다. 영화를 감상하고 기록을 남겨보세요!")
    st.stop()

st.divider()

col_g, col_m = st.columns(2)

with col_g:
    st.subheader("🎬 장르별 감상 현황")
    genre_df = pd.DataFrame(
        [
            {
                "장르": row["genre"],
                "감상 편수": int(row["watch_count"]),
                "평균 별점": float(row["avg_rating"]) if row["avg_rating"] is not None else 0.0,
            }
            for row in genre_stats
        ]
    )
    st.bar_chart(genre_df.set_index("장르")["감상 편수"])
    st.dataframe(genre_df, use_container_width=True, hide_index=True)

with col_m:
    st.subheader("🎭 기분별 감상 현황")
    mood_df = pd.DataFrame(
        [
            {
                "기분": f"{row['emoji']} {row['mood_name']}",
                "감상 편수": int(row["watch_count"]),
                "평균 별점": float(row["avg_rating"]) if row["avg_rating"] is not None else 0.0,
            }
            for row in mood_stats
        ]
    )
    st.bar_chart(mood_df.set_index("기분")["감상 편수"])
    st.dataframe(mood_df, use_container_width=True, hide_index=True)

st.divider()
st.subheader("📅 월별 감상 추이")
if monthly_stats:
    monthly_df = pd.DataFrame(
        [
            {
                "연월": row["watch_month"],
                "감상 편수": int(row["watch_count"]),
                "평균 별점": float(row["avg_rating"]) if row["avg_rating"] is not None else 0.0,
            }
            for row in monthly_stats
        ]
    )
    st.line_chart(monthly_df.set_index("연월")[["감상 편수", "평균 별점"]])
    st.dataframe(monthly_df, use_container_width=True, hide_index=True)
