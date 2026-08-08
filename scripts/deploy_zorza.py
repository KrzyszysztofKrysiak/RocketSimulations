"""
Skill: API Cloud Deployment
Uruchamia budowę i deployment kontenerów Docker z systemem ZORZA.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

def deploy_zorza():
    print("☁️ Skill: API Cloud Deployment uaktywniony.")
    print("   Uruchamianie docker-compose up --build -d ...")
    
    try:
        # Check if docker is installed
        subprocess.run(["docker", "--version"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Start containers
        subprocess.run(["docker-compose", "up", "--build", "-d"], cwd=ROOT, check=True)
        
        print("✅ System ZORZA API został zdeployowany w kontenerach!")
        print("   Adres: http://localhost:8000")
    except FileNotFoundError:
        print("BŁĄD: Docker nie jest zainstalowany na tym systemie lub nie jest w PATH.")
    except subprocess.CalledProcessError as e:
        print(f"BŁĄD podczas wykonywania komendy: {e}")

if __name__ == "__main__":
    deploy_zorza()
