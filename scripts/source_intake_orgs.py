"""The one organization-vs-person check for author names.

validate.py, regen-index.py, dashboard.py and migrate-institutional-authors.py
all import this. They used to carry separate copies, which drifted: a name the
index knew was an organization could still be rejected by the validator as a
person not in "Last, First" form, sending a good summary to _failed/_rejected/.
Add new organizations here and nowhere else.

Imported by name, so it is deployed under this same filename, next to the
scripts that use it (see install.sh). Standard library only.
"""
import re

# Words that mark a name as an organization. Whole words only, so "Courtney"
# is not a "Court".
_KEYWORDS = re.compile(
    r"\b("
    r"Offices?|Agency|Agencies|Bureau|Committees?|Commissions?|Councils?|Boards?|"
    r"Authority|Authorities|Departments?|Ministry|Ministries|Administration|"
    r"Governments?|Parliament|Senate|Assembly|Directorate|Courts?|Tribunals?|"
    r"Associations?|Foundations?|Society|Societies|Federation|Alliance|"
    r"Coalition|Union|Trust|Organi[sz]ations?|"
    r"Institutes?|Institutions?|Centers?|Centres?|Forum|Initiative|Programme|"
    r"Projects?|Groups?|Research|"
    r"University|Universities|College|Law School|School of|"
    r"Corporation|Company|Labs?|Laboratory|Laboratories|"
    r"State Bar|Bar of|"
    r"Inc|LLC|Ltd|PLC|GmbH"
    r")\b",
    re.I,
)

# Names no keyword catches. Put an organization here when it has no telltale
# word ("Bloomberg Law") or when a venue hint below would mask it ("National
# Science Foundation").
KNOWN_ORGS = frozenset({
    "GAO", "OECD", "IMF", "WHO", "UN", "EU",
    "NIST", "NASA", "NIH", "FDA", "EPA", "FBI", "DOJ", "CDC", "FCC", "SEC",
    "ABA", "NYCBA", "ACLU", "USPTO", "OPM", "BLS", "OWASP",
    "Anthropic", "OpenAI", "Google DeepMind", "DeepMind", "Microsoft Research",
    "Thomson Reuters", "LexisNexis", "Bloomberg Law",
    "National Science Foundation",
})
_KNOWN_ORG_WORDS = re.compile(
    r"\b(" + "|".join(re.escape(o) for o in sorted(KNOWN_ORGS, key=len, reverse=True)) + r")\b"
)

_VENUE_HINTS = re.compile(
    r"\b("
    r"arXiv|preprint|SSRN|"
    r"Journal|Review|Transactions|Letters|Proceedings|Conference|Workshop|"
    r"Nature|Cell|Science|JAMA|Lancet|"
    r"ICML|ICLR|NeurIPS|EMNLP|ACL|TACL|PMLR|COLM"
    r")\b"
)

_NAME_PARTICLES = {"van", "von", "der", "de", "da", "del", "di", "la", "le"}


def is_institutional_author(name: str) -> bool:
    """Return True if `name` should be displayed in full, as an organization.

    1. Known organization -> True
    2. Venue hint (arXiv, Nature, ICML...) -> False: a venue string listed in
       authors: by mistake is not an institution
    3. Organization keyword (Office, Bureau, Association...) -> True
    4. No comma, and contains a known organization ("Anthropic PBC") or has
       four or more words -> True
    5. Otherwise -> False
    """
    n = name.strip()
    if not n:
        return False
    if n in KNOWN_ORGS:
        return True
    if _VENUE_HINTS.search(n):
        return False
    if _KEYWORDS.search(n):
        return True
    return "," not in n and (bool(_KNOWN_ORG_WORDS.search(n)) or len(n.split()) >= 4)


def looks_like_person(name: str) -> bool:
    """Return True for what is probably a person not in "Last, First" form:
    two to four capitalized words, no comma, and nothing marking an
    organization.

    Stricter than `not is_institutional_author()` at both ends. A four-word
    personal name is still a person here, and a venue hint doesn't cancel an
    organization keyword: "Nature Publishing Group" is not a person.
    """
    n = name.strip()
    if "," in n or re.search(r"\(.*\)", n):
        return False
    if _KEYWORDS.search(n) or _KNOWN_ORG_WORDS.search(n):
        return False
    words = n.split()
    if not 2 <= len(words) <= 4:
        return False
    return all(w[:1].isupper() or w.lower() in _NAME_PARTICLES for w in words)
