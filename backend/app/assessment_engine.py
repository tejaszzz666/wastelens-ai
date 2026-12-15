def recommend(condition: str, operational_status: str | None, age_years: float | None) -> tuple[str, str]:
    if condition == "Excellent" and operational_status == "Working":
        return "Reuse", "The item is marked excellent and working, so direct reuse is the highest-priority path."
    if condition in {"Good", "Fair"} and operational_status in {"Not working", "Intermittent"}:
        return "Repair", "The item is not operating reliably but its condition suggests repair may recover value."
    if condition == "Damaged":
        return "Component recovery", "Visible condition is marked damaged; recover usable parts before authorised recycling."
    if age_years is not None and age_years > 8:
        return "Authorised recycling", "The approximate age is high and no stronger reuse signal was provided."
    return "Authorised recycling", "Insufficient operational and condition evidence for a reuse recommendation."
