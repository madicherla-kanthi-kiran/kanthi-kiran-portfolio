"""Scaled dot-product attention from scratch (Transformer core)."""
import math
def softmax(xs):
    m=max(xs); exps=[math.exp(x-m) for x in xs]; s=sum(exps); return [e/s for e in exps]
def attention(Q,K,V):
    d=len(Q[0]); out=[]
    for q in Q:
        scores=[sum(qi*ki for qi,ki in zip(q,k))/math.sqrt(d) for k in K]
        weights=softmax(scores)
        out.append([sum(weights[i]*V[i][j] for i in range(len(V))) for j in range(len(V[0]))])
    return out
if __name__=="__main__":
    Q=[[1,0],[0,1]]; K=[[1,0],[0,1]]; V=[[10,0],[0,20]]
    print("attention output:",[[round(x,2) for x in row] for row in attention(Q,K,V)])
