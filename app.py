import streamlit as st
from converter import translate, RULES
from python_to_java import translate_python

st.set_page_config(page_title='JavaBridge | Bidirectional Translator',layout='wide')
st.title('JavaBridge: Java ↔ Python')
st.caption('Live educational translation of supported syntax. Input code is not executed.')
direction=st.radio('Conversion direction',['Java → Python','Python → Java'],horizontal=True)
show_syntax=st.toggle('Show syntax reference',value=True)
show_explanation=st.toggle('Explain each translated line',value=True)
java_example='''public class Demo {
    public static void main(String[] args) {
        int count = 3;
        if (count > 2) {
            System.out.println("Ready");
        }
    }
}'''
python_example='''count = 3
if count > 2:
    print("Ready")'''
source_language='Java' if direction.startswith('Java') else 'Python'
target_language='Python' if source_language=='Java' else 'Java'
left,right=st.columns(2)
with left:
    st.subheader(source_language+' input')
    source=st.text_area('Enter '+source_language+' code',value=java_example if source_language=='Java' else python_example,height=340,key=source_language)
with right:
    st.subheader(target_language+' output')
    result=translate(source) if source_language=='Java' else translate_python(source)
    st.code(result.python or '// No output',language=target_language.lower())
    st.download_button('Download '+target_language+' code',result.python,'converted.py' if target_language=='Python' else 'Converted.java','text/plain')
if result.warnings: st.warning('\n'.join(result.warnings))
if show_explanation:
    st.subheader('Line-by-line explanations')
    for number,original,converted,why in result.explanations:
        with st.expander(f'Line {number}: {original.strip()[:75]}'):
            st.code(original,language=source_language.lower())
            st.code(converted,language=target_language.lower())
            st.write(why)
if show_syntax:
    st.subheader('Syntax reference')
    for java,python,why in RULES:
        st.markdown(f'**Java:** `{java}` → **Python:** `{python}`  \n{why}')
st.info('Subset translator: methods, arrays, collections, for loops, imports and many language-specific semantics need manual review. Python-to-Java type inference supports literal initial values only. Do not assume converted programs are equivalent.')
