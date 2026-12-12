# CASE 21: A Family of Cases


class Case:
    def __init__(self, case_id, title):
        # Store case_id and title.
        pass   # YOUR CODE HERE

    def priority(self):
        # A plain case has priority 1.
        pass   # YOUR CODE HERE

    # Add the magic methods here:
    #   __repr__  ->  Case('C-1', 'Shop robbery')   (use type(self).__name__)
    #   __eq__    ->  equal when case_id is equal
    #   __hash__  ->  so equal cases collapse in a set
    #   __lt__    ->  compare by case_id, so sorted() works


# class FraudCase ... inherits from Case, adds `amount`.
#   priority(): 3 if amount > 10000, otherwise 2
#   __repr__:   FraudCase('C-4', 'Bank job', 50000)


# class MissingPerson ... inherits from Case.
#   priority(): 5


def triage(cases):
    # Return the case_ids, highest priority first. Equal priority: by case_id.
    pass   # YOUR CODE HERE
