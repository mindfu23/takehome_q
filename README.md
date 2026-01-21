This is in response to the take-home questionnaire for James Beach, for a position as technical writer.

The approach I took was to query several different AI responses, synthesize them, then have another AI assess the results. And then, look over the responses so that I understood the differences and why.

In doing this, a couple of potential difficulties with answers from some engines emerged. In specifics, a potential pitfall occurred with some answers that centered around Boolean handling in Python:

isinstance(True, int)   # Returns True!
isinstance(False, int)  # Returns True!

This is because of a historial quirk in python, where bool is a subclass of int. Some solutions would incorrectly accept {"count": True} as valid. Others correctly rejected it. 

Another problem that emerged with some answers were designs that only validated items that already were dicts. One model response (Gemini) used type hints instead, which can be a more correct approach. 

This effort took up the total 15 minutes. :) So the results are presented below. If I were to approach this as more formal document, I would dive more deeply into these details. Questions such as how Python might have started out using Boolean values in this way, how the type hints approach might work better, and similar would be great just for my own understanding as well as potentially informative for others. 

Below is a more detailed set of information for this specific solution. 


# dict[str, int] Validation Decorator

A Python 3.11+ decorator that ensures function arguments are of type `dict[str, int]`.

**Author:** James Beach  
**Assessment for:** Friendli.ai Technical Writer Position

---

## Problem Statement

In a large monorepo, many functions share a common signature: they accept dictionaries with string keys and integer values (`dict[str, int]`). These functions appear across:

- API services
- Data processing pipelines
- CLI tools
- Scheduled billing jobs

This decorator provides **shared validation logic** to improve developer experience and reduce code duplication.

---

## Quick Start

### Installation

No external dependencies required. Copy `validate_dict_str_int.py` into your project.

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

The decorator inspects the function's type hints and only validates arguments annotated as `dict[str, int]`. This is more precise than validating "all dicts":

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

`DictValidationError` (a subclass of `TypeError`) allows calling code to catch validation errors specifically while still being compatible with generic `TypeError` handling.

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

