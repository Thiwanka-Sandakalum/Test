# Code Assessment Solutions

This document outlines the approach and best practices utilized to solve the two coding assignments.

---

## Assignment 1: C++ In-Place Word Reversal

### Problem
Reverse each word in an input string while leaving the order of the words unchanged. A word consists of alphanumeric characters; punctuation and spaces must remain strictly untouched. 

### Solution Approach
The goal was to provide a high-performance, production-quality C++ solution prioritizing both execution speed and clarity. 

1. **`constexpr` Lookup Table for Character Validation**
   Instead of relying on the standard library's `std::isalnum()`, which incurs function call overhead and locale-lookup delays, we implemented `AlnumTable`. This 256-entry boolean array is fully evaluated at compile time via `constexpr`. During runtime, validating whether a character is part of a word requires only a single `O(1)` memory access.

2. **In-Place Two-Pointer Reversal**
   To avoid the performance hit of allocating new strings, substring buffers, or string concatenation, we utilized an in-place two-pointer technique. The algorithm scans for the start and end of a valid word, and then calls `std::swap` from the outer boundaries moving inward. This results in an $O(N)$ time complexity and strict $O(1)$ auxiliary space complexity.

3. **Pass-by-Value Semantics**
   The function signature accepts `std::string str` by value rather than by `const std::string&`. Because a new reversed string must be returned anyway, passing by value provides optimal memory semantics: if an lvalue is provided, the string is copied exactly once; if an rvalue (temporary) is provided, the compiler employs zero-copy move semantics automatically.

---

## Assignment 2: Python Version Update Script Refactoring

### Problem
Refactor a legacy Python script created by an intern. The script is responsible for reading a build number from the environment and updating specific targets in an `SConstruct` file and a `VERSION` file. The original code was bug-prone, non-atomic, and violated Python conventions.

### Solution Approach
The refactored solution focused heavily on reliability, modularity, atomic file operations, and comprehensive automated testing.

1. **Atomic File Operations**
   The original code wrote to a temporary file, deleted the source file, and then renamed the temporary file back to the source. If the process crashed mid-execution, the target files would be completely lost. The new solution writes the modified content securely using Python's `tempfile` and performs a single `os.replace`. This syscall is atomic on both POSIX and modern Windows systems, guaranteeing that the target files are never in a corrupted or missing state.

2. **Robust Input Validation & Error Handling**
   The code was updated to safely fetch `BuildNum` and `SourcePath` using exception handling rather than raw dictionary lookups, preventing opaque stack traces on failure. We also validate that `BuildNum` strictly consists of integers (`isdigit()`), neutralizing the risk of regex injection vectors (such as unintended backslashes or capture group references).

3. **Boundary-Aware Regular Expressions**
   The original intern's script relied on naive regex matching (`point=[\d]+`) that would incorrectly flag partial matches like `viewpoint=5`. The refactored solution introduces word boundaries (`\b`) and flexible whitespace tracking (`\s*`), ensuring we exclusively target the exact configuration variables intended while remaining resilient to formatting changes upstream.

4. **DRY Abstractions and Testing**
   Duplicate logic for processing the `SConstruct` and `VERSION` files was modularized into a shared, generic `_replace_in_file` mechanism. Lastly, a complete `unittest` test suite was written to enforce the atomic behaviors, simulate file manipulation edge-cases (like preserving original line endings and file permissions), and guarantee correctness against missing or corrupted files.
