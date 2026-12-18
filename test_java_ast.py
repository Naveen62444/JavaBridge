import ast
from java_ast import translate_java_ast
from comparison import compare_fixture

def test_for_array_method():
    source='''public class Demo {
 public static int add(int a,int b){return a+b;}
 public static void main(String[] args){
 int[] nums={1,2,3};
 for(int i=0;i<3;i++){System.out.println(nums[i]);}
 System.out.println(add(2,3));
 }}'''
    r=translate_java_ast(source)
    ast.parse(r.python)
    assert 'nums = [1, 2, 3]' in r.python
    assert 'Demo.add(2, 3)' in r.python
    assert 'while (i < 3)' in r.python

def test_trusted_comparisons():
    assert compare_fixture('loops_arrays')['status']=='match'
    assert compare_fixture('method')['status']=='match'

def test_reject_arbitrary_execution():
    try: compare_fixture('user_code')
    except ValueError: pass
    else: assert False
