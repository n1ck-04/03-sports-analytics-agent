import sqlite3

import pytest

import tools


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    conn = sqlite3.connect(db_path)
    conn.execute("CREATE TABLE matches (home_team TEXT, away_team TEXT, home_score INT, away_score INT)")
    conn.execute("INSERT INTO matches VALUES ('India', 'Australia', 2, 1)")
    conn.commit()
    conn.close()
    monkeypatch.setattr(tools, "DB_PATH", db_path)
    return db_path


def test_run_sql_query_select_works(temp_db):
    df = tools.run_sql_query("SELECT * FROM matches")
    assert len(df) == 1
    assert df.iloc[0]["home_team"] == "India"


def test_run_sql_query_blocks_write(temp_db):
    with pytest.raises(tools.SQLExecutionError):
        tools.run_sql_query("DELETE FROM matches")


def test_run_sql_query_blocks_non_select(temp_db):
    with pytest.raises(tools.SQLExecutionError):
        tools.run_sql_query("CREATE TABLE evil (x INT)")
