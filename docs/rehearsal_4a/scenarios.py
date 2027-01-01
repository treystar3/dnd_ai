import sys,os,json
T=sys.argv[1]; os.chdir(T); sys.path[:0]=[T+"/tools/sim",T]; sys.argv=sys.argv[:1]
import simlib
stub=simlib.Stub("warrior",7); simlib.install(stub); shown=simlib.quiet_console()
import config; config.AUDIT_ENABLED=False
from engine import inventory as inv, items, objects, features
good=lambda uid,n,q=1,o="":inv.make_good(n,q).model_copy(update={"uid":uid,"origin":o})
gear=lambda uid,b,name,rar="common":items.make(b,rar,1 if rar=="common" else 3,name=name).model_copy(update={"uid":uid})
PARTS=("the doors","the rain barrel"); N=0; out=open("/tmp/df2_"+os.path.basename(T)+".jsonl","w")
def case(tag,line,*steps,pack=(),ground=(),loose=(),slots=None,at=""):
    """ground: (item, part or ''); loose: (name, what, part or '')."""
    global N; N+=1
    g=simlib.campaign(f"df2_{os.path.basename(T)}",seed=7,minutes=600,location="willowmead"); ws=g.scene; simlib.notes_seen(ws)
    with ws.operation("t","p"):
        P={n:features.register(ws,"willowmead",n,"room","a part","known","authored").ref for n in PARTS}
        for n,w,p in loose:
            e=objects.make(ws.store,"willowmead",n,w,minute=ws.minutes,**({"part":P[p]} if p else {}))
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
OT=[(tor("OLD",5),"")]
for whole in (0,1):
  def F(line,*fr):  # (kind,item,count,fragment)
      return [(k,i,c,line if whole else s) for k,i,c,s in fr]
  for D,ps in (("torch",lambda:[tor("MINE",2)]),("copper dagger",lambda:[dag("M1"),dag("M2")])):
    n=D.split()[-1]; pl={"torch":"torches","dagger":"daggers"}[n]
    for old in (0,1):
      og=[] if not old else OT if n=="torch" else [(dag("OLD"),"")]
      for a,cn,b,c2 in ((f"I drop two {pl}",2,"then pick them up",2),(f"I drop a {n}",1,"then pick it up",1),(f"I drop both {pl}",2,"pick one of them up",1),(f"I drop my {pl}",2,"take them both back",2),
                        (f"I drop the {pl}",2,f"pick up the {pl}",2+5*(old and n=="torch")+(old and n!="torch"))):
        for mid in ("",", look around"):
          line=a+mid+(", " if mid else " and ")+b+"."
          case(f"back {n} old={old} whole={whole}",line,*F(line,dr(D,cn,a),*([lk("look around")] if mid else []),pk(D,c2,b)),pack=ps(),ground=og)
  l="I drop a torch and a dagger, then pick them up."
  case("two kinds",l,*F(l,dr("torch",1,"I drop a torch"),dr("copper dagger",1,"a dagger"),pk("torch",1,"pick them up"),pk("copper dagger",1,"pick them up")),pack=[tor("MINE",1),dag("M1")],ground=OT)
  for l in ("I drop my ash quarterstaff and pick up the other ash quarterstaff.","I drop my ash quarterstaff and take the quarterstaff lying here.","I drop my quarterstaff and take the one that was lying here."):
    a,b=l.rstrip(".").split(" and ",1); case("swap",l,*F(l,dr("ash quarterstaff",1,a),pk("ash quarterstaff",1,b)),pack=[qs("MINE")],ground=[(qs("NEW","uncommon"),"")])
  for l,c in (("I examine the daggers and take both.",2),("I look at the daggers and take one.",1),("I look around and take the dagger.",1)):
    a,b=l.rstrip(".").split(" and ",1); case("look",l,*F(l,lk(a),pk("copper dagger",c,b)),ground=[(dag("D1"),""),(dag("D2"),"")])
  l="I pick up the lamp and set it down."; case("updown",l,*F(l,pk("brass lamp",1,"I pick up the lamp"),dr("brass lamp",1,"set it down")),loose=[("brass lamp","","")])
  l="I pick up the dagger and drop it."; case("updown",l,*F(l,pk("copper dagger",1,"I pick up the dagger"),dr("copper dagger",1,"drop it")),ground=[(dag("NEW"),"")],pack=[dag("M1","uncommon")])
