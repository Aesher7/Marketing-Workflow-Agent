def route_lead(classification: str, urgency_score: int) -> str:
    """
    Route lead to appropriate bucket based on classification and urgency.
    Returns one of: high_priority, nurture, disqualified
    """
    if classification == "unsubscribe":
        return "disqualified"

    if urgency_score >= 4:
        return "high_priority"

    if classification in ["demo_request", "pricing_inquiry"]:
        return "high_priority"

    if classification == "cold_outreach":
        if urgency_score >= 3:
            return "nurture"
        return "disqualified"

    if urgency_score >= 3:
        return "nurture"

    return "disqualified"
