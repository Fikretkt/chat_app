# server/chat_server.py
import time
import socket
import threading
import mariadb
import sys
import os

# Ortam değişkenlerinden yapılandırmayı al
DB_HOST = os.getenv('DB_HOST', 'mariadb')
DB_USER = os.getenv('DB_USER', 'chat_user')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'chat_password')
DB_NAME = os.getenv('DB_NAME', 'chat_db')
SERVER_HOST = '0.0.0.0'
SERVER_PORT = int(os.getenv('CHAT_PORT', 50000))
MAX_CLIENTS = int(os.getenv('MAX_CLIENTS', 30))

# Aktif istemciler listesi
clients = {} # {socket: username}

def get_db_connection(max_retries=5, delay=5):
    """MariaDB bağlantısı kurar, bağlantı başarısız olursa dener."""
    for attempt in range(max_retries):
        try:
            conn = mariadb.connect(
                user=DB_USER,
                password=DB_PASSWORD,
                host=DB_HOST, # Docker ağındaki servis adı: mariadb
                port=3306,
                database=DB_NAME
            )
            print("MariaDB'ye bağlantı başarılı.")
            return conn
        except mariadb.Error as e:
            print(f"MariaDB'ye bağlanma hatası (Deneme {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                print(f"{delay} saniye bekleyip tekrar deneniyor...")
                time.sleep(delay)
            else:
                # Maksimum denemeye ulaşıldı, programdan çık
                print("Maksimum bağlantı denemesine ulaşıldı. Sunucu kapatılıyor.")
                sys.exit(1)

def save_message(username, message):
    """Mesajı MariaDB'ye kaydeder."""
    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO messages (username, message) VALUES (?, ?)", 
            (username, message)
        )
        conn.commit()
    except mariadb.Error as e:
        print(f"Veritabanına kaydetme hatası: {e}")
    finally:
        if conn:
            conn.close()

def broadcast(message, sender_socket=None):
    """Tüm bağlı istemcilere mesaj gönderir."""
    for client_socket in clients:
        if client_socket != sender_socket:
            try:
                client_socket.send(message.encode('utf-8'))
            except:
                # Bağlantısı kopan istemciyi kaldır
                remove_client(client_socket)

def handle_client(client_socket):
    """Her istemci bağlantısını ayrı bir iş parçacığında yönetir."""
    conn = client_socket
    username = ""
    
    # Kullanıcı adı alma
    try:
        conn.send("Kullanici adiniz: ".encode('utf-8'))
        username = conn.recv(1024).decode('utf-8').strip()
        if not username:
             raise Exception("Bos kullanici adi")
        
        # Kullanıcı adını listeye ekle ve duyur
        clients[conn] = username
        print(f"Yeni baglanti: {username} ({conn.getpeername()})")
        broadcast(f"[SERVER] {username} sohbete katildi!", conn)
        
    except:
        conn.close()
        return

    # Mesaj döngüsü
    while True:
        try:
            message = conn.recv(1024).decode('utf-8')
            if message:
                full_message = f"[{username}] {message.strip()}"
                print(full_message)
                
                # Veritabanına kaydet
                save_message(username, message.strip())
                
                # Tüm kullanıcılara gönder
                broadcast(full_message, conn)
            else:
                # Bağlantı koptu
                remove_client(conn)
                break
        except:
            # Hata oluştu (bağlantı hatası)
            remove_client(conn)
            break

def remove_client(client_socket):
    """İstemciyi kaldırır ve duyurur."""
    if client_socket in clients:
        username = clients[client_socket]
        del clients[client_socket]
        client_socket.close()
        print(f"Baglanti kesildi: {username}")
        broadcast(f"[SERVER] {username} sohbetten ayrildi.", client_socket)

def start_server():
    """Sunucuyu başlatır."""
    
    global server
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # Aynı port yeniden kullanılabilir
    server.bind((SERVER_HOST, SERVER_PORT))  # IP ve port’a bağlan

    server.listen(MAX_CLIENTS)
    print(f"Chat Sunucusu {SERVER_HOST}:{SERVER_PORT} adresinde dinliyor...")
    print(f"Maksimum {MAX_CLIENTS} istemciye izin veriliyor.")
    
    # Başlangıçta veritabanı bağlantısını test et
    try:
        conn_test = get_db_connection()
        conn_test.close()
        print("MariaDB bağlantısı başarılı.")
    except Exception as e:
        print(f"MariaDB bağlantı testi başarısız: {e}")
        # Devam et, ancak mesaj kaydı başarısız olabilir.

    while True:
        try:
            client_socket, client_address = server.accept()
            print(f"Gelen bağlantı: {client_address}")
            
            if len(clients) >= MAX_CLIENTS:
                client_socket.send("[SERVER] Maksimum kisi sayisina ulasildi. Lutfen daha sonra tekrar deneyin.".encode('utf-8'))
                client_socket.close()
                continue
                
            # Her istemci için yeni bir iş parçacığı başlat
            thread = threading.Thread(target=handle_client, args=(client_socket,))
            thread.daemon = True
            thread.start()
        
        except KeyboardInterrupt:
            print("\nSunucu kapatiliyor...")
            for client_socket in clients:
                client_socket.close()
            server.close()
            sys.exit()
        except Exception as e:
            print(f"Hata: {e}")
            continue

if __name__ == "__main__":
    start_server()