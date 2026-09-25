"""
Error Recovery Manager for KIRA.
Classifies execution faults, adjusts parameters, initiates bounded retries, and selects fallback tools.
"""

import logging
from typing import Any, Dict, Optional
from backend.app.core.config import settings

logger = logging.getLogger("kira.recovery")


class FaultClassification:
    TIMEOUT = "TIMEOUT"
    PARAMETER_ERROR = "PARAMETER_ERROR"
    PERMISSION_DENIED = "PERMISSION_DENIED"
    RESOURCE_NOT_FOUND = "RESOURCE_NOT_FOUND"
    DATA_PARSE_ERROR = "DATA_PARSE_ERROR"
    TRANSIENT_NETWORK = "TRANSIENT_NETWORK"
    UNKNOWN = "UNKNOWN"


class RecoveryManager:
    @staticmethod
    def classify_error(error_message: str) -> str:
        err = error_message.lower()
        if "timed out" in err or "timeout" in err:
            return FaultClassification.TIMEOUT
        if "permission" in err or "blocked" in err or "denied" in err:
            return FaultClassification.PERMISSION_DENIED
        if "not found" in err or "no such" in err or "missing" in err:
            return FaultClassification.RESOURCE_NOT_FOUND
        if "json" in err or "schema" in err or "validation" in err:
            return FaultClassification.DATA_PARSE_ERROR
        if "connection" in err or "network" in err or "http" in err:
            return FaultClassification.TRANSIENT_NETWORK
        return FaultClassification.UNKNOWN

    @staticmethod
    def should_retry(retry_count: int, fault_type: str) -> bool:
        """Determines if a failure is recoverable and within bounded retry thresholds."""
        if retry_count >= settings.MAX_RECOVERY_RETRIES:
            logger.warning(f"Exceeded max recovery retries ({settings.MAX_RECOVERY_RETRIES}). Halting retry loop.")
            return False

        # Permissions violations are never automatically retried
        if fault_type == FaultClassification.PERMISSION_DENIED:
            return False

        return True

    @staticmethod
    def get_recovery_action(
        tool_name: str,
        fault_type: str,
        params: Dict[str, Any],
        retry_count: int,
    ) -> Dict[str, Any]:
        """Provides adjusted parameters or fallback tool options."""
        adjusted_params = dict(params)

        if fault_type == FaultClassification.TIMEOUT:
            # Shorten payload or limit records
            if "max_results" in adjusted_params:
                adjusted_params["max_results"] = max(1, adjusted_params["max_results"] // 2)
            return {
                "action": "RETRY_WITH_REDUCED_SCOPE",
                "adjusted_params": adjusted_params,
                "backoff_seconds": 1.0 * (2 ** retry_count),
            }

        elif fault_type == FaultClassification.DATA_PARSE_ERROR:
            return {
                "action": "RETRY_WITH_CLEANED_FORMAT",
                "adjusted_params": adjusted_params,
                "backoff_seconds": 0.5,
            }

        return {
            "action": "RETRY_WITH_SAME_PARAMS",
            "adjusted_params": adjusted_params,
            "backoff_seconds": 1.0,
        }
