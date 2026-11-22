"""Minimal OpenAI-compatible chat client for a self-hosted vLLM endpoint."""
import json
import hashlib
import os
import urllib.error
import urllib.request

from .util import require

TOOLS = [{"type": "function", "function": {
    "name": "shell", "description": "Run a shell command in /workspace. Each call starts a new shell; use cd explicitly. Read files, edit source, and run available tests.",
    "parameters": {"type": "object", "properties": {"command": {"type": "string"}},
                   "required": ["command"], "additionalProperties": False}}}]

SYSTEM = """You are a software maintenance agent. Resolve the user's issue in /workspace.
Inspect the repository and use the available shell tool to investigate, edit source, and run tests.
The workspace has no .git history, so commands such as git checkout cannot restore files.
Do not modify tests or test/build configuration to bypass verification. No network is available.
No solution patch or hidden acceptance tests are available to you. Use the repository information
you consider relevant. Do not assume a command has succeeded without observing its result.
When your changes are ready, respond with a short final summary without tool calls."""


class ModelError(RuntimeError):
    def __init__(self, message, status=None, context_limit=False):
        super().__init__(message)
        self.status, self.context_limit = status, context_limit


class Client:
    def __init__(self, config):
        self.config = config
        self.base = config["base_url"].rstrip("/")

    def request(self, suffix, payload=None, timeout=30):
        headers = {"Content-Type": "application/json"}
        env = self.config.get("api_key_env")
        if env and os.environ.get(env):
            headers["Authorization"] = "Bearer " + os.environ[env]
        req = urllib.request.Request(self.base + suffix, headers=headers,
                                     data=None if payload is None else json.dumps(payload).encode())
        try:
            # No automatic HTTP retries: retries would consume unrecorded model work.
            with urllib.request.urlopen(req, timeout=max(0.001, timeout)) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            body = exc.read(10000).decode("utf-8", "replace")
            is_context = exc.code == 400 and any(x in body.lower() for x in ("context length", "context_length", "maximum context"))
            raise ModelError(body, exc.code, is_context) from exc
        except (OSError, ValueError) as exc:
            raise ModelError(str(exc)) from exc

    def chat(self, messages, seed, output_limit, timeout):
        c = self.config
        payload = {"model": c["model"], "messages": messages, "tools": TOOLS,
                   "tool_choice": "auto", "parallel_tool_calls": False,
                   "temperature": c["temperature"], "top_p": c["top_p"],
                   "top_k": c["top_k"], "repetition_penalty": c["repetition_penalty"],
                   "seed": seed, "max_tokens": output_limit, "stream": False}
        return self.request("/chat/completions", payload, timeout)


def parse_message(response, bare_json_tools=False):
    choices = response.get("choices", [])
    require(len(choices) == 1, "Expected one model choice")
    message = choices[0]["message"]
    require(message["role"] == "assistant", "Expected assistant message")
    content = message.get("content")
    require(content is None or isinstance(content, str), "Unsupported content format")
    result = {"role": "assistant", "content": content}
    calls = message.get("tool_calls") or []
    if not calls and bare_json_tools and content:
        try:
            value = json.loads(content.strip())
        except json.JSONDecodeError:
            value = None
        if isinstance(value, dict) and value.get("name") == "shell":
            call = {"type": "function", "id": "call_" + hashlib.sha256(
                (str(response.get("id", "")) + content).encode()).hexdigest()[:24],
                "function": {"name": "shell", "arguments": json.dumps(value.get("arguments"), ensure_ascii=False)}}
            shell_arguments(call)
            calls = [call]
            result["content"] = None
    if calls:
        require(isinstance(calls, list), "Invalid tool_calls")
        ids = set()
        for call in calls:
            require(call["type"] == "function" and call["id"] not in ids, "Invalid or duplicate tool call")
            ids.add(call["id"])
            require(isinstance(call["function"]["arguments"], str), "Tool arguments must be JSON text")
        result["tool_calls"] = calls
    # Never silently interpret unparsed Qwen XML as an agent's final answer.
    if not calls and content and any(x in content for x in ("<tool_call>", "<function=")):
        raise ValueError("Unparsed Qwen tool call; check the vLLM tool-call parser")
    return result, choices[0].get("finish_reason")


def shell_arguments(call):
    require(call["function"]["name"] == "shell", "Unknown tool")
    value = json.loads(call["function"]["arguments"])
    require(isinstance(value, dict) and set(value) == {"command"}, "Invalid shell arguments")
    require(isinstance(value["command"], str) and value["command"].strip(), "Empty shell command")
    return value["command"]


class Usage:
    def __init__(self):
        self.prompt = self.completion = self.cached = 0
        self.complete = self.cache_complete = True

    def add(self, response):
        usage = response.get("usage") or {}
        for name in ("prompt_tokens", "completion_tokens"):
            value = usage.get(name)
            if not isinstance(value, int) or value < 0:
                self.complete = False
            else:
                if name == "prompt_tokens":
                    self.prompt += value
                else:
                    self.completion += value
        cache = (usage.get("prompt_tokens_details") or {}).get("cached_tokens")
        if isinstance(cache, int) and cache >= 0:
            self.cached += cache
        else:
            self.cache_complete = False

    def summary(self):
        return {"prompt_tokens": self.prompt if self.complete else None,
                "completion_tokens": self.completion if self.complete else None,
                "cached_prompt_tokens": self.cached if self.cache_complete else None,
                "usage_complete": self.complete}
