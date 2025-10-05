from textual.app import App, ComposeResult
from textual.widgets import Markdown, Static


profile = {
    "name": "Ty Todd",
    "headline": "I do cool shit",
    "locality": "Boston, MA",
    "url": "https://www.linkedin.com/in/tyrin-ian-todd/",
    "experience_data": {
        "title": "Firmware Engineer",
        "company_name": "Axon",
        "company_locality": "Boston, MA",
        "company_type": "Public Company",
        "company_linkedin_url": "https://www.linkedin.com/company/axon-protect-life/posts/?feedView=all",
        "company_description": "Axon is a company that makes cool shit",
    },
}


class MarkdownDemo(App):
    """A minimal Markdown viewer app."""

    BINDINGS = [
        ("ctrl+x", "quit", "Quit"),
    ]

    def compose(self) -> ComposeResult:
        yield Markdown(self.get_profile_markdown(profile))

    def get_profile_markdown(self, profile: dict):
        headline = f"{profile['headline']}  \n" if profile["headline"] else ""
        md_text = (
            f"# {profile['name']} - {profile['experience_data']['title']} · {profile['locality']} [🔗]({profile['url']})",
            f"{headline}",
            f"## {profile['experience_data']['company_name']} - {profile['experience_data']['company_locality']} · {profile['experience_data']['company_type']} [🔗]({profile['experience_data']['company_linkedin_url']})",
            f"{profile['experience_data']['company_description']}",
        )
        md_text = "\n".join(md_text)
        return md_text


if __name__ == "__main__":
    MarkdownDemo().run()
