"""
Agent Orchestrator for KIRA.
Coordinates the end-to-end execution loop: Intent -> Plan -> Tool Select -> Execute -> Verify -> Synthesize -> Deliver.
"""

import asyncio
import logging
import time
from typing import Dict, Any, Optional

from backend.app.core.config import settings
from backend.app.database.session import AsyncSessionLocal
from backend.app.llm.base import LLMProvider
from backend.app.llm.factory import get_llm_provider
from backend.app.models.enums import (
    TaskStatus,
    StepStatus,
    EventType,
    ActionRiskLevel,
    ApprovalStatus,
    ToolCategory,
)
from backend.app.models.tool import Approval
from backend.app.models.schemas import (
    PlanSchema,
    VerificationResultSchema,
    FinalResponseSchema,
    SourceSchema,
)
from backend.app.services.task_service import TaskService
from backend.app.agents.intent_analyzer import IntentAnalyzer
from backend.app.agents.planner import PlannerEngine
from backend.app.agents.critic import CriticAgent
from backend.app.agents.prompts.writer.prompts import WRITER_SYSTEM_PROMPT
from backend.app.llm.base import LLMMessage
from backend.app.services.recovery_manager import RecoveryManager, FaultClassification
from backend.app.tools.registry import tool_registry
from pydantic import BaseModel, Field
import json
import re


class DraftAnswerSchema(BaseModel):
    answer: str = Field(..., description="2-4 sentence direct answer to the objective, using only facts from the observations")
    key_findings: list[str] = Field(default_factory=list, description="3-5 specific findings, each grounded in the observations")
    insufficient_evidence: bool = Field(default=False, description="True if the observations cannot answer the objective")


_FILE_RE = re.compile(r"[\w\-.]+\.(?:csv|json|xlsx|txt|md|pdf|docx)", re.IGNORECASE)

logger = logging.getLogger("kira.orchestrator")


