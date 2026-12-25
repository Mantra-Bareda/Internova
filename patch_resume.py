import re

with open('templates/resume.html', 'r') as f:
    content = f.read()

# Make all analysis cards available to JS by removing Jinja conditions
content = re.sub(r'{%\s*if resume\.parent_resume_id\s*%}', '', content)
content = re.sub(r'{%\s*else\s*%}', '', content)
content = re.sub(r'{%\s*if not resume\.parent_resume_id\s*%}', '', content)
content = re.sub(r'{%\s*endif\s*%}', '', content)

# But wait, we shouldn't just blind replace because there are other {% if %} blocks (like version history, score change, etc).
