# CASE 11: The Interview Room


def greet(name, title="Detective"):
    # Return "Hello, <title> <name>"   e.g. greet("Rao") -> "Hello, Detective Rao"
    pass   # YOUR CODE HERE


def low_high_avg(nums):
    # Return a TUPLE of three things: (smallest, largest, mean rounded to 2 dp)
    # [3, 9, 5]  ->  (3, 9, 5.67)
    pass   # YOUR CODE HERE


def clamp(value, low=0, high=100):
    # Keep value between low and high.
    # clamp(150) -> 100,  clamp(-5) -> 0,  clamp(50) -> 50
    pass   # YOUR CODE HERE


def percent_change(old, new):
    # Percentage change from old to new, rounded to 1 decimal place.
    # percent_change(50, 75) -> 50.0
    pass   # YOUR CODE HERE


# ---------------------------------------------------------------
# The last detective left this one behind. It LOOKS correct.
# Call it twice without a list and watch what happens. Then fix it.
# ---------------------------------------------------------------
def add_note(note, notes=[]):
    notes.append(note)
    return notes
