"""Regresión: los modelos usan TIMESTAMP WITHOUT TIME ZONE en PostgreSQL."""

from datetime import datetime, timezone

from src.core.time import utc_now_naive
from src.models.orm import _now


def test_utc_now_naive_is_a_naive_utc_datetime():
    before = datetime.now(timezone.utc).replace(tzinfo=None)
    value = utc_now_naive()
    after = datetime.now(timezone.utc).replace(tzinfo=None)

    assert value.tzinfo is None
    assert before <= value <= after


def test_orm_timestamp_default_matches_postgres_schema():
    value = _now()

    assert value.tzinfo is None
