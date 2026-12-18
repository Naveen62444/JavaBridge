"""Educational Python-to-Java subset converter. Does not execute input."""
import ast
from converter import Result


def _expression(node):
    if isinstance(node, ast.Constant):
        if node.value is True: return 'true'
        if node.value is False: return 'false'
        if node.value is None: return 'null'
        if isinstance(node.value, str): return '"' + node.value.replace('\\','\\\\').replace('"','\\"') + '"'
        return repr(node.value)
    if isinstance(node, ast.Name): return node.id
    if isinstance(node, ast.BinOp):
        ops={ast.Add:'+',ast.Sub:'-',ast.Mult:'*',ast.Div:'/',ast.Mod:'%'}
        symbol=ops.get(type(node.op))
        if symbol: return f'({_expression(node.left)} {symbol} {_expression(node.right)})'
    if isinstance(node, ast.Compare) and len(node.ops)==1:
        ops={ast.Eq:'==',ast.NotEq:'!=',ast.Lt:'<',ast.LtE:'<=',ast.Gt:'>',ast.GtE:'>='}
        symbol=ops.get(type(node.ops[0]))
        if symbol: return f'{_expression(node.left)} {symbol} {_expression(node.comparators[0])}'
    if isinstance(node, ast.BoolOp):
        symbol=' && ' if isinstance(node.op,ast.And) else ' || '
        return '('+symbol.join(_expression(v) for v in node.values)+')'
    if isinstance(node, ast.UnaryOp) and isinstance(node.op,ast.Not): return '!('+_expression(node.operand)+')'
    raise ValueError('Unsupported Python expression')


def _type(value):
    if isinstance(value,ast.Constant):
        if isinstance(value.value,bool): return 'boolean'
        if isinstance(value.value,int): return 'int'
        if isinstance(value.value,float): return 'double'
        if isinstance(value.value,str): return 'String'
    return None


def translate_python(source):
    warnings=[]; explanations=[]; lines=['public class Converted {','    public static void main(String[] args) {']
    declared=set()
    try: tree=ast.parse(source)
    except SyntaxError as e:
        return Result('',[],[f'Python syntax error at line {e.lineno}: {e.msg}'])

    def block(statements,depth):
        for node in statements:
            padding='    '*depth
            try:
                if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
                    name=node.targets[0].id; typ=_type(node.value)
                    if name not in declared:
                        if not typ: raise ValueError('Cannot infer Java type for new variable')
                        declared.add(name)
                        line=f'{typ} {name} = {_expression(node.value)};'
                    else: line=f'{name} = {_expression(node.value)};'
                    why='Java variables need a declared type on first assignment.'
                elif isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id=='print' and len(node.value.args)==1 and not node.value.keywords:
                    line=f'System.out.println({_expression(node.value.args[0])});'
                    why='Python print becomes Java System.out.println.'
                elif isinstance(node,ast.If):
                    line=f'if ({_expression(node.test)}) {{'
                    lines.append(padding+line)
                    explanations.append((node.lineno,ast.get_source_segment(source,node).splitlines()[0],line,'Python if becomes a Java conditional block.'))
                    block(node.body,depth+1)
                    if node.orelse:
                        lines.append(padding+'} else {')
                        block(node.orelse,depth+1)
                    lines.append(padding+'}')
                    continue
                elif isinstance(node,ast.While):
                    line=f'while ({_expression(node.test)}) {{'
                    lines.append(padding+line)
                    explanations.append((node.lineno,ast.get_source_segment(source,node).splitlines()[0],line,'Python while becomes a Java while block.'))
                    block(node.body,depth+1)
                    lines.append(padding+'}')
                    continue
                elif isinstance(node,ast.AugAssign) and isinstance(node.target,ast.Name) and isinstance(node.op,(ast.Add,ast.Sub)):
                    sign='+=' if isinstance(node.op,ast.Add) else '-='
                    line=f'{node.target.id} {sign} {_expression(node.value)};'
                    why='Java supports compound assignment too.'
                elif isinstance(node,ast.Pass):
                    line='// pass';why='Java has no pass statement.'
                else: raise ValueError('Unsupported statement')
                lines.append(padding+line)
                explanations.append((node.lineno,ast.get_source_segment(source,node).splitlines()[0],line,why))
            except ValueError as error:
                original=ast.get_source_segment(source,node) or ''
                warnings.append(f'Line {node.lineno}: {error}: {original.splitlines()[0]}')
                lines.append(padding+'// TODO manual translation: '+original.splitlines()[0])
    block(tree.body,2)
    lines+=['    }','}']
    return Result('\n'.join(lines),explanations,warnings)
