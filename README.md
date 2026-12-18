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

## v0.3: AST-based Java parsing and practical comparison

Java-to-Python now uses **Tree-sitter Java** rather than line-by-line regular expressions. Supported cases include class wrappers, static methods, parameters, returns, local variables, array initialisers/indexing, simple `for` loops (translated to `while`), `if/else`, `while`, assignments, and basic expressions. It emits explanations and explicit TODOs for unsupported syntax. This is not a full Java semantic compiler.

The Python-to-Java side continues to use Python `ast` with its earlier supported subset. Type-aware warnings and documented semantic caveats cover numeric conversion, integer division, overflow and array differences. See `EXAMPLES.md`.

**Trusted comparison:** The UI can compile and compare only two bundled Java/Python examples. User-pasted code is **never executed**. A timeout around a subprocess is not a sandbox; secure arbitrary code execution is **not implemented**. The comparison tests need a local JDK (`javac` and `java`).

**Deployment:** `Dockerfile` provides a local Streamlit container. This is not a hardened multi-tenant deployment. The container does not include a JDK, so output comparison is unavailable there by default.

### Install and run
```bash
pip install -r requirements.txt
streamlit run app.py
pytest -q
```

### Roadmap status
- [x] Tree-sitter Java parser for supported AST nodes (not full semantic coverage)
- [x] Basic Java for loops, static methods, class wrappers, arrays
- [x] AST transformations and initial type/semantic warnings
- [x] Output comparison on trusted bundled examples only
- [x] Expanded examples and Docker local deployment starter
- [ ] General Java language coverage and faithful Java semantics
- [ ] Hardened sandbox for arbitrary user code (not enabled)
- [ ] Public production deployment and browser end-to-end validation
