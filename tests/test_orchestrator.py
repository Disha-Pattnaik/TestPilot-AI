from testpilot.agents.orchestrator import run_orchestrator


def test_orchestrator_success(monkeypatch, tmp_path):

    import testpilot.agents.orchestrator as orchestrator

    monkeypatch.setattr(
        orchestrator,
        "generate_test_prompt",
        lambda source, analysis: "Generate tests"
    )

    monkeypatch.setattr(
        orchestrator,
        "run_tests",
        lambda path: {
            "success": True,
            "return_code": 0,
            "output": "1 passed",
            "errors": ""
        }
    )

    monkeypatch.setattr(
        orchestrator,
        "generate_report",
        lambda result: {"status": "PASSED"}
    )

    result = run_orchestrator({
        "source_code": "def add(a, b): return a + b",
        "analysis": "Addition function",
        "generated_test_code": "def test_add(): assert 2 + 2 == 4",
        "test_file_path": str(tmp_path / "test_generated.py")
    })

    assert result["status"] == "completed"
    assert result["test_result"]["success"] is True
    assert result["report"]["status"] == "PASSED"


def test_orchestrator_failure(monkeypatch, tmp_path):

    import testpilot.agents.orchestrator as orchestrator

    monkeypatch.setattr(
        orchestrator,
        "generate_test_prompt",
        lambda source, analysis: "Generate tests"
    )
    
    monkeypatch.setattr(
       orchestrator,
       "generate_response",
       lambda prompt: "def test_add(): assert 2 + 2 == 5"
    )
    
    monkeypatch.setattr(
        orchestrator,
        "run_tests",
        lambda path: {
            "success": False,
            "return_code": 1,
            "output": "1 failed",
            "errors": "AssertionError"
        }
    )

    monkeypatch.setattr(
        orchestrator,
        "analyze_failures",
        lambda result: {
            "has_failures": True,
            "summary": "Test failed"
        }
    )

    monkeypatch.setattr(
        orchestrator,
        "suggest_fix",
        lambda error: {"suggestion": "Check expected value"}
    )

    monkeypatch.setattr(
        orchestrator,
        "generate_report",
        lambda result: {"status": "FAILED"}
    )

    result = run_orchestrator({
        "source_code": "def add(a, b): return a + b",
        "analysis": "Addition function",
        "generated_test_code": "def test_add(): assert 2 + 2 == 5",
        "test_file_path": str(tmp_path / "test_generated.py")
    })

    assert result["status"] == "completed_with_failures"
    assert result["test_result"]["success"] is False
    assert result["failure_analysis"]["has_failures"] is True
    assert len(result["fix_suggestions"]) == 1
    assert result["report"]["status"] == "FAILED"