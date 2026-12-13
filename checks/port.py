import ast
from pathlib import Path


def test_port_mapping():
    host, target = map(int, Path("publish.txt").read_text().strip().split(":"))
    assert host == 8080, "The release requires host port 8080"
    tree = ast.parse(Path("app.py").read_text())
    ports = [ast.literal_eval(kw.value) for call in ast.walk(tree)
             if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
             and call.func.attr == "run" for kw in call.keywords if kw.arg == "port"]
    assert ports == [target], f"Mapping targets {target}, but app.run declares {ports}"
