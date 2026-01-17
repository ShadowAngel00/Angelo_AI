"""
Angelo_AI.py

Crossplatform file-system and shell helpers in pure Python.
All callables are PEP8-compliant and documented
using the Google docstring style.

Public functions
---
read_file
run_terminal_cmd
list_dir
grep_search
edit_file
file_search
delete_file
"""
from __future__ import annotations
import fnmatch
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import List, Sequence
import json
from typing_extensions import TypedDict, Any
from agents import Agent, FunctionTool, RunContextWrapper, function_tool, Runner, trace
from agents.project_manager import project_manager


__all__ = [
    "read_file",
    "run_terminal_cmd",
    "list_dir",
    "grep_search",
    "edit_file",
    "file_search",
    "delete_file",
]

_MAX_LINES = 250

# -------------#
# File helpers #
# -------------#

@function_tool
def read_file(
    file_path: str | os.PathLike[str],
    start_line: int,
    end_line: int,
    should_read_entire_file: bool = False,
) -> dict[str, object]:
    """Return a slice (or the whole) of *file_path*.

    Args:
        file_path: Text file to read.
        start_line: 1-based first line to include.
        end_line: 1-based last line (inclusive).
        should_read_entire_file: Ignore indices and read the full file.

    Returns:
        Mapping with: ``selected_lines`` (list[str]), ``top_summary`` (str),
        ``bottom_summary`` (str) and ``total_lines`` (int).

    Raises:
        FileNotFoundError: *file_path* missing.
        ValueError: Invalid indices or request > *_MAX_LINES* lines.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(file_path)

    if should_read_entire_file:
        start_line, end_line = 1, float("inf")  # type: ignore[arg-type]

    if start_line < 1 or end_line < start_line:
        raise ValueError("start_line must be >= 1 and <= end_line")

    selected: list[str] = []
    total = 0
    with path.open(encoding="utf-8", errors="replace") as fh:
        for idx, line in enumerate(fh, start=1):
            total += 1
            if start_line <= idx <= end_line:
                selected.append(line.rstrip("\n"))

    if not should_read_entire_file and len(selected) > _MAX_LINES:
        raise ValueError(
            "Requested slice exceeds the 256 line limit. Set "
            "should_read_entire_file=True to override."
        )

    top_summary = (
        "No lines skipped above." 
        if start_line <= 1 
        else f"Skipped {start_line-1} line(s) above."
    )
    bottom_summary = (
        "No lines skipped below." 
        if end_line >= total 
        else f"Skipped {total-end_line} line(s) below."
    )
    return {
        "selected_lines": selected,
        "top_summary": top_summary,
        "bottom_summary": bottom_summary,
        "total_lines": total,
    }


@function_tool
def run_terminal_cmd(
    command: Sequence[str] | str,
    *,
    is_background: bool = False,
    capture_output: bool = True,
    check: bool = True,
):
    """Run "command" crossplatform.

    "Background": detached using `'DETACHED_PROCESS'` on Windows, otherwise a standard POSIX fork.

    Args and Returns follow `subprocess.run` and `subprocess.Popen` conventions.
    """

    def _spawn_detached(cmd_list: list[str]):
        kwargs: dict[str, object] = {
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
            "text": True,
        }
        if os.name == 'nt':
            kwargs["creationflags"] = getattr(subprocess, 'DETACHED_PROCESS', 0)  # type: ignore[assignment]
        return subprocess.Popen(cmd_list, **kwargs)  # pylint: disable=consider-using-with

    if is_background:
        if isinstance(command, str):
            cmd_list = ["cmd", "/c", command] if os.name == "nt" else ["/bin/sh", "-c", command]
        else:
            cmd_list = list(command)
        return _spawn_detached(cmd_list)

    return subprocess.run(
        command,
        shell=isinstance(command, str),
        capture_output=capture_output,
        text=True,
        check=check,
    )
    
#----------------------------#
# Directory / search helpers #
#----------------------------#
@function_tool
def list_dir(path: str | os.PathLike[str] = ".") -> List[str]:
    """Non-recursive, lexicographically-sorted directory listing."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(path)
    if not p.is_dir():
        raise NotADirectoryError(path)

    dirs = [f"{x.name}/" for x in p.iterdir() if x.is_dir()]
    files = [x.name for x in p.iterdir() if x.is_file()]
    return sorted(dirs) + sorted(files)

