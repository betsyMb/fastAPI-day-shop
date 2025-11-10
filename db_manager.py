import subprocess
import sys

def run_docker_command(command):
    """Ejecutar comando de Docker"""
    try:
        result = subprocess.run(
            ["sudo", "docker"] + command,
            capture_output=True,
            text=True
        )
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def start_db():
    """Iniciar base de datos"""
    success, stdout, stderr = run_docker_command(["start", "testo-postgres"])
    if success:
        print("✅ Base de datos iniciada")
    else:
        print("❌ Error:", stderr)

def stop_db():
    """Detener base de datos"""
    success, stdout, stderr = run_docker_command(["stop", "testo-postgres"])
    if success:
        print("✅ Base de datos detenida")
    else:
        print("❌ Error:", stderr)

def status_db():
    """Ver estado de la base de datos"""
    success, stdout, stderr = run_docker_command(["ps", "--filter", "name=testo-postgres"])
    if success:
        if "Up" in stdout:
            print("🟢 Base de datos CORRIENDO")
        else:
            print("🔴 Base de datos DETENIDA")
        print(stdout)
    else:
        print("❌ Error:", stderr)

def console_db():
    """Acceder a la consola de PostgreSQL"""
    success, stdout, stderr = run_docker_command([
        "exec", "-it", "testo-postgres",
        "psql", "-U", "testo_user", "-d", "testo_shop"
    ])
    if not success:
        print("❌ Error:", stderr)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python db_manager.py [start|stop|status|console]")
        sys.exit(1)

    command = sys.argv[1]
    if command == "start":
        start_db()
    elif command == "stop":
        stop_db()
    elif command == "status":
        status_db()
    elif command == "console":
        console_db()
    else:
        print("Comando no válido. Usa: start, stop, status, console")