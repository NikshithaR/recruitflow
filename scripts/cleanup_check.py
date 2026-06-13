#!/usr/bin/env python3
import os
import re
import sys

def check_env_file():
    """Check that .env exists and is in .gitignore"""
    env_exists = os.path.isfile(".env")
    gitignore_exists = os.path.isfile(".gitignore")
    env_in_gitignore = False
    if gitignore_exists:
        with open(".gitignore", "r") as f:
            if ".env" in f.read():
                env_in_gitignore = True
    return env_exists and env_in_gitignore, ".env file exists and in .gitignore"

def check_hardcoded_secrets():
    """Check all .py files for hardcoded API keys or passwords"""
    api_key_pattern = re.compile(r'(api[_-]?key|password)\s*[:=]\s*["\'][a-zA-Z0-9_\-]{10,}["\']', re.IGNORECASE)
    secrets_found = []
    for root, _, files in os.walk("."):
        for file in files:
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                # Skip venv and pytest cache
                if ".venv" in file_path or ".pytest_cache" in file_path or "tests" in root:
                    continue
                try:
                    with open(file_path, "r") as f:
                        content = f.read()
                        if api_key_pattern.search(content):
                            secrets_found.append(file_path)
                except Exception:
                    pass
    return len(secrets_found) == 0, f"No hardcoded secrets found (checked {len(secrets_found)} files)"

def check_init_files():
    """Check that all app subdirectories have __init__.py"""
    app_dirs = ["app", "app/ai_engine", "app/database", "app/middleware", "app/models", "app/parser", "app/routes", "app/utils", "tests"]
    all_present = True
    missing = []
    for directory in app_dirs:
        if not os.path.isfile(os.path.join(directory, "__init__.py")):
            all_present = False
            missing.append(directory)
    msg = "All __init__.py files present" if all_present else f"Missing __init__.py in: {', '.join(missing)}"
    return all_present, msg

def check_requirements():
    """Check that requirements.txt exists and uses == pins"""
    if not os.path.isfile("requirements.txt"):
        return False, "requirements.txt missing"
    with open("requirements.txt", "r") as f:
        lines = [line.strip() for line in f if line.strip() and not line.startswith("#")]
        # Check if any line doesn't have ==
        non_pinned = [line for line in lines if "==" not in line and "git+" not in line and "-e" not in line]
    if len(non_pinned) == 0:
        return True, "All dependencies have == version pins"
    else:
        return False, f"Non-pinned dependencies: {', '.join(non_pinned[:3])}{'...' if len(non_pinned) > 3 else ''}"

def check_uploads_dir():
    """Check that uploads directory exists"""
    return os.path.isdir("uploads"), "uploads directory exists"

def check_readme_exists():
    """Check that README.md exists"""
    return os.path.isfile("README.md"), "README.md exists"

def check_no_print_statements():
    """Check that no print() statements are in app/ files (use logger instead)"""
    print_found = []
    for root, _, files in os.walk("app"):
        for file in files:
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, "r") as f:
                        content = f.read()
                        # Look for print( but not in comments
                        lines = content.split("\n")
                        for line in lines:
                            stripped = line.strip()
                            if stripped.startswith("print(") and not stripped.startswith("#"):
                                print_found.append(file_path)
                                break
                except Exception:
                    pass
    return len(print_found) == 0, f"No print() statements in app/ (found {len(print_found)})"

def check_main_imports_routers():
    """Check that main.py imports all routers"""
    try:
        with open("main.py", "r") as f:
            content = f.read()
            has_upload = "upload_router" in content
            has_candidates = "candidates_router" in content
        return has_upload and has_candidates, "All routers imported in main.py"
    except Exception:
        return False, "Could not check main.py"

def check_exception_handlers():
    """Check that exception handlers are registered"""
    try:
        with open("main.py", "r") as f:
            content = f.read()
            has_exception_handlers = "add_exception_handler" in content
        return has_exception_handlers, "Exception handlers registered"
    except Exception:
        return False, "Could not check exception handlers"

def check_testing_report():
    """Check that docs/testing_report.md exists"""
    return os.path.isfile("docs/testing_report.md"), "docs/testing_report.md exists"

def main():
    checks = [
        ("check_env_file", check_env_file),
        ("check_hardcoded_secrets", check_hardcoded_secrets),
        ("check_init_files", check_init_files),
        ("check_requirements", check_requirements),
        ("check_uploads_dir", check_uploads_dir),
        ("check_readme_exists", check_readme_exists),
        ("check_no_print_statements", check_no_print_statements),
        ("check_main_imports_routers", check_main_imports_routers),
        ("check_exception_handlers", check_exception_handlers),
        ("check_testing_report", check_testing_report),
    ]

    print("RecruitFlow — Production Readiness Checklist")
    print("=" * 50)

    passed = 0
    failed = 0
    results = []

    for name, check_func in checks:
        ok, message = check_func()
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {message}")
        if ok:
            passed += 1
        else:
            failed += 1
        results.append((status, message))

    print("=" * 50)
    print(f"{passed}/{len(checks)} checks passed")

    if failed > 0:
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()
