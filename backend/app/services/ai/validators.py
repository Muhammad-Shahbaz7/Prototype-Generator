from typing import Any, Dict, List, Optional


def clean_json_str(raw_text: str) -> str:
    """Strip markdown code fences like ```json ... ``` from an LLM response."""
    text = raw_text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text


def validate_ai_object(payload: Any, expected_keys: Optional[List[str]] = None) -> Dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError("AI response must be a JSON object.")
    if expected_keys:
        missing = [key for key in expected_keys if key not in payload]
        if missing:
            raise ValueError(f"AI response missing required keys: {missing}")
    return payload


def validate_ai_list(payload: Any, expected_keys: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    if not isinstance(payload, list):
        raise ValueError("AI response must be a JSON array.")
    validated: List[Dict[str, Any]] = []
    for item in payload:
        if not isinstance(item, dict):
            raise ValueError("Each AI response item must be a JSON object.")
        if expected_keys:
            missing = [key for key in expected_keys if key not in item]
            if missing:
                raise ValueError(f"AI item missing keys: {missing}")
        validated.append(item)
    return validated
