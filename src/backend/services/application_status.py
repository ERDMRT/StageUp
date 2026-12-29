"""Başvuru durum makinesi: izinli geçişler yalnızca burada tanımlıdır (AGENTS.md kural 4)."""

from src.backend.models import ApplicationStatus

# Tabloda olmayan her geçiş yasaktır; geriye dönüş ve aynı durumda kalma da buna dahildir.
ALLOWED_TRANSITIONS: dict[ApplicationStatus, tuple[ApplicationStatus, ...]] = {
    ApplicationStatus.APPLIED: (ApplicationStatus.INTERVIEW, ApplicationStatus.REJECTED),
    ApplicationStatus.INTERVIEW: (ApplicationStatus.OFFER, ApplicationStatus.REJECTED),
    ApplicationStatus.OFFER: (),
    ApplicationStatus.REJECTED: (),
}

# Sonuçlanmamış durumlar: buradan hâlâ başka bir duruma geçilebilir.
OPEN_STATUSES = tuple(status for status, targets in ALLOWED_TRANSITIONS.items() if targets)

STATUS_LABELS = {
    ApplicationStatus.APPLIED: "Başvuruldu",
    ApplicationStatus.INTERVIEW: "Mülakat",
    ApplicationStatus.OFFER: "Teklif",
    ApplicationStatus.REJECTED: "Ret",
}


class InvalidStatusTransitionError(Exception):
    """Geçişe izin yok. Mesajı kullanıcıya gösterilebilir."""

    def __init__(self, current: ApplicationStatus, target: ApplicationStatus) -> None:
        label = STATUS_LABELS[current]
        allowed = ", ".join(STATUS_LABELS[status] for status in ALLOWED_TRANSITIONS[current])
        reason = (
            f"{label} durumundan geçilebilecekler: {allowed}."
            if allowed
            else f"{label} son durumdur, değiştirilemez."
        )
        super().__init__(f"{label} → {STATUS_LABELS[target]} geçişi yapılamaz. {reason}")


def ensure_transition_allowed(current: ApplicationStatus, target: ApplicationStatus) -> None:
    if target not in ALLOWED_TRANSITIONS[current]:
        raise InvalidStatusTransitionError(current, target)
