import os
import subprocess


def install_depend():
    depend_path = os.path.join(os.path.dirname(__file__), "ViGEmBusSetup_x64.msi")
    if os.path.exists(depend_path):
        subprocess.Popen(['msiexec', '/i', depend_path])