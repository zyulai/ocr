import base64
import json
import os
from typing import Any, Dict, Optional

import httpx
from tenacity import retry, stop_after_attempt, wait_random_exponential

API_BASE = os.getenv("SILICONFLOW_API_BASE", "https://api.siliconflow.cn/v1")
API_KEY = os.getenv("SILICONFLOW_API_KEY", "")
MODEL_ID = os.getenv("SILICONFLOW_MODEL", "zai-org/GLM-4.5V")


class SiliconFlowClient:
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or API_KEY
        self.base_url = (base_url or API_BASE).rstrip("/")
        self.model = model or MODEL_ID
        if not self.api_key:
            raise RuntimeError(
                "SILICONFLOW_API_KEY 未设置。请在环境变量或 .env 中配置。"
            )

    def _build_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    @staticmethod
    def _encode_image_to_data_url(image_path: str) -> str:
        with open(image_path, "rb") as f:
            data = base64.b64encode(f.read()).decode("utf-8")
        ext = image_path.lower()
        if ext.endswith(".png"):
            mime = "image/png"
        elif ext.endswith(".jpg") or ext.endswith(".jpeg"):
            mime = "image/jpeg"
        elif ext.endswith(".webp"):
            mime = "image/webp"
        else:
            mime = "application/octet-stream"
        return f"data:{mime};base64,{data}"

    @retry(
        stop=stop_after_attempt(5), wait=wait_random_exponential(multiplier=1, max=20)
    )
    def chat_completion_with_image(
        self,
        system_prompt: str,
        user_text: str,
        image_path: str,
        max_tokens: int = 4096,
        temperature: float = 0.0,
    ) -> str:
        image_data_url = self._encode_image_to_data_url(image_path)
        payload: Dict[str, Any] = {
            "model": self.model,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": user_text},
                        {"type": "image_url", "image_url": {"url": image_data_url}},
                    ],
                },
            ],
            "stream": False,
        }

        url = f"{self.base_url}/chat/completions"
        with httpx.Client(timeout=180.0) as client:
            resp = client.post(
                url, headers=self._build_headers(), content=json.dumps(payload)
            )
            resp.raise_for_status()
            data = resp.json()
            choices = data.get("choices") or []
            if not choices:
                raise RuntimeError(f"空响应: {data}")
            message = choices[0].get("message", {})
            content = message.get("content", "")
            if isinstance(content, list):
                parts = []
                for part in content:
                    if isinstance(part, dict) and part.get("type") == "text":
                        parts.append(part.get("text", ""))
                return "".join(parts)
            return content if isinstance(content, str) else str(content)
