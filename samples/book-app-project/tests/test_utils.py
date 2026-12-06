import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import utils


@pytest.mark.parametrize("invalid_choice", ["", "abc", "0", "6"])
def test_get_user_choice_retries_empty_and_invalid_input(
    invalid_choice: str,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    answers = iter([invalid_choice, "3"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))

    choice = utils.get_user_choice()

    assert choice == "3"
    assert "Invalid choice" in capsys.readouterr().out
