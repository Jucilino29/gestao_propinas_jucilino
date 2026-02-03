# kill_port.py
import os
import subprocess
import sys

def kill_port(port=8000):
    """Matar processo usando uma porta específica"""
    print(f"🔫 Tentando liberar porta {port}...")
    
    try:
        # Encontrar PID
        result = subprocess.run(
            ["netstat", "-ano"],
            capture_output=True,
            text=True,
            encoding="cp850"  # Português do Windows
        )
        
        pids = []
        for line in result.stdout.split('\n'):
            if f":{port}" in line and "LISTENING" in line:
                parts = line.split()
                pid = parts[-1]
                if pid.isdigit():
                    pids.append(pid)
                    print(f"   Encontrado PID {pid}")
        
        if pids:
            for pid in set(pids):  # Remover duplicados
                print(f"   Matando processo {pid}...")
                os.system(f"taskkill /PID {pid} /F")
            print(f"✅ Porta {port} liberada")
            return True
        else:
            print(f"✅ Nenhum processo usando porta {port}")
            return True
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

if __name__ == "__main__":
    kill_port(8000)
    input("\nPressione Enter para continuar...")