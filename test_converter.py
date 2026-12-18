from converter import translate

def test_basics():
    source='''public class Demo {
public static void main(String[] args) {
int count = 3;
if (count > 2) {
System.out.println("Hi");
}
}
}'''
    result=translate(source)
    assert result.python == 'count = 3\nif count > 2:\n    print("Hi")'
    assert not result.warnings

def test_unsupported_not_silently_changed():
    r=translate('for (int i=0; i<5; i++) {')
    assert r.warnings and 'TODO manual translation' in r.python

def test_boolean():
    assert 'flag = True' in translate('boolean flag = true;').python
