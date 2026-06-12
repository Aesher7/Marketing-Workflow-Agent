from anthropic import Anthropic, APIError

client = Anthropic()


def score_urgency(lead_message: str, classification: str) -> int:
    """
    Score lead urgency using Claude API.
    Returns a score from 1-5, where 5 is most urgent.
    """
    try:
        prompt = f"""You are a marketing lead scoring expert. Rate the urgency of this lead on a scale of 1-5.

Context:
- Lead classification: {classification}
- Message: {lead_message}

Scoring guidance:
- 5: Immediate action needed (explicit deadline, high intent, time-sensitive)
- 4: High priority (clear buying signal, specific questions)
- 3: Medium priority (interested but exploring options)
- 2: Low priority (light inquiry, early stage)
- 1: Very low priority (general inquiry, low engagement signal)

Respond with ONLY the number (1-5), nothing else."""

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=10,
            messages=[{"role": "user", "content": prompt}],
        )

        score_text = response.content[0].text.strip()
        score = int(score_text)

        if score < 1:
            score = 1
        elif score > 5:
            score = 5

        return score
    except (APIError, ValueError) as e:
        print(f"Error in score_urgency: {e}")
        return 2
    except Exception as e:
        print(f"Unexpected error in score_urgency: {e}")
        return 2
