"""TiDB Cloud(MySQL 호환) 연결 및 SQL 실행 유틸리티 모듈."""

from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Any, Iterator, Sequence

import certifi
import pymysql
from dotenv import load_dotenv
from pymysql.connections import Connection
from pymysql.cursors import DictCursor

# 로컬 실행 시 .env 파일에서 환경변수를 불러옵니다.
load_dotenv()


def _get_config(key: str, default: str | None = None) -> str | None:
    """환경변수 또는 Streamlit Secrets에서 설정값을 안전하게 조회합니다."""
    env_val = os.getenv(key)
    if env_val is not None and env_val.strip() != "":
        return env_val.strip()

    # Streamlit Community Cloud 배포 시 st.secrets 사용
    try:
        import streamlit as st

        if key in st.secrets:
            return str(st.secrets[key]).strip()
        if "tidb" in st.secrets and key in st.secrets["tidb"]:
            return str(st.secrets["tidb"][key]).strip()
    except Exception:
        # Streamlit 컨텍스트가 아닌 CLI 테스트 환경에서는 조용히 무시
        pass

    return default


def get_db_settings() -> dict[str, Any]:
    """TiDB Cloud 연결 설정을 검증하고 반환합니다."""
    required_keys = ("TIDB_HOST", "TIDB_USER", "TIDB_PASSWORD", "TIDB_DATABASE")
    settings: dict[str, Any] = {}
    missing: list[str] = []

    for key in required_keys:
        val = _get_config(key)
        if not val:
            missing.append(key)
        settings[key] = val

    if missing:
        raise RuntimeError(
            "TiDB Cloud 연결 환경변수가 설정되지 않았습니다: "
            + ", ".join(missing)
            + " (.env 파일 또는 Streamlit Secrets를 확인하세요.)"
        )

    port_str = _get_config("TIDB_PORT", "4000") or "4000"
    try:
        port = int(port_str)
    except ValueError as exc:
        raise RuntimeError(f"TIDB_PORT 값이 올바른 숫자가 아닙니다: {port_str}") from exc

    ssl_ca = _get_config("TIDB_SSL_CA") or certifi.where()

    return {
        "host": settings["TIDB_HOST"],
        "port": port,
        "user": settings["TIDB_USER"],
        "password": settings["TIDB_PASSWORD"],
        "database": settings["TIDB_DATABASE"],
        "ssl_ca": ssl_ca,
    }


def create_connection() -> Connection:
    """TiDB Cloud에 SSL/TLS로 연결된 새 PyMySQL Connection을 생성합니다."""
    cfg = get_db_settings()
    return pymysql.connect(
        host=cfg["host"],
        port=cfg["port"],
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
        charset="utf8mb4",
        cursorclass=DictCursor,
        autocommit=False,
        connect_timeout=10,
        ssl={"ca": cfg["ssl_ca"]},
        ssl_verify_cert=True,
        ssl_verify_identity=True,
    )


@contextmanager
def get_cursor(commit: bool = False) -> Iterator[DictCursor]:
    """트랜잭션과 리소스 정리를 보장하는 커서 컨텍스트 매니저."""
    conn = create_connection()
    try:
        with conn.cursor() as cursor:
            yield cursor
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def fetch_all(query: str, params: Sequence[Any] | dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """SELECT 다건 조회 결과를 딕셔너리 리스트로 반환합니다."""
    with get_cursor(commit=False) as cursor:
        cursor.execute(query, params)
        return list(cursor.fetchall())


def fetch_one(query: str, params: Sequence[Any] | dict[str, Any] | None = None) -> dict[str, Any] | None:
    """SELECT 단건 조회 결과를 딕셔너리 또는 None으로 반환합니다."""
    with get_cursor(commit=False) as cursor:
        cursor.execute(query, params)
        return cursor.fetchone()


def execute_query(
    query: str,
    params: Sequence[Any] | dict[str, Any] | None = None,
    *,
    return_last_id: bool = False,
) -> int:
    """INSERT/UPDATE/DELETE 쿼리를 실행하고 영향받은 행 수(또는 lastrowid)를 반환합니다."""
    with get_cursor(commit=True) as cursor:
        affected = cursor.execute(query, params)
        if return_last_id:
            return int(cursor.lastrowid)
        return int(affected)


def test_connection() -> dict[str, Any]:
    """TiDB Cloud 연결 상태와 현재 데이터베이스명을 확인합니다."""
    row = fetch_one("SELECT DATABASE() AS database_name, VERSION() AS version")
    return row or {}
