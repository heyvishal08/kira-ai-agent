"""
Critic and Verification Agent for KIRA.

Checks a drafted answer against what the tools actually returned, in two passes:

1. Deterministic checks (always run): did the steps succeed, were sources
   collected, and does every number in the draft appear in the tool output?
2. A language-model review of the draft against the observations.

The final verdict is the stricter of the two. If the model review is
unavailable, the verdict rests on the deterministic checks alone and says so.
"""

from __future__ import annotations

import json
import logging
import re
from typing import Any, Dict, List, Optional

from backend.app.agents.prompts.critic.prompts import CRITIC_SYSTEM_PROMPT
from backend.app.llm.base import LLMMessage, LLMProvider
from backend.app.models.schemas import VerificationResultSchema

logger = logging.getLogger("kira.agents.critic")

_NUM_RE = re.compile(r"(?<![\w.])-?\d[\d,]*(?:\.\d+)?")
_SEVERITY = {"PASS": 0, "NEEDS_RETRY": 1, "FAIL": 2}


def _numbers(text: str) -> List[float]:
    out = []
    for m in _NUM_RE.findall(text or ""):
        try:
            out.append(float(m.replace(",", "")))
        except ValueError:
            continue
    return out


def find_ungrounded_numbers(claims_text: str, evidence_text: str) -> List[str]:
    """Returns numbers in the claims that do not match any number in the evidence.

    A claim number matches if it is within 1% of an evidence number, allowing for
    thousands/millions/billions scaling ($1.5M vs 1,500,000) and sign (a "60.6% drop"
    vs -60.6). Small integers (0-31), such as step counts or list numbering, are skipped.
    """
    evidence = [abs(n) for n in _numbers(evidence_text)]
    missing = []
    for raw in set(_NUM_RE.findall(claims_text or "")):
        try:
            value = abs(float(raw.replace(",", "")))
        except ValueError:
            continue
        if value <= 31 and value == int(value):
            continue
        ok = False
        for scale in (1, 1e3, 1e6, 1e9):
            target = value * scale
            if any(abs(target - e) <= max(0.01 * max(target, e), 0.051) for e in evidence):
                ok = True
                break
        if not ok:
            missing.append(raw)
    return sorted(missing)


class CriticAgent:
    def __init__(self, llm_provider: Optional[LLMProvider]):
        self.llm = llm_provider

    async def verify(
        self,
        goal: str,
        observations: List[Dict[str, Any]],
        sources: List[Dict[str, Any]],
        draft: Optional[Dict[str, Any]] = None,
    ) -> VerificationResultSchema:
        if not observations:
            return VerificationResultSchema(
                status="FAIL",
                score=0.0,
                reasons=["No tool ran, so there is no evidence to check."],
                missing_sources=["All evidence missing"],
                suggested_action="Re-plan the task with at least one tool step.",
            )

        reasons: List[str] = []
        checks_passed = 0
        checks_total = 0
        status = "PASS"
        missing: List[str] = []
        suggested: Optional[str] = None

        # 1. Did the steps succeed?
        failed = [o for o in observations if isinstance(o.get("output"), dict) and o["output"].get("status") == "failed"]
        checks_total += 1
        if len(failed) == len(observations):
            status = "FAIL"
            reasons.append("Every tool step failed, so the answer has no evidence behind it.")
        elif failed:
            status = "NEEDS_RETRY"
            names = ", ".join(sorted({o["tool"] for o in failed}))
            reasons.append(f"{len(failed)} of {len(observations)} steps failed ({names}); the answer may be incomplete.")
            suggested = "Retry the failed steps or provide the missing input."
        else:
            checks_passed += 1
            reasons.append(f"All {len(observations)} tool steps completed without errors.")

        # 2. Were sources collected?
        checks_total += 1
        if sources:
            checks_passed += 1
            reasons.append(f"{len(sources)} source records were captured for citation.")
        else:
            reasons.append("No source records were captured, so claims cannot be cited.")
            if status == "PASS":
                status = "NEEDS_RETRY"

        evidence_text = goal + "\n" + json.dumps(observations, default=str) + "\n" + json.dumps(sources, default=str)
        claims_text = ""
        if draft:
            claims_text = (draft.get("answer") or "") + "\n" + "\n".join(draft.get("key_findings") or [])

        # 3. Numeric grounding: every number in the draft must come from the tool output
        if claims_text:
            checks_total += 1
            ungrounded = find_ungrounded_numbers(claims_text, evidence_text)
            if ungrounded:
                status = max(status, "NEEDS_RETRY", key=_SEVERITY.get)
                missing.extend(f"Number not found in tool output: {n}" for n in ungrounded[:8])
                reasons.append(f"{len(ungrounded)} number(s) in the draft do not appear in any tool output: {', '.join(ungrounded[:5])}.")
                suggested = "Rewrite the answer using only figures present in the tool output."
            else:
                checks_passed += 1
                count = len(set(_NUM_RE.findall(claims_text)))
                reasons.append(
                    f"All {count} figures in the answer match the tool output."
                    if count
                    else "The answer makes no numeric claims that need checking."
                )

        if draft and draft.get("insufficient_evidence"):
            if not sources:
                status = "FAIL"
                reasons.append("The tools did not return evidence that answers the objective.")
            else:
                status = max(status, "NEEDS_RETRY", key=_SEVERITY.get)
                reasons.append("The answer is partial: the evidence does not cover every part of the objective.")

        rule_score = checks_passed / checks_total if checks_total else 0.0

        # 4. Language-model review of the draft against the evidence
        llm_verdict: Optional[VerificationResultSchema] = None
        if self.llm is not None and draft:
            try:
                llm_verdict = await self.llm.structured_generate(
                    [
                        LLMMessage(role="system", content=CRITIC_SYSTEM_PROMPT),
                        LLMMessage(
                            role="user",
                            content=(
                                f"Objective: {goal}\n\n"
                                f"Draft answer:\n{claims_text}\n\n"
                                f"Tool observations (truncated):\n{json.dumps(observations, default=str)[:6000]}\n\n"
                                "Judge two things only: (1) is every claim in the draft supported by the observations, "
                                "and (2) does the draft answer the question that was asked? "
                                "Do not judge length, formatting or report structure. "
                                "Use FAIL only if the draft contradicts the observations or states unsupported facts. "
                                "Use NEEDS_RETRY if a part of the question is left unanswered. Otherwise PASS. "
                                "Give 1-3 short, specific reasons. Score is your confidence (0-1) that the draft is fully grounded."
                            ),
                        ),
                    ],
                    VerificationResultSchema,
                    temperature=0.0,
                )
            except Exception as exc:
                logger.warning(f"Critic model review unavailable: {exc}")

        if llm_verdict is not None:
            llm_status = (llm_verdict.status or "PASS").upper()
            if llm_status not in _SEVERITY:
                llm_status = "NEEDS_RETRY"
            status = max(status, llm_status, key=_SEVERITY.get)
            reasons.extend(r for r in llm_verdict.reasons[:3] if r)
            missing.extend(llm_verdict.missing_sources[:5])
            suggested = suggested or llm_verdict.suggested_action
            score = min(rule_score, float(llm_verdict.score))
        else:
            if draft:
                reasons.append("Model review was unavailable; this verdict uses the rule-based checks only.")
            score = rule_score

        if status == "FAIL":
            score = min(score, 0.3)
        elif status == "NEEDS_RETRY":
            score = min(score, 0.7)

        return VerificationResultSchema(
            status=status,
            score=round(max(0.0, min(1.0, score)), 2),
            reasons=reasons,
            missing_sources=missing,
            suggested_action=suggested,
        )
