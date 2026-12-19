
def suggest_fix(error_message):

    error_text = str(error_message)

    if "ModuleNotFoundError" in error_text:
        suggestion = (
            "Check whether the required Python module is installed "
            "and verify the module import path."
        )

    elif "AssertionError" in error_text:

        if "test_subtract" in error_text:
            suggestion = (
                "The subtract() function appears to be performing "
                "addition instead of subtraction. Replace "
                "'return a + b' with 'return a - b' "
                "inside the subtract() function."
            )

        elif "test_divide" in error_text:
            suggestion = (
                "Check the divide() function's calculation "
                "and ensure division by zero is handled correctly."
            )

        elif "test_multiply" in error_text:
            suggestion = (
                "Check the multiply() function to ensure "
                "it correctly multiplies the input values."
            )

        elif "test_add" in error_text:
            suggestion = (
                "Check the add() function to ensure "
                "it correctly adds the input values."
            )

        elif "test_power" in error_text:
            suggestion = (
                "Check the power() function's exponentiation "
                "logic, including zero and negative exponents."
            )

        else:
            suggestion = "Check the assertion by comparing expected and actual values to identify the incorrect implementation."

    elif "SyntaxError" in error_text:
        suggestion = (
            "Check Python syntax, indentation, brackets, "
            "and missing colons."
        )

    elif "NameError" in error_text:
        suggestion = (
            "Check whether the variable or function "
            "is defined before it is used."
        )

    elif "ImportError" in error_text:
        suggestion = (
            "Check import statements and module paths."
        )

    else:
        suggestion = (
            "Review the traceback and inspect the failing code."
        )

    return {
        "error": error_text,
        "suggestion": suggestion
    }