AB=lambda x,y:[(x,"the doors"),(y,"the rain barrel")]
for l in ("I take the quarterstaff.","I take the quarterstaff at the rain barrel.","I take the quarterstaff at the doors.","I take the quarterstaff by the barrel.","I take the quarterstaff from the rain barrel.","I take the one at the doors."):
    for r in ("common","uncommon"): case("place gear",l,pk("ash quarterstaff"),ground=AB(qs("A"),qs("B",r)))
    case("place loose",l.replace("quarterstaff","pole"),pk("boat pole"),loose=[("boat pole","","the doors"),("boat pole","","the rain barrel")])
for c,l in ((1,"I take a torch."),(1,"I take a torch at the rain barrel."),(2,"I take two torches."),(5,"I take the torches."),(5,"I take all the torches."),(4,"I take four torches."),(2,"I take the torches at the rain barrel.")):
    case("place torches",l,pk("torch",c),ground=AB(tor("A",3),tor("B",2)))
for l,i in (("I pick up the rusty hilt.","rusty hilt"),("I pick up the gilded hilt.","gilded hilt"),("I pick up the rusty hilt.","the hilt"),("I pick up the hilt.","hilt")): case("hilts",l,pk(i),loose=[("the hilt","a gilded hilt",""),("the hilt","a rusty hilt","")])
for i,l,k in (("ash quarterstaff","I take both quarterstaves.",2),("oak quarterstaff","I take the oak quarterstaff.",1),("quarterstaff","I take the quarterstaff.",1)): case("two staffs",l,pk(i,k),ground=[(qs("A"),""),(qs("B","common","oak quarterstaff"),"")])
case("loose many","I take both poles.",pk("boat pole",2),loose=[("boat pole","","")]*2); case("loose many","I take the torches.",pk("torch",3),loose=[("torch","","")]*3)
for sl,ps in ((0,[]),(1,[tor("M1",9)]),(1,[]),(0,[dag("M1")])):
    case(f"room {sl}","I pick up the torches.",pk("torch",4),ground=[(tor("A",4),"")],slots=sl,pack=ps); case(f"room {sl}","I pick up the dagger.",pk("copper dagger",1),ground=[(dag("D1"),"")],slots=sl,pack=ps); case(f"room {sl}","I pick up the torch.",pk("torch"),loose=[("torch","","")],slots=sl,pack=ps)
case("dup","I pick up the torch.",pk("torch"),ground=[(tor("A",1),""),(tor("A",2),"")]); case("dup","I pick up the torches.",pk("torch",3),ground=[(tor("A",1),""),(tor("A",2),"")])
case("heavy","I take the anvil.",pk("anvil"),loose=[("the heavy anvil","","")]); case("mix","I take the torch.",pk("torch"),ground=OT,loose=[("torch","","")]); case("mix","I take the meal.",pk("hearty meal"),loose=[("hearty meal","","")])
for it in ("the lamp","the brass lamp"): case("unnamed",f"I grab {it}.",pk(""),loose=[("brass lamp","","")])
case("unnamed","I pick up the torches.",pk("",5),ground=OT)
case("coin","I pick up the silver coin.",pk("silver coin"),loose=[("a silver coin","","")]); case("scenery","I pick up a pebble.",pk("pebble")); case("none","I pick up the rope.",pk("rope"))
case("venison","I take the venison.",pk("venison",2),ground=[(good("A","venison",2),""),(good("B","venison",3,"prey_animal"),"")]); case("venison","I take the venison from the deer.",pk("venison",3),ground=[(good("A","venison",2),""),(good("B","venison",3,"prey_animal"),"")])
case("fuller","I take the iron lantern.",pk("iron lantern"),loose=[("iron lantern","","")],ground=[(gear("A","longsword","iron longsword"),"")])
print(N,file=sys.__stdout__); out.close()
