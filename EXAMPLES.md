# Practical examples and limitations

## Java arrays and for loop
```java
public class Demo {
 public static void main(String[] args) {
  int[] nums = {1,2,3};
  for (int i=0; i<3; i++) { System.out.println(nums[i]); }
 }
}
```
The AST converter emits a Python class, static `main`, list `nums`, a `while` loop and index access. The loop update is appended after the body. **Caution:** a Java `continue` would need special handling and is not supported.

## Java static method
```java
public class Demo {
 public static int add(int a, int b) { return a+b; }
 public static void main(String[] args) { System.out.println(add(2,3)); }
}
```
The converter maps `add` to `@staticmethod` and qualifies calls as `Demo.add(...)`.

## Python to Java
```python
count = 3
if count > 2:
    print("Ready")
```
Converts to a `Converted` class with `main`, an `int` declaration, `if` and `System.out.println`.

## Type-aware caveats
- Java `int` has fixed-width overflow; Python `int` does not.
- Java integer `/` truncates toward zero; Python `/` yields float.
- Java arrays have fixed size; Python lists can resize.
- Java instance/class field semantics differ from Python.
- Java `String` concatenation and `null` differ from Python `str` and `None`.
- Conversion is not proof of equivalent behaviour.

## Output comparison
`python -m pytest -q` includes two fixed examples compiled with `javac`, executed with `java`, and compared with Python output. Requires JDK. The application never executes pasted code. `subprocess` timeouts are not a secure sandbox; a public arbitrary-code execution feature would require hardened isolation such as a separate microVM, no network, resource limits and authentication.

## Deploy locally
```bash
docker build -t javabridge .
docker run --rm -p 8501:8501 javabridge
```
The Docker image provides the translator UI but does not include the JDK; the comparison panel will report `unavailable` unless Java tools are installed. Do not expose this starter publicly without authentication, rate limiting, monitoring and review.
