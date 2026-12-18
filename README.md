# JavaBridge | Live Java-to-Python Learning Translator

A beginner-friendly **Streamlit** web application that translates a supported subset of Java to Python as you type. It shows both languages side by side, explains translated lines, and lets users turn the syntax reference on or off. You can download the generated `.py` file.

## Current working features
- Live translation from Java input to Python output
- Optional syntax reference toggle
- Optional per-line explanations, including original Java and resulting Python
- Python code download
- Explicit warnings for unsupported Java constructs
- Basic tests

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL Streamlit prints (usually `http://localhost:8501`). No API key is needed. Do not execute untrusted converted code.

## Supported syntax (initial MVP)
- Java `class` and `public static void main` wrappers (omitted)
- Typed declarations and assignments (`int`, `double`, `float`, `long`, `boolean`, `String`, `char`)
- `System.out.println(...)` → `print(...)`
- `if`, `else`, `while`, braces, semicolons
- `true`, `false`, `null`, `&&`, `||`, `!`
- `x++`, `x--`, comments

**Not supported:** general Java programs, `for`, methods, classes with fields, constructors, arrays, collections, exceptions, generics, imports, switch, inheritance and many Java-specific semantics. These produce warnings rather than invented translations. A syntactically plausible result is not guaranteed to behave identically: types, integer division, scoping, string concatenation and overflow differ between languages.

## How the code works
1. `app.py` creates the Streamlit user interface. The Java text area triggers a rerun when edited.
2. The `Show Java and Python syntax reference` toggle controls whether the rule reference appears.
3. The `Explain each translated line` toggle controls expandable per-line explanations.
4. `converter.py` reads each line, removes Java-only wrappers and braces, and tracks indentation.
5. Regular expressions recognise supported statements; `expr()` replaces simple Java literals and logical operators.
6. Unsupported statements become `# TODO manual translation` comments with visible warnings.
7. The result is displayed with Python syntax highlighting and can be downloaded.
8. `test_converter.py` checks a basic program, unsupported syntax and boolean conversion.

## Roadmap
- [x] Interactive Java/Python editor, syntax toggle, per-line explanations, downloads
- [ ] Full Java parser (tree-sitter or JavaParser) instead of simple regular expressions
- [ ] Java `for` loops, methods, classes and arrays
- [ ] AST-based semantic transformations and type-aware warnings
- [ ] Java/Python test comparison using sandboxed execution
- [ ] Richer documentation, examples and deployment

## Honest limitations
This is a **learning tool and subset translator**, not a production Java-to-Python compiler. It does not run Java or Python code. Review every conversion before using it.

## License
MIT.

## v0.2: Python to Java added

The application now has a **Conversion direction** selector for both `Java → Python` and `Python → Java`. Python-to-Java conversion uses Python's built-in `ast` parser, supports basic assignments with literal type inference, `print`, `if/else`, `while`, compound increments and `pass`, and generates a Java `Converted` class with a `main` method. Each supported line includes an explanation; the syntax reference and explanations can be toggled independently. Java code can be downloaded as `Converted.java`.

### Python-to-Java example

Python:
```python
count = 3
if count > 2:
    print("Ready")
```
Java:
```java
public class Converted {
    public static void main(String[] args) {
        int count = 3;
        if (count > 2) {
            System.out.println("Ready");
        }
    }
}
```

**Limitations:** Python-to-Java is a teaching prototype. It does not support arbitrary functions, imports, dynamic typing, list comprehensions or complex Python programs. A new variable must start with a literal value for the simple type inference to work. Java output must be reviewed and compiled before use.

Run `pytest -q` to check both directions.
