from typing import TypedDict, Any


class TestPilotState(TypedDict, total=False):

    # Repository details
    owner: str
    repo: str
    python_files: list
    repository_analysis: dict[str, Any]

    # Code analysis
    source_code: str
    analysis: dict[str, Any]

    # Test generation
    prompt: str
    generated_test_code: str
    test_file_path: str

    # Test execution
    test_result: dict[str, Any]

    # Failure analysis
    failure_analysis: dict[str, Any]
    fix_suggestions: list[dict[str, Any]]

    # Retry tracking
    retry_count: int
    max_retries: int
    retry_error: str

    # Report
    report: dict[str, Any]

    # Workflow status
    status: str
    error: str