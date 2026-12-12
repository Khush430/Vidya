# BOSS CASE: The Case File Analyser
#
# The raw data looks like this (a list of text lines):
#
#   "id,type,district,value,solved"      <- header, NOT a record
#   "1,theft,north,120.0,yes"
#   ""                                   <- blank, skip it
#   "2,fraud,south,900.5,no"
#
# Build it in this order. Run `python3 play.py check` after each function:
# the message tells you which part is still wrong.


def parse_record(line):
    # One line of text -> one dict:
    #   {"id": 1, "type": "theft", "district": "north", "value": 120.0, "solved": True}
    # id is an int, value is a float, solved is True for "yes" (any case).
    # Strip stray spaces from every part.
    pass   # YOUR CODE HERE


def load_all(lines):
    # All the lines -> a list of records.
    # Skip the FIRST line (the header) and any line that is blank.
    pass   # YOUR CODE HERE


def count_by(records, field):
    # How many records have each value of `field`.
    # count_by(records, "type") -> {"theft": 3, "fraud": 1, ...}
    pass   # YOUR CODE HERE


def total_by(records, group_field, value_field):
    # Sum of value_field for each group.
    # total_by(records, "district", "value") -> {"north": 225.0, "south": 980.5}
    pass   # YOUR CODE HERE


def solve_rate(records):
    # Percentage of records with solved == True, rounded to 1 decimal place.
    # An empty list must return 0.0, not crash.
    pass   # YOUR CODE HERE


def report(lines):
    # Use your functions above. Do NOT copy their logic in here.
    # Return a dict with exactly these keys:
    #   "incidents"          number of records
    #   "by_type"            count_by(records, "type")
    #   "value_by_district"  total_by(records, "district", "value")
    #   "solve_rate"         solve_rate(records)
    #   "worst_district"     the district with the highest total value
    pass   # YOUR CODE HERE
