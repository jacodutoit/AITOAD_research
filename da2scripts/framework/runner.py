"""
Program execution support.
"""

import subprocess

from .config import *
from .build import build_submission


def initialise_test_suite():

    return build_submission()


def run_program(
    input_data,
    timeout=TIMEOUT_SECONDS
):

    build_result = build_submission()

    if not build_result["success"]:

        return {
            "success": False,
            "build_error": True,
            "stdout": "",
            "stderr":
                build_result.get(
                    "stderr",
                    build_result.get(
                        "error",
                        "Build failed."
                    )
                )
        }

    try:

        result = subprocess.run(
            [f"./{EXECUTABLE}"],
            input=input_data,
            text=True,
            capture_output=True,
            timeout=timeout
        )

        return {
            "success": True,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        }

    except subprocess.TimeoutExpired:

        return {
            "success": False,
            "timeout": True,
            "stdout": "",
            "stderr": "Execution timeout."
        }