import sys,os,json
T=sys.argv[1]; os.chdir(T); sys.path[:0]=[T+"/tools/sim",T]; sys.argv=sys.argv[:1]
import simlib
stub=simlib.Stub("warrior",7); simlib.install(stub); shown=simlib.quiet_console()
import config; config.AUDIT_ENABLED=False
from engine import inventory as inv, items, objects
good=lambda uid,n,q=1,o="":inv.make_good(n,q).model_copy(update={"uid":uid,"origin":o})
gear=lambda uid,b,name,rar="common":items.make(b,rar,1 if rar=="common" else 3,name=name).model_copy(update={"uid":uid})
V=["I pick up","I take","I grab","take","I scoop up","I gather","I lift","I snatch up","I collect","I reach down and take","I bend down and pick up","I retrieve","I stoop to grab","I pocket"]
O=[("torch",1,["a torch","one torch","one of the torches","a single torch from the ground"]),("torch",5,["the torches","all the torches","all five torches","every torch here","the pile of torches"]),
("copper dagger",1,["the dagger","a dagger","the copper dagger","one of the daggers"]),("copper dagger",2,["both daggers","the daggers","two copper daggers"]),
("rope",1,["the rope","that rope","the coil of rope","the rope from the floor"]),("brass lamp",1,["the lamp","the brass lamp","that old lamp","the lamp lying there"]),
("iron longsword",1,["the longsword","the iron longsword","the sword","that blade"]),("silverleaf",3,["the silverleaf","all the silverleaf","the herbs"]),("boat pole",1,["the pole","the boat pole"]),
("wolf meat",2,["the wolf meat","the meat","both cuts of wolf meat"])]
cases=[]
for i,(it,c,ws_) in enumerate(O):
    for w in ws_:
        for v in V: cases.append((f"{v} {w}.",[("pick_up",it,c,"")]))
PRE=[("look around","look",""),("look at the {n}","look",""),("examine the {n} closely","look",""),("drop my {m}","drop","{m}"),("wait a moment","wait",""),("kneel","look","")]
for it,c,ws_ in O:
    n=it.split()[-1]
    for pre,k,pi in PRE:
        p="I "+pre.format(n=n,m="bandage"); 
        for post in (f"take {ws_[0]}",f"pick up {ws_[-1]}","pick it up","take it","take one" if c==1 else "take them"):
            for j in (" and ",", then "):
                line=p+j+post+"."
                cases.append((line,[(k,pi.format(m="bandage"),1,p),("pick_up",it,c,post)])); 
                if j==" and ": cases.append((line,[(k,pi.format(m="bandage"),1,line),("pick_up",it,c,line)]))
g=None; out=open("/tmp/df_"+os.path.basename(T)+".jsonl","w")
g=simlib.campaign("df_"+os.path.basename(T),seed=7,minutes=600,location="willowmead"); ws=g.scene; simlib.notes_seen(ws)
with ws.operation("test","loose"):
    L=[objects.make(ws.store,"willowmead",n,"",minute=ws.minutes) for n in("brass lamp","boat pole")]
refs=[e.ref for e in L]
for line,steps in cases:
    me=ws.player_of(ws.acting); me.character.inventory=[good("ba","bandage",2)]; ws.store.save_player(me)
    st=ws.store.load_place("willowmead"); st.ground=[]
    for x in (good("T","torch",5),gear("D1","dagger","copper dagger"),gear("D2","dagger","copper dagger"),good("R","rope"),gear("S","longsword","iron longsword"),good("H","silverleaf",3),good("W","wolf_meat",2)): inv.leave_on_ground(st,x,ws.minutes)
    ws.store.save_place(st)
    with ws.operation("test","reset"):
        for r in refs:
            e=ws.store.load_entity(r)
            if e.state!="here" or e.owner: objects.drop(ws.store,e,"willowmead",ws.minutes)
    del shown[:]; stub.plan=[dict(kind=k,item=i,count=c,**({"summary":s} if s else {})) for k,i,c,s in steps]
    try: ws.turn(line)
    except Exception as e: print(repr(e),file=sys.__stdout__)
    got={}
    for i in ws.store.load_player().character.inventory: got[i.name]=got.get(i.name,0)+i.quantity
    got.pop("bandage",None)
    for o in objects.carried(ws.store,ws.acting): got[o.name]=got.get(o.name,0)+1
    out.write(json.dumps(dict(line=line,steps=steps,got=got,crash=bool(ws.last_crash),page=[t for k,t in shown if k in("note","ledger")]))+"\n")
print(len(cases),file=sys.__stdout__)
