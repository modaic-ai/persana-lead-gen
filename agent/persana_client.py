import requests
from typing import Optional, Literal
import os
from dotenv import load_dotenv

load_dotenv()

CompanyType = Literal[
    "Public Company",
    "Educational",
    "Self Employed",
    "Government Agency",
    "Non Profit",
    "Self Owned",
    "Privately Held",
    "Partnership",
]


class PersanaClient:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("PERSANA_KEY")
        if not self.api_key:
            raise ValueError("PERSANA_KEY is not set")

    def people_search(
        self,
        include_job_titles: Optional[list[str]] = None,
        exclude_job_titles: Optional[list[str]] = None,
        include_companies: Optional[list[str]] = None,
        exclude_companies: Optional[list[str]] = None,
        company_type: Optional[CompanyType] = None,
        company_include_keywords: Optional[list[str]] = None,
        company_exclude_keywords: Optional[list[str]] = None,
        include_industries: Optional[list[str]] = None,
        exclude_industries: Optional[list[str]] = None,
    ):
        params = {
            "title_includes": include_job_titles,
            "title_excludes": exclude_job_titles,
            "companies_includes": include_companies,
            "companies_excludes": exclude_companies,
            "company_types": company_type,
            "company_keywords_includes": company_include_keywords,
            "company_keywords_excludes": company_exclude_keywords,
            "industries_includes": include_industries,
            "industries_excludes": exclude_industries,
        }
        response = requests.post(
            "https://prod.api.persana.ai/api/v1/people/search",
            headers={
                "Content-Type": "application/json",
                "x-api-key": self.api_key,
            },
            json={k: v for k, v in params.items() if v is not None},
        )
        json_data = response.json()
        return json_data["data"]["profiles"]
