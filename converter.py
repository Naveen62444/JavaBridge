"""Small, deliberately bounded educational Java-to-Python translator.
Supports a subset, not general Java. Never executes user code.
"""
import re
from dataclasses import dataclass

@dataclass
class Result:
    python: str
    explanations: list
    warnings: list

RULES = [
    ('System.out.println', 'print', 'Java prints a line with System.out.println; Python uses print.'),
    ('boolean', 'bool', 'Java boolean values use boolean; Python annotations use bool.'),
    ('true / false', 'True / False', 'Python boolean literals are capitalised.'),
    ('&& / || / !', 'and / or / not', 'Python uses words for logical operators.'),
    ('{ } and ;', 'indentation and newline', 'Python uses indentation instead of braces and semicolons.'),
]

def expr(text):
    text = re.sub(r'\btrue\b', 'True', text)
    text = re.sub(r'\bfalse\b', 'False', text)
    text = re.sub(r'\bnull\b', 'None', text)
    text = text.replace('&&', ' and ').replace('||', ' or ')
    text = re.sub(r'!(?!=)', 'not ', text)
    text = re.sub(r'\bMath\.pow\(', 'pow(', text)
    return text.strip()

def translate(source):
    out, explanations, warnings = [], [], []
    indent = 0
    lines = source.splitlines()
    for n, original in enumerate(lines, 1):
        s = original.strip()
        if not s:
            continue
        if s.startswith('//'):
            out.append('    '*indent + '# ' + s[2:].strip())
            explanations.append((n, original, out[-1].strip(), 'Java comment becomes a Python comment.'))
            continue
        while s.startswith('}'):
            indent = max(0, indent-1)
            s=s[1:].strip()
        if not s:
            continue
        if s.startswith('import ') or s.startswith('package '):
            warnings.append(f'Line {n}: Java package/import requires manual Python equivalent.')
            continue
        # Skip class and main wrappers, retaining their bodies.
        if re.fullmatch(r'(public\s+)?class\s+\w+\s*\{',s):
            explanations.append((n,original,'(wrapper omitted)','Python script does not need a Java class wrapper.'))
            continue
        if re.fullmatch(r'public\s+static\s+void\s+main\s*\(String\[\]\s+\w+\)\s*\{',s):
            explanations.append((n,original,'(wrapper omitted)','Top-level Python code runs without Java main.'))
            continue
        closes = 0
        while s.endswith('}'):
            s=s[:-1].rstrip()
            closes += 1
        opens = s.endswith('{')
        if opens:
            s=s[:-1].rstrip()
        s=s.rstrip(';').strip()
        rendered = None
        why = ''
        match = re.fullmatch(r'System\.out\.println\((.*)\)',s)
        if match:
            rendered='print('+expr(match.group(1))+')'
            why='System.out.println maps to print.'
        if rendered is None:
            match=re.fullmatch(r'(?:final\s+)?(?:int|double|float|long|boolean|String|char)\s+(\w+)\s*=\s*(.+)',s)
            if match:
                rendered=f'{match.group(1)} = {expr(match.group(2))}'
                why='Python variables do not require Java type declarations.'
        if rendered is None:
            match=re.fullmatch(r'(?:int|double|float|long|boolean|String|char)\s+(\w+)',s)
            if match:
                rendered=f'{match.group(1)} = None'
                why='Uninitialised declaration becomes None; review Java defaults and types.'
        if rendered is None:
            match=re.fullmatch(r'(if|while)\s*\((.+)\)',s)
            if match and opens:
                rendered=f'{match.group(1)} {expr(match.group(2))}:'
                why='Parenthesised condition and brace become a colon and indentation.'
        if rendered is None and s=='else' and opens:
            rendered='else:'
            why='Else uses a colon and indentation.'
        if rendered is None:
            match=re.fullmatch(r'(\w+)\+\+',s)
            if match:
                rendered=f'{match.group(1)} += 1'
                why='Python has no ++ operator.'
        if rendered is None:
            match=re.fullmatch(r'(\w+)--',s)
            if match:
                rendered=f'{match.group(1)} -= 1'
                why='Python has no -- operator.'
        if rendered is None:
            match=re.fullmatch(r'(\w+)\s*(=|\+=|-=|\*=|/=)\s*(.+)',s)
            if match:
                rendered=f'{match.group(1)} {match.group(2)} {expr(match.group(3))}'
                why='Assignment syntax is similar; expressions may need semantic review.'
        if rendered is None:
            warnings.append(f'Line {n}: unsupported Java syntax: {original.strip()}')
            rendered=f'# TODO manual translation: {original.strip()}'
            why='Unsupported construct was preserved as a comment, not silently converted.'
        out.append('    '*indent + rendered)
        explanations.append((n,original,rendered,why))
        if opens:
            indent+=1
        indent=max(0,indent-closes)
    if not out:
        warnings.append('Enter Java code to translate.')
    return Result('\n'.join(out),explanations,warnings)
