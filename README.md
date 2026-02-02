**Author:** James Beach  
**Assessment for:** Friendli.ai Technical Writer Position

This is in response to the take-home questionnaire for James Beach, for a position as technical writer.

**Background**

You are working in a large monorepo and notice that many functions share a common signature: each accepts a dictionary with string keys and whole number values. These functions appear across a variety of contexts, including API services, data processing pipelines, CLI tools, and scheduled billing jobs. To improve the team’s developer experience and reduce duplicated validation logic, you decide to introduce a shared utility.

**Problem**

Your task is to implement a Python 3.11+ decorator that ensures only variables of type
dict[str, int] are passed to the wrapped function.

**My Approach**

The approach I took to answer this question was to query several different publicly available AI models, synthesize them, and then have another AI assess the results. At that point I looked over the the intial responses and their synthesis, to understand the differences and why. I then took what seemed to be the most sensible of the steps offered, and moved forward.

In the process, a couple of potential difficulties with answers from some engines emerged. In specifics, a potential pitfall occurred with some answers that centered around Boolean handling in Python:

isinstance(True, int)   # Returns True!
isinstance(False, int)  # Returns True!

This is because of a historial quirk in python, where bool is a subclass of int. Some solutions would incorrectly accept {"count": True} as valid. Others correctly rejected it. 

Another problem with some answers were designs that only validated items that already were dicts. One model response (Gemini) used type hints instead, which can be a more correct approach. 

This effort took up the total 15 minutes. :) So the results are presented below. If I were to approach this as a more formal document, I would dive more deeply into these details. In specifics, I would go deeper into why Python might have started out using Boolean values in this way, and how the type hints approach might work better, and similar. Being more deeply familiar with details like these greatly benefits my own understanding, as well as being potentially informative for others. 

**Solution**

Following is more detailed information for this specific solution. 

# dict[str, int] Validation Decorator

A Python 3.11+ decorator that ensures function arguments are of type `dict[str, int]`.



---

## Problem Statement

In a large monorepo, many functions can share a common signature. They accept dictionaries with string keys and integer values (`dict[str, int]`). These functions appear across:

- API services
- Data processing pipelines
- CLI tools
- Scheduled billing jobs

This decorator provides **shared validation logic** to improve developer experience and reduce code duplication.

---

## Quick Start

### Installation

No external dependencies are required. Copy `validate_dict_str_int.py` into your project.

### Basic Usage

```python
from validate_dict_str_int import validate_dict_str_int

@validate_dict_str_int
def process_counts(data: dict[str, int]) -> int:
    return sum(data.values())

# Valid usage
process_counts({"apples": 3, "oranges": 5})  # Returns 8

# Invalid usage - raises DictValidationError
process_counts({"apples": "three"})  # String value
process_counts({"apples": True})     # Boolean value
process_counts({123: 456})           # Integer key
```

---

## How to Run

### Run the demonstration script

```bash
python validate_dict_str_int.py
```

This runs built-in examples showing both valid and invalid inputs.

### Run with pytest (optional)

```bash
pip install pytest
pytest test_validate_dict_str_int.py -v
```

---

## Design Decisions

### Why use type hints to determine what to validate?

The decorator inspects the function's type hints, and only validates arguments annotated as `dict[str, int]`. This is more precise than validating "all dicts":

```python
@validate_dict_str_int
def process(data: dict[str, int], config: dict[str, str]) -> int:
    # Only 'data' is validated; 'config' has different typing
    return sum(data.values())
```

### Why reject booleans?

In Python, `bool` is a subclass of `int`:

```python
isinstance(True, int)   # Returns True!
```

For most business logic (counts, prices, quantities), accepting `True` as "1" would be a bug. This decorator explicitly rejects boolean values.

### Why use a custom exception?

`DictValidationError` (a subclass of `TypeError`) allows calling code to catch validation errors specifically, while still being compatible with generic `TypeError` handling.

---

## Files

| File | Description |
|------|-------------|
| `validate_dict_str_int.py` | Main decorator implementation with examples |
| `test_validate_dict_str_int.py` | pytest test suite |
| `README.md` | This documentation |

---

## Requirements

- Python 3.11+
- No external dependencies

---

## License

MIT License - Free to use and modify.

