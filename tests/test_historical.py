import pytest

from bicing_intelligence.ingestion.historical import read_historical_ids


def test_read_historical_ids_from_multiple_files(tmp_path):
    first_csv = tmp_path / "first.csv"
    first_csv.write_text(
        "station_id,bikes_available\n 001 ,5\n2,0\n2,3\n", encoding="utf-8"
    )
    second_csv = tmp_path / "second.csv"
    second_csv.write_text("station_id,bikes_available\n 02 ,4\n3,2\n", encoding="utf-8")

    assert read_historical_ids([first_csv, second_csv]) == {1, 2, 3}


@pytest.mark.parametrize("station_id", ["", "0", "-1", "abc"])
def test_read_historical_ids_rejects_invalid_id(tmp_path, station_id):
    csv_path = tmp_path / "invalid.csv"
    csv_path.write_text(
        f"station_id,bikes_available\n{station_id},5\n", encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Invalid historical ID"):
        read_historical_ids([csv_path])


def test_read_historical_ids_rejects_csv_without_rows(tmp_path):
    csv_path = tmp_path / "empty.csv"
    csv_path.write_text("station_id,bikes_available\n", encoding="utf-8")

    with pytest.raises(ValueError, match="No historical station IDs"):
        read_historical_ids([csv_path])
