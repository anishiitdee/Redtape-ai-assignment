from typing import List, Dict, Optional
from dataclasses import dataclass, asdict


@dataclass
class EvaluationResult:
    audio_file: str
    playback_time: Optional[float]
    decision_reason: Optional[str]
    compliant: bool
    notes: str


class Evaluator:
    """
    Evaluates voicemail drop decisions for compliance and reporting.
    """

    def __init__(
        self,
        min_safe_start_sec: float = 0.0
    ):
        """
        min_safe_start_sec:
            Optional guardrail if you want to assert that playback
            should not start before a known-safe time.
        """
        self.min_safe_start_sec = min_safe_start_sec
        self.results: List[EvaluationResult] = []

    def evaluate(
        self,
        audio_file: str,
        playback_time: Optional[float],
        decision_reason: Optional[str]
    ) -> EvaluationResult:
        """
        Evaluate a single voicemail decision.

        Compliance rules (proxy):
        - playback_time must exist
        - playback_time must be >= min_safe_start_sec
        """

        if playback_time is None:
            compliant = False
            notes = "Playback was never scheduled"
        elif playback_time < self.min_safe_start_sec:
            compliant = False
            notes = (
                f"Playback started too early at {playback_time:.2f}s "
                f"(min safe {self.min_safe_start_sec:.2f}s)"
            )
        else:
            compliant = True
            notes = "Playback scheduled conservatively"

        result = EvaluationResult(
            audio_file=audio_file,
            playback_time=playback_time,
            decision_reason=decision_reason,
            compliant=compliant,
            notes=notes
        )

        self.results.append(result)
        return result

    def summary(self) -> Dict:
        """
        Produce aggregate metrics.
        """
        total = len(self.results)
        compliant_count = sum(r.compliant for r in self.results)

        by_reason = {}
        for r in self.results:
            by_reason[r.decision_reason] = by_reason.get(r.decision_reason, 0) + 1

        return {
            "total_calls": total,
            "compliant_calls": compliant_count,
            "compliance_rate": compliant_count / total if total > 0 else 0.0,
            "decisions_by_reason": by_reason,
        }

    def to_dict(self) -> List[Dict]:
        """
        Export results for JSON / CSV / logs.
        """
        return [asdict(r) for r in self.results]

    def pretty_print(self):
        """
        Human-readable output (for demo).
        """
        print("\nVoicemail Drop Evaluation Results")
        print("-" * 40)
        for r in self.results:
            print(
                f"{r.audio_file:20s} | "
                f"time={None if r.playback_time is None else f'{r.playback_time:.2f}s':>8} | "
                f"reason={r.decision_reason:>15} | "
                f"compliant={r.compliant}"
            )

        summary = self.summary()
        print("\nSummary")
        print("-" * 40)
        print(f"Total calls      : {summary['total_calls']}")
        print(f"Compliant calls  : {summary['compliant_calls']}")
        print(f"Compliance rate : {summary['compliance_rate']:.2%}")
        print(f"Decision counts : {summary['decisions_by_reason']}")