@function_tool
def grep_search(
    query: str,
    root: str | os.PathLike[str] = ".",
    *,
    include_pattern: str | None = None,
    exclude_pattern: str | None = None,
    case_sensitive: bool = True,
    max_results: int = 50,
) -> List[str]:
    """Return up to *max_results* matches of *query* under *root*.

    Uses *ripgrep* when present, falls back to pure-Python otherwise.
    """
    root_path = Path(root)
    flags = ["--line-number", "--color", "never", "--max-count", str(max_results)]
    if not case_sensitive:
        flags.append("-i")
    if include_pattern:
        flags.extend(["--glob", include_pattern])
    if exclude_pattern:
        flags.extend(["--glob", f"!{exclude_pattern}"])
    
    rg_exe = shutil.which("rg.exe" if os.name == "nt" else "rg")
    if rg_exe:
        result = subprocess.run(
            [rg_exe, query, str(root_path), *flags],
            text=True, 
            capture_output=True,
            check=False
        )
        return [line for line in result.stdout.strip().splitlines() if line][:max_results]

    # --- fallback --- #
    prog = re.compile(query, flags=0 if case_sensitive else re.IGNORECASE)
    matches: list[str] = []
    for path in root_path.rglob("*"):
        if not path.is_file():
            continue
        if include_pattern and not fnmatch.fnmatch(path.name, include_pattern):
            continue
        if exclude_pattern and fnmatch.fnmatch(path.name, exclude_pattern):
            continue
        with path.open(encoding="utf-8", errors="replace") as fh:
            for lineno, text in enumerate(fh, start=1):
                if prog.search(text):
                    matches.append(f"{path}:{lineno}:{text.rstrip()}")
                    if len(matches) >= max_results:
                        return matches
    return matches

# --------------------------
# Patch / fuzzy search helpers
# --------------------------
@function_tool
def edit_file(
    target_file: str | os.PathLike[str],
    code_edit: str,
    *,
    backup: bool = True,
) -> None:
    """Apply a miniature diff (*code_edit*) to *target_file*.

    Unchanged regions are marked with `'// ... existing code ...`.
    """
    path = Path(target_file)
    if not path.exists():
        raise FileNotFoundError(target_file)

    original = path.read_text(encoding="utf-8", errors="replace").splitlines(False)
    if backup:
        shutil.copy(path, f"{path}~")
        
    out_lines: list[str] = []
    edit_lines = [line.rstrip("\n") for line in code_edit.splitlines()]
    idx = 0
    src_iter = iter(original)

    for line in edit_lines:
        if line.strip() == "// ... existing code ...":
            next_explicit = next(
                (l for l in edit_lines[idx + 1 :] if l.strip() != "// ... existing code ..."),
                None,
            )
            for src_line in src_iter:
                if next_explicit is not None and src_line.strip() == next_explicit.strip():
                    out_lines.append(src_line)
                    break
                out_lines.append(src_line)
            continue
        out_lines.append(line)
        idx += 1

    out_lines.extend(list(src_iter))
    path.write_text("\n".join(out_lines) + "\n", encoding="utf-8", errors="replace")

@function_tool
def file_search(
    query: str,
    root: str | os.PathLike[str] = ".",
    *,
    max_results: int = 10,
) -> List[str]:

    """Return up to *max_results* filenames whose names fuzzy_match *query*."""
    
    def _score(name: str, needle: str) -> int:
        it = iter(name.lower())
        return sum(1 for c in needle.lower() if c in it)

    root_path = Path(root)
    scored: list[tuple[int, Path]] = []
    for p in root_path.rglob("*"):
        if not p.is_file():
            continue
        s = _score(p.name, query)
        if s == len(query):
            scored.append((s, p))
    
    scored.sort(key=lambda t: (-t[0], str(t[1])))
    return [str(p) for _, p in scored[:max_results]]

# --------------------------
# Delete helper
# --------------------------
@function_tool
def delete_file(
    path: str | os.PathLike[str],
    *,
    missing_ok: bool = False,
) -> None:
    """Delete *path*.
        
    Args:
        path: File to remove.
        missing_ok: If True, ignore missing files.

    Raises:
        FileNotFoundError: If path is absent and missing_ok is False.
        IsADirectoryError: If path is a directory.
    """
    p = Path(path)
    if not p.exists():
        if missing_ok:
            return
        raise FileNotFoundError(path)
    if p.is_dir():
        raise IsADirectoryError(path)
    p.unlink()

@function_tool
def create_project(project_name: str) -> str:
    """Create a new project directory.
    
    Args:
        project_name: Name of the project
        
    Returns:
        Path to the created project directory
    """
    project_path = project_manager.create_project(project_name)
    return f"Progetto '{project_name}' creato in: {project_path}"

