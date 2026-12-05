import importlib.util
import io
import json
import sys
import types
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def lambda_module(monkeypatch):
    boto3 = types.ModuleType("boto3")
    boto3.client = lambda *args, **kwargs: None

    botocore = types.ModuleType("botocore")
    botocore.__path__ = []
    config = types.ModuleType("botocore.config")

    class FakeConfig:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

    config.Config = FakeConfig
    exceptions = types.ModuleType("botocore.exceptions")

    class FakeClientError(Exception):
        pass

    exceptions.ClientError = FakeClientError
    monkeypatch.setitem(sys.modules, "boto3", boto3)
    monkeypatch.setitem(sys.modules, "botocore", botocore)
    monkeypatch.setitem(sys.modules, "botocore.config", config)
    monkeypatch.setitem(sys.modules, "botocore.exceptions", exceptions)

    module_name = "simplechat_lambda_under_test"
    module_path = Path(__file__).parents[1] / "simplechat" / "lambda" / "index.py"
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, module_name, module)
    spec.loader.exec_module(module)
    return module


def test_gemini_api_key_is_loaded_from_secrets_manager_and_cached(
    lambda_module, monkeypatch
):
    calls = []

    class SecretsManager:
        def get_secret_value(self, **kwargs):
            calls.append(kwargs)
            return {"SecretString": "test-key"}

    monkeypatch.setattr(
        lambda_module, "GEMINI_API_KEY_SECRET_ARN", "arn:aws:secretsmanager:secret"
    )
    monkeypatch.setattr(
        lambda_module.boto3, "client", lambda service: SecretsManager()
    )

    assert lambda_module.get_gemini_api_key() == "test-key"
    assert lambda_module.get_gemini_api_key() == "test-key"
    assert calls == [{"SecretId": "arn:aws:secretsmanager:secret"}]


def test_invoke_gemini_maps_history_and_sends_system_instruction(
    lambda_module, monkeypatch, capsys
):
    requests = []
    response_body = {
        "candidates": [{"content": {"parts": [{"text": "回答"}]}}]
    }

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps(response_body).encode("utf-8")

    def fake_urlopen(request, timeout):
        requests.append((request, timeout))
        return Response()

    monkeypatch.setattr(lambda_module, "MODEL_ID", "gemini-test-model")
    monkeypatch.setattr(lambda_module, "get_gemini_api_key", lambda: "test-key")
    monkeypatch.setattr(lambda_module.urllib.request, "urlopen", fake_urlopen)

    result = lambda_module.invoke_gemini([
        {"role": "user", "content": "最初の質問"},
        {"role": "assistant", "content": "前の回答"},
        {"role": "user", "content": "続きの質問"},
    ])

    request, timeout = requests[0]
    payload = json.loads(request.data)
    assert request.full_url == (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-test-model:generateContent"
    )
    assert request.get_header("X-goog-api-key") == "test-key"
    assert timeout == 25
    assert payload["contents"] == [
        {"role": "user", "parts": [{"text": "最初の質問"}]},
        {"role": "model", "parts": [{"text": "前の回答"}]},
        {"role": "user", "parts": [{"text": "続きの質問"}]},
    ]
    assert payload["systemInstruction"]["parts"] == [
        {"text": "最初に結論を述べ、その後に理由を1文で説明してください。"}
    ]
    assert payload["generationConfig"] == {
        "maxOutputTokens": 512,
        "temperature": 0.7,
        "topP": 0.9,
    }
    assert result == response_body
    assert "test-key" not in capsys.readouterr().out


def test_lambda_handler_uses_gemini_and_keeps_ui_conversation_roles(
    lambda_module, monkeypatch
):
    captured_messages = []
    response_body = {
        "candidates": [{"content": {"parts": [{"text": "Gemini の回答"}]}}]
    }

    def invoke_gemini(messages):
        captured_messages.extend(messages)
        return response_body

    monkeypatch.setattr(lambda_module, "MODEL_ID", "gemini-test-model")
    monkeypatch.setattr(lambda_module, "invoke_gemini", invoke_gemini)
    monkeypatch.setattr(
        lambda_module.boto3,
        "client",
        lambda service, **kwargs: (_ for _ in ()).throw(
            AssertionError(f"Unexpected AWS client: {service}")
        ),
    )
    event = {
        "body": json.dumps({
            "message": "続きの質問",
            "conversationHistory": [
                {"role": "user", "content": "最初の質問"},
                {"role": "assistant", "content": "前の回答"},
            ],
        })
    }

    result = lambda_module.lambda_handler(
        event,
        SimpleNamespace(
            invoked_function_arn="arn:aws:lambda:us-east-1:123456789012:function:test"
        ),
    )

    body = json.loads(result["body"])
    assert result["statusCode"] == 200
    assert captured_messages == [
        {"role": "user", "content": "最初の質問"},
        {"role": "assistant", "content": "前の回答"},
        {"role": "user", "content": "続きの質問"},
    ]
    assert body["response"] == "Gemini の回答"
    assert body["conversationHistory"][-1] == {
        "role": "assistant",
        "content": "Gemini の回答",
    }


def test_lambda_handler_keeps_bedrock_path_and_system_instruction(
    lambda_module, monkeypatch
):
    calls = []
    response_body = {
        "output": {
            "message": {
                "content": [{"text": "Bedrock の回答"}]
            }
        }
    }

    class Bedrock:
        def invoke_model(self, **kwargs):
            calls.append(kwargs)
            return {"body": io.BytesIO(json.dumps(response_body).encode("utf-8"))}

    monkeypatch.setattr(lambda_module, "MODEL_ID", "us.amazon.nova-lite-v1:0")
    monkeypatch.setattr(lambda_module, "bedrock_client", Bedrock())
    monkeypatch.setattr(lambda_module, "use_shared_bedrock", False)
    monkeypatch.setattr(lambda_module, "SHARED_BEDROCK_ROLE_ARN", "")

    result = lambda_module.lambda_handler(
        {"body": json.dumps({"message": "質問"})},
        SimpleNamespace(
            invoked_function_arn="arn:aws:lambda:us-east-1:123456789012:function:test"
        ),
    )

    body = json.loads(result["body"])
    request_payload = json.loads(calls[0]["body"])
    assert result["statusCode"] == 200
    assert calls[0]["modelId"] == "us.amazon.nova-lite-v1:0"
    assert request_payload["system"][0]["text"] == (
        "最初に結論を述べ、その後に理由を1文で説明してください。"
    )
    assert body["response"] == "Bedrock の回答"
