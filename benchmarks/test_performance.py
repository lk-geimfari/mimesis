"""Run with pytest benchmarks/test_performance.py --durations=0."""

from mimesis import Generic, Person, random


def test_generic_initialization():
    for _ in range(1_000):
        Generic()


def test_million_unique_emails(monkeypatch):
    monkeypatch.setattr(random, "global_seed", None)
    person = Person()
    count = 1_000_000
    emails = {person.email(domains=["example.com"], unique=True) for _ in range(count)}
    assert len(emails) == count
