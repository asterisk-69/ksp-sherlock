import sys
# Eject typing_extensions from import cache and apply monkeypatch for compatibility
if 'typing_extensions' in sys.modules:
    del sys.modules['typing_extensions']
import typing_extensions
orig_typeddict_meta_new = typing_extensions._TypedDictMeta.__new__
def patched_typeddict_meta_new(cls, name, bases, ns, *, total=True, closed=False, **kwargs):
    kwargs.pop('extra_items', None)
    return orig_typeddict_meta_new(cls, name, bases, ns, total=total, closed=closed, **kwargs)
typing_extensions._TypedDictMeta.__new__ = patched_typeddict_meta_new

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_ai_routes_exist():
    # 1. Test schema validation on summarize-fir (fir_id is required)
    response = client.post("/api/v1/ai/summarize-fir", json={})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"

    # 2. Test schema validation on nl-search (query is required)
    response = client.post("/api/v1/ai/nl-search", json={})
    assert response.status_code == 422

    # 3. Test schema validation on similar-cases
    response = client.post("/api/v1/ai/similar-cases", json={})
    assert response.status_code == 422

    # 4. Test schema validation on investigation-insights
    response = client.post("/api/v1/ai/investigation-insights", json={})
    assert response.status_code == 422

    print("All API route mapping and input validations passed successfully!")

if __name__ == "__main__":
    test_ai_routes_exist()
