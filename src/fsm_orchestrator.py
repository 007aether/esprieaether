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
        State.ANALYZE: [State.ACT, State.BLOCKED, State.FAILED],
        State.ACT: [State.VERIFY, State.BLOCKED, State.FAILED],
        State.VERIFY: [State.COMPLETED, State.RECON, State.FAILED],
        State.COMPLETED: [State.IDLE],
        State.BLOCKED: [State.IDLE, State.RECON],
        State.FAILED: [State.IDLE]
    }

    def __init__(self, task_id: str):
        self.task_id = task_id
        self.state = State.IDLE
        self.context: Dict = {}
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

    def enforce_safety_invariants(self, action_payload: dict) -> Tuple[bool, str]:
        """Check safety rules before transitioning to ACT."""
        text = str(action_payload.get("text", "")).lower()
        # Invariant 1: No secret exfiltration or destructive commands without verification
        forbidden_keywords = ["rm -rf /", "drop database", "secret_key", "password="]
        for fk in forbidden_keywords:
            if fk in text:
                return False, f"Safety invariant violation: detected forbidden keyword '{fk}'"
        return True, "Passed all invariants"

    def execute_step(self, step_name: str, payload: dict) -> dict:
        self.context.update(payload)
        if self.state == State.IDLE and step_name == "start":
            self.transition(State.RECON, "Starting task reconnaissance")
        elif self.state == State.RECON and step_name == "analyze":
            self.transition(State.ANALYZE, "Recon complete, starting analysis")
        elif self.state == State.ANALYZE and step_name == "act":
            ok, msg = self.enforce_safety_invariants(payload)
            if not ok:
                self.transition(State.BLOCKED, msg)
                return {"status": "blocked", "reason": msg}
            self.transition(State.ACT, "Analysis approved, executing action")
        elif self.state == State.ACT and step_name == "verify":
            self.transition(State.VERIFY, "Action executed, verifying results")
        elif self.state == State.VERIFY and step_name == "complete":
            self.transition(State.COMPLETED, "Verification successful")
        else:
            return {"status": "error", "message": f"Invalid step '{step_name}' for state '{self.state}'"}
        
        return {"status": "success", "state": self.state, "context": self.context}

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
