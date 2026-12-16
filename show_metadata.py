#!/usr/bin/env python3
import subprocess
import json

def sh(args):
    try:
        return subprocess.check_output(args, text=True).strip()
    except subprocess.CalledProcessError as e:
        return e.output.strip()
    except Exception as e:
        return str(e)

def list_players():
    out = sh(["playerctl", "-l"])
    return [p for p in out.splitlines() if p]

def show_metadata(player=None):
    cmd = ["playerctl"]
    if player:
        cmd += ["--player", player]
    cmd += ["metadata"]

    print(f"\n=== Metadata for player: {player or 'default'} ===")
    raw = sh(cmd)

    if not raw.strip():
        print("⚠️ Aucune donnée renvoyée par MPRIS.")
        return

    # On affiche chaque ligne clé = valeur
    for line in raw.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) == 2:
            key, value = parts
            print(f"{key:<25} : {value}")
        else:
            print(line)

if __name__ == "__main__":
    players = list_players()
    if not players:
        print("Aucun player détecté ! Lance Deezer dans Chromium ou Firefox.")
    else:
        print("Players détectés :", players)
        for p in players:
            show_metadata(p)
