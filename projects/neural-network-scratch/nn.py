"""Neural network from scratch solving XOR with backpropagation."""
import math, random
random.seed(42)
def sigmoid(z): return 1/(1+math.exp(-z))
# 2-2-1 network
W1=[[random.uniform(-1,1) for _ in range(2)] for _ in range(2)]; b1=[0,0]
W2=[random.uniform(-1,1) for _ in range(2)]; b2=0
X=[[0,0],[0,1],[1,0],[1,1]]; Y=[0,1,1,0]; lr=1.0
for epoch in range(20000):
    for x,y in zip(X,Y):
        h=[sigmoid(W1[i][0]*x[0]+W1[i][1]*x[1]+b1[i]) for i in range(2)]
        out=sigmoid(W2[0]*h[0]+W2[1]*h[1]+b2)
        d_out=(out-y)*out*(1-out)
        d_h=[d_out*W2[i]*h[i]*(1-h[i]) for i in range(2)]
        for i in range(2):
            W2[i]-=lr*d_out*h[i]
            for j in range(2): W1[i][j]-=lr*d_h[i]*x[j]
            b1[i]-=lr*d_h[i]
        b2-=lr*d_out
def predict(x):
    h=[sigmoid(W1[i][0]*x[0]+W1[i][1]*x[1]+b1[i]) for i in range(2)]
    return round(sigmoid(W2[0]*h[0]+W2[1]*h[1]+b2),3)
if __name__=="__main__":
    print("XOR predictions:",[predict(x) for x in X])
