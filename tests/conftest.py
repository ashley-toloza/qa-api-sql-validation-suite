import os
import socket
import threading
import time
from collections.abc import Generator
from pathlib import Path

import pytest
import requests
import uvicorn

from sut_app.database import init_db
from sut_app.main import app


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def db_path(tmp_path_factory: pytest.TempPathFactory) -> str:
    path = tmp_path_factory.mktemp("sut_db") / "test_orders.sqlite3"
    os.environ["SUT_DB_PATH"] = str(path)
    init_db(str(path))
    return str(path)


@pytest.fixture(scope="session")
def api_base_url(db_path: str) -> Generator[str, None, None]:
    port = _free_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)
    server.install_signal_handlers = lambda: None

    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    base_url = f"http://127.0.0.1:{port}"
    deadline = time.time() + 10
    while time.time() < deadline:
        try:
            r = requests.get(f"{base_url}/health", timeout=0.5)
            if r.status_code == 200:
                break
        except requests.RequestException:
            time.sleep(0.1)
    else:
        raise RuntimeError("SUT FastAPI server did not start in time")

    yield base_url

    server.should_exit = True
    thread.join(timeout=5)
    db_file = Path(db_path)
    if db_file.exists():
        db_file.unlink()
