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
_FIRST = re.compile(r"\b(?:" + "|".join("""Alec Andre André Anja Ann Annelies Annemie Arne Bart Bea Bieke Bram Brecht Brigitte Bruno Carine Caroline Charlotte Chris Christel Christof Christophe Danny David Davy Debbie Dennis Diego Dieter Dimitri Dirk Eddy Edwin Eline Elke Ellen Els Eric Erik Erwin Etienne Eva Evelien Filip Francis Frank Freddy Frederik Geert Gert Gino Glenn Greet Griet Guy Hans Hedwig Hendrik Henk Henri Hilde Ilse Inge Isabelle Ivan Jacques Jan Jana Jean Jef Jens Jeroen Jimmy Johan Johny Joke Jonas Jonathan Joost Joris Jos José Jozef Jurgen Karel Karen Karin Karl Kathleen Katleen Katrien Kenny Kevin Kim Koen Kris Kristof Kurt Laura Laurens Laurent Leen Lien Lies Lieven Linda Lisa Lore Luc Luciano Maarten Marc Marie Marijke Mario Mark Martine Mathias Matthias Mia Michael Michel Mieke Nathalie Nele Nick Nico Nicolas Olivier Pascal Patrick Paul Peter Petra Philippe Pierre Piet Pieter Pim Raf Rick Rik Rob Robert Roel Roger Ronny Rony Ruben Rudi Rudy Sabine Sam Sandra Sara Sarah Sigrid Simon Siska Sofie Sophie Stefaan Stefan Steven Stijn Sven Thomas Tim Tine Tom Tomas Tony Toon Tuur Valerie Veerle Vera Vincent Walter Werner Willem Willy Wim Wouter Yannick Yves""".split()) + r")\s+(?:(?:[Vv]an|[Dd]e|[Vv]anden|[Dd]en|[Dd]er|[Vv]ande|[Tt]e)\s+)*[A-ZÀ-Ý][a-zà-ÿ]{2,}[\w'’-]*(?! ?(?:en henri|straat))")
# The same names with a surname or initials after them, or a surname before them, and a first name alone after words such as met, door or aan
_N1 = "(?:" + "|".join(sorted((set(re.search(r"\(\?:(.*?)\)\\s\+", _FIRST.pattern)[1].split("|")) | set("Bjorn Björn Cedric Cédric Frederic Heidi Joachim John Robby Robin Stephan Thijs Didier".split())) - {"Brecht", "Veerle"}, key=lambda x: (-len(x), x))) + ")"
_FULL = re.compile(r"\b" + _N1 + r"\s+(?:(?:[Vv]an|[Dd]e|[Vv]anden|[Dd]en|[Dd]er|[Vv]ande|[Tt]e)\s+)*[A-ZÀ-Ý][A-Za-zÀ-ÿ]{2,}[\w'’-]*(?! ?(?:en henri|straat))|\b" + _N1 + r" (?:[A-Z]{2,3}\b|[A-Z]\b\.?(?: ?[A-Z]\b\.?)?)(?! ?\d)")
_BACK = re.compile(r"\b(?P<b>(?:via|olv|ism|/)\s?)[A-ZÀ-Ý][a-zà-ÿ]{2,},?\s+" + _N1 + r"\b")
_ALONE = re.compile(r"(?:(?<=met )|(?<=door )|(?<=aan )|(?<=bij )|(?<=iov )|(?<=technieker )|(?<=gelieve )|(?<=voor )|(?<=//)|(?<=Aanvulling )|(?<=mail ))" + _N1 + r"(?:(?:, | en )" + _N1 + r")*\b(?!\s+(?:[A-ZÀ-Ý][a-z]|\d{4}|[a-z]*(?:straat|laan|plein))|-)")
_ANY = re.compile(r"\b" + _N1 + r"\b(?:\s+[A-Z]{1,3}\b\.?)?")
_PLACE = re.compile(r"(?i)straat|laan|lei\b|plein|steenweg|weg\b|baan|brug|dreef|kaai|dok|park|square|school|college|tunnel|kerk|hof|ziekenhuis|viaduct|sluis|markt|dijk|rotonde|pad\b|site|zaal|ring|instituut|molen|vaart|haven|veld|berg\b|poort|avenue|rue|boulevard|gracht|wijk")
_CLINE = re.compile(r"(?i)(\bcontact\s*persoo?n(?:en)?\s*[=:])(?!\s*(?:\[removed\]|\n|$))[^\n]+")
_ADDR = re.compile(r"\[removed\]\s*\u200b?[^\n\[]{3,60}\d+[A-Za-z]?\s*\n\s*\u200b?\d{4}\s[^\n\[]{2,40}\n(?:\s*\u200b?[^\n\[]{2,40}\n)?\s*\u200b?\[removed\]")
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
    s = _CLINE.sub(lambda m: m.group(1) + " [removed]", s); s = _ADDR.sub("[removed]", s)      # the whole line of a contact person, a firm included; the address between two removed parts
    return re.sub(r"\[removed\](?:[\s\u200b,;/()-]*\[removed\])+", "[removed]", s)