class AgentOrchestrator:
    def __init__(self, llm_provider: Optional[LLMProvider] = None):
        self.llm = llm_provider or get_llm_provider()
        self.intent_analyzer = IntentAnalyzer(self.llm)
        self.planner = PlannerEngine(self.llm)
        self.critic = CriticAgent(self.llm)

    async def execute_task(self, task_id: str) -> None:
        """
        Main asynchronous execution loop for a task.
        Transitions task state through explicit states:
        PENDING -> PLANNING -> EXECUTING -> VERIFYING -> COMPLETED / FAILED.
        """
        logger.info(f"Orchestrator starting execution for task: {task_id}")
        start_time = time.time()

        async with AsyncSessionLocal() as db:
            task = await TaskService.get_task(db, task_id)
            if not task:
                logger.error(f"Task {task_id} not found in database.")
                return

            if task.status == TaskStatus.CANCELLED:
                logger.info(f"Task {task_id} was cancelled before execution started.")
                return

            try:
                # -------------------------------------------------------------
                # 1. UNDERSTAND & INTENT ANALYSIS
                # -------------------------------------------------------------
                task.status = TaskStatus.PLANNING
                await TaskService.add_event(
                    db,
                    task_id,
                    EventType.STEP_STARTED,
                    "Analyzing objective intent and parameters...",
                )

                intent = await self.intent_analyzer.analyze(task.goal)

                # -------------------------------------------------------------
                # 2. PLAN DECOMPOSITION
                # -------------------------------------------------------------
                preferred_tools = self._preferred_tools(task)
                plan: PlanSchema = await self.planner.create_plan(task.goal, intent, preferred_tools=preferred_tools)
                await TaskService.set_task_plan(db, task_id, plan)

                # -------------------------------------------------------------
                # 3. EXECUTE STEPS LOOP
                # -------------------------------------------------------------
                task.status = TaskStatus.EXECUTING
                task.current_step = 1
                await db.commit()

                observations = []
                all_sources: list[Dict[str, Any]] = []
                for step_idx, step_schema in enumerate(plan.steps, start=1):
                    # Check for cancellation between steps
                    await db.refresh(task)
                    if task.status == TaskStatus.CANCELLED:
                        logger.info(f"Task {task_id} cancelled during step {step_idx}.")
                        return

                    task.current_step = step_idx
                    await db.commit()

                    await TaskService.add_event(
                        db,
                        task_id,
                        EventType.TOOL_SELECTED,
                        f"Step {step_idx}/{len(plan.steps)}: Selected tool '{step_schema.tool}'",
                        payload={"step_id": step_schema.id, "tool": step_schema.tool},
                    )

                    await TaskService.add_event(
                        db,
                        task_id,
                        EventType.TOOL_STARTED,
                        f"Executing: {step_schema.description}",
                        payload={"tool": step_schema.tool},
                    )

                    # ---------------------------------------------------------
                    # HUMAN-IN-THE-LOOP APPROVAL GATEWAY
                    # ---------------------------------------------------------
                    tool_obj = tool_registry.get(step_schema.tool)
                    is_action_protected = tool_obj and tool_obj.risk_level in (
                        ActionRiskLevel.EXTERNAL_ACTION,
                        ActionRiskLevel.WRITE,
                        ActionRiskLevel.DESTRUCTIVE,
                    )

                    if task.requires_approval and is_action_protected:
                        approval = Approval(
                            task_id=task_id,
                            action_type=f"EXECUTE_{step_schema.tool.upper()}",
                            risk_level=tool_obj.risk_level,
                            description=f"Approval requested to run tool '{step_schema.tool}': {step_schema.description}",
                            tool_name=step_schema.tool,
                            payload={"step_id": step_schema.id, "goal": task.goal},
                            status=ApprovalStatus.PENDING,
                        )
                        db.add(approval)
                        task.status = TaskStatus.WAITING_FOR_APPROVAL
                        await db.commit()

                        await TaskService.add_event(
                            db,
                            task_id,
                            EventType.APPROVAL_REQUIRED,
                            f"Action '{step_schema.tool}' requires human approval before execution",
                            payload={"approval_id": approval.id, "tool": step_schema.tool, "risk": tool_obj.risk_level.value},
                        )

                        # Non-blocking poll for user approval resolution in UI
                        approval_granted = False
                        poll_elapsed = 0.0
                        while poll_elapsed < 180.0:
                            await asyncio.sleep(1.0)
                            poll_elapsed += 1.0
                            await db.refresh(approval)
                            await db.refresh(task)
                            if task.status == TaskStatus.CANCELLED:
                                logger.info(f"Task {task_id} was cancelled while awaiting approval.")
                                return
                            if approval.status == ApprovalStatus.APPROVED:
                                approval_granted = True
                                break
                            elif approval.status == ApprovalStatus.REJECTED:
                                break

                        if not approval_granted:
                            task.status = TaskStatus.FAILED
                            task.error_summary = f"Action cancelled: Human approval rejected or timed out for {step_schema.tool}."
                            await TaskService.add_event(
                                db,
                                task_id,
                                EventType.APPROVAL_REJECTED,
                                f"Human approval rejected for '{step_schema.tool}'. Halting step.",
                                payload={"reason": approval.rejection_reason or "Approval timed out"},
                            )
                            await db.commit()
                            return

                        task.status = TaskStatus.EXECUTING
                        await db.commit()

                    step_start = time.time()
                    # Execute tool or simulated step runner
                    tool_output, tool_sources = await self._run_step_tool(
                        task_id=task_id,
                        step_tool=step_schema.tool,
                        step_desc=step_schema.description,
                        goal=task.goal,
                        observations=observations,
                        db=db,
                    )
                    step_duration = time.time() - step_start

                    # Record observation
                    observations.append({
                        "step": step_idx,
                        "tool": step_schema.tool,
                        "description": step_schema.description,
                        "output": tool_output,
                    })

                    step_failed = isinstance(tool_output, dict) and tool_output.get("status") == "failed"

                    # Update step status in database
                    if task.steps and step_idx <= len(task.steps):
                        db_step = task.steps[step_idx - 1]
                        await TaskService.update_step_status(
                            db,
                            db_step.id,
                            StepStatus.FAILED if step_failed else StepStatus.COMPLETED,
                            output_data={"result": tool_output},
                            execution_time=step_duration,
                        )

                    # Persist any extracted sources
                    for src in tool_sources:
                        await TaskService.add_source(db, task_id, src)
                        all_sources.append(src)

                    if step_failed:
                        await TaskService.add_event(
                            db,
                            task_id,
                            EventType.TOOL_FAILED,
                            f"Step {step_idx} failed: {str(tool_output.get('error'))[:160]}",
                            payload={"tool": step_schema.tool, "error": tool_output.get("error")},
                        )
                    else:
                        await TaskService.add_event(
                            db,
                            task_id,
                            EventType.TOOL_COMPLETED,
                            f"Step {step_idx} completed: {step_schema.tool}",
                            payload={"execution_time": step_duration, "sources": len(tool_sources)},
                        )

                # If every step failed there is nothing to report: fail honestly.
                failed_obs = [o for o in observations if isinstance(o["output"], dict) and o["output"].get("status") == "failed"]
                if observations and len(failed_obs) == len(observations):
                    task.status = TaskStatus.FAILED
                    task.error_summary = "Every step failed:\n" + "\n".join(
                        f"- {o['tool']}: {o['output'].get('error')}" for o in failed_obs
                    )
                    await TaskService.add_event(
                        db, task_id, EventType.TASK_FAILED, "All tool steps failed; no answer was produced.",
                        payload={"errors": [o["output"].get("error") for o in failed_obs]},
                    )
                    await db.commit()
                    return

                # -------------------------------------------------------------
                # 4. DRAFT ANSWER (WRITER) -> VERIFY (CRITIC) -> REVISE ONCE
                # -------------------------------------------------------------
                task.status = TaskStatus.VERIFYING
                await TaskService.add_event(
                    db, task_id, EventType.STEP_STARTED, "Writing a draft answer from the tool results...",
                )
                draft = await self._draft_answer(task.goal, observations, all_sources, direct=plan.is_direct)

                if plan.is_direct:
                    # General-knowledge question: no tool evidence exists, so say so instead of scoring it.
                    verification = VerificationResultSchema(
                        status="UNVERIFIED",
                        score=0.0,
                        reasons=[
                            "Answered from the language model's general knowledge.",
                            "No tools ran, so there is no evidence to check this answer against.",
                        ],
                    )
                else:
                    await TaskService.add_event(
                        db,
                        task_id,
                        EventType.VERIFICATION_STARTED,
                        "Critic checking the draft against the tool output...",
                    )
                    verification = await self.critic.verify(task.goal, observations, all_sources, draft.model_dump())

                if verification.status == "NEEDS_RETRY" and not failed_obs:
                    await TaskService.add_event(
                        db,
                        task_id,
                        EventType.RETRY_STARTED,
                        "Critic flagged issues; revising the answer once.",
                        payload={"reasons": verification.reasons, "missing": verification.missing_sources},
                    )
                    revised = await self._draft_answer(task.goal, observations, all_sources, feedback=verification)
                    revised_check = await self.critic.verify(task.goal, observations, all_sources, revised.model_dump())
                    if revised_check.score >= verification.score:
                        draft, verification = revised, revised_check

                task.verification_result = verification.model_dump()
                await TaskService.add_event(
                    db,
                    task_id,
                    EventType.VERIFICATION_COMPLETED,
                    f"Verification {verification.status} (score: {verification.score})",
                    payload=verification.model_dump(),
                )

                # -------------------------------------------------------------
                # 5. DELIVER
                # -------------------------------------------------------------
                final_res = FinalResponseSchema(
                    answer=draft.answer,
                    key_findings=draft.key_findings,
                    evidence=[
                        SourceSchema(**{k: v for k, v in src.items() if k in SourceSchema.model_fields})
                        for src in all_sources[:20]
                    ],
                    artifacts=[],
                    execution_summary={
                        "steps_completed": len(observations) - len(failed_obs),
                        "steps_failed": len(failed_obs),
                        "verification_status": verification.status,
                        "verification_score": verification.score,
                    },
                    insufficient_evidence=draft.insufficient_evidence or verification.status == "FAIL",
                )
                task.final_response = final_res.model_dump()
                task.status = TaskStatus.COMPLETED

                total_duration = time.time() - start_time
                await TaskService.add_event(
                    db,
                    task_id,
                    EventType.TASK_COMPLETED,
                    f"Task execution completed in {total_duration:.1f}s",
                    payload={"duration_seconds": total_duration, "steps": len(plan.steps)},
                )
                await db.commit()
                logger.info(f"Task {task_id} successfully completed in {total_duration:.2f}s")

            except Exception as exc:
                logger.error(f"Error executing task {task_id}: {exc}", exc_info=True)
                task.status = TaskStatus.FAILED
                task.error_summary = str(exc)
                await TaskService.add_event(
                    db,
                    task_id,
                    EventType.TASK_FAILED,
                    f"Execution failed: {str(exc)[:150]}",
                    payload={"error": str(exc)},
                )
                await db.commit()

    @staticmethod
    def _preferred_tools(task) -> list[str]:
        """Tools the user picked when creating the task (recorded on the TASK_CREATED event)."""
        for ev in task.events or []:
            if ev.event_type == EventType.TASK_CREATED and isinstance(ev.payload, dict):
                tools = ev.payload.get("preferred_tools") or []
                return [t for t in tools if tool_registry.get(t)]
        return []

    async def _run_step_tool(
        self,
        task_id: str,
        step_tool: str,
        step_desc: str,
        goal: str,
        observations: Optional[list[Dict[str, Any]]] = None,
        db=None,
    ) -> tuple[Dict[str, Any], list[Dict[str, Any]]]:
        """
        Executes a step tool using the central Tool Registry if registered.
        """
        import re
        registered = tool_registry.get(step_tool)
        if registered:
            named_file = _FILE_RE.search(goal)
            params: Dict[str, Any] = {
                "query": goal,
                "file_path": named_file.group(0).strip() if named_file else "",
                "code": None,
                "repo_url": goal,
            }
            if step_tool == "email_tool":
                email_match = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", goal)
                to_addr = email_match.group(0) if email_match else "executive-team@company.internal"
                clean_goal = goal.replace("send email to", "").replace("send email", "").strip()
                subject = f"KIRA Briefing: {clean_goal[:45]}"
                body_parts = [f"KIRA Automated Task Execution Briefing\nObjective: {goal}\n"]
                if observations:
                    body_parts.append("\nSummary of Executed Evidence:")
                    for obs in observations:
                        body_parts.append(f"- Step {obs['step']} ({obs['tool']}): {str(obs['output'])[:120]}...")
                else:
                    body_parts.append(f"Completed analysis and task dispatch for: {goal}")
                params = {
                    "to_email": to_addr,
                    "subject": subject,
                    "body": "\n".join(body_parts),
                    "send_mode": "auto",
                }
            elif step_tool == "web_search":
                # Search for this step's sub-question, not the whole multi-part goal.
                generic = not step_desc or step_desc.startswith(("Execute ", "Run "))
                params["query"] = goal if generic else step_desc
                params["context_query"] = goal
            elif step_tool == "system_terminal":
                cmd = None
                cmd_match = re.search(r"[`'\"]([^`'\"]+)[\"']", goal)
                if cmd_match and len(cmd_match.group(1).strip()) > 2:
                    cmd = cmd_match.group(1).strip()
                elif "create folder" in goal.lower() or "mkdir" in goal.lower():
                    cmd = "New-Item -ItemType Directory -Force -Path 'kira_workspace_output'; Get-Item 'kira_workspace_output' | Select-Object FullName, CreationTime"
                elif "system" in goal.lower() or "specs" in goal.lower() or "info" in goal.lower():
                    cmd = "Get-ComputerInfo | Select-Object OsName, OsVersion, CsProcessors, CsTotalPhysicalMemory | Format-List"
                elif "files" in goal.lower() or "list" in goal.lower() or "dir" in goal.lower() or "desktop" in goal.lower():
                    cmd = "Get-ChildItem -Path . | Select-Object -First 10 Name, Length, LastWriteTime | Format-Table"
                else:
                    cmd = "Get-Date -Format 'yyyy-MM-dd HH:mm:ss K'; Write-Output 'KIRA System Terminal Host: Active'"
                params = {
                    "command": cmd,
                    "shell": "powershell",
                }
            elif step_tool == "report_generator":
                findings = [
                    f"Observation from {obs['tool']}: {str(obs['output'])[:100]}"
                    for obs in (observations or [])
                ]
                params = {
                    "title": f"KIRA Task Report: {goal[:50]}",
                    "executive_summary": f"Autonomous execution completed for objective: {goal}",
                    "key_findings": findings if findings else None,
                }

            return await self._execute_with_recovery(task_id, step_tool, params, db)

        return {"status": "failed", "error": f"Tool '{step_tool}' is not registered."}, []

    async def _execute_with_recovery(
        self,
        task_id: str,
        tool_name: str,
        params: Dict[str, Any],
        db=None,
    ) -> tuple[Dict[str, Any], list[Dict[str, Any]]]:
        """Runs a tool, retrying a recoverable failure once via the Recovery Manager. Never invents output."""
        attempt = 0
        last_error = "unknown error"
        while True:
            res = await tool_registry.execute_tool(tool_name, task_id, params)
            if res.status == "success":
                out = res.output if isinstance(res.output, dict) else {"output": res.output}
                return out, res.evidence_extracted or []

            last_error = res.error or "Tool returned no result"
            fault = RecoveryManager.classify_error(last_error)
            retryable = fault not in (FaultClassification.RESOURCE_NOT_FOUND, FaultClassification.PERMISSION_DENIED)
            if attempt >= 1 or not retryable or not RecoveryManager.should_retry(attempt, fault):
                break
            action = RecoveryManager.get_recovery_action(tool_name, fault, params, attempt)
            attempt += 1
            if db is not None:
                await TaskService.add_event(
                    db,
                    task_id,
                    EventType.RETRY_STARTED,
                    f"{tool_name} failed ({fault.lower()}); retrying.",
                    payload={"error": last_error, "attempt": attempt, "action": action.get("action")},
                )
            await asyncio.sleep(min(float(action.get("backoff_seconds", 1.0)), 2.0))
            params = action.get("adjusted_params", params)

        return {"status": "failed", "error": last_error, "attempts": attempt + 1}, []

    async def _draft_answer(
        self,
        goal: str,
        observations: list[Dict[str, Any]],
        sources: list[Dict[str, Any]],
        feedback: Optional[VerificationResultSchema] = None,
        direct: bool = False,
    ) -> DraftAnswerSchema:
        """Asks the language model to answer the goal using only the tool observations."""
        if direct:
            try:
                draft = await self.llm.structured_generate(
                    [
                        LLMMessage(role="system", content=WRITER_SYSTEM_PROMPT),
                        LLMMessage(
                            role="user",
                            content=(
                                f"Question: {goal}\n\nAnswer briefly from general knowledge. "
                                "No tools were used, so do not cite sources. Leave key_findings empty unless useful."
                            ),
                        ),
                    ],
                    DraftAnswerSchema,
                    temperature=0.1,
                )
                if draft.answer.strip():
                    return draft
            except Exception as exc:
                logger.warning(f"Direct answer via LLM failed: {exc}")
            return DraftAnswerSchema(
                answer="The language model was unavailable, so this question could not be answered.",
                insufficient_evidence=True,
            )

        evidence_lines = [f"[{i + 1}] {src.get('title')}: {src.get('snippet')}" for i, src in enumerate(sources[:15])]
        obs_json = json.dumps(
            [{"step": o["step"], "tool": o["tool"], "output": o["output"]} for o in observations], default=str
        )[:9000]
        prompt = (
            f"Objective: {goal}\n\n"
            f"Tool observations (JSON, truncated):\n{obs_json}\n\n"
            "Source snippets:\n" + ("\n".join(evidence_lines) or "(none)") + "\n\n"
            "Write the answer for the user. Use only facts and numbers that appear above and copy numbers exactly. "
            "If the data is bundled sample data or a fictional sample document, say so. "
            "If a step failed, say what is missing. "
            "If the observations cannot answer the objective, set insufficient_evidence to true."
        )
        if feedback is not None:
            prompt += (
                "\n\nA reviewer rejected the previous draft for these reasons:\n- "
                + "\n- ".join(list(feedback.reasons) + list(feedback.missing_sources))
                + "\nFix these problems."
            )
        try:
            draft = await self.llm.structured_generate(
                [LLMMessage(role="system", content=WRITER_SYSTEM_PROMPT), LLMMessage(role="user", content=prompt)],
                DraftAnswerSchema,
                temperature=0.1,
            )
            if draft.answer.strip():
                return draft
        except Exception as exc:
            logger.warning(f"Answer drafting via LLM failed, using extractive summary: {exc}")

        # Extractive fallback: quote the evidence directly rather than inventing prose.
        failed = [o for o in observations if isinstance(o["output"], dict) and o["output"].get("status") == "failed"]
        findings = [f"{src.get('title')}: {src.get('snippet')}" for src in sources[:5]]
        findings += [f"Step {o['step']} ({o['tool']}) failed: {o['output'].get('error')}" for o in failed]
        return DraftAnswerSchema(
            answer=(
                "The language model was unavailable, so these are the tool results exactly as recorded."
                if sources
                else "The tools ran but returned no evidence that answers this objective."
            ),
            key_findings=findings,
            insufficient_evidence=not sources,
        )
