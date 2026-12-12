"""입력값 검증 및 화면 표시용 포맷팅 유틸리티 모듈."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

VALID_RATINGS: tuple[float, ...] = (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0)


def validate_rating(rating: float | int | Decimal | str) -> Decimal:
    """별점이 0.5 ~ 5.0 범위의 0.5 단위인지 검증하고 Decimal(2,1) 값을 반환합니다."""
    try:
        dec = Decimal(str(rating)).quantize(Decimal("0.1"))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("별점은 숫자(0.5 ~ 5.0)여야 합니다.") from exc

    if dec < Decimal("0.5") or dec > Decimal("5.0"):
        raise ValueError("별점은 0.5 이상 5.0 이하만 입력할 수 있습니다.")

    # 0.5 단위(0.5, 1.0, ..., 5.0)인지 검증
    if (dec * 10) % 5 != 0:
        raise ValueError("별점은 0.5 단위로만 입력할 수 있습니다. (예: 3.5, 4.0)")

    return dec


def format_stars(rating: float | Decimal | None) -> str:
    """숫자 별점을 보기 좋은 별 문자열로 변환합니다."""
    if rating is None:
        return "평가 없음"
    val = float(rating)
    full = int(val)
    half = 1 if (val - full) >= 0.5 else 0
    empty = 5 - full - half
    return f"{'★' * full}{'⯪' * half}{'☆' * empty} ({val:.1f})"


def format_runtime(minutes: int | None) -> str:
    """상영 시간(분)을 'O시간 O분' 형식으로 변환합니다."""
    if not minutes:
        return "-"
    hours, mins = divmod(int(minutes), 60)
    if hours > 0 and mins > 0:
        return f"{hours}시간 {mins}분"
    if hours > 0:
        return f"{hours}시간"
    return f"{mins}분"
