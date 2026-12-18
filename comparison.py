"""Compare ONLY bundled, trusted examples. Never run user-submitted code."""
from pathlib import Path
import subprocess
import tempfile
import sys
import shutil
from java_ast import translate_java_ast

FIXTURES={
    'loops_arrays': '''public class Demo {
 public static void main(String[] args) {
  int[] nums = {1,2,3};
  for (int i=0; i<3; i++) {
   System.out.println(nums[i]);
  }
 }
}''',
    'method': '''public class Demo {
 public static int add(int a, int b) { return a+b; }
 public static void main(String[] args) { System.out.println(add(2,3)); }
}''',
}

def compare_fixture(name):
    if name not in FIXTURES: raise ValueError('Only bundled fixtures may be executed')
    if not shutil.which('javac') or not shutil.which('java'):
        return {'status':'unavailable','detail':'JDK tools javac and java are required'}
    source=FIXTURES[name]
    result=translate_java_ast(source)
    if any('TODO' in line for line in result.python.splitlines()):
        return {'status':'unsupported','detail':'Conversion contains TODOs'}
    # Trusted fixed fixtures only; subprocess timeout is NOT a sandbox.
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)
        (path/'Demo.java').write_text(source)
        (path/'converted.py').write_text(result.python)
        try:
            compile_result=subprocess.run(['javac','Demo.java'],cwd=path,capture_output=True,text=True,timeout=10)
            if compile_result.returncode:
                return {'status':'java_compile_error','detail':compile_result.stderr[:1500]}
            java=subprocess.run(['java','-cp',str(path),'Demo'],cwd=path,capture_output=True,text=True,timeout=5)
            python=subprocess.run([sys.executable,'-I','converted.py'],cwd=path,capture_output=True,text=True,timeout=5)
        except subprocess.TimeoutExpired:
            return {'status':'timeout','detail':'Trusted fixture timed out'}
    return {'status':'match' if java.returncode==python.returncode==0 and java.stdout==python.stdout else 'mismatch',
            'java_stdout':java.stdout[:2000], 'python_stdout':python.stdout[:2000],
            'java_error':java.stderr[:1000], 'python_error':python.stderr[:1000]}
