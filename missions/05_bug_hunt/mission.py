# CASE 5: Bug Hunt. Both functions below have ONE bug each. Find and fix them.

def average(prices):
    total = 0
    for i in range(1, len(prices)):
        total = total + prices[i]
    return total / len(prices)


def most_expensive(prices):
    best = prices[0]
    for p in prices:
        if p < best:
            best = p
    return best
