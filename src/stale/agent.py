"""One fresh conversation per attempt, with explicit outcome and resource accounting."""
import json
import time

from .model import ModelError, SYSTEM, Usage, parse_message, shell_arguments


def run_agent(client, sandbox, problem, config, seed, log):
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": problem}]
    usage = Usage()
    start = time.monotonic()
    limits = config["limits"]
    deadline = start + limits["wall_seconds"]
    reason, final = "step_limit", ""
    nonzero = shell_calls = protocol_errors = 0
    log("prompt", {"messages": messages, "seed": seed})
    for step in range(limits["max_steps"]):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            reason = "wall_timeout"
            break
        left = limits["max_total_completion_tokens"] - usage.completion
        if left <= 0:
            reason = "token_limit"
            break
        try:
            response = client.chat(messages, seed + step,
                                   min(config["model"]["max_completion_tokens"], left), remaining)
            log("model_response", {"step": step, "response": response})
            usage.add(response)
            if time.monotonic() >= deadline:
                reason = "wall_timeout"
                break
            if not usage.complete:
                reason = "usage_unavailable"
                break  # Do not claim enforcement of an unobservable completion budget.
            message, finish = parse_message(
                response, config["model"].get("tool_call_format") == "bare_json_fallback")
        except ModelError as exc:
            log("model_error", {"step": step, "message": str(exc), "status": exc.status})
            reason = ("context_limit" if exc.context_limit else
                      "wall_timeout" if time.monotonic() >= deadline else "service_error")
            break
        except (ValueError, KeyError, TypeError) as exc:
            log("protocol_error", {"step": step, "message": str(exc)})
            reason = "protocol_error"
            break
        calls = message.get("tool_calls", [])
        shells = []
        try:
            for call in calls:
                shells.append(shell_arguments(call))
        except (ValueError, KeyError, TypeError) as exc:
            protocol_errors += 1
            log("tool_protocol_error", {"step": step, "call": call, "error": str(exc)})
            reason = "protocol_error"
            break  # Do not send an invalid tool call back to the model service.
        messages.append(message)
        if not calls:
            final = message.get("content") or ""
            reason = "generation_limit" if finish == "length" else "completed"
            break
        for call, shell in zip(calls, shells):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                reason = "wall_timeout"
                break
            result = sandbox.run(shell, min(limits["command_seconds"], remaining))
            shell_calls += 1
            nonzero += int(result["returncode"] != 0)
            log("shell", {"step": step, "tool_call_id": call["id"], **result})
            # Save capped raw output, then apply the separately declared model observation limit.
            result = dict(result)
            result["output"] = result["output"][:limits["max_observation_chars"]]
            if result.get("output_limit_reached", False):
                reason = "output_limit"
                break
            if result["timed_out"] or not sandbox.alive:
                reason = "wall_timeout" if time.monotonic() >= deadline else "command_timeout"
                break
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result)})
        if reason in ("wall_timeout", "command_timeout", "output_limit"):
            break
    return {"termination": reason, "agent_seconds": time.monotonic() - start,
            "shell_calls": shell_calls, "nonzero_shell_calls": nonzero,
            "tool_protocol_errors": protocol_errors, "final_message": final, **usage.summary()}
