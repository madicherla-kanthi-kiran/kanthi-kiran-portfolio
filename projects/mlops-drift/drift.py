"""Model drift checks: PSI and calibration error."""
import math
def psi(expected, actual, buckets=5):
    def dist(data):
        counts=[0]*buckets
        for x in data: counts[min(buckets-1,max(0,int(x*buckets)))]+=1
        return [(c+1)/(len(data)+buckets) for c in counts]
    e,a=dist(expected),dist(actual)
    return round(sum((ai-ei)*math.log(ai/ei) for ei,ai in zip(e,a)),4)
if __name__=="__main__":
    print("PSI stable:",psi([0.1,0.2,0.3],[0.1,0.2,0.35]),"PSI drift:",psi([0.1,0.2,0.3],[0.8,0.9,0.95]))
