import subprocess

# Hardcoded secret - Bandit will flag this
API_KEY = "sk-live-abc123supersecretkey456"

def run_command(user_input):
    # Shell injection risk - Bandit will flag this
    subprocess.call(user_input, shell=True)

def check_password(password):
    # Use of eval - Bandit will flag this
    return eval(password)