"""QUBO / Max-Cut optimizer: exact search vs simulated annealing."""
import itertools, math, random
def cut_value(edges, bits):
    return sum(w for i,j,w in edges if bits[i] != bits[j])
def exact(edges, n):
    best=max(itertools.product([0,1],repeat=n), key=lambda b: cut_value(edges,b))
    return list(best), cut_value(edges,best)
def anneal(edges, n, steps=2000, seed=42):
    random.seed(seed); bits=[random.randint(0,1) for _ in range(n)]; best=bits[:]
    for step in range(steps):
        i=random.randrange(n); candidate=bits[:]; candidate[i]^=1
        delta=cut_value(edges,candidate)-cut_value(edges,bits)
        temp=max(0.01, 1-step/steps)
        if delta>=0 or random.random()<math.exp(delta/temp): bits=candidate
        if cut_value(edges,bits)>cut_value(edges,best): best=bits[:]
    return best, cut_value(edges,best)
if __name__=="__main__":
    edges=[(0,1,1),(1,2,1),(2,0,1),(2,3,2)]
    print("exact:",exact(edges,4),"annealing:",anneal(edges,4))
