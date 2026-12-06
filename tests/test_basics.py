from job_agent.storage import job_id
from job_agent.verify import has_scam_signals


def test_job_id_ignores_query_string():
    assert job_id("https://x.com/job/1?utm=a") == job_id("https://x.com/job/1?utm=b")


def test_scam_detection():
    assert has_scam_signals("Pay a registration fee to confirm your seat")
    assert not has_scam_signals("Python developer, 3 years experience")