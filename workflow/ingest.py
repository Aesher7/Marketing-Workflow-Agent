from typing import Dict, Optional
import re


class LeadValidator:
    """Validate and parse lead data."""

    @staticmethod
    def validate_email(email: str) -> bool:
        """Simple email validation."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    @staticmethod
    def validate_lead(lead_data: Dict) -> tuple[bool, Optional[str]]:
        """Validate lead data structure and content."""
        required_fields = ["name", "email", "source", "message"]

        for field in required_fields:
            if field not in lead_data or not lead_data[field]:
                return False, f"Missing or empty required field: {field}"

        if not LeadValidator.validate_email(lead_data["email"]):
            return False, f"Invalid email format: {lead_data['email']}"

        if len(lead_data["name"].strip()) < 2:
            return False, "Name must be at least 2 characters"

        if len(lead_data["message"].strip()) < 10:
            return False, "Message must be at least 10 characters"

        return True, None

    @staticmethod
    def parse_lead(lead_data: Dict) -> Optional[Dict]:
        """Parse and normalize lead data."""
        is_valid, error = LeadValidator.validate_lead(lead_data)
        if not is_valid:
            raise ValueError(f"Lead validation failed: {error}")

        return {
            "name": lead_data["name"].strip(),
            "email": lead_data["email"].strip().lower(),
            "source": lead_data["source"].strip(),
            "message": lead_data["message"].strip(),
        }
