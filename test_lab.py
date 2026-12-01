import importlib.util
from pathlib import Path


def load_app(rel_path: str):
    path = Path(__file__).parent / rel_path
    spec = importlib.util.spec_from_file_location(rel_path.replace("/", "_"), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.app.config["TESTING"] = True
    return module.app.test_client()


def test_vulnerable_allows_bola():
    client = load_app("vulnerable/app.py")
    res = client.get("/orders/2", headers={"X-User": "alice"})
    assert res.status_code == 200
    assert res.get_json()["owner"] == "bob"


def test_fixed_blocks_bola_and_allows_owner():
    client = load_app("fixed/app.py")
    forbidden = client.get("/orders/2", headers={"X-User": "alice"})
    assert forbidden.status_code == 403

    allowed = client.get("/orders/1", headers={"X-User": "alice"})
    assert allowed.status_code == 200
    assert allowed.get_json()["owner"] == "alice"
