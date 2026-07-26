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

def run_tests():
    print("Starting KSP Sherlock analytical endpoints verification...")
    
    # 1. Test visual network graph endpoint
    print("Testing /api/v1/network/graph...")
    r = client.get("/api/v1/network/graph")
    assert r.status_code == 200, f"Network Graph failed: {r.text}"
    graph = r.json()
    assert "nodes" in graph and "edges" in graph
    print(f"-> SUCCESS: Visual graph returned {len(graph['nodes'])} nodes and {len(graph['edges'])} edges.")
    
    # 2. Test emerging trend alerts endpoint
    print("Testing /api/v1/trends/alerts...")
    r = client.get("/api/v1/trends/alerts")
    assert r.status_code == 200, f"Trend Alerts failed: {r.text}"
    alerts = r.json()
    assert isinstance(alerts, list)
    print(f"-> SUCCESS: Trend alerts returned {len(alerts)} items.")
    if alerts:
        alert = alerts[0]
        assert "previous_count" in alert and "current_count" in alert
        assert "percentage_change" in alert and "severity" in alert
        assert "confidence" in alert and "explanation" in alert
        print(f"   Example Alert: '{alert['title']}' | Severity: {alert['severity']} | Conf: {alert['confidence']}")
        
    # 3. Test spatiotemporal time heatmap endpoint
    print("Testing /api/v1/dashboard/time-heatmap...")
    r = client.get("/api/v1/dashboard/time-heatmap?district_id=1")
    assert r.status_code == 200, f"Time Heatmap failed: {r.text}"
    heatmap = r.json()
    assert isinstance(heatmap, list)
    print(f"-> SUCCESS: Time heatmap returned {len(heatmap)} hours.")
    if heatmap:
        cell = heatmap[0]
        assert "district" in cell and "hour" in cell and "count" in cell
        assert "dominant_crime_type" in cell and "intensity" in cell
        print(f"   Example Cell: Hour {cell['hour']} | Count: {cell['count']} | Dominant: {cell['dominant_crime_type']} | Intensity: {cell['intensity']}")

    # 4. Test suspect list endpoint
    print("Testing /api/v1/suspects...")
    r = client.get("/api/v1/suspects")
    assert r.status_code == 200, f"Suspects list failed: {r.text}"
    suspects = r.json()
    assert isinstance(suspects, list)
    print(f"-> SUCCESS: Suspect list returned {len(suspects)} suspects.")
    if suspects:
        s = suspects[0]
        assert "risk_score" in s and "risk_level" in s and "total_firs" in s
        print(f"   Example Suspect: '{s['name']}' | Score: {s['risk_score']} | Level: {s['risk_level']}")
        
    # 5. Test suspect details endpoint
    if suspects:
        s_id = suspects[0]["id"]
        print(f"Testing /api/v1/suspects/{s_id} (Risk Profile)...")
        r = client.get(f"/api/v1/suspects/{s_id}")
        assert r.status_code == 200, f"Suspect detail failed: {r.text}"
        detail = r.json()
        assert "timeline" in detail and "known_associates" in detail
        assert "crime_category_distribution" in detail and "risk_score" in detail
        print(f"-> SUCCESS: Risk Profile for '{detail['name']}' retrieved. Associates count: {len(detail['known_associates'])}.")

    # 6. Test modus operandi endpoint
    print("Testing /api/v1/ai/modus-operandi...")
    r = client.post("/api/v1/ai/modus-operandi", json={"fir_id": 1})
    assert r.status_code == 200, f"Modus Operandi failed: {r.text}"
    mo = r.json()
    assert mo["success"] is True
    assert "mo_analysis" in mo
    analysis = mo["mo_analysis"]
    assert "entry_method" in analysis and "weapons" in analysis
    assert "victim_profile" in analysis and "confidence" in analysis
    print(f"-> SUCCESS: Modus Operandi analyzed. Confidence: {analysis['confidence']}")

    # 7. Test similar cases with connection strength endpoint
    print("Testing /api/v1/ai/similar-cases...")
    r = client.post("/api/v1/ai/similar-cases", json={"fir_id": 1})
    assert r.status_code == 200, f"Similar Cases failed: {r.text}"
    similar = r.json()
    assert similar["success"] is True
    assert "cases" in similar
    cases = similar["cases"]
    print(f"-> SUCCESS: Similar Cases returned {len(cases)} items.")
    if cases:
        c = cases[0]
        assert "connection_strength" in c and "shared_attributes" in c and "reasons" in c
        print(f"   Example Case connection: Strength {c['connection_strength']}% | Attributes: {c['shared_attributes']}")

    print("\nAll analytical and intelligence endpoints passed verification successfully!")

if __name__ == "__main__":
    try:
        run_tests()
    except AssertionError as e:
        print(f"\nAssertion Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected Error: {e}")
        sys.exit(1)
