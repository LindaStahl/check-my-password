import subprocess

# Hardcoded secret - Bandit will flag this (B105/B106)
API_KEY = "sk-live-abc123supersecretkey456"

def run_command(user_input):
    # Shell injection risk - Bandit will flag this (B602)
    subprocess.call(user_input, shell=True)

def check_password(password):
    # Use of eval - Bandit will flag this (B307)
    return eval(password)