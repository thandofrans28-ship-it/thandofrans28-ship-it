"""The free-agent client must fail closed on anything not provably free. No network used."""
import pytest

from app.integrations.free_agent import PaidRouteError, check_free


def test_free_model_at_zero_cost_passes():
    check_free("nvidia/nemotron-3.5-lightning:free", "0.0000000000")


@pytest.mark.parametrize("model,cost", [
    ("nvidia/nemotron-3.5-lightning", "0"),          # paid sibling of a free model
    ("nvidia/openai/gpt-oss-120b", "0"),             # OmniRoute's emergency fallback target
    ("x/y:free", "0.0001"),                          # non-zero cost
    ("x/y:free", None),                              # missing cost header
    ("x/y:free", "n/a"),                             # unreadable cost header
])
def test_anything_not_provably_free_is_blocked(model, cost):
    with pytest.raises(PaidRouteError):
        check_free(model, cost)


def test_registry_routes_are_all_marked_verified_free():
    from app.integrations.status import free_agents_available
    assert all(r["verified_free"] and r["route"].endswith(":free") for r in free_agents_available())
