#!/usr/bin/env python3
"""
fsm_orchestrator.py — Deterministic State-Action Protocol (SAP) & Safety Invariants

WHAT: Replaces unstructured LLM execution chains with a rigorous Finite State Machine (FSM)
enforced by PolicyGate and state safety checks.
STATES: IDLE -> RECON -> ANALYZE -> ACT -> VERIFY -> COMPLETED (or FAILED/BLOCKED)
"""

import json
import logging
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    from policy_gate import decide as policy_decide, AuthorityMode
except Exception:  # pragma: no cover - policy gate optional at import time
    policy_decide = None
    AuthorityMode = None

logger = logging.getLogger("fsm_orchestrator")
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")

class State(str, Enum):
    IDLE = "IDLE"
    RECON = "RECON"
    ANALYZE = "ANALYZE"
    ACT = "ACT"
    VERIFY = "VERIFY"
    COMPLETED = "COMPLETED"
    BLOCKED = "BLOCKED"
    FAILED = "FAILED"

class FSMOrchestrator:
    VALID_TRANSITIONS = {
        State.IDLE: [State.RECON, State.FAILED],
        State.RECON: [State.ANALYZE, State.BLOCKED, State.FAILED],
        State.ANALYZE: [State.ACT, State.VERIFY, State.BLOCKED, State.FAILED],
        State.ACT: [State.VERIFY, State.BLOCKED, State.FAILED],
        State.VERIFY: [State.COMPLETED, State.RECON, State.FAILED],
        State.COMPLETED: [State.IDLE],
        State.BLOCKED: [State.IDLE, State.RECON],
        State.FAILED: [State.IDLE]
    }

    def __init__(self, task_id: str, cache=None, mode=None, use_policy: bool = True):
        self.task_id = task_id
        self.state = State.IDLE
        self.context: Dict = {}
        self.cache = cache
        self.mode = mode
        self.use_policy = use_policy
        self.history: List[Tuple[str, str, str]] = [] # (from_state, to_state, reason)

    def transition(self, target_state: State, reason: str = "") -> bool:
        allowed = self.VALID_TRANSITIONS.get(self.state, [])
        if target_state in allowed:
            old_state = self.state
            self.state = target_state
            self.history.append((old_state, target_state, reason))
            logger.info(f"[FSM:{self.task_id}] {old_state} -> {target_state} | Reason: {reason}")
            return True
        else:
            logger.error(f"[FSM:{self.task_id}] INVALID TRANSITION {self.state} -> {target_state}")
            return False

    def cache_lookup(self, query: str):
        if self.cache is None:
            return None
        res = self.cache.get(query)
        if res.get("hit"):
            self.context["cache_hit"] = True
            self.context["cached_response"] = res["response"]
            self.context["cache_score"] = res["score"]
        else:
            self.context["cache_hit"] = False
        return res

    def cache_store(self, query: str, response: str):
        if self.cache is None:
            return
        self.cache.set(query, response)

    def enforce_safety_invariants(self, action_payload: dict) -> Tuple[bool, str]:
        """Check safety rules before transitioning to ACT.
        Uses FSM keyword invariants + policy_gate.decide when configured."""
        text = str(action_payload.get("text", "")).lower()
        forbidden_keywords = ["rm -rf /", "drop database", "secret_key", "password="]
        for fk in forbidden_keywords:
            if fk in text:
                return False, f"Safety invariant violation: detected forbidden keyword '{fk}'"

        if self.use_policy and policy_decide is not None:
            mode = self.mode
            if mode is None:
                from policy_gate import AuthorityMode as _AM
                mode = _AM.FULL_LOCAL
            host = action_payload.get("host")
            path = action_payload.get("path")
            action = str(action_payload.get("action", "run"))
            d = policy_decide(action, host=host, path=path, mode=mode, internet=False)
            if not d.allowed:
                return False, f"PolicyGate blocked: {d.reason} ({d.action})"
        return True, "Passed all invariants"

    def execute_step(self, step_name: str, payload: dict) -> dict:
        self.context.update(payload)

        # Layer3 integration: before doing expensive work in RECON, consult cache.
        if step_name in ("start", "analyze"):
            q = payload.get("query")
            if q:
                self.cache_lookup(q)

        if self.state == State.IDLE and step_name == "start":
            self.transition(State.RECON, "Starting task reconnaissance")
        elif self.state == State.RECON and step_name == "analyze":
            self.transition(State.ANALYZE, "Recon complete, starting analysis")
        elif self.state == State.ANALYZE and step_name == "act":
            # Payload may carry cache metadata for this step
            if payload.get("query"):
                self.cache_lookup(payload["query"])
            if self.context.get("cache_hit"):
                self.transition(State.VERIFY, "Cache hit — skipped execution")
                self.context["cached_response"] = self.context.get("cached_response")
                return {"status": "success", "state": self.state, "cache_hit": True, "context": self.context}
            ok, msg = self.enforce_safety_invariants(payload)
            if not ok:
                self.transition(State.BLOCKED, msg)
                return {"status": "blocked", "reason": msg}
            self.transition(State.ACT, "Analysis approved, executing action")
        elif self.state == State.ACT and step_name == "verify":
            self.transition(State.VERIFY, "Action executed, verifying results")
        elif self.state == State.VERIFY and step_name == "complete":
            # Store for future reuse if query + result provided
            q = payload.get("query") or self.context.get("query")
            r = payload.get("result") or self.context.get("result")
            if q and r and not self.context.get("cache_hit"):
                self.cache_store(q, str(r))
            self.transition(State.COMPLETED, "Verification successful")
        else:
            return {"status": "error", "message": f"Invalid step '{step_name}' for state '{self.state}'"}
        
        return {"status": "success", "state": self.state, "context": self.context}

    def run_query(self, query: str, executor) -> dict:
        """End-to-end Layer2+3 pipeline: RECON (cache) → ANALYZE → ACT (policy) → VERIFY → COMPLETED.
        executor: callable(query) -> result string. Skipped on cache hit."""
        self.execute_step("start", {"query": query})
        self.execute_step("analyze", {"query": query})

        # Cache hit path: skip execution, go straight to verification
        if self.cache and self.context.get("cache_hit"):
            self.transition(State.VERIFY, "Cache hit — skipped execution")
            self.transition(State.COMPLETED, "Cache hit complete")
            res = self.cache.get(query)
            return {
                "status": "cached",
                "state": self.state,
                "response": res["response"],
                "score": res["score"],
                "history": self.history,
            }

        # Execution path: ACT → VERIFY → COMPLETED
        step = self.execute_step("act", {"query": query, "text": query, "action": "run"})
        if step.get("status") == "blocked":
            return step

        result = executor(query) if callable(executor) else executor
        self.cache_store(query, str(result))

        self.execute_step("verify", {"result": result})
        self.execute_step("complete", {"result": result})

        return {
            "status": "success",
            "state": self.state,
            "result": result,
            "history": self.history,
        }

if __name__ == "__main__":
    fsm = FSMOrchestrator("test-task-1")
    print("Initial:", fsm.state)
    fsm.execute_step("start", {"target": "github_sync"})
    fsm.execute_step("analyze", {"data": "analyzed repo"})
    fsm.execute_step("act", {"text": "git push origin main"})
    fsm.execute_step("verify", {"status": "ok"})
    fsm.execute_step("complete", {})
    print("Final State:", fsm.state)
    print("History:", fsm.history)
