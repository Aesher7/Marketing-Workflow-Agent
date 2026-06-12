# Marketing Workflow Automation Prototype

A production-inspired marketing lead pipeline automation system built with Python, demonstrating AI-driven classification, scoring, and routing of inbound leads. This project showcases agentic decision-making, instrumentation, and real-time observability patterns used in enterprise Marketing Automation Platforms (MAPs).

## Overview

This prototype automates the first-touch classification and routing of incoming leads through a sophisticated pipeline that:

1. **Ingests** leads from manual submission or API endpoints
2. **Classifies** intent (cold outreach, demo request, pricing inquiry, unsubscribe, other) using Claude
3. **Scores** urgency (1-5) based on message content and intent
4. **Routes** leads to appropriate response buckets (high-priority, nurture, disqualified)
5. **Generates** personalized follow-up emails using Claude
6. **Logs** all metrics and traces to SQLite for observability

The system includes a lightweight web dashboard for real-time monitoring of pipeline health, lead processing, and performance metrics.

## Project Motivation

This project was built to demonstrate applied AI engineering for marketing operations roles, showcasing:

- **Agentic decision-making**: Using Claude API to make intelligent routing decisions based on natural language
- **Instrumentation at scale**: Tracking latency per stage, error rates, and uptime to measure pipeline health
- **Production patterns**: Graceful error handling, idempotent operations, and comprehensive logging
- **Real-time observability**: Dashboard-driven insights into workflow execution and performance

## Tech Stack

| Component | Technology |
|-----------|------------|
| **Runtime** | Python 3.11+ |
| **AI/LLM** | Anthropic Claude API (claude-sonnet-4-6) |
| **Web Framework** | Flask 3.0.0 |
| **Database** | SQLAlchemy + SQLite |
| **Frontend** | Vanilla JS + Plain CSS |
| **Configuration** | python-dotenv |

## Setup Instructions

### Prerequisites

