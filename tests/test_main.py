from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def test_root_returns_running_status():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "欢迎来到金湾小区研究系统后端！",
        "status": "running",
    }