def first_names(t):
    """The text without any of the common first names, for records that were read and hold a name that the rules cannot tell from a street."""
    return _ANY.sub("[removed]", t) if isinstance(t, str) else t
# Records that were read and hold a name that no rule finds. The names are not written here: the key (with source_type behind it for that field) gives the places of the words in the text that is left after the rules above, counted from 0
_FIRST_ONLY = set("""BE-A51914-1 BE-A51914-2 BE-A53178-1 BE-A46625-1 BE-A46632-1 BE-A48904-1 BE-A49285-1 BE-A49285-2 BE-A49896-1 BE-A49899-1 BE-A49900-1 BE-A51928-1 BE-A51937-1 BE-A48441-1 BE-A51709-1 BE-A36663-1 BE-A39790-1
BE-A41911-1 BE-A40340-1 BE-A46452-1 BE-A55270-1 BE-A55428-1 BE-A56326-1""".split())
_WORDS = {'BE-A40099-1': (5, 6, 7), 'BE-A52532-1': (0, 1), 'NL-NDW03_655947_8c60c': (4, 5, 6), 'NL-NDW03_655947_8c60c source_type': (1, 2, 3), 'NL-NDW03_649862_e73db': (4, 5, 6), 'NL-NDW03_649862_e73db source_type': (1, 2, 3), 'BE-A43751-1': (9, 10, 11), 'BE-A43751-2': (9, 10, 11), 'BE-A43751-3': (9, 10, 11), 'BE-A54173-1': (27, 28), 'BE-A47166-1': (9, 11, 12, 13, 14), 'BE-A31328-1': (6,), 'BE-A35695-1': (47,), 'BE-A36496-1': (25,), 'BE-A40642-1': (13,),
          'BE-A40642-2': (13,), 'BE-A40642-3': (13,), 'BE-A40642-4': (13,), 'BE-A42140-1': (43,), 'BE-A42505-1': (7,), 'BE-A46750-1': (3,), 'BE-A52075-1': (34,), 'BE-A52075-2': (34,), 'BE-A52566-1': (14,), 'BE-A52592-1': (17,), 'BE-A53621-1': (71,), 'NL-AND01_A034CBC538984412ADAFE30A2E03B158': (0, 1, 2),
          'BE-A40291-1': (17, 18, 19), 'BE-A40291-2': (17, 18, 19), 'BE-A40291-3': (17, 18, 19), 'BE-A40291-4': (17, 18, 19), 'BE-A37432-1': (12, 13), 'BE-A47400-1': (15, 16, 17), 'BE-A41318-1': (25, 26),
          'BE-A40705-1': (8, 9), 'BE-A37710-1': (16,), 'BE-A54507-1': (22,), 'BE-A56286-1': (28,), 'BE-A56301-1': (27,), 'BE-A49146-1': (2, 3), 'BE-A34771-1': (22,), 'BE-A42765-1': (18,), 'BE-A39967-1': (4,),
          'BE-A50972-1': (245,), 'BE-A35039-1': (8, 9), 'BE-A53434-1': (17, 18), 'BE-A51137-1': (30,), 'NL-NDW03_648368_1d0f1': (9,), 'NL-NDW03_648368_1d0f1 source_type': (5,), 'NL-NDW03_648382_a3fd1': (7,), 'NL-NDW03_648382_a3fd1 source_type': (5,), 'NL-NDW03_650610_8c0a7': (12,), 'NL-NDW03_650610_8c0a7 source_type': (6,), 'NL-NDW03_662733_8c397': (11,), 'NL-NDW03_662733_8c397 source_type': (8,), 'NL-NDW03_662734_c559a': (10,),
          'NL-NDW03_662734_c559a source_type': (8,), 'NL-NDW03_662735_3b354': (9,), 'NL-NDW03_662735_3b354 source_type': (6,), 'NL-NDW03_662931_ae2e8': (5, 6), 'NL-NDW03_662931_ae2e8 source_type': (3, 4)}
def by_key(key, t):
    """The text of a record that was read, without the name in it."""
    if not isinstance(t, str): return t
    if key in _FIRST_ONLY: return re.sub(r"\[removed\](?:[\s,;/()-]*\[removed\])+", "[removed]", first_names(t))
    if key not in _WORDS or len(t.split()) <= max(_WORDS[key]) or "[removed]" in [w.strip(".,;:()") for k, w in enumerate(t.split()) if k in _WORDS[key]]: return t
    k = iter(range(10 ** 6)); s = re.sub(r"\S+", lambda m: re.sub(r"[\w'’-]+(?:\.[A-Za-z][\w'’-]*)*", "[removed]", m.group(0), count=1) if next(k) in _WORDS[key] else m.group(0), t)
    return re.sub(r"\[removed\](?:[\s,;/()-]*\[removed\])+", "[removed]", s)