- Python 3.11 or higher
- Anthropic API key (get one at [console.anthropic.com](https://console.anthropic.com))
- pip (Python package manager)

### Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd "Marketing Workflow AI"
   ```

2. **Create a Python virtual environment (recommended):**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   ```
   Then edit `.env` and add your Anthropic API key:
   ```
   ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxxx
   FLASK_ENV=development
   DATABASE_URL=sqlite:///workflow.db
   ```

### Running the Application

#### Option 1: Web Dashboard (Recommended)

Start the Flask web server:
```bash
python app.py
```

Open your browser to `http://localhost:5000` and you'll see the dashboard. You can:
- Submit test leads via the form
- View recent leads processed
- Monitor pipeline metrics in real-time
- Auto-refreshes every 30 seconds

#### Option 2: CLI Demo

Run the workflow on sample leads from the command line:
```bash
python main.py
```

This will process 5 sample leads and display workflow results and metrics.

## Project Structure

```
marketing-workflow-agent/
├── main.py                      # CLI entry point for workflow execution
├── app.py                       # Flask web server & API routes
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variable template
├── README.md                    # This file
├── sample_leads.json            # Test data (5 sample leads)
│
├── workflow/                    # Core workflow automation
│   ├── __init__.py
│   ├── ingest.py               # Lead validation & parsing
│   ├── classify.py             # Claude: intent classification
│   ├── score.py                # Claude: urgency scoring (1-5)
│   ├── route.py                # Routing logic (high-priority/nurture/disqualified)
│   ├── draft.py                # Claude: personalized email generation
│   └── instrumentation.py      # Latency tracking, metrics, uptime
│
├── db/                         # Database layer
│   ├── __init__.py
│   ├── models.py              # SQLAlchemy models (Lead, WorkflowRun)
│   └── database.py            # Session management & initialization
│
├── templates/                 # Frontend
│   └── index.html            # Dashboard (single-page app)
│
└── static/                    # Static assets
    └── style.css             # Dashboard styling
```

## Instrumentation & Metrics

This system is built around **comprehensive instrumentation** to measure pipeline health and efficiency.

### What is Tracked

For every workflow run, we capture:

#### Per-Stage Metrics
- **Latency (ms)**: Time spent in each stage (ingest, classify, score, route, draft)
- **Error tracking**: Error type and message if a stage fails
- **Stage breakdown**: Average latency across all runs for each stage

#### Aggregate Metrics
- **Total leads processed**: Count of leads successfully routed
- **Average end-to-end latency**: Total time from ingest to completion
- **Error rate**: Percentage of runs with any failure
- **Uptime percentage**: (successful_runs / total_runs) * 100
- **Estimated time saved**: Based on 15-minute manual baseline per lead

### Why This Matters

This instrumentation pattern mirrors production MAPs and CRMs:

1. **Performance tuning**: Identify bottlenecks (e.g., if Claude API latency spikes)
2. **SLA compliance**: Track uptime to ensure service reliability
3. **Business metrics**: Calculate efficiency gains vs. manual processes
4. **Error observability**: Understand failure modes and improve reliability
5. **Cost analysis**: Correlate latency and API calls with expenses

### Dashboard Metrics Display

The web dashboard shows:

```
Leads Processed: [count]      | Average Latency: [ms]   | Uptime: [%]
Error Rate: [%]               | Time Saved: [hours]

Stage Latencies:
├── Ingest:      X.XX ms
├── Classify:    X.XX ms
├── Score:       X.XX ms
├── Route:       X.XX ms
└── Draft:       X.XX ms
```

## API Reference

### Web Server

The Flask app exposes the following endpoints:

#### `GET /` 
Serves the dashboard

#### `GET /api/leads`
Returns the last 20 leads processed
```json
[
  {
    "id": 1,
    "name": "John Smith",
    "email": "john@example.com",
    "classification": "demo_request",
    "urgency_score": 4,
    "routing_bucket": "high_priority",
    "generated_email": "...",
    "created_at": "2026-06-12T10:30:00"
  }
]
```

#### `POST /api/leads`
Submit a new lead to the workflow
```json
{
  "name": "Jane Doe",
  "email": "jane@company.com",
  "source": "LinkedIn",
  "message": "Hi, interested in a demo..."
}
```

Returns the processed lead with classification, score, routing, and generated email.

#### `GET /api/metrics`
Returns aggregated pipeline metrics
```json
{
  "total_leads_processed": 5,
  "average_latency_ms": 2451.23,
  "error_rate": 0,
  "uptime_percentage": 100,
  "estimated_time_saved_hours": 1.25,
  "stage_latencies": {
    "ingest": 45.23,
    "classify": 620.15,
    "score": 580.32,
    "route": 12.45,
    "draft": 1192.68
  },
  "error_breakdown": {}
}
```

## Classification Categories

The system classifies leads into these intent categories:

| Category | Behavior |
|----------|----------|
| **demo_request** | Explicitly asking for demo/trial | → High priority |
| **pricing_inquiry** | Asking about pricing or plans | → High priority |
| **cold_outreach** | Generic unsolicited message | → Route by urgency |
| **unsubscribe** | Requesting to be removed | → Disqualified |
| **other** | Doesn't fit above | → Route by urgency score |

## Routing Logic

Leads are routed to one of three buckets:

```
high_priority    → Sales team (urgent action needed)
nurture          → Marketing nurture campaigns
disqualified     → Not a fit (cold outreach low signal, unsubscribes)
```

### Routing Rules
- **Unsubscribe** → Always disqualified
- **Demo/Pricing request** → Always high priority (high-intent signals)
- **Urgency score 4-5** → High priority
- **Urgency score 3 + not cold_outreach** → Nurture
- **Everything else** → Disqualified

## Error Handling

All Claude API calls are wrapped in try/except blocks to ensure the workflow never fully crashes:

- If classification fails → defaults to "other"
- If scoring fails → defaults to urgency score of 2
- If draft generation fails → returns generic fallback email
- If any stage fails → error is logged with type and message

The system gracefully degrades and logs all errors for debugging.

## Database Schema

### Leads Table
```
id           INTEGER PRIMARY KEY
name         VARCHAR(255)
email        VARCHAR(255)
source       VARCHAR(100)
message      TEXT
classification VARCHAR(50)
urgency_score INTEGER
routing_bucket VARCHAR(50)
generated_email TEXT
created_at   DATETIME
updated_at   DATETIME
```

### WorkflowRuns Table
```
id           INTEGER PRIMARY KEY
lead_id      INTEGER (FK)
stage        VARCHAR(50)
latency_ms   FLOAT
error_type   VARCHAR(100)
error_message TEXT
created_at   DATETIME
```

## Marketing Ops Application

This prototype demonstrates patterns used in real Marketing Automation Platforms at scale.

### How This Applies to Production Systems

#### 1. **Lead Pipeline Automation**
Modern MAPs (HubSpot, Marketo, Salesforce) process millions of leads through classification pipelines. This prototype shows:
- Multi-stage lead processing (ingest → classify → route)
- Fallback handling for API failures
- Database persistence for audit trails

**In production**: Replace sample Claude calls with third-party APIs (data providers, IP geolocation, firmographic data) or your own custom ML models.

#### 2. **Intelligent Routing**
Real marketing teams need leads routed to the right team at the right time. This system:
- Uses NLP (Claude) to understand intent from free-form text
- Combines intent with urgency scoring for routing decisions
- Generates context-aware responses

**In production**: Add A/B testing, feedback loops (did sales convert?), and model retraining based on conversion outcomes.

#### 3. **Observability at Scale**
Enterprise MAPs track metrics obsessively:
- Per-stage latency (where do we lose time?)
- Error rates (which integrations are flaky?)
- Throughput (can we handle traffic spikes?)
- SLA tracking (uptime commitments)

**In production**: Export metrics to observability platforms (Datadog, New Relic). Set up alerting for latency degradation, error spikes.

#### 4. **Agentic Decision Making**
This system uses Claude API to make decisions (classification, scoring). Real MAP teams use:
- Custom ML models trained on historical conversion data
- Rules engines for complex routing (e.g., if high-tech company + $10M+ revenue → sales team)
- Predictive scoring (propensity to buy, churn risk)
- Feedback loops to continuously improve

**In production**: Implement a feedback system where sales outcomes are logged back and used to retrain scoring models.

#### 5. **Draft Generation**
Personalized email generation at scale is a competitive advantage. This prototype:
- Uses Claude to generate context-aware follow-ups
- Respects routing bucket (tone changes based on route)
- Allows manual review before sending

**In production**: Add email sending, tracking (open/click rates), and A/B testing of subject lines and content.

### Scaling Considerations

To scale this to production (100K+ leads/day):

1. **Async processing**: Use task queues (Celery, RQ) instead of synchronous processing
2. **Caching**: Cache Claude responses for identical messages to save API costs
3. **Batch APIs**: Group lead requests for batch processing where possible
4. **Database**: Migrate from SQLite to PostgreSQL/MySQL for concurrency
5. **Monitoring**: Add Prometheus metrics, structured logging (ELK stack), and tracing (Jaeger)
6. **CI/CD**: Automated testing, staging environment, gradual rollout
7. **Feedback loops**: Integrate sales outcomes to continuously improve routing accuracy

### Portfolio Value

This project demonstrates:
- ✅ Understanding of marketing ops workflows (lead routing, nurturing, qualification)
- ✅ Applied AI/LLM integration (Claude API, prompt engineering, error handling)
- ✅ Production engineering patterns (instrumentation, observability, graceful degradation)
- ✅ Full-stack capability (backend API, database, frontend dashboard)
- ✅ End-to-end thinking (from lead intake to metrics visualization)

Hiring managers in marketing tech will recognize these patterns and appreciate the attention to observability and error handling.

## Testing the System

### Quick Test

1. Start the dashboard: `python app.py`
2. Open `http://localhost:5000`
3. Submit this test lead:
   - Name: "Alice Cooper"
   - Email: "alice@musicdev.com"
   - Source: "Event"
   - Message: "Hi! Loved your talk at the conference. Can we schedule a demo ASAP? We're launching our campaign Friday."

Expected result:
- Classification: `demo_request`
- Urgency: `4` or `5` (high due to explicit deadline)
- Routing: `high_priority`
- Email: Personalized demo response

### Bulk Test

Run the CLI to test 5 sample leads:
```bash
python main.py
```

## Troubleshooting

### "No module named anthropic"
Install dependencies: `pip install -r requirements.txt`

### "ANTHROPIC_API_KEY not found"
1. Check `.env` file exists
2. Add your API key: `ANTHROPIC_API_KEY=sk-ant-...`
3. Restart the Flask app

### "database is locked" (SQLite concurrency)
This is normal with SQLite under high concurrency. For production, use PostgreSQL.

### Claude API timing out
- Check your API key and rate limits
- Verify internet connection
- Monitor your Anthropic dashboard for quota usage

## Future Enhancements

Potential additions to make this production-ready:

- [ ] Email sending integration (SendGrid/Mailgun)
- [ ] Lead scoring model based on historical conversion data
- [ ] A/B testing framework for email drafts
- [ ] Feedback loop (did sales close this deal?)
- [ ] Multi-language support
- [ ] Webhook integrations (Slack alerts for high-priority leads)
- [ ] Batch lead import (CSV/API)
- [ ] Advanced filtering and search in dashboard
- [ ] User authentication and role-based access
- [ ] Audit logs for compliance

## License

This is a portfolio project. Feel free to use it as a reference.

---

**Built for**: Applied AI Marketing Engineering roles | **Date**: 2026
