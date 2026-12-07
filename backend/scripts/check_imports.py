"""
Vérifie, SANS rien importer ni se connecter à MongoDB/Redis, que chaque
`from app... import ...` pointe vers un module et un nom qui existent.

    cd backend && python -m scripts.check_imports

Affiche tous les problèmes d'un coup (au lieu d'une erreur à la fois au démarrage d'uvicorn).
"""

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # backend/
SCAN_DIRS = ["app", "scripts"]


def module_path(module: str) -> Path | None:
    base = ROOT.joinpath(*module.split("."))
    if base.with_suffix(".py").is_file():
        return base.with_suffix(".py")
    if (base / "__init__.py").is_file():
        return base / "__init__.py"
    if base.is_dir():  # paquet sans __init__.py (espace de noms)
        return base
    return None


def _walk_statements(body):
    """Instructions de premier niveau, y compris dans les if/try."""
    for node in body:
        yield node
        if isinstance(node, ast.If):
            yield from _walk_statements(node.body + node.orelse)
        elif isinstance(node, ast.Try):
            yield from _walk_statements(node.body + node.orelse + node.finalbody)
            for handler in node.handlers:
                yield from _walk_statements(handler.body)


def defined_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names: set[str] = set()
    for node in _walk_statements(tree.body):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                names.update(n.id for n in ast.walk(target) if isinstance(n, ast.Name))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            names.update((a.asname or a.name).split(".")[0] for a in node.names)
    return names


def main() -> int:
    missing_modules: dict[str, list[str]] = {}
    missing_names: dict[str, list[str]] = {}
    syntax_errors: list[str] = []
    odd_files: list[Path] = []

    files: list[Path] = []
    for folder in SCAN_DIRS:
        files += sorted((ROOT / folder).rglob("*.py"))

    for file in files:
        if file.name != file.name.strip() or file.name.startswith(" "):
            odd_files.append(file)
        try:
            tree = ast.parse(file.read_text(encoding="utf-8"))
        except SyntaxError as exc:
            syntax_errors.append(f"{file.relative_to(ROOT)}:{exc.lineno}  {exc.msg}")
            continue

        for node in ast.walk(tree):
            if not isinstance(node, ast.ImportFrom) or node.level or not node.module:
                continue
            if node.module.split(".")[0] != "app":
                continue

            where = f"{file.relative_to(ROOT)}:{node.lineno}"
            target = module_path(node.module)
            if target is None:
                missing_modules.setdefault(node.module, []).append(where)
                continue
            if target.is_dir():
                continue

            available = defined_names(target)
            for alias in node.names:
                if alias.name == "*" or alias.name in available:
                    continue
                if module_path(f"{node.module}.{alias.name}"):  # sous-module
                    continue
                key = f"{node.module} -> {alias.name}"
                missing_names.setdefault(key, []).append(where)

    problems = len(missing_modules) + len(missing_names) + len(syntax_errors)

    if odd_files:
        print("Fichiers au nom suspect (espace au début) : à renommer")
        for f in odd_files:
            print(f"  {f.relative_to(ROOT)!r}")
        print()

    if syntax_errors:
        print("Erreurs de syntaxe :")
        for line in syntax_errors:
            print(f"  {line}")
        print()

    if missing_modules:
        print("Modules introuvables :")
        for module, places in sorted(missing_modules.items()):
            print(f"  {module}")
            for place in places:
                print(f"      importé par {place}")
        print()

    if missing_names:
        print("Noms introuvables dans un module existant :")
        for key, places in sorted(missing_names.items()):
            print(f"  {key}")
            for place in places:
                print(f"      importé par {place}")
        print()

    if problems:
        print(f"{problems} problème(s) d'import à corriger.")
        return 1
    print("Tous les imports internes sont résolus.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
