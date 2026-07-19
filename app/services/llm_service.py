import json
import time
from typing import Any, Dict, Type

from google import genai
from openai import OpenAI
from pydantic import BaseModel

from app.config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    DEEPSEEK_API_KEY,
    DEEPSEEK_MODEL,
    DEEPSEEK_BASE_URL,
    LLM_MAX_RETRIES,
)

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing in .env")

gemini_client = genai.Client(api_key=GEMINI_API_KEY)

deepseek_client = None
if DEEPSEEK_API_KEY:
    deepseek_client = OpenAI(
        api_key=DEEPSEEK_API_KEY,
        base_url=DEEPSEEK_BASE_URL,
    )


def _call_gemini_json(
    system_prompt: str,
    user_prompt: str,
    response_model: Type[BaseModel],
) -> Dict[str, Any]:
    prompt = f"{system_prompt}\n\n{user_prompt}"

    response = gemini_client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_json_schema": response_model.model_json_schema(),
        },
    )

    return json.loads(response.text)


def _call_deepseek_json(
    system_prompt: str,
    user_prompt: str,
    response_model: Type[BaseModel],
) -> Dict[str, Any]:
    if deepseek_client is None:
        raise ValueError("DEEPSEEK_API_KEY is missing in .env")

    schema_json = json.dumps(response_model.model_json_schema(), ensure_ascii=False)

    completion = deepseek_client.chat.completions.create(
        model=DEEPSEEK_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": (
                    f"{user_prompt}\n\n"
                    "Return raw JSON only. Do not include markdown fences. "
                    "Do not include explanatory text.\n\n"
                    f"JSON schema:\n{schema_json}"
                ),
            },
        ],
        temperature=0.1,
        response_format={"type": "json_object"},
    )

    content = completion.choices[0].message.content
    return json.loads(content)


def call_llm_json_with_fallback(
    system_prompt: str,
    user_prompt: str,
    response_model: Type[BaseModel],
) -> Dict[str, Any]:
    last_error = None

    for attempt in range(1, LLM_MAX_RETRIES + 1):
        try:
            return _call_gemini_json(system_prompt, user_prompt, response_model)
        except Exception as e:
            last_error = e
            if attempt < LLM_MAX_RETRIES:
                time.sleep(1.5 * attempt)

    if deepseek_client is not None:
        try:
            return _call_deepseek_json(system_prompt, user_prompt, response_model)
        except Exception as e:
            raise ValueError(
                f"Gemini failed after {LLM_MAX_RETRIES} retries. "
                f"DeepSeek fallback also failed: {e}"
            )

    raise ValueError(
        f"Gemini failed after {LLM_MAX_RETRIES} retries and no DeepSeek fallback is configured. "
        f"Last Gemini error: {last_error}"
    )