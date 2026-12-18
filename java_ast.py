"""Tree-sitter Java -> Python subset translator with explicit unsupported warnings."""
import re
from tree_sitter import Language, Parser
import tree_sitter_java
from converter import Result


def translate_java_ast(source):
    data=source.encode('utf-8')
    root=Parser(Language(tree_sitter_java.language())).parse(data).root_node
    warnings=[]; explanations=[]; output=[]
    current_class=''; static_methods=set()
    def text(n): return data[n.start_byte:n.end_byte].decode('utf-8') if n else ''
    def field(n,k): return n.child_by_field_name(k)
    def error(n,msg):
        warnings.append(f'Line {n.start_point.row+1}: {msg}: {text(n)[:110]}')
        return 'pass  # TODO: '+msg
    def exp(n):
        if n is None: raise ValueError('missing expression')
        t=n.type
        if t in ('identifier','decimal_integer_literal','decimal_floating_point_literal','string_literal','character_literal'):
            return text(n)
        if t in ('true','false','null_literal'): return {'true':'True','false':'False','null_literal':'None'}[t]
        if t=='parenthesized_expression': return '('+exp(n.named_children[0])+')'
        if t=='binary_expression':
            a,b=n.named_children[:2]
            between=data[a.end_byte:b.start_byte].decode().strip()
            op={'&&':'and','||':'or'}.get(between,between)
            if op not in ('+','-','*','/','%','<','>','<=','>=','==','!=','and','or'):
                raise ValueError('unsupported operator '+op)
            return f'({exp(a)} {op} {exp(b)})'
        if t=='unary_expression':
            op=text(n)[:n.named_children[0].start_byte-n.start_byte].strip()
            return ('not ' if op=='!' else op)+exp(n.named_children[0])
        if t=='update_expression':
            raise ValueError('update expression only supported as statement')
        if t=='array_access': return exp(n.named_children[0])+'['+exp(n.named_children[1])+']'
        if t=='array_initializer': return '['+', '.join(exp(c) for c in n.named_children)+']'
        if t=='method_invocation':
            name=text(field(n,'name'))
            args=field(n,'arguments')
            values=[exp(c) for c in args.named_children] if args else []
            obj=text(field(n,'object'))
            if obj=='System.out' and name in ('println','print'):
                return 'print('+', '.join(values)+')'
            if obj: raise ValueError('unsupported object method call')
            return (current_class+'.' if name in static_methods else '')+name+'('+', '.join(values)+')'
        if t=='assignment_expression':
            left,right=field(n,'left'),field(n,'right')
            between=data[left.end_byte:right.start_byte].decode().strip()
            if between not in ('=','+=','-=','*=','/='): raise ValueError('unsupported assignment')
            return f'{exp(left)} {between} {exp(right)}'
        raise ValueError('unsupported expression '+t)
    def emit(line,n,depth,why):
        output.append('    '*depth+line)
        explanations.append((n.start_point.row+1,text(n).splitlines()[0][:100],line,why))
    def statements(nodes,depth):
        for n in nodes:
            try:
                t=n.type
                if t in ('block','class_body'):
                    statements(n.named_children,depth);continue
                if t=='local_variable_declaration':
                    declared=text(field(n,'type'))
                    for v in [c for c in n.named_children if c.type=='variable_declarator']:
                        name=text(field(v,'name'));value=field(v,'value')
                        if not value: raise ValueError('uninitialised variable')
                        rendered=exp(value)
                        if declared in ('int','long') and value.type=='decimal_floating_point_literal':
                            warnings.append(f'Line {n.start_point.row+1}: narrowing float to integer')
                        emit(f'{name} = {rendered}',n,depth,f'Java {declared} declaration becomes a Python assignment; check type semantics.')
                    continue
                if t=='expression_statement':
                    e=n.named_children[0]
                    if e.type=='update_expression':
                        raw=text(e);name=raw.strip('+- ')
                        line=f'{name} '+('+= 1' if '++' in raw else '-= 1')
                    else: line=exp(e)
                    emit(line,n,depth,'Java expression statement translated to Python.');continue
                if t=='return_statement':
                    emit('return '+exp(n.named_children[0]) if n.named_children else 'return',n,depth,'Return value from method.');continue
                if t=='if_statement':
                    cond=field(n,'condition');yes=field(n,'consequence');no=field(n,'alternative')
                    emit('if '+exp(cond)+':',n,depth,'Java if condition uses Python indentation.')
                    statements(yes.named_children if yes.type=='block' else [yes],depth+1)
                    if no:
                        emit('else:',n,depth,'Alternative branch.')
                        statements(no.named_children if no.type=='block' else [no],depth+1)
                    continue
                if t=='while_statement':
                    emit('while '+exp(field(n,'condition'))+':',n,depth,'While loop.')
                    body=field(n,'body');statements(body.named_children if body.type=='block' else [body],depth+1)
                    continue
                if t=='for_statement':
                    init,cond,update=field(n,'init'),field(n,'condition'),field(n,'update')
                    if not (init and cond and update): raise ValueError('for loop missing components')
                    if init.type!='local_variable_declaration': raise ValueError('for initialiser not supported')
                    statements([init],depth)
                    emit('while '+exp(cond)+':',n,depth,'Java for becomes Python while; update runs at end.')
                    body=field(n,'body')
                    statements(body.named_children if body.type=='block' else [body],depth+1)
                    if update.type=='update_expression':
                        raw=text(update);name=raw.replace('++','').replace('--','').strip()
                        emit(name+(' += 1' if '++' in raw else ' -= 1'),update,depth+1,'For loop update.')
                    else: emit(exp(update),update,depth+1,'For loop update.')
                    continue
                emit(error(n,'unsupported statement '+t),n,depth,'Requires manual translation.')
            except (ValueError,IndexError) as exc:
                emit(error(n,str(exc)),n,depth,'Requires manual translation.')
    if root.has_error:
        warnings.append('Java parser found a syntax error; check source before trusting output.')
    for n in root.named_children:
        if n.type=='class_declaration':
            name=text(field(n,'name'));body=field(n,'body')
            current_class=name
            methods=[c for c in body.named_children if c.type=='method_declaration']
            other=[c for c in body.named_children if c.type!='method_declaration']
            static_methods={text(field(m,'name')) for m in methods if 'static' in text(next((c for c in m.named_children if c.type=='modifiers'),None))}
            if other: warnings.append('Class fields/constructors require manual conversion.')
            emit('class '+name+':',n,0,'Java class becomes a Python class namespace; object semantics may differ.')
            if not methods: output.append('    pass')
            for m in methods:
                method_name=text(field(m,'name'))
                params=field(m,'parameters')
                args=[text(field(p,'name')) for p in params.named_children if p.type=='formal_parameter'] if params else []
                modifiers=text(next((c for c in m.named_children if c.type=='modifiers'),None))
                static='static' in modifiers
                if method_name=='main' and static: args=[]
                elif not static: args=['self']+args
                if static: emit('@staticmethod',m,1,'Static Java method needs no self.')
                emit('def '+method_name+'('+', '.join(args)+'):',m,1,'Method declaration becomes Python def.')
                b=field(m,'body')
                if b and b.named_children: statements(b.named_children,2)
                else: output.append('        pass')
            if any(text(field(m,'name'))=='main' for m in methods):
                output.extend(['','if __name__ == "__main__":',f'    {name}.main()'])
        else: emit(error(n,'unsupported top-level construct'),n,0,'Manual translation.')
    if 'pass  # TODO:' in '\n'.join(output): warnings.append('Generated code includes incomplete constructs and is not ready to run.')
    warnings.append('Review Java/Python numeric division, integer overflow, array bounds and class semantics before using this conversion.')
    return Result('\n'.join(output),explanations,warnings)
