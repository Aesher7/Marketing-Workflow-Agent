import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from db.database import SessionLocal, init_db
from db.models import Lead, WorkflowRun
from workflow.ingest import LeadValidator
from workflow.classify import classify_intent
from workflow.score import score_urgency
from workflow.route import route_lead
from workflow.draft import generate_email_draft
from workflow.instrumentation import LatencyTracker, MetricsCalculator

load_dotenv()
init_db()

app = Flask(__name__, template_folder="templates", static_folder="static")
tracker = LatencyTracker()


def get_db() -> Session:
    """Get database session."""
    return SessionLocal()


def run_workflow(lead_data: dict, db: Session) -> dict:
    """Execute complete workflow for a single lead."""
    try:
        with tracker.track_stage("ingest", 0, db):
            parsed_lead = LeadValidator.parse_lead(lead_data)
    except Exception as e:
        raise Exception(f"Ingestion failed: {e}")

    with tracker.track_stage("classify", 0, db):
        classification = classify_intent(parsed_lead["message"])

    with tracker.track_stage("score", 0, db):
        urgency_score = score_urgency(parsed_lead["message"], classification)

    with tracker.track_stage("route", 0, db):
        routing_bucket = route_lead(classification, urgency_score)

    with tracker.track_stage("draft", 0, db):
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

    return lead.to_dict()


@app.route("/")
def index():
    """Serve the dashboard."""
    return render_template("index.html")


@app.route("/api/leads", methods=["GET"])
def get_leads():
    """Get recent leads (last 20)."""
    db = get_db()
    try:
        leads = db.query(Lead).order_by(Lead.created_at.desc()).limit(20).all()
        return jsonify([lead.to_dict() for lead in leads])
    finally:
        db.close()


@app.route("/api/leads", methods=["POST"])
def submit_lead():
    """Submit a new lead to the workflow."""
    try:
        data = request.get_json()

        is_valid, error = LeadValidator.validate_lead(data)
        if not is_valid:
            return jsonify({"error": error}), 400

        db = get_db()
        try:
            lead_result = run_workflow(data, db)
            return jsonify(lead_result), 201
        finally:
            db.close()
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/metrics", methods=["GET"])
def get_metrics():
    """Get workflow metrics."""
    db = get_db()
    try:
        metrics = MetricsCalculator.get_metrics(db)
        return jsonify(metrics)
    finally:
        db.close()


if __name__ == "__main__":
    app.run(debug=True, port=5000)
