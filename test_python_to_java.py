from python_to_java import translate_python

def test_python_to_java():
    r=translate_python('count = 3\nif count > 2:\n    print("Ready")')
    assert 'int count = 3;' in r.python
    assert 'if (count > 2) {' in r.python
    assert 'System.out.println("Ready");' in r.python
    assert not r.warnings

def test_unsupported():
    r=translate_python('items = [1,2,3]')
    assert r.warnings
    assert 'TODO manual translation' in r.python

def test_syntax_error():
    assert translate_python('if:').warnings
