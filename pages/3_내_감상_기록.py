"""로그인한 사용자의 본인 감상 기록 조회, 수정, 삭제 페이지."""

from __future__ import annotations

import streamlit as st

from src.queries import (
    delete_watch_log,
    get_all_moods,
    get_user_watch_logs,
    update_watch_log,
)
from src.ui import init_page, render_sidebar_auth, require_login
from src.utils import VALID_RATINGS, format_runtime, format_stars

init_page("내 감상 기록", page_icon="📓")
render_sidebar_auth()

user = require_login()
user_id = int(user["user_id"])

st.title(f"📓 {user['nickname']}님의 감상 기록")
st.caption("본인이 작성한 감상 기록만 조회, 수정, 삭제할 수 있습니다.")

try:
    moods = get_all_moods()
except Exception as err:
    st.error(f"기분 목록을 불러오는 중 오류가 발생했습니다: {err}")
    st.stop()

mood_filter_map: dict[str, int | None] = {"전체 기분": None}
mood_edit_map: dict[str, int | None] = {"선택 안 함": None}
for m in moods:
    label = f"{m['emoji']} {m['mood_name']}"
    mood_filter_map[label] = int(m["mood_id"])
    mood_edit_map[label] = int(m["mood_id"])

col_f1, col_f2, col_f3 = st.columns([2, 1, 1])
with col_f1:
    filter_kw = st.text_input("영화 제목 또는 리뷰 검색", placeholder="검색어를 입력하세요")
with col_f2:
    selected_mood_filter = st.selectbox("감상 당시 기분", options=list(mood_filter_map.keys()))
with col_f3:
    min_rating = st.selectbox("최소 별점", options=[0.0, *VALID_RATINGS], format_func=lambda x: "전체" if x == 0.0 else f"{x:.1f}점 이상")

try:
    logs = get_user_watch_logs(
        user_id=user_id,
        keyword=filter_kw,
        mood_id=mood_filter_map[selected_mood_filter],
        min_rating=min_rating if min_rating > 0 else None,
    )
except Exception as err:
    st.error(f"감상 기록을 불러오는 중 오류가 발생했습니다: {err}")
    st.stop()

st.subheader(f"총 {len(logs)}건의 감상 기록")

if not logs:
    st.info("아직 조건에 맞는 감상 기록이 없습니다. '영화 추천' 또는 '영화 검색' 메뉴에서 첫 기록을 남겨보세요!")
    st.stop()

for log in logs:
    log_id = int(log["log_id"])
    rating_val = float(log["rating"])
    fav_badge = " ⭐ 인생 영화" if log["is_favorite"] else ""
    mood_text = f"{log['mood_emoji']} {log['mood_name']}" if log.get("mood_name") else "기분 미지정"
    sub_genre = f" · {log['sub_genre']}" if log.get("sub_genre") else ""

    with st.container(border=True):
        top_left, top_right = st.columns([3, 1])
        with top_left:
            st.markdown(f"#### {log['movie_title']} ({log['release_year']}){fav_badge}")
            st.caption(
                f"감상일: {log['watched_date']} | 기분: {mood_text} | "
                f"장르: {log['genre']}{sub_genre} | {format_runtime(log.get('runtime_minutes'))}"
            )
            st.write(log.get("review") or "_작성된 리뷰가 없습니다._")
        with top_right:
            st.metric("내 별점", f"{rating_val:.1f} / 5.0")
            st.caption(format_stars(rating_val))

        with st.expander("✏️ 수정 / 🗑️ 삭제"):
            current_mood_label = "선택 안 함"
            if log.get("mood_id") is not None:
                for label, m_id in mood_edit_map.items():
                    if m_id == int(log["mood_id"]):
                        current_mood_label = label
                        break

            with st.form(key=f"edit_form_{log_id}"):
                e_col1, e_col2 = st.columns(2)
                with e_col1:
                    new_date = st.date_input("감상 날짜", value=log["watched_date"])
                    new_mood_label = st.selectbox(
                        "감상 당시 기분",
                        options=list(mood_edit_map.keys()),
                        index=list(mood_edit_map.keys()).index(current_mood_label),
                    )
                with e_col2:
                    new_rating = st.select_slider(
                        "별점 (0.5 ~ 5.0)",
                        options=list(VALID_RATINGS),
                        value=rating_val if rating_val in VALID_RATINGS else 4.0,
                    )
                    new_favorite = st.checkbox("⭐ 인생 영화(즐겨찾기)", value=bool(log["is_favorite"]))

                new_review = st.text_area("리뷰", value=log.get("review") or "", height=100)
                save_clicked = st.form_submit_button("수정 내용 저장", type="primary")

                if save_clicked:
                    try:
                        updated = update_watch_log(
                            log_id=log_id,
                            user_id=user_id,
                            mood_id=mood_edit_map[new_mood_label],
                            watched_date=new_date,
                            rating=new_rating,
                            review=new_review,
                            is_favorite=new_favorite,
                        )
                        if updated:
                            st.success("감상 기록이 수정되었습니다.")
                            st.rerun()
                        else:
                            st.error("수정 권한이 없거나 기록을 찾을 수 없습니다.")
                    except ValueError as err:
                        st.error(str(err))
                    except Exception as err:
                        st.error(f"수정 중 오류가 발생했습니다: {err}")

            st.divider()
            confirm_del = st.checkbox(
                "이 감상 기록을 정말 삭제하겠습니다.",
                key=f"confirm_del_{log_id}",
            )
            if st.button("🗑️ 기록 삭제", key=f"del_btn_{log_id}", disabled=not confirm_del):
                try:
                    deleted = delete_watch_log(log_id=log_id, user_id=user_id)
                    if deleted:
                        st.success("감상 기록이 삭제되었습니다.")
                        st.rerun()
                    else:
                        st.error("삭제 권한이 없거나 기록을 찾을 수 없습니다.")
                except Exception as err:
                    st.error(f"삭제 중 오류가 발생했습니다: {err}")
