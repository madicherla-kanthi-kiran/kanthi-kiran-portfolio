"""Logistic regression from scratch with gradient descent."""
import math, random
def sigmoid(z): return 1 / (1 + math.exp(-z))
class LogisticRegression:
    def __init__(self, lr=0.1, epochs=1000):
        self.lr, self.epochs, self.w, self.b = lr, epochs, None, 0.0
    def fit(self, X, y):
        self.w = [0.0] * len(X[0])
        for _ in range(self.epochs):
            for xi, yi in zip(X, y):
                pred = sigmoid(sum(w*x for w, x in zip(self.w, xi)) + self.b)
                err = pred - yi
                for j in range(len(self.w)): self.w[j] -= self.lr * err * xi[j] / len(X)
                self.b -= self.lr * err / len(X)
        return self
    def predict(self, X):
        return [1 if sigmoid(sum(w*x for w, x in zip(self.w, xi)) + self.b) >= 0.5 else 0 for xi in X]
if __name__ == "__main__":
    X = [[0,0],[0,1],[1,0],[1,1],[2,2],[3,3]]; y = [0,0,0,1,1,1]
    model = LogisticRegression().fit(X, y)
    print("predictions:", model.predict(X), "accuracy:", sum(p==t for p,t in zip(model.predict(X),y))/len(y))
