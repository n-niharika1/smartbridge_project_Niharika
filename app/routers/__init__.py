"""HTTP routers grouping the FinRelief AI REST endpoints by domain."""
from app.routers import ai, auth, financial, loans, settlement, system

# Ordered so the OpenAPI docs read logically (system, auth, then features).
all_routers = [
    system.router,
    auth.router,
    loans.router,
    financial.router,
    settlement.router,
    ai.router,
]

__all__ = ["all_routers"]
