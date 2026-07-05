"""Service layer — business logic orchestrating repositories, engines and AI.

Routers depend on these services rather than touching repositories or models
directly, keeping HTTP handlers thin and the domain logic independently testable.
"""
