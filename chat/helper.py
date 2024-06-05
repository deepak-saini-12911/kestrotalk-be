

def stringify_values(data):
    """
    Recursively convert all values in the dictionary to strings.
    """
    if isinstance(data, dict):
        return {str(k): stringify_values(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [stringify_values(i) for i in data]
    else:
        return str(data)