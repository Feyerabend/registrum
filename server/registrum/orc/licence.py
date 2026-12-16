"""Licences: the four kinds, and the underwriting relation.

Chapter 2 sorts the licences a state is *given with* into three kinds:

  1. the semantic licence, V itself -- exactly one of it;
  2. the four closure assumptions, one to a component;
  3. the non-licence of an assertion: nothing licenses an assertion.

Chapter 17 adds a fourth kind, which a state is not given with but which its
record *issues*: an author's authority for a formula (Definition 17.2).

Underwriting (Chapter 2, §2.3) holds in two places and no others:
  CLO_W underwrites CLO_RHO,   CLO_C underwrites CLO_V.
Nothing underwrites the semantic licence.  Nothing underwrites at two
removes and nothing underwrites itself.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


class Licence:
    """Base class.  A licence is not an entry of Gamma."""

    given_with_state: bool = True

    def underwriters(self) -> tuple["Licence", ...]:
        return ()


@dataclass(frozen=True)
class Semantic(Licence):
    """The one semantic licence: V itself.  Nothing underwrites it."""

    def __str__(self) -> str:
        return "V"


@dataclass(frozen=True)
class Closure(Licence):
    """A closure assumption, one to a component of the model.

    Only two of the four license anything on their own.  The assumption
    about rho licenses inferring from absence; the assumption about V
    licenses inferring falsity from failure to establish truth.  The
    assumptions about W and C warrant nothing on their own and are there
    to underwrite the other two.
    """

    component: str  # "W", "C", "rho", "V"

    def warrants_on_its_own(self) -> bool:
        return self.component in ("rho", "V")

    def underwriters(self) -> tuple[Licence, ...]:
        if self.component == "rho":
            return (Closure("W"),)
        if self.component == "V":
            return (Closure("C"),)
        return ()

    def __str__(self) -> str:
        return f"CLO[{self.component}]"


@dataclass(frozen=True)
class Authority(Licence):
    """Definition 17.2.  `a`'s authority for the formula `w<phi>`.

    It underwrites nothing and nothing underwrites it.  It is not a licence
    the state is given with, so it does not take Definition 2.2's default;
    it states its own condition, which liveness.py applies.
    """

    author: str
    obj: str
    content: str

    given_with_state: bool = False

    def formula(self) -> str:
        return f"{self.obj}<{self.content}>"

    def __str__(self) -> str:
        return f"Auth({self.author}: {self.formula()})"


SEMANTIC = Semantic()
CLO_W = Closure("W")
CLO_C = Closure("C")
CLO_RHO = Closure("rho")
CLO_V = Closure("V")

CLOSURE_ASSUMPTIONS = (CLO_W, CLO_C, CLO_RHO, CLO_V)
GIVEN_WITH_STATE = (SEMANTIC,) + CLOSURE_ASSUMPTIONS


def is_closure(lic: Optional[Licence]) -> bool:
    return isinstance(lic, Closure)
