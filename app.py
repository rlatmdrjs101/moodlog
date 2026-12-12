"""MoodLog 메인 엔트리 포인트: 로그인, 회원가입 및 서비스 홈 화면."""

from __future__ import annotations

import streamlit as st

from src.auth import authenticate_user, register_user
from src.queries import get_user_summary_stats
from src.ui import get_current_user, init_page, render_sidebar_auth
from src.utils import format_runtime

init_page("홈", page_icon="🎬")
render_sidebar_auth()

st.title("🎬 MoodLog — 기분 기반 영화 추천 & 감상 기록")
st.caption("지금 나의 기분과 취향에 딱 맞는 영화를 찾고, 별점과 리뷰로 나만의 영화 일기를 남겨보세요.")

user = get_current_user()

if user:
    st.subheader(f"반갑습니다, {user['nickname']}님! 👋")

    try:
        stats = get_user_summary_stats(int(user["user_id"]))
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("총 감상 기록", f"{int(stats['total_logs'] or 0)}편")
        avg = float(stats["avg_rating"]) if stats["avg_rating"] is not None else None
        c2.metric("나의 평균 별점", f"{avg:.2f} / 5.0" if avg is not None else "-")
        c3.metric("인생 영화", f"{int(stats['favorite_count'] or 0)}편")
        c4.metric("누적 감상 시간", format_runtime(int(stats["total_minutes"] or 0)))
    except Exception as err:
        st.error(f"데이터베이스 연결 또는 통계 조회 중 오류가 발생했습니다: {err}")

    st.divider()
    st.markdown("### 바로 가기")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.page_link("pages/1_영화_추천.py", label="🎭 기분별 영화 추천", use_container_width=True)
    with col2:
        st.page_link("pages/2_영화_검색.py", label="🔍 영화 검색 & 기록", use_container_width=True)
    with col3:
        st.page_link("pages/3_내_감상_기록.py", label="📓 내 감상 기록 관리", use_container_width=True)
    with col4:
        st.page_link("pages/4_감상_통계.py", label="📊 나의 감상 통계", use_container_width=True)
else:
    tab_login, tab_signup = st.tabs(["🔑 로그인", "✨ 회원가입"])

    with tab_login:
        with st.form("login_form"):
            identifier = st.text_input("아이디 또는 이메일", placeholder="mood_reader 또는 email@example.com")
            password = st.text_input("비밀번호", type="password")
            login_submitted = st.form_submit_button("로그인", type="primary", use_container_width=True)

        if login_submitted:
            try:
                logged_in_user = authenticate_user(identifier, password)
                if logged_in_user:
                    st.session_state["user"] = logged_in_user
                    st.success(f"{logged_in_user['nickname']}님, 환영합니다!")
                    st.rerun()
                else:
                    st.error("아이디(또는 이메일) 또는 비밀번호가 올바르지 않습니다.")
            except Exception as err:
                st.error(f"로그인 처리 중 오류가 발생했습니다: {err}")

    with tab_signup:
        with st.form("signup_form"):
            new_username = st.text_input("아이디", placeholder="영문/숫자/밑줄(_) 3~30자")
            new_email = st.text_input("이메일", placeholder="example@email.com")
            new_nickname = st.text_input("닉네임", placeholder="화면에 표시될 이름 (2~30자)")
            new_password = st.text_input("비밀번호", type="password", placeholder="8자 이상")
            new_password_confirm = st.text_input("비밀번호 확인", type="password")
            signup_submitted = st.form_submit_button("회원가입", type="primary", use_container_width=True)

        if signup_submitted:
            if new_password != new_password_confirm:
                st.error("비밀번호와 비밀번호 확인이 일치하지 않습니다.")
            else:
                try:
                    ok, message, created_user = register_user(
                        new_username, new_email, new_password, new_nickname
                    )
                    if ok and created_user:
                        st.session_state["user"] = created_user
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
                except Exception as err:
                    st.error(f"회원가입 처리 중 오류가 발생했습니다: {err}")

    st.divider()
    st.info(
        "비회원 상태에서도 왼쪽 메뉴에서 **영화 추천**과 **영화 검색**을 체험할 수 있으며, "
        "감상 기록 등록·수정·삭제와 개인 통계는 로그인 후 이용 가능합니다."
    )
