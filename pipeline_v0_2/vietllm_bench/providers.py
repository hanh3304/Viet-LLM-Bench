"""OpenAI-compatible generation and JSON annotation clients."""

from __future__ import annotations

import json
import os
import re
import time

from .rubric import JUDGE_SCHEMA


class ProviderError(RuntimeError):
    pass


def _required_env(*names):
    for name in names:
        value = os.getenv(name, "").strip()
        if value:
            return value
    # Google Colab secrets are optional; importing in local CLI is unnecessary.
    try:
        from google.colab import userdata
        for name in names:
            try:
                value = userdata.get(name)
                if value:
                    return value
            except Exception:
                continue
    except ImportError:
        pass
    raise ProviderError(f"Missing API key: set one of {', '.join(names)}")


def _openai_client(api_key, base_url):
    try:
        from openai import OpenAI
    except ImportError as e:
        raise ProviderError("Install openai (pip install -r requirements.txt)") from e
    return OpenAI(api_key=api_key, base_url=base_url, timeout=90, max_retries=1)


def get_generator(model):
    if model == "Qwen":
        api_key = _required_env("QWEN_API_KEY", "DASHSCOPE_API_KEY")
        base = os.getenv("QWEN_BASE_URL", "https://dashscope-intl.aliyuncs.com/compatible-mode/v1")
        model_id = os.getenv("QWEN_MODEL", "qwen-plus-character")
    elif model == "DeepSeek":
        api_key = _required_env("DEEPSEEK_API_KEY")
        base = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        model_id = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
    else:
        raise ValueError("--model must be Qwen or DeepSeek")
    return _openai_client(api_key, base), model_id


def _extract_json(text):
    if not text or not text.strip():
        raise ProviderError("Empty JSON response")
    candidate = re.sub(r"\A```(?:json)?\s*|\s*```\Z", "", text.strip(), flags=re.I)
    return json.loads(candidate)


def _fatal(exc):
    return getattr(exc, "status_code", None) in (400, 401, 403, 404, 422)


def retry(operation, attempts=3):
    for attempt in range(attempts):
        try:
            return operation()
        except Exception as exc:
            if _fatal(exc) or attempt == attempts - 1:
                raise ProviderError(f"{type(exc).__name__}: {exc}") from exc
            time.sleep(min(2 ** attempt, 8))


def generate(client, model_id, prompt, temperature, max_tokens):
    """Return a real provider answer; failures never produce placeholder responses."""
    system = "Bạn là trợ lý học thuật chuẩn mực, trả lời chính xác, khách quan và tuân thủ chặt chẽ yêu cầu."

    def send():
        response = client.chat.completions.create(
            model=model_id,
            messages=[{"role": "system", "content": system},
                      {"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        if not response.choices:
            raise ProviderError("Provider returned no choices")
        first = response.choices[0]
        if first.finish_reason == "length":
            raise ProviderError("Generation was truncated by max_tokens")
        answer = first.message.content
        if not answer or not answer.strip():
            raise ProviderError("Provider returned an empty answer")
        return answer.strip()

    return retry(send)


class JudgeClient:
    def __init__(self):
        self.provider = os.getenv("JUDGE_API_FORMAT", "openai").lower()
        self.model = os.getenv("JUDGE_MODEL", "").strip()
        if not self.model:
            raise ProviderError("Set JUDGE_MODEL to the exact available provider model ID")
        if self.provider == "openai":
            key = _required_env("JUDGE_API_KEY", "THIRD_PARTY_API_KEY")
            base = os.getenv("JUDGE_BASE_URL", os.getenv("THIRD_PARTY_BASE_URL"))
            if not base:
                raise ProviderError("Set JUDGE_BASE_URL for the OpenAI-compatible judge")
            self.client = _openai_client(key, base)
        elif self.provider == "anthropic":
            try:
                import anthropic
            except ImportError as e:
                raise ProviderError("Install anthropic for JUDGE_API_FORMAT=anthropic") from e
            key = _required_env("JUDGE_API_KEY", "ANTHROPIC_API_KEY")
            self.client = anthropic.Anthropic(api_key=key,
                base_url=os.getenv("JUDGE_BASE_URL") or None,
                timeout=90, max_retries=1)
        else:
            raise ProviderError("JUDGE_API_FORMAT must be 'openai' or 'anthropic'")

    def evaluate(self, system, prompt):
        def send():
            if self.provider == "openai":
                # JSON mode also works with some OpenAI-compatible proxies that
                # do not implement tool calls. Schema is validated locally.
                res = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "system", "content": system +
                               "\nReturn only a JSON object with keys: " +
                               ", ".join(JUDGE_SCHEMA["required"])},
                              {"role": "user", "content": prompt}],
                    response_format={"type": "json_object"},
                    max_tokens=1600,
                )
                if not res.choices or res.choices[0].finish_reason == "length":
                    raise ProviderError("Judge response missing or truncated")
                return _extract_json(res.choices[0].message.content)
            # Newer Anthropic models may reject a forced tool_choice.
            # Use automatic tool selection and require a tool_use in the response.
            response = self.client.messages.create(
                model=self.model, max_tokens=1600, system=system +
                "\nUse the submit_judgement tool to submit the final structured evaluation.",
                messages=[{"role": "user", "content": prompt}],
                tools=[{"name": "submit_judgement",
                        "description": "Submit final benchmark evaluation labels.",
                        "input_schema": JUDGE_SCHEMA}],
            )
            if response.stop_reason == "max_tokens":
                raise ProviderError("Judge response truncated")
            for block in response.content:
                if block.type == "tool_use" and block.name == "submit_judgement":
                    return dict(block.input)
            raise ProviderError("Judge did not use the required structured tool")
        return retry(send)
