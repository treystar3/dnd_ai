"""speed.py TREE OUT ROUNDS [dry]: whole turns with things lying at named parts, every call on the real model; the time of each call."""
import sys,os,json,time
T,OUT,ROUNDS,DRY=sys.argv[1],sys.argv[2],int(sys.argv[3]),len(sys.argv)>4; os.chdir(T); sys.path[:0]=[T+"/tools/sim",T]; sys.argv=sys.argv[:1]
import simlib
stub=simlib.Stub("warrior",7); simlib.install(stub); simlib.quiet_console()
from engine import inventory as inv, objects, features
log=[]
if not DRY:
    from llm import backend
    from tools import runtime_cli
    source=runtime_cli.load(out=OUT+".srv").source
    below=source.chat
    def chat(req,deadline=None):
        r=below(req,deadline); log.append((backend.title(req) or "narration",r.usage)); return r
    source.chat=chat
    simlib.stand_in(chat=lambda **k: backend.PASS,name="speed",below=source)
PARTS=("the wine cellar","the rain barrel","the far doorway","the cold hearth"); out=open(OUT,"w")
for r,n in [(r,n) for r in range(ROUNDS) for n in (3,8)]:
    g=simlib.campaign("words_"+os.path.basename(T),seed=7,minutes=600,location="willowmead"); ws=g.scene; simlib.notes_seen(ws)
    with ws.operation("t","p"):
        P=[features.register(ws,"willowmead",x,"room","a part","known","authored").ref for x in PARTS]
        for i in range(n//2): objects.make(ws.store,"willowmead",["brass lamp","boat pole","iron pot","clay jug"][i],"",minute=ws.minutes,part=P[i%4])
    st=ws.store.load_place("willowmead")
    for i in range(n-n//2):
        inv.leave_on_ground(st,inv.make_good(["torch","rope","venison","hearty_meal"][i],2).model_copy(update={"uid":f"G{i}"}),ws.minutes); st.ground[-1]["part"]=P[i%4]
    ws.store.save_place(st)
    for line,kind in [(l,"") for l in ("I look around.","I sit down on the nearest step and rest my legs.","I listen for anyone coming.","I kick some dirt over my tracks.","I wave to whoever is nearby.",
        "I climb up somewhere high to get a better view.","I stretch and yawn.","I sharpen a stick with my knife.","I hum an old marching tune.","I scratch a circle in the dirt.","I check the sky for rain.","I wedge the door with my boot.")]:
        stub.plan=[dict(kind=kind,item="",count=1,summary=line)]; del log[:]; t0=time.time(); ws.turn(line); took=time.time()-t0
        out.write(json.dumps(dict(r=r,n=n,line=line,took=took,calls=log),default=str)+"\n"); out.flush()
    g.close()
print("DONE",file=sys.__stdout__,flush=True); os._exit(0)
