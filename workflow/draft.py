from anthropic import Anthropic, APIError

client = Anthropic()


def generate_email_draft(
    lead_name: str, classification: str, routing_bucket: str, original_message: str
) -> str:
    """
    Generate a personalized email draft response using Claude API.
    """
    try:
        tone_guidance = {
            "high_priority": "urgent and professional",
            "nurture": "friendly and helpful",
            "disqualified": "polite and brief",
        }

        tone = tone_guidance.get(routing_bucket, "professional")

        prompt = f"""You are a marketing automation expert. Write a personalized follow-up email to a lead.

Lead Information:
- Name: {lead_name}
- Classification: {classification}
- Routing Bucket: {routing_bucket}
- Their Message: {original_message}

Requirements:
- Tone: {tone}
- Length: 3-5 sentences
- Personalize to their intent
- Include a clear call-to-action
- Professional but approachable

Write ONLY the email body, no subject line or greeting."""

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}],
        )

        email_draft = response.content[0].text.strip()
        return email_draft
    except APIError as e:
        print(f"Claude API error in generate_email_draft: {e}")
        return f"Hi {lead_name},\n\nThank you for reaching out. We appreciate your interest and will be in touch soon.\n\nBest regards,\nMarketing Team"
    except Exception as e:
        print(f"Unexpected error in generate_email_draft: {e}")
        return f"Hi {lead_name},\n\nThank you for reaching out. We appreciate your interest and will be in touch soon.\n\nBest regards,\nMarketing Team"
