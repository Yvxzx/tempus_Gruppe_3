#!/bin/bash

# Exit on any fail
set -e

# Ins Verzeichnis wechseln, in dem das Skript liegt
cd "$(dirname "$(realpath "$0")")"

# Datenverzeichnis erstellen, falls nicht vorhanden
mkdir -p "Daten"
echo "Datenverzeichniss existent"

# Demodaten kopieren, falls noch keine Datenbank existiert
if [ ! -f "Daten/tempus.sqlite3" ] && [ ! -f "Daten/saldo.sqlite3" ]; then
    cp "Demodaten/tempus.sqlite3" "Daten/tempus.sqlite3"
    echo "Demodaten kopiert"
fi

# Anwendung starten
echo "Anwendung wird gestartet:"
dotnet run --project "Tempus.Web" -- --DataDir "$(pwd)/Daten"
