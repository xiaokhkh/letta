import pytest

from letta.errors import LettaToolCreateError, LettaToolNameSchemaMismatchError
from letta.schemas.tool import Tool as PydanticTool
from letta.services.tool_manager import ToolManager


def test_normalize_tool_name_wraps_parameter_json_schema_from_python_source():
    args_schema = {"type": "object", "properties": {}, "additionalProperties": False}
    source_code = '''
def list_classrooms() -> str:
    """List accessible classroom summaries."""
    return "[]"
'''.strip()
    tool = PydanticTool(source_code=source_code, source_type="python", json_schema=args_schema)

    ToolManager._normalize_tool_name_and_json_schema(tool)

    assert tool.name == "list_classrooms"
    assert tool.json_schema == {
        "name": "list_classrooms",
        "description": "List accessible classroom summaries.",
        "parameters": args_schema,
    }


def test_normalize_tool_name_fills_openai_schema_name_from_python_source():
    tool = PydanticTool(
        source_code="def list_classrooms() -> str:\n    return '[]'",
        source_type="python",
        json_schema={"parameters": {"type": "object", "properties": {}}},
    )

    ToolManager._normalize_tool_name_and_json_schema(tool)

    assert tool.name == "list_classrooms"
    assert tool.json_schema["name"] == "list_classrooms"
    assert tool.json_schema["parameters"] == {"type": "object", "properties": {}}


def test_normalize_tool_name_rejects_missing_name_when_it_cannot_be_derived():
    tool = PydanticTool(
        source_code="export const listClassrooms = () => [];",
        source_type="typescript",
        json_schema={"type": "object", "properties": {}, "additionalProperties": False},
    )

    with pytest.raises(LettaToolCreateError, match="Tool name could not be derived"):
        ToolManager._normalize_tool_name_and_json_schema(tool)


def test_normalize_tool_name_preserves_existing_name_schema_mismatch_check():
    tool = PydanticTool(
        name="list_classrooms",
        source_code="def list_classrooms() -> str:\n    return '[]'",
        source_type="python",
        json_schema={"name": "other_tool", "parameters": {"type": "object", "properties": {}}},
    )

    with pytest.raises(LettaToolNameSchemaMismatchError):
        ToolManager._normalize_tool_name_and_json_schema(tool)
