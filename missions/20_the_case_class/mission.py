# CASE 20: The Case Class


class Case:
    def __init__(self, case_id, title, district):
        # Store case_id, title and district on self.
        # A new case starts with status "open" and an empty evidence list.
        pass   # YOUR CODE HERE

    def add_evidence(self, item, value):
        # Store the pair (item, value) in this case's evidence.
        pass   # YOUR CODE HERE

    def total_value(self):
        # The sum of every evidence value.
        pass   # YOUR CODE HERE

    def close(self):
        # Set status to "closed". If it is ALREADY closed, raise ValueError.
        pass   # YOUR CODE HERE

    def summary(self):
        # "C-1 Shop robbery [open] 2 items, value 170.5"
        pass   # YOUR CODE HERE
