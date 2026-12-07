"""
ASC-Core — Role basisinterface (Regel 1, 9)

Elke rol in de organisatie erft van `Role` en implementeert `execute()`.
De interface is bewust klein: een rol heeft een naam, een capability-check,
en een execute-methode die een RoleResult teruggeeft.

Rijke feedback (Regel 9) is het contract tussen rollen: een falende rol
geeft niet "error" terug, maar een gestructureerde Feedback met:
- welke gate faalde
- wat de fout was
- wat de suggestie is voor de volgende iteratie
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class RoleStatus(str, Enum):
    OK = "ok"
    FAILED = "failed"
    ESCALATE = "escalate"   # rol kan niet verder, mens nodig (Regel 9)


@dataclass(frozen=True)
class Feedback:
    """Rijke feedback van een rol naar de volgende iteratie."""
    gate_id: str            # bv. "G9", "G7", "G3"
    reason: str             # korte reden, machine-leesbaar
    detail: str             # langere uitleg, mens-leesbaar
    suggestion: str = ""    # concrete suggestie voor de volgende poging
    severity: str = "error" # "error" | "warning" | "info"

    def as_prompt(self) -> str:
        """Zet de feedback om in een prompt-fragment voor de Engineer."""
        parts = [f"[{self.gate_id}] {self.reason}"]
        if self.detail:
            parts.append(f"Detail: {self.detail}")
        if self.suggestion:
            parts.append(f"Suggestie: {self.suggestion}")
        return "\n".join(parts)


@dataclass
class RoleResult:
    """Het resultaat van een rol-executie."""
    status: RoleStatus
    output: Any = None
    feedback: list[Feedback] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.status == RoleStatus.OK

    def failures(self) -> list[Feedback]:
        return [f for f in self.feedback if f.severity == "error"]


class Role(ABC):
    """Abstracte basis voor alle rollen."""

    name: str = "abstract"
    tier: int = 0            # 1=strategisch, 2=tactisch, 3=uitvoerend, 4=infra
    description: str = ""

    @abstractmethod
    def can_handle(self, task: dict) -> bool:
        """Kan deze rol deze taak aan?"""
        ...

    @abstractmethod
    def execute(self, task: dict) -> RoleResult:
        """Voer de taak uit. Mag nooit een exception laten ontsnappen;
        fouten worden als Feedback in RoleResult teruggegeven (Regel 9)."""
        ...

    def __repr__(self) -> str:
        return f"<Role {self.name} (tier {self.tier})>"


if __name__ == "__main__":
    # Rooktest: interface is importeerbaar en bruikbaar
    from factory.roles.base import Role, RoleResult, RoleStatus, Feedback

    class _Dummy(Role):
        name = "dummy"
        tier = 3
        description = "testrol"
        def can_handle(self, task): return True
        def execute(self, task): return RoleResult(status=RoleStatus.OK)

    d = _Dummy()
    assert d.can_handle({}) is True
    assert d.execute({}).ok is True

    fb = Feedback(
        gate_id="G9",
        reason="mutatie overleefde",
        detail="Mutant a>b -> a>=b overleefde test 3",
        suggestion="Voeg assert toe voor a==b",
    )
    assert fb.gate_id == "G9"
    assert "Suggestie" in fb.as_prompt()

    print("Role-interface OK")
    print(f"Feedback voorbeeld:\n{fb.as_prompt()}")
