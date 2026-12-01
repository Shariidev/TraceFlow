
from recovery.diagnostics import diagnose_failure


class RecoveryManager:

    def analyze(self, workflow_plan):

        if workflow_plan.status != "failed":
            raise ValueError(
                "Recovery analysis requires a failed workflow."
            )

        diagnosis = diagnose_failure(workflow_plan)

        return {
            "workflow_id": workflow_plan.workflow_id,
            "workflow_status": workflow_plan.status,
            "diagnosis": diagnosis,
            "failed_steps": [
                step.step_id
                for step in workflow_plan.steps
                if step.status == "failed"
            ],
            "skipped_steps": [
                step.step_id
                for step in workflow_plan.steps
                if step.status == "skipped"
            ],
        }
