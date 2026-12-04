"""Nine small checks of the memory store and the evidence store as they stood on 4 December 2026. Run from the repository root."""
import sys; sys.path.insert(0,'python')
from orderguard_memory import Memory
m=Memory()
col=lambda n,t:{"name":n,"type":t}
m.apply([{"op":"add_table","table":"revenue","key":["company","period"],"columns":[col("company","text"),col("period","text"),col("change_pct","number"),col("note","text")]},
         {"op":"add_table","table":"view","key":["company"],"columns":[col("company","text"),col("verdict","text"),col("size","text")]}])
m.add("d1","2026-03-17T15:00","filing","issuer","Kestrel","Kestrel restates Q3 revenue by -14% and Q4 revenue by -14%. FY2025 revenue is now 394.82m, from 428.00m.")
r=m.file("d1","revenue",{"company":{"value":"Kestrel","quote":"Kestrel"},"period":{"value":"FY2025","quote":"FY2025"},"change_pct":{"value":-14,"quote":"-14%"}})
print("1 right number on the wrong thing accepted:",m.why(r)["row"])
m.add("n1","2026-03-18T09:00","note","agent","my note","Kestrel Q1 revenue will be 90m. verdict cheap. size small")
r2=m.file("n1","view",{"company":{"value":"Kestrel","quote":"Kestrel"},"verdict":{"value":"cheap","quote":"cheap"}},rests_on=[r])
print("2 agent's own note is an accepted source:",m.why(r2)["row"])
m.add("n2","2026-03-19T09:00","note","agent","later","Kestrel size small")
r3=m.file("n2","view",{"company":{"value":"Kestrel","quote":"Kestrel"},"size":{"value":"small","quote":"small"}})
w=m.why(r3); print("3 carried verdict, its support:",w["row"].get("verdict"),len(w["rests_on"]))
m.add("d2","2026-03-20T09:00","filing","issuer","Kestrel","Kestrel FY2025 revenue change is -7.75%")
m.file("d2","revenue",{"company":{"value":"Kestrel","quote":"Kestrel"},"period":{"value":"FY2025","quote":"FY2025"},"change_pct":{"value":-7.75,"quote":"-7.75%"}})
print("  after the figure changed, row reopened?",m.why(r3)["row"]["reopened"])
m.add("n3","2026-03-21T09:00","note","agent","x","Kestrel Two verdict rich")
r4=m.file("n3","view",{"company":{"value":"Kestrel Two","quote":"Kestrel Two"},"verdict":{"value":"rich","quote":"rich"}},rests_on=[r])
print("4 new row resting on an already replaced row: reopened?",m.why(r4)["row"]["reopened"])
# 5 same values refiled with other support
r5=m.file("n3","view",{"company":{"value":"Kestrel Two","quote":"Kestrel Two"},"verdict":{"value":"rich","quote":"rich"}},rests_on=[r2])
print("5 new support recorded?",r5==r4,[x["row"]["row_id"] for x in m.why(r5)["rests_on"]])
# 6 recheck with parent still dead
m.recheck(r4); print("6 recheck clears the flag without looking:",m.why(r4)["row"]["reopened"])
# 7 diamonds
import time
ids=[r]; prev=[r]
m.apply([{"op":"add_table","table":"st","key":["k"],"columns":[col("k","text")]}])
body=" ".join(f"k{i}a k{i}b" for i in range(40)); m.add("d9","2026-03-22T09:00","filing","i","t",body)
for i in range(18): prev=[m.file("d9","st",{"k":{"value":f"k{i}{s}","quote":f"k{i}{s}"}},rests_on=prev) for s in "ab"]
t=time.time(); m.why(prev[0]); print("7 why() on 18 layers of 2 rows:",round(time.time()-t,2),"s (doubles per layer)")

print("\nEvidenceStore (orderguard_autonomy/supervise.py)")
from orderguard_autonomy.supervise import EvidenceStore
e=EvidenceStore()
a=e.register("wire","Walvern will buy Ostrel Labs for $40 a share in cash, the companies said on Monday.",0)
b=e.register("paper-2","Ostrel Labs has agreed to a $40-per-share all-cash takeover by Walvern, according to a Monday release.",0)
print("8 a reworded copy counts as a second source:",e.assess([a.sha256,b.sha256],1,99).independent_origins)
c=e.register("blog","My summary of the deal",0,derived_from=("0"*64,))
print("9 an item whose parent is not on record is accepted as its own root:",e.assess([c.sha256],1,99))
