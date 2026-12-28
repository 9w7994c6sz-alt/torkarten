import re,base64
h=open('web/index.html').read()
h=re.sub(r'url\(lib/([^)]+)\)',lambda m:'url(data:font/woff2;base64,'+base64.b64encode(open('web/lib/'+m[1],'rb').read()).decode()+')',h)
app=open('web/app.js').read();x="C=await(await fetch('cards.json')).json()";assert app.count(x)==1
app=app.replace(x,"C=JSON.parse(document.getElementById('cards').textContent)")
def inl(m):
    p=m[1];s=app if p=='app.js' else open('web/'+p).read()
    s=re.sub(r'\n?//# sourceMappingURL=.*','',s);s=re.sub(r'</(script)',r'<\\/\1',s,flags=re.I)
    return ('<script type="application/json" id="cards">'+open('web/cards.json').read().replace('<','\\u003c')+'</script>\n' if p=='app.js' else '')+'<script>'+s+'</script>'
h=re.sub(r'<script src="([^"]+)"></script>',inl,h);assert 'src="lib' not in h
open('../index.html','w').write(h)
