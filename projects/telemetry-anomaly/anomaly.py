"""Streaming anomaly detection with EWMA and z-score."""
import math
class Detector:
    def __init__(self, alpha=0.3):
        self.alpha=alpha; self.mean=None; self.var=0
    def update(self,x):
        if self.mean is None: self.mean=x; return False
        diff=x-self.mean; self.mean+=self.alpha*diff; self.var=(1-self.alpha)*(self.var+self.alpha*diff*diff)
        return abs(diff)>2*math.sqrt(self.var or 1)
if __name__=="__main__":
    d=Detector(); print([d.update(x) for x in [10,10,11,10,50]])
