"""Las excepciones SQL no deben imprimir valores enlazados (emails o hashes)."""

from src.db.session import engine


def test_sqlalchemy_hides_bound_parameter_values():
    assert engine.sync_engine.hide_parameters is True
