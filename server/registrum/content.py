"""Contents and object terms, read through Volume I's grammar and nothing else.

The grammar is the one in the books' engine, orc/grammar.py: a transcription
of the first volume's Appendix A, which says nothing may be added to it. This
module parses a written content into that grammar's expressions and asks the
grammar whether it is formed. It adds no production.

Written syntax, which is only spelling:
    atom      p, whale, fish_1   (lower-case identifier)
    negation  ~c
    conj      (c & d)
    disj      (c | d)
    raised    <c>                (the content raised: a cognition of c)

Identity of contents is this server's choice, not the calculus's. The books do
not say when two terms name one member of C. Here two contents are the same
just when their canonical spellings coincide (orc's own printing). The choice
is declared in CONFORMANCE.md.
"""

from __future__ import annotations

import re

from .orc import grammar as g  # noqa: E402

IDENT = re.compile(r"[a-z][A-Za-z0-9_]*")
OBJ = re.compile(r"[A-Za-z][A-Za-z0-9_\-]*")


DEEPEST = 40  # a limit of this server: a deeper content could be written and then not be read again


class Malformed(ValueError):
    pass


def object_term(t: str) -> str:
    """An ontological constant. The marks 0 and ? are not taken from users:
    0 enters only through `eliminate`, and ? is never a member of a pair
    (Volume I, Ch. 10 renders unc as the absence of a pair)."""
    t = t.strip()
    if t in g.MARKS:
        raise Malformed(
            f"'{t}' is a mark of the grammar, not an object: use eliminate for 0, "
            "and for ? record nothing (unc is the absence of a pair)"
        )
    if not OBJ.fullmatch(t):
        raise Malformed(f"not an object term: {t!r}")
    return t


def parse(text: str) -> "g.Expr":
    s = text.replace(" ", "")
    pos = 0

    def peek() -> str:
        return s[pos] if pos < len(s) else ""

    def eat(ch: str) -> None:
        nonlocal pos
        if peek() != ch:
            raise Malformed(f"expected {ch!r} at {pos} in {text!r}")
        pos += 1

    def cog(deep: int = 0):
        nonlocal pos
        if deep > DEEPEST:
            raise Malformed(f"a content may be nested {DEEPEST} deep, not more")
        c = peek()
        if c == "~":
            pos += 1
            return g.neg(cog(deep + 1))
        if c == "<":
            pos += 1
            inner = cog(deep + 1)
            eat(">")
            return g.raise_content(inner)
        if c == "(":
            pos += 1
            left = cog(deep + 1)
            op = peek()
            if op not in "&|" or not op:
                raise Malformed(f"expected & or | at {pos} in {text!r}")
            pos += 1
            right = cog(deep + 1)
            eat(")")
            return g.conj(left, right) if op == "&" else g.disj(left, right)
        m = IDENT.match(s, pos)
        if not m:
            raise Malformed(f"not a content at {pos} in {text!r}")
        pos = m.end()
        return g.atom(m.group(0))

    e = cog()
    if pos != len(s):
        raise Malformed(f"trailing text at {pos} in {text!r}")
    return e


def atoms(e) -> set[str]:
    if e.token is not None:
        return {e.token}
    out: set[str] = set()
    for ch in e.children:
        out |= atoms(ch)
    return out


def content(text: str) -> str:
    """Parse, check formedness against the grammar, return the canonical spelling."""
    e = parse(text)
    if not g.formed(e, cog_atoms=tuple(sorted(atoms(e)))) or g.sort_of(
        e, cog_atoms=tuple(sorted(atoms(e)))
    ) != "cog":
        raise Malformed(f"not a formed content of the cognitive sort: {text!r}")
    return str(e)


def conjuncts(e) -> list:
    if e.name == "conjunction":
        return conjuncts(e.children[0]) + conjuncts(e.children[1])
    return [e]


def written_contradiction(text: str) -> list[tuple[str, str]]:
    """Pairs (c, ~c) among the conjuncts of one content term.

    This finds a contradiction *written inside one content*, which is the case
    Proposition 10.1 (Localisation) of Volume I places in the right-hand
    coordinate. It is a report about spelling. C is closed under nothing, so
    nothing here is derived."""
    cs = conjuncts(parse(text))
    spelled = {str(c) for c in cs}
    out = []
    for c in cs:
        if c.name == "negation" and str(c.children[0]) in spelled:
            out.append((str(c.children[0]), str(c)))
    return out


def negation_of(text: str) -> str:
    return str(g.neg(parse(text)))
