import time
from contextlib import contextmanager
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from db.models import WorkflowRun, Lead


class LatencyTracker:
    """Track latency for workflow stages and calculate metrics."""

    def __init__(self):
        self.stage_latencies: Dict[str, List[float]] = {}
        self.total_runs = 0
        self.failed_runs = 0
        self.stage_errors: Dict[str, int] = {}

    @contextmanager
    def track_stage(self, stage_name: str, lead_id: int, db: Session):
        """Context manager to track latency for a workflow stage."""
        start_time = time.time()
        error_info = (None, None)

        try:
            yield
        except Exception as e:
            error_type = type(e).__name__
            error_message = str(e)
            error_info = (error_type, error_message)
            self.stage_errors[stage_name] = self.stage_errors.get(stage_name, 0) + 1
            self.failed_runs += 1
            raise
        finally:
            latency_ms = (time.time() - start_time) * 1000

            if stage_name not in self.stage_latencies:
                self.stage_latencies[stage_name] = []
            self.stage_latencies[stage_name].append(latency_ms)

            run_record = WorkflowRun(
                lead_id=lead_id,
                stage=stage_name,
                latency_ms=latency_ms,
                error_type=error_info[0],
                error_message=error_info[1],
            )
            db.add(run_record)
            db.commit()

    def get_average_latency(self, stage_name: str) -> Optional[float]:
        """Get average latency for a stage."""
        if stage_name not in self.stage_latencies or not self.stage_latencies[stage_name]:
            return None
        return sum(self.stage_latencies[stage_name]) / len(self.stage_latencies[stage_name])

    def get_all_stage_averages(self) -> Dict[str, float]:
        """Get average latencies for all stages."""
        return {stage: self.get_average_latency(stage) for stage in self.stage_latencies}

    def record_run_completion(self):
        """Record a completed workflow run."""
        self.total_runs += 1


class MetricsCalculator:
    """Calculate workflow metrics from database records."""

    @staticmethod
    def get_metrics(db: Session) -> Dict:
        """Calculate and return all metrics."""
        leads = db.query(Lead).all()
        runs = db.query(WorkflowRun).all()

        total_leads = len(leads)
        total_runs_count = len(runs)

        if total_runs_count == 0:
            return {
                "total_leads_processed": 0,
                "average_latency_ms": 0,
                "error_rate": 0,
                "uptime_percentage": 100,
                "estimated_time_saved_hours": 0,
                "stage_latencies": {},
                "error_breakdown": {},
            }

        successful_runs = len([r for r in runs if r.error_type is None])
        error_rate = ((total_runs_count - successful_runs) / total_runs_count * 100) if total_runs_count > 0 else 0
        uptime = (successful_runs / total_runs_count * 100) if total_runs_count > 0 else 0

        all_latencies = [r.latency_ms for r in runs if r.latency_ms is not None]
        average_latency = sum(all_latencies) / len(all_latencies) if all_latencies else 0

        stage_latencies = {}
        for stage in set(r.stage for r in runs):
            stage_runs = [r for r in runs if r.stage == stage]
            stage_latencies[stage] = sum(r.latency_ms for r in stage_runs) / len(stage_runs) if stage_runs else 0

        error_breakdown = {}
        for run in runs:
            if run.error_type:
                error_breakdown[run.error_type] = error_breakdown.get(run.error_type, 0) + 1

        manual_baseline_minutes = 15
        estimated_time_saved_minutes = total_leads * manual_baseline_minutes
        estimated_time_saved_hours = estimated_time_saved_minutes / 60

        return {
            "total_leads_processed": total_leads,
            "average_latency_ms": round(average_latency, 2),
            "error_rate": round(error_rate, 2),
            "uptime_percentage": round(uptime, 2),
            "estimated_time_saved_hours": round(estimated_time_saved_hours, 2),
            "stage_latencies": {k: round(v, 2) for k, v in stage_latencies.items()},
            "error_breakdown": error_breakdown,
        }


def create_latency_tracker() -> LatencyTracker:
    """Factory to create a latency tracker instance."""
    return LatencyTracker()
