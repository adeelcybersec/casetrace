"""Shows the difference between the two functions in search_demo.py."""

from search_demo import ATTACK, make_database, search_fixed, search_vulnerable


def test_both_functions_work_for_normal_text():
    for search in (search_vulnerable, search_fixed):
        assert search(make_database(), "ali", "phone") == ["Stolen phone"]


def test_attack_shows_a_secret_case_only_in_the_vulnerable_function():
    assert "Secret case" in search_vulnerable(make_database(), "ali", ATTACK)
    assert search_fixed(make_database(), "ali", ATTACK) == []
