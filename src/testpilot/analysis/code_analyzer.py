import ast


def analyze_code(source_code):
    tree = ast.parse(source_code)

    analysis = {
        "functions": [],
        "classes": [],
        "imports": [],
        "function_details": {},
        "total_lines": len(source_code.splitlines())
    }

    for node in ast.walk(tree):

        if isinstance(node, ast.FunctionDef):
            analysis["functions"].append(node.name)

            operations = []

            for child in ast.walk(node):

                if isinstance(child, ast.BinOp):
                    if isinstance(child.op, ast.Add):
                        operations.append("addition (+)")
                    elif isinstance(child.op, ast.Sub):
                        operations.append("subtraction (-)")
                    elif isinstance(child.op, ast.Mult):
                        operations.append("multiplication (*)")
                    elif isinstance(child.op, ast.Div):
                        operations.append("division (/)")
                    elif isinstance(child.op, ast.Pow):
                        operations.append("exponentiation (**)")

                elif isinstance(child, ast.Compare):
                    operations.append("comparison")

                elif isinstance(child, ast.Raise):
                    operations.append("exception handling")

            analysis["function_details"][node.name] = {
                "operations": list(set(operations)),
                "source": ast.get_source_segment(source_code, node)
            }

        elif isinstance(node, ast.ClassDef):
            analysis["classes"].append(node.name)

        elif isinstance(node, ast.Import):
            for name in node.names:
                analysis["imports"].append(name.name)

        elif isinstance(node, ast.ImportFrom):
            analysis["imports"].append(node.module)

    return analysis
