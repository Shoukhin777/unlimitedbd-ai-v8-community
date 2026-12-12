# Created and owned by Shoukhin.
import json,re
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}",x):raise ValueError("invalid identifier")
    return x
def num(x,lo=0,hi=10**12):
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid integer")
    return x
def rows(x,limit=1000):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("invalid list")
    return x
def text(x,limit=2000):
    if not isinstance(x,str) or not x.strip() or len(x)>limit:raise ValueError("invalid text")
    return x
import hashlib
def run(d):
    limit=num(d["max_output_bytes"],1,1000000);table={}
    for x in rows(d["steps"],100):
        i=ident(x["id"]);op=x["op"];deps=[ident(v) for v in rows(x["deps"],100)]
        if i in table or len(set(deps))!=len(deps) or op not in ("normalize","sha256","word_count","join"):raise ValueError("invalid step")
        if op=="join":
            if not deps or "value" in x or "from" in x:raise ValueError("join requires dependencies only")
        elif ("value" in x)==("from" in x):raise ValueError("exactly one input")
        elif "from" in x and x["from"] not in deps:raise ValueError("undeclared dependency")
        elif "value" in x:text(x["value"],10000)
        table[i]=x
    pending=set(table);order=[];done=set()
    while pending:
        ready=sorted(i for i in pending if set(table[i]["deps"])<=done)
        if not ready:raise ValueError("missing dependency or cycle")
        for i in ready:order.append(i);pending.remove(i);done.add(i)
    out={};status={};used=0
    for i in order:
        x=table[i];deps=x["deps"]
        if any(status[v]!="ok" for v in deps):status[i]="blocked";continue
        try:
            op=x["op"]
            if op=="join":
                if any(not isinstance(out[v],str) for v in deps):raise ValueError("expected strings")
                result=" ".join(out[v] for v in deps)
            else:
                value=out[x["from"]] if "from" in x else x["value"]
                if not isinstance(value,str):raise ValueError("expected string")
                if op=="normalize":result=" ".join(value.casefold().split())
                elif op=="sha256":result=hashlib.sha256(value.encode()).hexdigest()
                else:result=len(value.split())
            size=len(json.dumps(result,ensure_ascii=True).encode())
            if used+size>limit:raise ValueError("budget exceeded")
            out[i]=result;used+=size;status[i]="ok"
        except (ValueError,TypeError,UnicodeError):status[i]="failed"
    return {"order":order,"status":status,"outputs":out,"output_bytes":used}
