# BOSS CASE: The Case Board
# Build these three classes in order. Run `python3 play.py check` often:
# the tests go class by class and tell you exactly what is still wrong.


class Case:
    def __init__(self, case_id, district, value):
        # Store case_id, district, value. A new case has detective = None.
        pass   # YOUR CODE HERE


class Detective:
    def __init__(self, name, capacity=2):
        # Store name and capacity. A new detective has an empty list of cases.
        pass   # YOUR CODE HERE

    def is_free(self):
        # True if this detective holds fewer cases than their capacity.
        pass   # YOUR CODE HERE


class Board:
    def __init__(self):
        # self.cases = {}       case_id -> Case
        # self.detectives = {}  name    -> Detective
        pass   # YOUR CODE HERE

    def add_case(self, case_id, district, value):
        # Create a Case and store it. ValueError if the id already exists.
        pass   # YOUR CODE HERE

    def add_detective(self, name, capacity=2):
        # Create a Detective and store it. ValueError if the name already exists.
        pass   # YOUR CODE HERE

    def assign(self, case_id, name):
        # ValueError if: unknown case, unknown detective, case already
        # assigned, or detective at capacity. CHECK ALL OF THESE FIRST,
        # then update BOTH the case and the detective.
        pass   # YOUR CODE HERE

    def unassigned(self):
        # Sorted list of case ids that have no detective.
        pass   # YOUR CODE HERE

    def workload(self):
        # {detective name: number of cases they hold}
        pass   # YOUR CODE HERE

    def value_by_district(self):
        # {district: total value of its cases}
        pass   # YOUR CODE HERE

    def auto_assign(self):
        # For each unassigned case, in id order: give it to the free detective
        # with the FEWEST cases (ties: name A-Z). Stop when nobody is free.
        # Return how many cases you assigned.
        pass   # YOUR CODE HERE
