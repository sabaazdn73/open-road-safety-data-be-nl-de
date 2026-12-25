# Takes names of persons, telephone numbers, e-mail addresses and logins out of free text. Used by works.py and compiled_tables.py. The rules find most of them, not all: report one that is left.
import re
_L = r"A-Za-zÀ-ÖØ-öø-ÿ"
_F = r"(?:(?![Ww]erf|[Cc]ontact|[Tt]oezicht|[Pp]rojectl|[Oo]pdracht|KS\b|KP\b|WVB)(?:[A-ZÀ-Ý][" + _L + r"'’.-]*[a-zà-ÿ][" + _L + r"'’-]*|[A-Z]\.?(?=\s|$)|[A-Z]{2,}))"
_N = _F + r"(?:[ \u00a0]+(?:" + _F + r"|van|vanden|den?|der|vande|te|Jr\.?)){0,4}"
_MAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_TEL = re.compile(r"\+(?!32)\d\d[ (]*0?[) ]*\d[\d ./-]{7,}\d|(?<=[a-z])04\d{8}(?!\d)|(?<![\w/.,-])(?:\+\s?32[ (]*0?[) ]*|0032[ ]*|0)(?:4\d{2}[ ./-]*\d{2,3}[ .]*\d{2,3}[ .]*\d{0,2}|[1-9]\d?[ ./-]+\d{2,3}[ .]*\d{2}[ .]*\d{2}(?:[ .]*\d{2})?)(?![\d/])")
_LEAD = re.compile(r"(?i:\b(?:contact\s*persoo?n(?:en)?|werf\s*toezichter|toezichter(?:/wegenwachter)?|wegentoezichter|wegenwachter|werfleider|projectleider|werkvoorbereider|werfcontroleur|leidend ambtenaar|districtshoofd|handelaar|aanspreekpunt|contact (?:op te )?(?:nemen|opnemen) met|contact opnemen met|opgevolgd door|te bepalen ter plaatsen door|vragen naar|afspreken met|dhr\b\.?|de heer|mevr\b\.?|mevrouw))(?:\s*(?i:dhr\.?|mevr\.?|de heer|mevrouw|is))?[\s:=()-]*(?P<n>" + _N + r"(?:\s*(?:,|en|&)\s*" + _N + r")*)")
_CODE = re.compile(r"(\bV/\d{4}-\d\d-\d\d/\d+)/[a-z]{5,9}\b")      # login of the person who made the finding
_NEAR = re.compile(r"(?P<n>" + _N + r")\s*[:(,-]*\s*(?=\[removed\])")
# Common first names, to find a name without a word such as contact person before it. A name followed by a word of a street or a building stays
_FIRST = re.compile(r"\b(?:" + "|".join("""Alec Andre André Anja Ann Annelies Annemie Arne Bart Bea Bieke Bram Brecht Brigitte Bruno Carine Caroline Charlotte Chris Christel Christof Christophe Danny David Davy Debbie Dennis Dieter Dimitri Dirk Eddy Edwin Eline Elke Ellen Els Eric Erik Erwin Etienne Eva Evelien Filip Francis Frank Freddy Frederik Geert Gert Gino Glenn Greet Griet Guy Hans Hedwig Hendrik Henk Henri Hilde Ilse Inge Isabelle Ivan Jacques Jan Jana Jean Jef Jens Jeroen Jimmy Johan Johny Joke Jonas Jonathan Joost Joris Jos José Jozef Jurgen Karel Karen Karin Karl Kathleen Katleen Katrien Kenny Kevin Kim Koen Kris Kristof Kurt Laura Laurens Laurent Leen Lien Lies Lieven Linda Lisa Lore Luc Luciano Maarten Marc Marie Marijke Mario Mark Martine Mathias Matthias Mia Michael Michel Mieke Nathalie Nele Nick Nico Nicolas Olivier Pascal Patrick Paul Peter Petra Philippe Pierre Piet Pieter Pim Raf Rick Rik Rob Robert Roel Roger Ronny Rony Ruben Rudi Rudy Sabine Sam Sandra Sara Sarah Sigrid Simon Siska Sofie Sophie Stefaan Stefan Steven Stijn Sven Thomas Tim Tine Tom Tomas Tony Toon Tuur Valerie Veerle Vera Vincent Walter Werner Willem Willy Wim Wouter Yannick Yves""".split()) + r")\s+(?:(?:[Vv]an|[Dd]e|[Vv]anden|[Dd]en|[Dd]er|[Vv]ande|[Tt]e)\s+)*[A-ZÀ-Ý][a-zà-ÿ]{2,}[\w'’-]*(?! ?(?:en henri|straat))")
# The same names with a surname or initials after them, or a surname before them, and a first name alone after words such as met, door or aan
_N1 = "(?:" + "|".join(sorted((set(re.search(r"\(\?:(.*?)\)\\s\+", _FIRST.pattern)[1].split("|")) | set("Bjorn Björn Cedric Cédric Frederic Heidi Joachim John Robby Robin Stephan Thijs Didier".split())) - {"Brecht", "Veerle"}, key=lambda x: (-len(x), x))) + ")"
_FULL = re.compile(r"\b" + _N1 + r"\s+(?:(?:[Vv]an|[Dd]e|[Vv]anden|[Dd]en|[Dd]er|[Vv]ande|[Tt]e)\s+)*[A-ZÀ-Ý][A-Za-zÀ-ÿ]{2,}[\w'’-]*(?! ?(?:en henri|straat))|\b" + _N1 + r" (?:[A-Z]{2,3}\b|[A-Z]\b\.?(?: ?[A-Z]\b\.?)?)(?! ?\d)")
_BACK = re.compile(r"\b(?P<b>(?:via|olv|ism|/)\s?)[A-ZÀ-Ý][a-zà-ÿ]{2,},?\s+" + _N1 + r"\b")
_ALONE = re.compile(r"(?:(?<=met )|(?<=door )|(?<=aan )|(?<=bij )|(?<=iov )|(?<=technieker )|(?<=gelieve )|(?<=voor )|(?<=//)|(?<=Aanvulling )|(?<=mail ))" + _N1 + r"(?:(?:, | en )" + _N1 + r")*\b(?!\s+(?:[A-ZÀ-Ý][a-z]|\d{4}|[a-z]*(?:straat|laan|plein))|-)")
_ANY = re.compile(r"\b" + _N1 + r"\b(?:\s+[A-Z]{1,3}\b\.?)?")
_PLACE = re.compile(r"(?i)straat|laan|lei\b|plein|steenweg|weg\b|baan|brug|dreef|kaai|dok|park|square|school|college|tunnel|kerk|hof|ziekenhuis|viaduct|sluis|markt|dijk|rotonde|pad\b|site|zaal|ring|instituut|molen|vaart|haven|veld|berg\b|poort|avenue|rue|boulevard|gracht|wijk")
KEEP = re.compile(r"^(?:AWV|Van de|De Lijn|Gewone|Voorsignalisatie|Waar|Wanneer|Labo|Stad|Politie|Federale|Regie|Werken?|Planning|Team|District|Aannemer|Brussel|Gent|N\d+|E\d+|R\d+|A\d+)\b")
def scrub(t):
    """The text without e-mail addresses, telephone numbers, logins and names of persons. A removed part reads [removed]."""
    if not isinstance(t, str) or not re.search(r"[@\d]|(?i:persoon|toezicht|leider|controleur|dhr|heer|mevr|door|nemen)", t) and not re.search(_N1, t): return t
    s = _MAIL.sub("[removed]", t); s = re.sub(r"\+32(?:[ ./]?\d){8,9}(?!\d)", "[removed]", _TEL.sub("[removed]", s)); s = _CODE.sub(r"\1", s)
    def f(m):
        n = m.group("n"); return m.group(0) if KEEP.match(n) else m.group(0)[:m.start("n") - m.start()] + "[removed]"
    s = _LEAD.sub(f, s)
    s = _NEAR.sub(lambda m: m.group(0) if KEEP.match(m.group("n")) else "", s) if "[removed]" in s else s
    s = _FIRST.sub(lambda m: m.group(0) if _PLACE.search(m.string[m.start():m.end() + 14]) else "[removed]", s)
    street = lambda m: _PLACE.search(m.string[m.start():m.end() + 14])
    s = _FULL.sub(lambda m: m.group(0) if street(m) else "[removed]", s); s = _BACK.sub(lambda m: m.group(0) if street(m) else m.group("b") + "[removed]", s); s = _ALONE.sub("[removed]", s)
    return re.sub(r"\[removed\](?:[\s,;/()-]*\[removed\])+", "[removed]", s)
def first_names(t):
    """The text without any of the common first names, for records that were read and hold a name that the rules cannot tell from a street."""
    return _ANY.sub("[removed]", t) if isinstance(t, str) else t
