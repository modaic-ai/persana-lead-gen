from agent.persana_client import PersanaClient


def test_people_search():
    client = PersanaClient()
    result = client.people_search(
        include_job_titles=["Software Engineer"],
        exclude_job_titles=["Data Scientist"],
        include_companies=["Google"],
        exclude_companies=["Apple"],
    )
    assert result is not None
