"""Noisy quantum expectation: ideal vs depolarizing noise."""
def noisy_expectation(ideal, noise_rate):
    return round(ideal*(1-noise_rate),4)
if __name__=="__main__":
    print([(rate,noisy_expectation(1.0,rate)) for rate in [0,0.01,0.05,0.1]])
