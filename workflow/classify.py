import os
from anthropic import Anthropic, APIError

client = Anthropic()


def classify_intent(lead_message: str) -> str:
    """
    Classify lead intent using Claude API.
    Returns one of: cold_outreach, demo_request, pricing_inquiry, unsubscribe, other
    """
    try:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=100,
            system="""You are a marketing automation expert. Classify the intent of a lead message into exactly ONE category.

Categories:
- cold_outreach: Unsolicited message, generic outreach
- demo_request: Explicitly asking for a demo or trial
- pricing_inquiry: Asking about pricing or plans
- unsubscribe: Requesting to be removed from list
- other: Doesn't fit above categories

Respond with ONLY the category name, nothing else.""",
            messages=[{"role": "user", "content": f"Classify this message:\n\n{lead_message}"}],
        )

        classification = response.content[0].text.strip().lower()

        valid_categories = ["cold_outreach", "demo_request", "pricing_inquiry", "unsubscribe", "other"]
        if classification not in valid_categories:
            return "other"

        return classification
    except APIError as e:
        print(f"Claude API error in classify_intent: {e}")
        return "other"
    except Exception as e:
        print(f"Unexpected error in classify_intent: {e}")
        return "other"
