from .calibration import CalibrationReport
import json

class ReportingService:
    """
    Generates reports from calibration results.
    """

    def generate_json_report(self, report: CalibrationReport) -> str:
        """Generate JSON string of the report"""
        return report.model_dump_json(indent=2)

    def generate_markdown_report(self, report: CalibrationReport) -> str:
        """Generate Markdown summary"""

        lines = [
            f"# Calibration Report: {report.study_id}",
            f"**Run ID:** {report.run_id}",
            f"**Date:** {report.timestamp}",
            f"**Sample Size:** {report.sample_size}",
            "",
            "## Scores",
            f"- **Overall Confidence:** {report.overall_score:.2f}",
            f"- **Semantic Similarity:** {report.semantic_similarity:.2f}",
            "",
            "## Question Breakdown"
        ]

        for res in report.details.get("question_results", []):
            lines.append(f"### Q: {res['question']}")
            lines.append(f"- **Similarity:** {res['semantic_similarity']:.2f}")
            lines.append("- **Sample Responses:**")
            for r in res['synthetic_responses'][:3]:
                lines.append(f"  - \"{r[:100]}...\"")
            lines.append("")

        return "\n".join(lines)
