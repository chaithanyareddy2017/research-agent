def add_numbers(a, b):
    result = a + b
    return result

def describe_topic(topic, count):
    sentence = f"Fetching {count} papers about {topic}"
    return sentence

# Call both functions
print(add_numbers(3, 5))
print(describe_topic("reinforcement learning", 3))