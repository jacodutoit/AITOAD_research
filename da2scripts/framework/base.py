"""
Base class for test scripts.
"""

from .results import aggregate_script


class TestScript:

    def __init__(
        self,
        script_id,
        criterion
    ):

        self.script_id = script_id
        self.criterion = criterion
        self.results = []

    def add_result(
        self,
        result
    ):

        self.results.append(result)

    def aggregate(self):

        return aggregate_script(
            self.script_id,
            self.criterion,
            self.results
        )