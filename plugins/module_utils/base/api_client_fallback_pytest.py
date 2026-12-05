import importlib
import sys

import pytest

API_MODULE = 'ansible_collections.oxlorg.opnsense.plugins.module_utils.base.api'


def _reload_api_without(monkeypatch, *missing: str):
    for name in missing:
        monkeypatch.setitem(sys.modules, name, None)  # makes "import <name>" raise ImportError
    sys.modules.pop(API_MODULE, None)
    return importlib.import_module(API_MODULE)


@pytest.fixture(autouse=True)
def _restore_api_module():
    yield
    sys.modules.pop(API_MODULE, None)
    importlib.import_module(API_MODULE)


def test_import_without_httpx(monkeypatch):
    api = _reload_api_without(monkeypatch, 'httpx')
    assert api.HAS_LIB_HTTPX is False
    assert api.HAS_LIB_REQUESTS is True


def test_import_without_requests(monkeypatch):
    api = _reload_api_without(monkeypatch, 'requests', 'requests.exceptions')
    assert api.HAS_LIB_REQUESTS is False
    assert api.HAS_LIB_HTTPX is True
