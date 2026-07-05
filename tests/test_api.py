"""Integration tests for the FastAPI endpoints (in-memory DB)."""
from __future__ import annotations


def test_root_and_healthcheck(client):
    assert client.get("/").json()["status"] == "running"
    assert client.get("/test-db").json()["database_status"] == "Connected"


def test_register_login_and_duplicate(client):
    reg = {"name": "Alice", "email": "alice@example.com", "password": "secret123"}
    assert client.post("/register", json=reg).status_code == 201
    # Duplicate email is rejected.
    assert client.post("/register", json=reg).status_code == 409
    # Login succeeds and returns a token.
    resp = client.post("/login", json={"email": reg["email"], "password": reg["password"]})
    assert resp.status_code == 200 and "access_token" in resp.json()
    # Wrong password is rejected.
    bad = client.post("/login", json={"email": reg["email"], "password": "nope"})
    assert bad.status_code == 401


def test_protected_route_requires_auth(client):
    assert client.get("/loans").status_code == 401
    assert client.get("/dashboard-data").status_code == 401


def test_full_flow(client, auth_headers):
    # Profile (incl. lump_sum_available per SRS)
    prof = client.put(
        "/update-profile",
        json={
            "monthly_income": 60000,
            "monthly_expenses": 20000,
            "existing_debts": 0,
            "lump_sum_available": 50000,
        },
        headers=auth_headers,
    )
    assert prof.status_code == 200
    assert prof.json()["financial_health_score"] >= 0
    assert prof.json()["lump_sum_available"] == 50000

    # Add two loans
    loan1 = {
        "lender_name": "HDFC", "loan_type": "Personal Loan", "loan_amount": 500000,
        "outstanding_amount": 80000, "interest_rate": 14.5, "emi": 40000, "overdue_months": 3,
    }
    loan2 = {
        "lender_name": "SBI", "loan_type": "Vehicle Loan", "loan_amount": 300000,
        "outstanding_amount": 120000, "interest_rate": 9.0, "emi": 8000, "overdue_months": 0,
    }
    r1 = client.post("/add-loan", json=loan1, headers=auth_headers)
    assert r1.status_code == 201
    loan_id = r1.json()["loan_id"]
    assert client.post("/add-loan", json=loan2, headers=auth_headers).status_code == 201

    # Listing
    loans = client.get("/loans", headers=auth_headers).json()
    assert len(loans) == 2

    # Financial health
    health = client.get("/financial-health", headers=auth_headers).json()
    assert health["total_loans"] == 2
    assert health["stress_level"] == "High"  # EMI 48000 / income 60000 = 80%

    # Debt timeline
    timeline = client.get("/debt-timeline", headers=auth_headers).json()
    assert "months_to_debt_free" in timeline

    # Settlement predictor (persists records)
    settlements = client.get("/settlement-predictor", headers=auth_headers).json()
    assert len(settlements) == 2
    assert all(40 <= s["suggested_settlement_percentage"] <= 75 for s in settlements)

    # Dashboard aggregate (now includes the financial profile with lump sum)
    dash = client.get("/dashboard-data", headers=auth_headers).json()
    assert len(dash["loans"]) == 2 and len(dash["settlements"]) == 2
    assert dash["profile"]["lump_sum_available"] == 50000

    # AI strategy (fallback, no API key)
    strategy = client.get("/ai-negotiation-strategy", headers=auth_headers).json()
    assert strategy["source"] == "fallback" and "PRIORITISATION" in strategy["strategy"]
    # Lump sum (50000) should surface in the strategy content.
    assert "lump sum" in strategy["strategy"].lower()

    # AI letter for a specific loan
    email = client.get(f"/generate-negotiation-email/{loan_id}", headers=auth_headers).json()
    assert email["lender_name"] == "HDFC" and "HDFC" in email["letter"]

    # Bad loan id -> 404
    assert client.get("/generate-negotiation-email/99999", headers=auth_headers).status_code == 404

    # AI history has both interactions
    history = client.get("/ai-history", headers=auth_headers).json()
    assert sorted(h["interaction_type"] for h in history) == ["email", "strategy"]

    # Delete a loan
    assert client.delete(f"/delete-loan/{loan_id}", headers=auth_headers).status_code == 200
    assert len(client.get("/loans", headers=auth_headers).json()) == 1


def test_cannot_delete_others_loan(client):
    a = register_and_login_local(client, "a@example.com")
    b = register_and_login_local(client, "b@example.com")
    loan = {
        "lender_name": "ICICI", "loan_type": "Home Loan", "loan_amount": 100000,
        "outstanding_amount": 100000, "interest_rate": 8, "emi": 2000, "overdue_months": 0,
    }
    loan_id = client.post("/add-loan", json=loan, headers=a).json()["loan_id"]
    # User B must not be able to delete User A's loan.
    assert client.delete(f"/delete-loan/{loan_id}", headers=b).status_code == 404


def register_and_login_local(client, email):
    """Register+login a distinct user and return auth headers."""
    client.post("/register", json={"name": "U", "email": email, "password": "secret123"})
    token = client.post("/login", json={"email": email, "password": "secret123"}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
