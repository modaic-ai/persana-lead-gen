from modaic import PrecompiledAgent, PrecompiledConfig
import dspy
from typing import Literal, Optional, List
from typing_extensions import TypedDict
from .persana_client import PersanaClient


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
    tools: list[dspy.Tool] = dspy.InputField()
    tool_calls: dspy.ToolCalls = dspy.OutputField()


class FeedbackSignature(dspy.Signature):
    """
    You are a helpful assistant that helps a user give feedback to an AI agent that generates search parameters for a Persana API,
    given a company description and a target customer description from the user. Use the search result profiles the user selected, along with the
    results the user deselected, along with the feedback from the user to give feedback to the AI agent.
    """

    search_parameters: dict = dspy.InputField(
        description="The search parameters for the Persana API"
    )

    selected_profiles: List[dict] = dspy.InputField(
        description="The profiles the user selected"
    )
    unselected_profiles: List[dict] = dspy.InputField(
        description="The profiles the user did not select"
    )
    user_feedback: Optional[str] = dspy.InputField(
        description="Feedback from the user on the previous search"
    )

    feedback: Optional[str] = dspy.OutputField(
        description="Feedback to the AI agent that generated the search parameters"
    )


class PersanaConfig(PrecompiledConfig):
    model: str = "anthropic/claude-3-5-haiku-20241022"


class PersanaSearcher(PrecompiledAgent):
    config: PersanaConfig

    feedback_history: List[SearchFeedback] = []
    search_parameters: Optional[dict] = None

    def __init__(self, config: PersanaConfig, api_key: Optional[str] = None):
        super().__init__(config)
        self.client = PersanaClient(api_key=api_key)
        self.search_creator = dspy.Predict(ICPTOSearchSignature)
        self.search_creator.set_lm(dspy.LM(config.model))
        self.feedback_creator = dspy.Predict(FeedbackSignature)
        self.feedback_creator.set_lm(dspy.LM(config.model))

    def forward(self, company_description: str, target_customer: str) -> List[str]:
        # run's search and saves it to self.profiles
        for _ in range(10):
            response = self.search_creator(
                company_description=company_description,
                target_customer=target_customer,
                feedback_history=self.feedback_history,
                tools=[dspy.Tool(self.client.people_search)],
            )
            # print("response", response)
            tool_call = response.tool_calls.tool_calls[0]
            self.search_parameters = tool_call.args
            try:
                profiles = self.client.people_search(**tool_call.args)
                return profiles
            except TypeError as e:
                feedback = str(e)
                self.feedback_history.append(
                    SearchFeedback(
                        search_parameters=self.search_parameters,
                        feedback=feedback,
                    )
                )

    def enter_feedback(
        self,
        selected_profiles: List[dict],
        unselected_profiles: List[dict],
        user_feedback: Optional[str] = None,
    ):
        """
        Allows user to enter feedback on the previous search results
        Args:
            score: The score of the previous search between 0 and 1
            feedback: The feedback on the previous search
        """
        feedback_response = self.feedback_creator(
            search_parameters=self.search_parameters,
            selected_profiles=truncate_profiles(selected_profiles),
            unselected_profiles=truncate_profiles(unselected_profiles),
            user_feedback=user_feedback,
        )
        self.feedback_history.append(
            SearchFeedback(
                search_parameters=self.search_parameters,
                feedback=feedback_response.feedback,
            )
        )


def truncate_profiles(profiles: List[dict]) -> List[dict]:
    new_profiles = []
    experience_data_keep_keys = [
        "title",
        "company_name",
        "company_company_headline",
        "company_hero_image",
        "company_description",
        "company_type",
    ]
    profile_keep_keys = ["name", "headline", "company", "title"]
    for profile in profiles:
        new_experience_data = {
            k: v
            for k, v in profile["experience_data"].items()
            if k in experience_data_keep_keys
        }
        new_profile = {k: v for k, v in profile.items() if k in profile_keep_keys}
        new_profile["experience_data"] = new_experience_data
        new_profiles.append(new_profile)
    return new_profiles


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
    searcher.enter_feedback(
        selected_profiles=results[:-1],
        unselected_profiles=[results[-1]],
        user_feedback="Look for businesses that would need mobile apps",
    )
    results = searcher(
        company_description="A company that makes software for businesses",
        target_customer="A business that needs software",
    )
    print("--------------------------------")
    print("--------------------------------")
    print("--------------------------------")
    print("--------------------------------")
    print(results)
    print(searcher.feedback_history)
    print(searcher.search_parameters)
