import textwrap
from rich.console import Console
from rich.markdown import Markdown

console = Console()


def display_person_profile(profile: dict):
    md_text = f"""
        # {profile["name"]} - {profile["experience_data"]["title"]}
        
        - {profile["url"]}
        
        - {profile["headline"]}
        
        - {profile["locality"]}

        ## Works at {profile["experience_data"]["company_name"]} - {profile["experience_data"]["company_locality"]}
        
        - {profile["experience_data"]["company_type"]} 
        - {profile["experience_data"]["company_linkedin_url"]}
        - {profile["experience_data"]["company_description"]}
        
    """
    md_text = "\n".join(line.lstrip() for line in md_text.splitlines() if line.strip())
    md = Markdown(md_text)
    console.print(md)


def display_profiles(profiles: list[dict]):
    md_text = ""
    for profile in profiles:
        md_text += f"[ ] {profile['name']} - {profile['experience_data']['title']} at {profile['experience_data']['company_name']}\n"
    md = Markdown(md_text)
    console.print(md)
