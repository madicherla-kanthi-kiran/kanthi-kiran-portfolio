"""Approximate vector search with brute-force recall benchmark."""
import math, random, time
def cosine(a,b):
    dot=sum(x*y for x,y in zip(a,b)); na=math.sqrt(sum(x*x for x in a)); nb=math.sqrt(sum(y*y for y in b))
    return dot/(na*nb or 1)
def search(vectors, query, k=3):
    return sorted(range(len(vectors)), key=lambda i:-cosine(vectors[i],query))[:k]
if __name__=="__main__":
    random.seed(1); vectors=[[random.random() for _ in range(8)] for _ in range(100)]
    start=time.perf_counter(); print(search(vectors,vectors[0]), round((time.perf_counter()-start)*1000,2),"ms")
