"""
Build and compilation support.
"""

import os
import subprocess

from .config import *

_BUILD_CACHE = None
_SOURCE_TIMESTAMP = None


def invalidate_build_cache():

    global _BUILD_CACHE
    global _SOURCE_TIMESTAMP

    _BUILD_CACHE = None
    _SOURCE_TIMESTAMP = None


def source_changed():

    global _SOURCE_TIMESTAMP

    if not os.path.exists(ASM_SOURCE):
        return True

    current = os.path.getmtime(ASM_SOURCE)

    if _SOURCE_TIMESTAMP is None:
        _SOURCE_TIMESTAMP = current
        return True

    if current != _SOURCE_TIMESTAMP:
        _SOURCE_TIMESTAMP = current
        return True

    return False


def validate_submission():

    if not os.path.exists(ASM_SOURCE):

        return {
            "success": False,
            "error":
                f"Submission file '{ASM_SOURCE}' not found."
        }

    return {
        "success": True
    }


def assemble_library():

    if not os.path.exists(LIB_SOURCE):

        return {
            "success": False,
            "error":
                f"Library file '{LIB_SOURCE}' not found."
        }

    result = subprocess.run(
        NASM_ARGS + [LIB_SOURCE],
        capture_output=True,
        text=True
    )

    return {
        "success":
            result.returncode == 0,
        "returncode":
            result.returncode,
        "stdout":
            result.stdout,
        "stderr":
            result.stderr
    }


def assemble_submission():

    result = subprocess.run(
        NASM_ARGS + [ASM_SOURCE],
        capture_output=True,
        text=True
    )

    return {
        "success":
            result.returncode == 0,
        "returncode":
            result.returncode,
        "stdout":
            result.stdout,
        "stderr":
            result.stderr
    }


def link_program():

    result = subprocess.run(
        LD_ARGS +
        [
            "-o",
            EXECUTABLE,
            ASM_OBJECT,
            LIB_OBJECT
        ],
        capture_output=True,
        text=True
    )

    return {
        "success":
            result.returncode == 0,
        "returncode":
            result.returncode,
        "stdout":
            result.stdout,
        "stderr":
            result.stderr
    }


def build_submission(force_rebuild=False):

    global _BUILD_CACHE

    if (
        not force_rebuild
        and _BUILD_CACHE is not None
        and not source_changed()
    ):
        return _BUILD_CACHE

    validation = validate_submission()

    if not validation["success"]:
        _BUILD_CACHE = validation
        return _BUILD_CACHE

    library = assemble_library()

    if not library["success"]:
        _BUILD_CACHE = library
        return _BUILD_CACHE

    student = assemble_submission()

    if not student["success"]:
        _BUILD_CACHE = student
        return _BUILD_CACHE

    linker = link_program()

    if not linker["success"]:
        _BUILD_CACHE = linker
        return _BUILD_CACHE

    _BUILD_CACHE = {
        "success": True
    }

    return _BUILD_CACHE