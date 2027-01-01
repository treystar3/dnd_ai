import sys,os,json
T=sys.argv[1]; os.chdir(T); sys.path[:0]=[T+"/tools/sim",T]; sys.argv=sys.argv[:1]
import simlib
stub=simlib.Stub("warrior",7); simlib.install(stub); shown=simlib.quiet_console()
import config; config.AUDIT_ENABLED=False
from engine import inventory as inv, items, objects, features
good=lambda uid,n,q=1,o="":inv.make_good(n,q).model_copy(update={"uid":uid,"origin":o})
gear=lambda uid,b,name,rar="common":items.make(b,rar,1 if rar=="common" else 3,name=name).model_copy(update={"uid":uid})
PARTS=("the doors","the rain barrel"); N=0; out=open("/tmp/df6_"+os.path.basename(T)+".jsonl","w")
def case(tag,line,*steps,pack=(),ground=(),loose=(),slots=None,at=""):
    """ground: (item, part or ''); loose: (name, what, part or '')."""
    global N; N+=1
    g=simlib.campaign(f"df6_{os.path.basename(T)}",seed=7,minutes=600,location="willowmead"); ws=g.scene; simlib.notes_seen(ws)
    with ws.operation("t","p"):
        P={n:features.register(ws,"willowmead",n,"room","a part","known","authored").ref for n in PARTS}
        for n,w,p in loose:
            e=objects.make(ws.store,"willowmead",n,w,minute=ws.minutes,**({"part":P[p]} if p else {}))
    if tag.startswith("old"):
        for e in objects.here(ws.store,"willowmead",ws.minutes): e.data.pop("instance"); ws.store.save_entity(e)
    me=ws.player_of(ws.acting); me.character.inventory=[i.model_copy(deep=True) for i in pack]; me.spot=P.get(at,""); ws.store.save_player(me)
    st=ws.store.load_place("willowmead")
    for it,p in ground:
        inv.leave_on_ground(st,it.model_copy(deep=True),ws.minutes)
        if p: st.ground[-1]["part"]=P[p]
    ws.store.save_place(st)
    if slots is not None: ws.pack_slots=lambda:slots
    said=[]; nar=ws.narrate; ws.narrate=lambda e,*a,**k:(said.append(str(e)),nar(e,*a,**k))[1]
    for L,plan in ([(line,steps)] if steps and not isinstance(steps[0],list) else zip(line,steps)):
        stub.plan=[dict(kind=k,item=i,count=c,**({"summary":s} if s else {})) for k,i,c,s in plan]; del shown[:]; ws.turn(L)
    out.write(json.dumps(dict(tag=tag,line=line,pack=sorted((i.name,i.uid if i.uid in KEEP else "",i.quantity) for i in ws.store.load_player().character.inventory),
      ground=sorted((i.uid if i.uid in KEEP else "",i.name,i.quantity) for i in ws.ground_here()),hand=sorted((o.name,o.data.get("what","")) for o in objects.carried(ws.store,ws.acting)),
      loose=sorted((o.name,o.data.get("what","")) for o in objects.here(ws.store,"willowmead",ws.minutes)),page=[t for k,t in shown if k in("note","ledger")],told=said,crash=bool(ws.last_crash)))+"\n"); g.close()
KEEP={"OLD","NEW","MINE","M1","M2","A","B","D1","D2"}
pk=lambda i,c=1,s="":("pick_up",i,c,s); dr=lambda i,c=1,s="":("drop",i,c,s); lk=lambda s="":("look","",1,s)
tor=lambda u,n:good(u,"torch",n); dag=lambda u,r="common":gear(u,"dagger","copper dagger",r); qs=lambda u,r="common",n="ash quarterstaff":gear(u,"quarterstaff",n,r)
AB=lambda x,y:[(x,"the doors"),(y,"the rain barrel")]
OT=[(tor("OLD",5),"")]
for c in (1,2,3,5):
    for g,o in ((AB(tor("A",3),tor("B",2)),"doors first"),([(tor("B",2),"the rain barrel"),(tor("A",3),"the doors")],"barrel first")):
        for l in ("I take the torches at the rain barrel.","I take the torches at the doors.","I take the torches."): case(f"parts {c} {o}",l,pk("torch",c),ground=g)
for c in (1,5): case(f"same spot {c}","I take the torches.",pk("torch",c),ground=[(tor("A",3),"the doors"),(tor("B",2),"the doors")])
case("old","I pick up the brass lamp.",pk("brass lamp"),loose=[("brass lamp","","")]); case("old torch","I pick up the torch.",pk("torch"),loose=[("torch","","")])
print(N,file=sys.__stdout__); out.close()
