# Measurement Calculation

def calculate_volume(length, width, height, items):

    total_volume = length * width * height * items

    return total_volume


# Billing Calculation

def calculate_bill(quantity, rate):

    expected_cost = quantity * rate

    return expected_cost


# Discrepancy Calculation

def calculate_discrepancy(billed_amount, expected_cost):

    difference = billed_amount - expected_cost

    return difference