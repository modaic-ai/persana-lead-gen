text = """
[[ ## tool_calls ##]]
{"args": {"company_description": "A company that makes software for businesses", "target_customer": "A business that needs software"}, "name": "search_creator"}
[[ ## completed ##]]
"""

import re

pattern = re.compile(
    r"\[\[ ## tool_calls ##\]\](.*?)\[\[ ## completed ##\]\]", re.DOTALL
)
matches = re.findall(pattern, text)
print(matches)

for match in matches:
    print(match)
