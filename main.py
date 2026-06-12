import json
import sys
from sqlalchemy.orm import Session
from db.database import SessionLocal, init_db
from db.models import Lead
from workflow.ingest import LeadValidator
from workflow.classify import classify_intent
from workflow.score import score_urgency
from workflow.route import route_lead
from workflow.draft import generate_email_draft
from workflow.instrumentation import LatencyTracker, MetricsCalculator


def run_workflow(lead_data: dict, db: Session, tracker: LatencyTracker) -> dict:
    """
    Execute the complete workflow for a single lead.
    """
    try:
        with tracker.track_stage("ingest", lead_data.get("id", 0), db):
            parsed_lead = LeadValidator.parse_lead(lead_data)
    except Exception as e:
        print(f"Ingestion failed: {e}")
        return None

    with tracker.track_stage("classify", lead_data.get("id", 0), db):
        classification = classify_intent(parsed_lead["message"])

    with tracker.track_stage("score", lead_data.get("id", 0), db):
        urgency_score = score_urgency(parsed_lead["message"], classification)

    with tracker.track_stage("route", lead_data.get("id", 0), db):
        routing_bucket = route_lead(classification, urgency_score)

    with tracker.track_stage("draft", lead_data.get("id", 0), db):
        email_draft = generate_email_draft(parsed_lead["name"], classification, routing_bucket, parsed_lead["message"])

    lead = Lead(
        name=parsed_lead["name"],
        email=parsed_lead["email"],
        source=parsed_lead["source"],
        message=parsed_lead["message"],
        classification=classification,
        urgency_score=urgency_score,
        routing_bucket=routing_bucket,
        generated_email=email_draft,
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)

    tracker.record_run_completion()

    return {
        "id": lead.id,
        "name": parsed_lead["name"],
        "email": parsed_lead["email"],
        "classification": classification,
        "urgency_score": urgency_score,
        "routing_bucket": routing_bucket,
        "email_draft": email_draft,
    }


def main():
    """CLI entry point to run workflow manually."""
    init_db()
    db = SessionLocal()

    sample_leads = [
        {
            "name": "John Smith",
            "email": "john@example.com",
            "source": "LinkedIn",
            "message": "Hi, I saw your product and would love to schedule a demo this week. We're looking to modernize our marketing stack.",
        },
        {
            "name": "Sarah Johnson",
            "email": "sarah@acme.com",
            "source": "Website Contact Form",
            "message": "Can you please remove me from your mailing list? I'm no longer interested.",
        },
        {
            "name": "Mike Chen",
            "email": "mike@techstartup.io",
            "source": "Event",
            "message": "Great speaking at the conference! Just wanted to follow up on the conversation about your pricing.",
        },
    ]

    tracker = LatencyTracker()

    print("=" * 60)
    print("Marketing Workflow Automation - CLI Demo")
    print("=" * 60)

    for i, lead_data in enumerate(sample_leads, 1):
        print(f"\nProcessing Lead {i}...")
        result = run_workflow(lead_data, db, tracker)

        if result:
            print(f"✓ Lead processed successfully")
            print(f"  Name: {result['name']}")
            print(f"  Classification: {result['classification']}")
            print(f"  Urgency: {result['urgency_score']}/5")
            print(f"  Routing: {result['routing_bucket']}")
            print(f"  Email Draft: {result['email_draft'][:100]}...")

    print("\n" + "=" * 60)
    print("Workflow Summary")
    print("=" * 60)

    metrics = MetricsCalculator.get_metrics(db)
    print(f"Total Leads Processed: {metrics['total_leads_processed']}")
    print(f"Average Latency: {metrics['average_latency_ms']:.2f}ms")
    print(f"Uptime: {metrics['uptime_percentage']:.2f}%")
    print(f"Error Rate: {metrics['error_rate']:.2f}%")
    print(f"Estimated Time Saved: {metrics['estimated_time_saved_hours']:.2f} hours")

    print("\nStage Latencies:")
    for stage, latency in metrics["stage_latencies"].items():
        print(f"  {stage}: {latency:.2f}ms")

    db.close()


if __name__ == "__main__":
    main()
