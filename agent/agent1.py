from modaic import PrecompiledAgent, PrecompiledConfig
import dspy
from typing import Literal, Optional, List
from typing_extensions import TypedDict
from persana_client import PersanaClient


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


class SearchFeedback(TypedDict):
    search_parameters: dict
    results: List[dict]
    score: Optional[int]
    feedback: Optional[str]


class ICPTOSearchSignature(dspy.Signature):
    """
    You are a marketing agent that comes up with the ideal people search paramaters for Persana given a
    company description and a target customer description. The search API allows the following parameters:
    - Included Job Titles
    - Excluded Job Titles
    - Included Companies
    - Excluded Companies
    - Company Type
    - Company Include Keywords
    - Company Exclude Keywords
    - Included Industries
    - Excluded Industries

    You may use all or some of these parameters to craft your search. It is recommended not to use all parameters unless necessary.
    """

    company_description: str = dspy.InputField(
        description="The description of the company"
    )
    target_customer: str = dspy.InputField(
        description="The target customer of the company"
    )
    feedback_history: List[SearchFeedback] = dspy.InputField(
        description="Feedback on previous searches"
    )
    search_parameters: dict = dspy.OutputField(
        description="The search parameters for the Persana API"
    )


class SearchFormatter(dspy.Signature):
    """
    You are a helpful assistant that uses the function people_search to call the Persana API given a set of search parameters.
    """

    search_parameters: dict = dspy.InputField(
        description="The search parameters for the Persana API"
    )


class PersanaConfig(PrecompiledConfig):
    model: str = "anthropic/claude-3-5-haiku-20241022"


class PersanaSearcher(PrecompiledAgent):
    config: PersanaConfig

    profiles: Optional[List[dict]] = None
    feedback_history: List[SearchFeedback] = []
    search_parameters: Optional[dict] = None

    def __init__(self, config: PersanaConfig, api_key: Optional[str] = None):
        super().__init__(config)
        self.client = PersanaClient(api_key=api_key)
        self.search_creator = dspy.Predict(ICPTOSearchSignature)
        self.search_creator.set_lm(dspy.LM(config.model))
        self.search_formatter = dspy.ReAct(SearchFormatter, tools=[self.people_search])
        self.search_formatter.set_lm(dspy.LM(config.model))

    def forward(self, company_description: str, target_customer: str) -> List[str]:
        search_parameters = self.search_creator(
            company_description=company_description,
            target_customer=target_customer,
            feedback_history=self.feedback_history,
        )
        # run's search and saves it to self.profiles
        self.search_formatter(search_parameters=search_parameters)
        return self.profiles

    def enter_feedback(self, score: float, feedback: Optional[str] = None):
        """
        Allows user to enter feedback on the previous search results
        Args:
            score: The score of the previous search between 0 and 1
            feedback: The feedback on the previous search
        """
        if len(self.feedback_history) > 0:
            feedback = self.feedback_history[-1]
            feedback["score"] = score
            feedback["feedback"] = feedback
            self.feedback_history[-1] = feedback
        else:
            raise ValueError(
                "Previous searches to to enter feedback on. Please run a search first."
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
        search_parameters = {
            "include_job_titles": include_job_titles,
            "exclude_job_titles": exclude_job_titles,
            "include_companies": include_companies,
            "exclude_companies": exclude_companies,
            "company_type": company_type,
            "company_include_keywords": company_include_keywords,
            "company_exclude_keywords": company_exclude_keywords,
            "include_industries": include_industries,
            "exclude_industries": exclude_industries,
        }
        results = self.client.people_search(**search_parameters)
        feedback = SearchFeedback(
            search_parameters=search_parameters,
            results=results,
            score=None,
            feedback=None,
        )
        self.feedback_history.append(feedback)
        self.profiles = results
        return results


if __name__ == "__main__":
    import os
    from dotenv import load_dotenv

    load_dotenv()
    searcher = PersanaSearcher(config=PersanaConfig(), api_key=os.getenv("PERSANA_KEY"))
    results = searcher(
        company_description="A company that makes software for businesses",
        target_customer="A business that needs software",
    )

    print(results)
    searcher.enter_feedback(score=0.5, feedback="The results are not good")
    results = searcher(
        company_description="A company that makes software for businesses",
        target_customer="A business that needs software",
    )
    print(results)
    print(searcher.feedback_history)
    print(searcher.search_parameters)
