"""训练记录接口的测试。运行：python -m pytest tests -v"""
import pytest
from fastapi.testclient import TestClient

from app import storage
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def use_temp_data_file(tmp_path, monkeypatch):
    """每个测试开始前，把数据文件临时换成一个空的临时文件，不碰真实数据"""
    monkeypatch.setattr(storage, "DATA_FILE", tmp_path / "workouts.json")


def test_list_is_empty_at_first():
    resp = client.get("/workouts")
    assert resp.status_code == 200
    assert resp.json() == []


def test_add_set_then_get_it_back():
    body = {"exercise": "杠铃卧推", "weight": 60, "reps": 8, "is_warmup": False}
    resp = client.post("/workouts/2026-01-01/sets", json=body)
    assert resp.status_code == 201
    assert resp.json() == {"date": "2026-01-01", "set_count": 1}

    resp = client.get("/workouts/2026-01-01")
    assert resp.status_code == 200
    data = resp.json()
    assert data["workout"]["sets"][0]["exercise"] == "杠铃卧推"
    assert data["summary"] == {"formal_count": 1, "total_volume": 480.0}


def test_get_missing_date_returns_404():
    resp = client.get("/workouts/2099-01-01")
    assert resp.status_code == 404


def test_bad_date_returns_422():
    resp = client.get("/workouts/abc")
    assert resp.status_code == 422


def test_negative_weight_returns_422():
    body = {"exercise": "杠铃卧推", "weight": -5, "reps": 8}
    resp = client.post("/workouts/2026-01-01/sets", json=body)
    assert resp.status_code == 422
    assert client.get("/workouts").json() == [], "校验失败时不应该保存任何数据"

def test_max_weight_is_empty_at_first():
        resp = client.get("/stats/max-weight")
        assert resp.status_code == 200
        assert resp.json() == {}

def test_max_weight_ignores_warmup_and_picks_heaviest():
        client.post(
            "/workouts/2026-01-01/sets",
            json={"exercise": "杠铃卧推", "weight": 80, "reps": 10, "is_warmup": True},
        )
        client.post(
            "/workouts/2026-01-01/sets",
            json={"exercise": "杠铃卧推", "weight": 50, "reps": 8, "is_warmup": False},
        )
        client.post(
            "/workouts/2026-01-02/sets",
            json={"exercise": "杠铃卧推", "weight": 60, "reps": 6, "is_warmup": False},
        )

        resp = client.get("/stats/max-weight")
        assert resp.status_code == 200
        assert resp.json() == {"杠铃卧推": 60.0}