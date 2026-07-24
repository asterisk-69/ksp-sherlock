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
