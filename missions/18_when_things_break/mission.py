# CASE 18: When Things Break


def safe_divide(a, b):
    # Return a / b. If b is zero, return None instead of crashing.
    pass   # YOUR CODE HERE


def parse_age(text):
    # Turn text like " 42 " into the int 42.
    # Not a whole number?  raise ValueError("age must be a whole number")
    # Not 0 to 120?        raise ValueError("age out of range")
    pass   # YOUR CODE HERE


def load_ages(texts):
    # Return TWO lists: (good_ages, bad_inputs)
    #   good_ages:  every input that parse_age accepted, as ints
    #   bad_inputs: every input it rejected, as its ORIGINAL text
    # One bad input must never stop the others from being processed.
    pass   # YOUR CODE HERE


def require_fields(record, fields):
    # Return True if every name in `fields` is a key of the dict `record`.
    # Otherwise raise ValueError listing ALL missing ones, sorted:
    #   "missing fields: age, city"
    pass   # YOUR CODE HERE