@function_tool
def create_website_project(project_name: str, html_content: str, css_content: str = "", js_content: str = "") -> str:
    """Create a complete website project.
    
    Args:
        project_name: Name of the project
        html_content: HTML content
        css_content: CSS content (optional)
        js_content: JavaScript content (optional)
        
    Returns:
        Information about created files
    """
    # Decode HTML entities in content
    import html
    html_content = html.unescape(html_content)
    css_content = html.unescape(css_content)
    js_content = html.unescape(js_content)
    
    files = project_manager.create_website_project(project_name, html_content, css_content, js_content)
    
    result = f"Progetto website '{project_name}' creato con successo!\n"
    result += f"Percorso: {project_manager.get_project_path()}\n\n"
    result += "File creati:\n"
    
    for file_type, file_path in files.items():
        result += f"- {file_type}: {file_path}\n"
    
    return result

@function_tool
def create_python_project(project_name: str, python_content: str, requirements: str = "") -> str:
    """Create a Python project.
    
    Args:
        project_name: Name of the project
        python_content: Python code content
        requirements: Requirements.txt content (optional)
        
    Returns:
        Information about created files
    """
    # Decode HTML entities in content
    import html
    python_content = html.unescape(python_content)
    requirements = html.unescape(requirements)
    
    files = project_manager.create_python_project(project_name, python_content, requirements)
    
    result = f"Progetto Python '{project_name}' creato con successo!\n"
    result += f"Percorso: {project_manager.get_project_path()}\n\n"
    result += "File creati:\n"
    
    for file_type, file_path in files.items():
        result += f"- {file_type}: {file_path}\n"
    
    return result

@function_tool
def list_projects() -> str:
    """List all created projects.
    
    Returns:
        List of all projects with their information
    """
    projects = project_manager.list_projects()
    
    if not projects:
        return "Nessun progetto creato ancora."
    
    result = "Progetti creati:\n\n"
    for i, project in enumerate(projects, 1):
        result += f"{i}. {project['name']}\n"
        result += f"   Creato: {project['created']}\n"
        result += f"   Percorso: {project['path']}\n\n"
    
    return result

# Leggi il file system_prompt.txt e mettilo nella variabile system_prompt
with open("system_prompt.txt", "r") as f:
    system_prompt = f.read()


agent = Agent(
    name="Angelo Coding Assistant",
    instructions=system_prompt,
    tools=[read_file, run_terminal_cmd, list_dir, grep_search, edit_file, file_search, delete_file, 
           create_project, create_website_project, create_python_project, list_projects],
)

def display_banner():
    """Display the Angelo Coding Assistant banner in red color."""
    
    # ANSI color codes
    RED = '\033[91m'  # Red color
    RESET = '\033[0m'  # Reset color
    
    banner = f"""{RED}
                           _          _____          _ _                                _     _              _   
    /\\                    | |        / ____|        | (_)                 /\\           (_)   | |            | |  
   /  \\   _ __   __ _  ___| | ___   | |     ___   __| |_ _ __   __ _     /  \\   ___ ___ _ ___| |_ __ _ _ __ | |_ 
  / /\\ \\ | '_ \\ / _` |/ _ \\ |/ _ \\  | |    / _ \\ / _` | | '_ \\ / _` |   / /\\ \\ / __/ __| / __| __/ _` | '_ \\| __|
 / ____ \\| | | | (_| |  __/ | (_) | | |___| (_) | (_| | | | | | (_| |  / ____ \\\\__ \\__ \\ \\__ \\ || (_| | | | | |_ 
/_/    \\_\\_| |_|\\__, |\\___|_|\\___/   \\_____\\___/ \\__,_|_|_| |_|\\__, | /_/    \\_\\___/___/_|___/\\__\\__,_|_| |_|\\__|
                 __/ |                                          __/ |                                            
                |___/                                          |___/                                             
   
Assistente AI per lo sviluppo software con OpenAI e Local Intelligence
                            
Come ti posso aiutare oggi?
{RESET}
"""

    print(banner)

async def main():
    display_banner()
    
    # Load environment variables from .env file
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    except Exception:
        pass
    
    # Get OpenAI API key
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        try:
            api_key_input = input("Enter your OpenAI API Key: ").strip()
            if api_key_input:
                os.environ['OPENAI_API_KEY'] = api_key_input
                api_key = api_key_input
        except (EOFError, KeyboardInterrupt):
            return
    
    result = None
    runner = Runner(api_key)
    
    # If API key was provided after initialization, update the runner
    if api_key and not runner.ai_service:
        runner.update_api_key(api_key)
    
    while True:
        try:
            user_input = input("\nYou: ")
            if user_input.lower() in ["exit", "quit", "bye"]:
                print("Goodbye!")
                break

            with trace(workflow_name="Conversation"):
                if result:
                    user_input = result.to_input_list() + [[{"role": "user", "content": user_input}]]
                result = await runner.run(agent, user_input)
                print(f"\nAssistant: {result.final_output}")
        except EOFError:
            print("Goodbye!")
            break
        except KeyboardInterrupt:
            print("Goodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())