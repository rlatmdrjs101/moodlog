"""회원가입, 로그인, bcrypt 비밀번호 해시 처리 모듈."""

from __future__ import annotations

import re
from typing import Any

import bcrypt
from pymysql.err import IntegrityError

from src.db import execute_query, fetch_one

_USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,30}$")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def hash_password(plain_password: str) -> str:
    """평문 비밀번호를 솔트가 적용된 bcrypt 해시 문자열로 변환합니다."""
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """평문 비밀번호와 저장된 bcrypt 해시가 일치하는지 검증합니다."""
    if not plain_password or not password_hash:
        return False
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            password_hash.encode("utf-8"),
        )
    except ValueError:
        return False


def validate_registration_input(
    username: str,
    email: str,
    password: str,
    nickname: str,
) -> tuple[bool, str]:
    """회원가입 입력값의 형식과 길이를 검증합니다."""
    if not _USERNAME_RE.match(username):
        return False, "아이디는 영문, 숫자, 밑줄(_) 조합 3~30자로 입력해 주세요."
    if not _EMAIL_RE.match(email):
        return False, "올바른 이메일 형식을 입력해 주세요."
    if len(password) < 8:
        return False, "비밀번호는 보안을 위해 8자 이상으로 입력해 주세요."
    if not (2 <= len(nickname) <= 30):
        return False, "닉네임은 2자 이상 30자 이하로 입력해 주세요."
    return True, ""


def register_user(
    username: str,
    email: str,
    password: str,
    nickname: str,
) -> tuple[bool, str, dict[str, Any] | None]:
    """신규 회원을 등록합니다. 비밀번호는 bcrypt 해시로만 저장합니다."""
    clean_username = username.strip()
    clean_email = email.strip().lower()
    clean_nickname = nickname.strip()

    is_valid, err_msg = validate_registration_input(
        clean_username, clean_email, password, clean_nickname
    )
    if not is_valid:
        return False, err_msg, None

    existing = fetch_one(
        "SELECT username, email FROM users WHERE username = %s OR email = %s",
        (clean_username, clean_email),
    )
    if existing:
        if existing["username"] == clean_username:
            return False, "이미 사용 중인 아이디입니다.", None
        return False, "이미 가입된 이메일 주소입니다.", None

    password_hash = hash_password(password)

    try:
        new_user_id = execute_query(
            """
            INSERT INTO users (username, email, password_hash, nickname)
            VALUES (%s, %s, %s, %s)
            """,
            (clean_username, clean_email, password_hash, clean_nickname),
            return_last_id=True,
        )
    except IntegrityError:
        return False, "이미 존재하는 아이디 또는 이메일입니다.", None

    user = {
        "user_id": new_user_id,
        "username": clean_username,
        "email": clean_email,
        "nickname": clean_nickname,
    }
    return True, "회원가입이 완료되었습니다!", user


def authenticate_user(username_or_email: str, password: str) -> dict[str, Any] | None:
    """아이디 또는 이메일과 비밀번호를 검증해 로그인 사용자 정보를 반환합니다."""
    identifier = username_or_email.strip()
    if not identifier or not password:
        return None

    row = fetch_one(
        """
        SELECT user_id, username, email, password_hash, nickname
        FROM users
        WHERE username = %s OR email = %s
        LIMIT 1
        """,
        (identifier, identifier.lower()),
    )
    if not row:
        return None

    if not verify_password(password, row["password_hash"]):
        return None

    return {
        "user_id": row["user_id"],
        "username": row["username"],
        "email": row["email"],
        "nickname": row["nickname"],
    }
