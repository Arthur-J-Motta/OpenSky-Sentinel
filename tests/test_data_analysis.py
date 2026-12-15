
import pytest

from app.modules.data_analysis import DatasetAnalyzer


def create_csv(tmp_path, content):
    file_path = tmp_path / "test_dataset.csv"
    file_path.write_text(content, encoding="utf-8")
    return file_path


def test_load_valid_csv(tmp_path):
    file_path = create_csv(
        tmp_path,
        "altitude,speed\n120,45.5\n150,50.0\n",
    )

    analyzer = DatasetAnalyzer(file_path)
    columns, rows = analyzer.load_dataset()

    assert columns == ["altitude", "speed"]
    assert len(rows) == 2
    assert rows[0]["altitude"] == "120"


def test_analyze_numeric_columns(tmp_path):
    file_path = create_csv(
        tmp_path,
        "altitude,speed\n120,45\n140,50\n160,55\n",
    )

    analyzer = DatasetAnalyzer(file_path)
    report, numeric_values = analyzer.analyze_with_numeric_values()

    assert report["total_rows"] == 3
    assert report["total_columns"] == 2

    assert report["columns"]["altitude"]["numeric"] is True
    assert report["columns"]["altitude"]["minimum"] == 120.0
    assert report["columns"]["altitude"]["maximum"] == 160.0
    assert report["columns"]["altitude"]["mean"] == 140.0

    assert numeric_values["altitude"] == [120.0, 140.0, 160.0]


def test_detect_non_numeric_column(tmp_path):
    file_path = create_csv(
        tmp_path,
        "timestamp,altitude\n10:00,120\n10:05,140\n",
    )

    analyzer = DatasetAnalyzer(file_path)
    report, numeric_values = analyzer.analyze_with_numeric_values()

    assert report["columns"]["timestamp"]["numeric"] is False
    assert report["columns"]["altitude"]["numeric"] is True
    assert "timestamp" not in numeric_values


def test_detect_missing_values(tmp_path):
    file_path = create_csv(
        tmp_path,
        "altitude,speed\n120,45\n,50\n160,\n",
    )

    analyzer = DatasetAnalyzer(file_path)
    report, _ = analyzer.analyze_with_numeric_values()

    assert report["columns"]["altitude"]["missing_values"] == 1
    assert report["columns"]["speed"]["missing_values"] == 1


def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        DatasetAnalyzer("nonexistent_dataset.csv")


def test_reject_non_csv_file(tmp_path):
    file_path = tmp_path / "dataset.txt"
    file_path.write_text("test", encoding="utf-8")

    with pytest.raises(ValueError, match="Only CSV files are supported"):
        DatasetAnalyzer(file_path)


def test_reject_csv_without_header(tmp_path):
    file_path = create_csv(tmp_path, "")

    analyzer = DatasetAnalyzer(file_path)

    with pytest.raises(ValueError, match="CSV file has no header"):
        analyzer.analyze()


def test_analyze_empty_csv_with_header(tmp_path):
    file_path = create_csv(
        tmp_path,
        "altitude,speed\n",
    )

    analyzer = DatasetAnalyzer(file_path)
    report, numeric_values = analyzer.analyze_with_numeric_values()

    assert report["total_rows"] == 0
    assert report["total_columns"] == 2
    assert numeric_values == {}
