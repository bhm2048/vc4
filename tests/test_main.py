import pytest

import main


class TestDoFetch:
    def test_calls_fetch_and_save_count_times(self, mocker):
        mock_fetch = mocker.patch("main.fetch_quote", return_value=("c", "a"))
        mock_save = mocker.patch("main.save_quote")

        main.do_fetch(3)

        assert mock_fetch.call_count == 3
        assert mock_save.call_count == 3
        mock_save.assert_called_with("c", "a")

    def test_count_zero_does_nothing(self, mocker):
        mock_fetch = mocker.patch("main.fetch_quote")
        mock_save = mocker.patch("main.save_quote")

        main.do_fetch(0)

        mock_fetch.assert_not_called()
        mock_save.assert_not_called()

    def test_prints_quote_and_author(self, mocker, capsys):
        mocker.patch("main.fetch_quote", return_value=("hello world", "someone"))
        mocker.patch("main.save_quote")

        main.do_fetch(1)

        out = capsys.readouterr().out
        assert '"hello world"' in out
        assert "— someone" in out


class TestDoList:
    def test_empty_prints_message(self, mocker, capsys):
        mocker.patch("main.list_quotes", return_value=[])

        main.do_list()

        out = capsys.readouterr().out
        assert "尚無儲存的名言。" in out

    def test_prints_each_quote_with_index(self, mocker, capsys):
        quotes = [
            {"content": "first", "author": "A", "fetched_at": "2026-01-01T00:00:00+00:00"},
            {"content": "second", "author": "B", "fetched_at": "2026-02-01T00:00:00+00:00"},
        ]
        mocker.patch("main.list_quotes", return_value=quotes)

        main.do_list()

        out = capsys.readouterr().out
        assert "[1]" in out
        assert "[2]" in out
        assert "2026-01-01T00:00:00+00:00" in out
        assert '"first"' in out
        assert '"second"' in out
        assert "— A" in out
        assert "— B" in out


class TestMainCli:
    def test_list_flag_invokes_do_list(self, mocker, monkeypatch):
        monkeypatch.setattr("sys.argv", ["main.py", "--list"])
        mock_list = mocker.patch("main.do_list")
        mock_fetch = mocker.patch("main.do_fetch")

        main.main()

        mock_list.assert_called_once()
        mock_fetch.assert_not_called()

    def test_count_flag_invokes_do_fetch(self, mocker, monkeypatch):
        monkeypatch.setattr("sys.argv", ["main.py", "--count", "5"])
        mock_list = mocker.patch("main.do_list")
        mock_fetch = mocker.patch("main.do_fetch")

        main.main()

        mock_fetch.assert_called_once_with(5)
        mock_list.assert_not_called()

    def test_default_invokes_do_fetch_with_one(self, mocker, monkeypatch):
        monkeypatch.setattr("sys.argv", ["main.py"])
        mock_fetch = mocker.patch("main.do_fetch")
        mocker.patch("main.do_list")

        main.main()

        mock_fetch.assert_called_once_with(1)

    def test_list_and_count_are_mutually_exclusive(self, monkeypatch):
        monkeypatch.setattr("sys.argv", ["main.py", "--list", "--count", "2"])

        with pytest.raises(SystemExit):
            main.main()
