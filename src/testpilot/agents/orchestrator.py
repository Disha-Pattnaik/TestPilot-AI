from pathlib import Path

from langgraph.graph import StateGraph, START, END

from testpilot.github.github_client import (
    get_python_files,
    get_file_content,
)

from testpilot.api.llm_service import (
    generate_response,
    clean_generated_code,
)

from testpilot.analysis.repository_analyzer import analyze_repository
from testpilot.agents.state import TestPilotState
from testpilot.analysis.code_analyzer import analyze_code

from testpilot.generation.test_generator import (
    generate_test_prompt,
    generate_retry_prompt,
)

from testpilot.execution.test_executor import run_tests
from testpilot.analysis.failure_analyzer import analyze_failures
from testpilot.fixes.fix_suggester import suggest_fix
from testpilot.execution.report_generator import generate_report


# NODE 0: Analyze source code
def analyze_code_node(state: TestPilotState):

    source_code = state["source_code"]

    analysis = analyze_code(source_code)

    return {
        "analysis": analysis
    }


# NODE: Analyze GitHub repository
def analyze_repository_node(state: TestPilotState):

    owner = state["owner"]
    repo = state["repo"]

    repository_analysis = analyze_repository(
        owner,
        repo
    )

    python_files = get_python_files(
        owner,
        repo
    )

    if not python_files:
        return {
            "repository_analysis": repository_analysis,
            "status": "no_python_files",
            "error": "No Python files found in the repository."
        }

    # Select the first Python file
    file_path = python_files[0]["path"]

    source_code = get_file_content(
        owner,
        repo,
        file_path
    )

    analysis = analyze_code(source_code)

    return {
        "repository_analysis": repository_analysis,
        "source_code": source_code,
        "analysis": analysis,
        "test_file_path": "generated_tests/test_generated.py",
        "status": "repository_analyzed"
    }


# NODE 1: Generate test prompt
def generate_prompt_node(state: TestPilotState):

    prompt = generate_test_prompt(
        state["source_code"],
        state["analysis"]
    )

    return {
        "prompt": prompt
    }


# NODE: Generate tests
def generate_tests_node(state: TestPilotState):

    if state.get("generated_test_code"):

        generated_test_code = clean_generated_code(
            state["generated_test_code"]
        )

        return {
            "generated_test_code": generated_test_code
        }

    prompt = state["prompt"]

    generated_test_code = generate_response(prompt)

    generated_test_code = clean_generated_code(
        generated_test_code
    )

    return {
        "generated_test_code": generated_test_code,
        "status": "tests_generated"
    }


# NODE 2: Execute generated tests
def execute_tests_node(state: TestPilotState):

    test_file_path = state.get(
        "test_file_path",
        "generated_tests/test_generated.py"
    )

    test_file = Path(test_file_path)

    test_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Clean generated code again before execution
    generated_test_code = clean_generated_code(
        state["generated_test_code"]
    )

    test_file.write_text(
        generated_test_code,
        encoding="utf-8"
    )

    test_result = run_tests(str(test_file))

    return {
        "test_file_path": str(test_file),
        "generated_test_code": generated_test_code,
        "test_result": test_result
    }


# NODE 3: Analyze test failures
def analyze_failures_node(state: TestPilotState):

    failure_analysis = analyze_failures(
        state["test_result"]
    )

    return {
        "failure_analysis": failure_analysis
    }


# NODE 4: Suggest fixes
def suggest_fixes_node(state: TestPilotState):

    test_result = state["test_result"]

    error_details = (
        test_result.get("output", "")
        + "\n"
        + test_result.get("errors", "")
    )

    fix_suggestion = suggest_fix(error_details)

    return {
        "fix_suggestions": [fix_suggestion]
    }


# NODE: Generate corrected tests for retry
def prepare_retry_node(state: TestPilotState):

    retry_count = state.get("retry_count", 0)

    test_result = state["test_result"]

    error_message = (
        test_result.get("output", "")
        + "\n"
        + test_result.get("errors", "")
    )

    retry_prompt = generate_retry_prompt(
        state["source_code"],
        state["analysis"],
        state["generated_test_code"],
        error_message
    )

    corrected_test_code = generate_response(
        retry_prompt
    )

    # IMPORTANT: Clean Gemini response before retry execution
    corrected_test_code = clean_generated_code(
        corrected_test_code
    )

    return {
        "generated_test_code": corrected_test_code,
        "retry_count": retry_count + 1,
        "retry_error": error_message,
        "status": "retrying"
    }


# NODE 5: Generate final report
def generate_report_node(state: TestPilotState):

    report = generate_report(
        state["test_result"]
    )

    return {
        "report": report,
        "status": (
            "completed"
            if state["test_result"]["success"]
            else "completed_with_failures"
        )
    }


# ROUTE: Choose analysis mode
def route_analysis_mode(state: TestPilotState):

    if state.get("owner") and state.get("repo"):
        return "repository"

    return "direct_code"


# ROUTE: Decide whether to retry
def route_after_execution(state: TestPilotState):

    if state["test_result"]["success"]:
        return "report"

    retry_count = state.get("retry_count", 0)

    max_retries = state.get("max_retries", 2)

    if retry_count < max_retries:
        return "retry"

    return "analyze"


# BUILD LANGGRAPH WORKFLOW
def build_testpilot_graph():

    workflow = StateGraph(TestPilotState)

    workflow.add_node(
        "analyze_code",
        analyze_code_node
    )

    workflow.add_node(
        "analyze_repository",
        analyze_repository_node
    )

    workflow.add_node(
        "generate_prompt",
        generate_prompt_node
    )

    workflow.add_node(
        "generate_tests",
        generate_tests_node
    )

    workflow.add_node(
        "execute",
        execute_tests_node
    )

    workflow.add_node(
        "analyze",
        analyze_failures_node
    )

    workflow.add_node(
        "suggest_fixes",
        suggest_fixes_node
    )

    workflow.add_node(
        "prepare_retry",
        prepare_retry_node
    )

    workflow.add_node(
        "report",
        generate_report_node
    )

    # START routing
    workflow.add_conditional_edges(
        START,
        route_analysis_mode,
        {
            "repository": "analyze_repository",
            "direct_code": "analyze_code"
        }
    )

    # Analysis flow
    workflow.add_edge(
        "analyze_code",
        "generate_prompt"
    )

    workflow.add_edge(
        "analyze_repository",
        "generate_prompt"
    )

    workflow.add_edge(
        "generate_prompt",
        "generate_tests"
    )

    workflow.add_edge(
        "generate_tests",
        "execute"
    )

    # Execution routing
    workflow.add_conditional_edges(
        "execute",
        route_after_execution,
        {
            "report": "report",
            "analyze": "analyze",
            "retry": "prepare_retry"
        }
    )

    # Retry flow
    workflow.add_edge(
        "prepare_retry",
        "execute"
    )

    # Failure analysis flow
    workflow.add_edge(
        "analyze",
        "suggest_fixes"
    )

    workflow.add_edge(
        "suggest_fixes",
        "report"
    )

    # Final report
    workflow.add_edge(
        "report",
        END
    )

    return workflow.compile()


# RUN THE AGENT
def run_orchestrator(initial_state: TestPilotState):

    graph = build_testpilot_graph()

    return graph.invoke(initial_state)
