"""
paths.py
---------
Har file (.env, client_secret.json, tokens/, script.txt, wagera) ka sahi
location dhoondta hai — chahe ye tool normal Python script ke tor par
chal raha ho, ya PyInstaller se bani hui .exe ke tor par.

Wajah: jab .exe --onefile se banti hai, to sys.executable us .exe file
ka path deta hai (jahan user ne use rakha hai), jabke sys._MEIPASS ek
temporary extraction folder hota hai jo har run pe delete ho jata hai —
isliye .env / tokens jaisi cheezein wahan save nahi kar sakte. Is liye
hum hamesha sys.executable (.exe mode) ya is script (__file__) ke
folder ko "base" maante hain, temp folder ko nahi.
"""

import os
import sys


def _base_dir() -> str:
    if getattr(sys, "frozen", False):
        # Running as a PyInstaller .exe -> use the folder the .exe sits in
        return os.path.dirname(os.path.abspath(sys.executable))
    # Running as a normal .py script -> use this file's folder
    return os.path.dirname(os.path.abspath(__file__))


def path(filename: str) -> str:
    """Return the full path to `filename` next to the .exe / script."""
    return os.path.join(_base_dir(), filename)
