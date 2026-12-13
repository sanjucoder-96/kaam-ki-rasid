"""Every test run gets a fresh, empty data folder and ignores keys, a PIN or a frozen date set in the shell."""
import os
import tempfile

os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="kkr-test-")
os.environ["SEED_SAMPLE_DATA"] = "true"
for name in ("SARVAM_API_KEY", "LLM_API_KEY", "LLM_PROVIDER", "HELPER_PIN", "DEMO_TODAY"):
    os.environ.pop(name, None)


import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def _fresh_circuit_breakers():
    """v1.12.0: one test's simulated outage must not leave a breaker open for the next test."""
    from app import resilience

    resilience.reset_all()
    yield
    resilience.reset_all()
