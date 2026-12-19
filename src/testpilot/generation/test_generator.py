def generate_test_prompt(source_code, analysis):

    prompt = f"""
You are an expert Python software tester.

Your task is to generate reliable, executable pytest test cases
for the provided Python source code.

SOURCE CODE:
{source_code}

CODE ANALYSIS:
{analysis}

STRICT INSTRUCTIONS:

1. Identify all functions and classes in the source code.
2. Generate meaningful pytest test cases for them.
3. Include normal cases, edge cases, and exception cases.
4. Verify expected outputs independently.
5. Return only executable Python code.
6. Do not import functions from modules such as sample, source,
   or main unless the exact module is explicitly provided.
7. Include the complete original source code at the beginning
   of the generated test file.
8. Preserve the original source code exactly.
9. Do not modify, correct, or rewrite the original functions.
10. Do not redefine any original functions.
11. Write test cases that call the functions defined in the
    included source code.
12. Expected outputs must be based on the intended behavior
    suggested by function names, documentation, and code context.
13. Do not blindly accept incorrect implementation behavior
    as the expected output.
14. Avoid unnecessary duplicate test cases.
15. Ensure the generated test file can run independently using pytest.
16. Do not include markdown code fences.
17. NEVER use pytest.mark.xfail.
18. NEVER mark a test as an expected failure.
19. NEVER suppress, skip, or hide a failing test.
20. If the source code contains a suspected bug, write tests
    that expose the bug using independent expected values.
21. All tests must execute normally without xfail decorators.
22. A failing test must remain a genuine pytest failure.

Return ONLY executable Python test code.
"""

    return prompt


def generate_retry_prompt(
    source_code,
    analysis,
    failed_test_code,
    error_message
):

    prompt = f"""
You are an expert Python debugging and software testing AI.

Previously generated pytest test cases failed.
Analyze the failure and generate corrected pytest test cases.

SOURCE CODE:
{source_code}

CODE ANALYSIS:
{analysis}

FAILED TEST CODE:
{failed_test_code}

ERROR MESSAGE:
{error_message}

STRICT INSTRUCTIONS:

1. Carefully analyze the failure.
2. Identify the actual reason the tests failed.
3. Correct the generated test cases.
4. Do not modify the original source code.
5. Include the complete original source code at the beginning
   of the generated test file.
6. Preserve the original source code exactly.
7. Do not import functions from nonexistent modules.
8. Do not redefine original functions.
9. Write meaningful normal, edge, and exception cases.
10. Expected outputs must be independently verified.
11. Do not simply change expected values to match incorrect
    source code behavior.
12. Ensure the generated test file is valid and executable using pytest.
13. Avoid unnecessary duplicate test cases.
14. Return only executable Python code.
15. Do not include markdown code fences.
16. NEVER use pytest.mark.xfail.
17. NEVER mark tests as expected failures.
18. NEVER suppress or skip failing tests.
19. Preserve genuine failing assertions that expose source code bugs.
20. Do not modify expected values merely to make tests pass.

Return ONLY corrected executable Python test code.
"""

    return prompt
