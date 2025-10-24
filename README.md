# Kleine Chat App

Ein einfaches Chat-System mit Python und MariaDB.  
Mehrere Benutzer können sich verbinden und Nachrichten senden.

## Features

- Mehrbenutzer-Chat per Terminal
- Nachrichten werden in MariaDB gespeichert
- Verwendung von Docker Compose für Server und Datenbank

## Nutzung

1. Docker Compose starten:  
   `docker compose up --build`

2. Chat-Client ausführen:  
   `python client/chat_client.py`

3. Benutzername eingeben und chatten!

## Voraussetzungen

- Python 3
- Docker und Docker Compose
