"""Async DAG task runner with dependency ordering."""
import asyncio
async def run_dag(tasks):
    done={}; remaining=dict(tasks)
    while remaining:
        ready=[name for name,(deps,_) in remaining.items() if all(d in done for d in deps)]
        if not ready: raise ValueError("Cycle detected")
        results=await asyncio.gather(*[remaining[name][1]() for name in ready])
        for name,result in zip(ready,results): done[name]=result; del remaining[name]
    return done
async def step(value): return value
if __name__=="__main__":
    tasks={"fetch":([],lambda: step(1)),"process":(["fetch"],lambda: step(2)),"report":(["process"],lambda: step(3))}
    print(asyncio.run(run_dag(tasks)))
