import re

def contains_instruction(
    source_code,
    instruction
):

    pattern = (
        rf"^\s*{instruction}\b"
    )

    return re.search(
        pattern,
        source_code,
        re.MULTILINE
    ) is not None


def contains_any_instruction(
    source_code,
    instructions
):

    for instruction in instructions:

        if contains_instruction(
            source_code,
            instruction
        ):
            return True

    return False

def contains_label(
    source_code,
    label
):

    pattern = (
        rf"^\s*{label}:"
    )

    return re.search(
        pattern,
        source_code,
        re.MULTILINE
    ) is not None

def find_labels(
    source_code
):

    return re.findall(
        r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*:",
        source_code,
        re.MULTILINE
    )

def contains_ret(source_code):

    return re.search(
        r"^\s*ret\b",
        source_code,
        re.MULTILINE | re.IGNORECASE
    ) is not None


def find_calls(source_code):

    matches = re.findall(
        r"^\s*call\s+([A-Za-z_][A-Za-z0-9_]*)",
        source_code,
        re.MULTILINE | re.IGNORECASE
    )

    return set(
        m.lower()
        for m in matches
    )


def is_library_call(name):

    library_calls = {

        "outputstr",
        "outputint",
        "outputuint",

        "inputint",
        "inputstr",

        "exit",

        "copybuffer",
        "clearbuffer",
        "inputtext"
    }

    return (
        name.lower()
        in library_calls
    )