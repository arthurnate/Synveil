import time

from app.agents.state import AuditState
from app.agents.verification import verify_with_recovery
from app.analysis.evidence import EvidenceValidator
from app.retrieval.hybrid_search import HybridRetriever


def create_verification_node(
    validator: EvidenceValidator,
    retriever: HybridRetriever
):

    def verification_node(state: AuditState):

        start = time.perf_counter()

        findings = state.get("findings", [])

        verified_findings = []
        final_findings = []

        summary = {
            "total": len(findings),
            "confirmed": 0,
            "rejected": 0,
            "uncertain": 0,
            "corrected": 0
        }

        print(
            f"\n[verification] Reviewing "
            f"{len(findings)} findings"
        )

        for index, finding in enumerate(findings, 1):

            print(
                f"[verification] {index}/{len(findings)}: "
                f"{finding.title}"
            )

            result = verify_with_recovery(
                finding=finding,
                validator=validator,
                retriever=retriever
            )

            verified_findings.append(result)

            verdict = result.decision.verdict

            summary[verdict] += 1

            if verdict == "confirmed":

                corrected = result.decision.corrected_finding

                if corrected is not None:

                    final_findings.append(corrected)
                    summary["corrected"] += 1

                else:

                    final_findings.append(finding)

            print(f"[verification] Verdict: {verdict}")

        execution_time = time.perf_counter() - start

        summary["execution_time"] = execution_time

        return {
            "verified_findings": verified_findings,
            "final_findings": final_findings,
            "verification_summary": summary,
            "execution_history": [
                {
                    "agent": "verification",
                    **summary
                }
            ]
        }

    return verification_node