# Project (models)
class Project:

    def __init__(
        self,
        project_id,
        project_name,
        budget
    ):

        self.project_id = project_id
        self.project_name = project_name
        self.budget = float(budget)

    def calculate_utilization(self, expenses):

        if self.budget == 0:
            return 0

        return (expenses / self.budget) * 100

    def is_over_budget(self, expenses):

        return expenses > self.budget