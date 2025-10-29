"""
Helper functions for esm_runscripts Snakemake wrapper.

This module provides wrapper-specific utilities for executing .run scripts.
For resource extraction functions (get_resources), use esm_runscripts.snakemake_helpers.

Example Usage in Snakefile
---------------------------
For resource extraction::

    from esm_runscripts.snakemake_helpers import get_resources

    rule compute_phase:
        params:
            runscript="awicm.yaml",
            task="compute",
            expid="exp001"
        resources:
            **get_resources("awicm.yaml", "compute", expid="exp001")
        wrapper:
            "file://path/to/esm_runscripts"
"""

__author__ = "Paul Gierz"
__copyright__ = "Copyright 2025, Paul Gierz"
__email__ = "paul.gierz@awi.de"
__license__ = "MIT"

import os
import re
import warnings
from pathlib import Path

# Re-export get_resources from esm_runscripts for backward compatibility
try:
    from esm_runscripts.snakemake_helpers import get_resources, Task
except ImportError:
    warnings.warn(
        "Could not import from esm_runscripts.snakemake_helpers. "
        "Please ensure esm-tools is installed.",
        ImportWarning
    )
    # Provide stub for type hints
    get_resources = None
    Task = None


# Wrapper execution functions (remain in this module)

def find_run_script(expid: str, task: str, base_dir: Path = None) -> Path:
    """
    Locate the generated .run file.

    esm_runscripts generates files with pattern:
    {expid}_{cluster}_{datestamp}.run

    Parameters
    ----------
    expid : str
        Experiment ID
    task : str
        Task name (prepcompute/compute/tidy/post)
    base_dir : Path, optional
        Base directory to search (default: current directory)

    Returns
    -------
    Path
        Path to the .run script

    Raises
    ------
    FileNotFoundError
        If run script cannot be found
    """
    search_dir = base_dir if base_dir else Path.cwd()

    # Search in common locations
    search_paths = [
        search_dir / expid / "scripts",
        search_dir / "scripts",
        search_dir,
    ]

    for search_path in search_paths:
        if not search_path.exists():
            continue

        # Pattern: {expid}_*.run
        # Find the most recent one matching the pattern
        pattern = f"{expid}_*.run"
        matches = list(search_path.glob(pattern))

        if matches:
            # Return the most recent one
            most_recent = max(matches, key=lambda p: p.stat().st_mtime)
            return most_recent

    raise FileNotFoundError(
        f"Could not find .run script for expid={expid} in {search_dir}"
    )


def extract_executable_content(run_script_path: Path) -> str:
    """
    Parse .run script and extract executable content.

    This function strips SLURM directives and sbatch commands while keeping
    all executable content including:
    - Shebang
    - Module load commands
    - Export statements
    - Working directory changes
    - Model execution commands

    Parameters
    ----------
    run_script_path : Path
        Path to the .run script

    Returns
    -------
    str
        Executable shell script content as string
    """
    with open(run_script_path) as f:
        lines = f.readlines()

    executable_lines = []
    skip_patterns = [
        r"^\s*#SBATCH",  # SLURM directives
        r"^\s*#\$",  # SGE/PBS directives (just in case)
        r".*sbatch\s+.*\.run",  # sbatch submission commands
    ]

    for line in lines:
        # Check if line should be skipped
        should_skip = any(re.match(pattern, line) for pattern in skip_patterns)

        if not should_skip:
            executable_lines.append(line)

    content = "".join(executable_lines)

    # Ensure we have content
    if not content.strip():
        raise ValueError(f"No executable content found in {run_script_path}")

    return content


def write_executable_script(content: str, output_path: Path):
    """
    Write executable content to a temporary script file.

    Parameters
    ----------
    content : str
        Shell script content
    output_path : Path
        Path where script should be written
    """
    with open(output_path, "w") as f:
        f.write(content)

    # Make executable
    os.chmod(output_path, 0o755)
