from modaic import PrecompiledAgent, PrecompiledConfig
import dspy
from typing import Literal, Optional, List


class PersanaConfig(PrecompiledConfig):
    model = "anthropic/claude-3-5-haiku-20241022"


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


class ICPTOSearchSignature(dspy.Signature):
    company_description: str = dspy.InputField(
        description="The description of the company"
    )
    target_customer: str = dspy.InputField(
        description="The target customer of the company"
    )

    include_job_titles: Optional[list[str]] = dspy.OutputField(
        description="The job titles to include in the search. (Optional) set to None unless requested"
    )

    exclude_job_titles: Optional[list[str]] = dspy.OutputField(
        description="The job titles to exclude from the search. (Optional) Set to None unless requested"
    )
    include_companies: Optional[list[str]] = dspy.OutputField(
        description="The companies to include in the search. (Optional) Set to None unless requested"
    )
    exclude_companies: Optional[list[str]] = dspy.OutputField(
        description="The companies to exclude from the search. (Optional) Set to None unless requested"
    )
    company_type: CompanyType = dspy.OutputField(description="The type of the company")
    company_include_keywords: list[str] = dspy.OutputField(
        description="The keywords to use to search for the company"
    )
    company_exclude_keywords: list[str] = dspy.OutputField(
        description="The keywords to exclude from the search for the company"
    )
    include_industries: Optional[list[str]] = dspy.OutputField(
        description="The industries to include in the search. (Optional) Set to None unless requested"
    )
    exclude_industries: Optional[list[str]] = dspy.OutputField(
        description="The industries to exclude from the search. (Optional) Set to None unless requested"
    )


class PersanaAgent(PrecompiledAgent):
    def __init__(self, config: PersanaConfig):
        super().__init__(config)
        self.search_agent = PrecompiledAgent(
            PersanaSearchSignature,
            model=config.model,
        )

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
    ) -> List[str]:
        """
        Runs a persana people search with the given filter parameters and returns the results
        Args:
            include_job_titles: The job titles to include in the search. (Optional) should stay set to None unless requested
            exclude_job_titles: The job titles to exclude from the search. (Optional) should stay set to None unless requested
            include_companies: The companies to include in the search. (Optional) should stay set to None unless requested
            exclude_companies: The companies to exclude from the search. (Optional) should stay set to None unless requested
            company_type: The type of the company. (Optional) should stay set to None unless requested
            company_include_keywords: The keywords to use to search for the company. (Optional) should stay set to None unless requested
            company_exclude_keywords: The keywords to exclude from the search for the company. (Optional) should stay set to None unless requested
            include_industries: The industries to include in the search. (Optional) should stay set to None unless requested
            exclude_industries: The industries to exclude from the search. (Optional) should stay set to None unless requested
        Returns:
            The results of the people search
        """
