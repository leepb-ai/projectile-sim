# List comprehension
def average_of_evens(numbers:list)->float:
    even_nums = [i for i in numbers if i % 2 == 0]
    return sum(even_nums)/len(even_nums) if len(even_nums) > 0 else 0

print(average_of_evens([1,2,3,4,6]))
print(average_of_evens([1,3,5]))

#list Comprehension
def word_lengths(words: list) -> dict:
    return {i : len(i) for i in words}

print(word_lengths(["hi","python"]))

# Cunting with dict
def count_letters(text:str)-> dict:
    counts = {}
    for letter in text:
        counts[letter] = counts.get(letter,0) + 1
    return counts
   

print(count_letters("banana"))





