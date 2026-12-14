def create_human_review(
    script_id,
    criterion,
    rubric_item,
    evidence,
    marks,
    description
):

    return {
        "script_id": script_id,
        "criterion": criterion,
        "result": "HUMAN_REVIEW",
        "total_marks_awarded": 0,
        "total_marks_available": marks,
        "tests": [],
        "human_review": {
            "required": True,
            "rubric_item": rubric_item,
            "evidence": evidence,
            "description": description
        }
    }