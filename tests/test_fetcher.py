import json
from datetime import datetime, timezone

import pytest
import requests

import fetcher


class TestFetchQuote:
    def test_returns_content_and_author(self, mocker, sample_api_response):
        mock_response = mocker.Mock()
        mock_response.json.return_value = sample_api_response
        mock_response.raise_for_status.return_value = None
        mocker.patch("fetcher.requests.get", return_value=mock_response)

        content, author = fetcher.fetch_quote()

        assert content == sample_api_response["content"]
        assert author == sample_api_response["author"]

    def test_calls_quote_url_with_timeout(self, mocker, sample_api_response):
        mock_response = mocker.Mock()
        mock_response.json.return_value = sample_api_response
        mock_response.raise_for_status.return_value = None
        mock_get = mocker.patch("fetcher.requests.get", return_value=mock_response)

        fetcher.fetch_quote()

        mock_get.assert_called_once()
        args, kwargs = mock_get.call_args
        assert args[0] == fetcher.QUOTE_URL
        assert kwargs.get("timeout") == 10

    def test_raises_on_http_error(self, mocker):
        mock_response = mocker.Mock()
        mock_response.raise_for_status.side_effect = requests.HTTPError("500")
        mocker.patch("fetcher.requests.get", return_value=mock_response)

        with pytest.raises(requests.HTTPError):
            fetcher.fetch_quote()

    def test_raises_on_timeout(self, mocker):
        mocker.patch("fetcher.requests.get", side_effect=requests.Timeout())

        with pytest.raises(requests.Timeout):
            fetcher.fetch_quote()

    def test_raises_keyerror_when_field_missing(self, mocker):
        mock_response = mocker.Mock()
        mock_response.json.return_value = {"content": "only content"}
        mock_response.raise_for_status.return_value = None
        mocker.patch("fetcher.requests.get", return_value=mock_response)

        with pytest.raises(KeyError):
            fetcher.fetch_quote()


class TestSaveQuote:
    def test_creates_file_when_missing(self, tmp_quotes_file):
        assert not tmp_quotes_file.exists()

        fetcher.save_quote("hello", "nobody")

        assert tmp_quotes_file.exists()
        data = json.loads(tmp_quotes_file.read_text())
        assert len(data) == 1
        assert data[0]["content"] == "hello"
        assert data[0]["author"] == "nobody"

    def test_appends_to_existing_file(self, tmp_quotes_file):
        existing = [{"content": "first", "author": "A", "fetched_at": "2026-01-01T00:00:00+00:00"}]
        tmp_quotes_file.write_text(json.dumps(existing))

        fetcher.save_quote("second", "B")

        data = json.loads(tmp_quotes_file.read_text())
        assert len(data) == 2
        assert data[0]["content"] == "first"
        assert data[1]["content"] == "second"
        assert data[1]["author"] == "B"

    def test_record_has_required_fields(self, tmp_quotes_file):
        fetcher.save_quote("c", "a")

        record = json.loads(tmp_quotes_file.read_text())[0]
        assert set(record.keys()) == {"content", "author", "fetched_at"}

    def test_fetched_at_is_utc_iso(self, tmp_quotes_file, mocker):
        fixed = datetime(2026, 5, 1, 12, 0, 0, tzinfo=timezone.utc)
        mock_dt = mocker.patch("fetcher.datetime")
        mock_dt.now.return_value = fixed

        fetcher.save_quote("c", "a")

        record = json.loads(tmp_quotes_file.read_text())[0]
        assert record["fetched_at"] == fixed.isoformat()
        mock_dt.now.assert_called_once_with(timezone.utc)

    def test_unicode_content_preserved(self, tmp_quotes_file):
        fetcher.save_quote("人生苦短,我用 Python", "魯迅")

        raw = tmp_quotes_file.read_text(encoding="utf-8")
        assert "人生苦短" in raw
        assert "魯迅" in raw
        record = json.loads(raw)[0]
        assert record["content"] == "人生苦短,我用 Python"
        assert record["author"] == "魯迅"


class TestListQuotes:
    def test_returns_empty_when_file_missing(self, tmp_quotes_file):
        assert not tmp_quotes_file.exists()
        assert fetcher.list_quotes() == []

    def test_returns_full_list(self, tmp_quotes_file):
        data = [
            {"content": "one", "author": "A", "fetched_at": "2026-01-01T00:00:00+00:00"},
            {"content": "two", "author": "B", "fetched_at": "2026-02-01T00:00:00+00:00"},
        ]
        tmp_quotes_file.write_text(json.dumps(data))

        assert fetcher.list_quotes() == data

    def test_returns_empty_list_when_file_is_empty_array(self, tmp_quotes_file):
        tmp_quotes_file.write_text("[]")
        assert fetcher.list_quotes() == []
