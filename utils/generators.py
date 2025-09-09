from datetime import date
from textwrap import dedent
from typing import List, Dict

BULLET_PATTERNS = [
    "Organized and preserved {topic} by {action}, improving {impact}.",
    "Built and maintained {deliverable} using {tools}, supporting {goal}.",
    "Applied {method} to enhance {process}, resulting in {outcome}.",
    "Collaborated with peers to develop {project}, showcasing {skill}."
]

COVER_LETTER_TEMPLATE = dedent("""
{your_name}
{your_city}
{your_email} | {your_phone}

{today}

Hiring Manager
{company}

Re: {role}

I am excited to apply for the {role} position at {company}. With a Bachelor of Arts in History from Michigan State University and a minor in Digital Cultural Heritage and History, I bring expertise in {three_themes}. My academic and professional experiences have prepared me to support your team with precision, creativity, and a strong commitment to accessible information.

In my recent projects I have:
- {bullet_1}
- {bullet_2}
- {bullet_3}

I am confident that my background in digital history, archival methods, and data analysis aligns with your goals and will contribute to advancing your mission. I look forward to the opportunity to discuss how I can support {company}'s work.

Sincerely,
{your_name}
""")


def make_bullets(topics: List[dict]) -> List[str]:
    # Default values so patterns never fail
    defaults = {
        'topic': 'projects',
        'action': 'improving workflows',
        'impact': 'better results',
        'deliverable': 'tools',
        'tools': 'Python',
        'goal': 'efficiency',
        'method': 'analysis',
        'process': 'documentation',
        'outcome': 'improved performance',
        'project': 'a project',
        'skill': 'collaboration',
    }
    out = []
    for idx, t in enumerate(topics):
        p = BULLET_PATTERNS[idx % len(BULLET_PATTERNS)]
        merged = {**defaults, **t}   # merge defaults with given keys
        out.append(p.format(**merged))
    return out

def make_cover_letter(context: Dict[str,str]) -> str:
    ctx = dict(context)
    ctx.setdefault('today', date.today().isoformat())
    return COVER_LETTER_TEMPLATE.format(**ctx)