# client/chat_client.py
import socket
import threading
import sys

# Docker Compose'da sunucu için tanımlanan port ve host
SERVER_HOST = '127.0.0.1' # Sunucu Docker'da çalışsa bile host'tan bağlanmak için
SERVER_PORT = 50000

def receive_messages(client_socket):
    """Sunucudan gelen mesajları dinler ve ekrana yazdırır."""
    while True:
        try:
            # Sunucudan veri al
            message = client_socket.recv(1024).decode('utf-8')
            if message:
                print(f"\n{message}")
                # Kullanıcının giriş satırının kesintiye uğramasını önlemek için
                sys.stdout.write(f"Siz: ")
                sys.stdout.flush()
            else:
                # Bağlantı kesildi
                print("\n[HATA] Sunucu bağlantıyı kesti.")
                client_socket.close()
                break
        except:
            # Bir hata oluştu veya bağlantı kapandı
            client_socket.close()
            break

def start_client():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        client.connect((SERVER_HOST, SERVER_PORT))
        print(f"Sunucuya bağlandı: {SERVER_HOST}:{SERVER_PORT}")
    except Exception as e:
        print(f"Sunucuya bağlanma hatası: {e}")
        return

    # Kullanıcı adı istemini al ve gönder
    try:
        username_prompt = client.recv(1024).decode('utf-8')
        sys.stdout.write(username_prompt)
        sys.stdout.flush()
        username = sys.stdin.readline().strip()
        client.send(username.encode('utf-8'))
    except Exception as e:
        print(f"Kullanıcı adı hatası: {e}")
        client.close()
        return

    # Mesaj alma iş parçacığını başlat
    receive_thread = threading.Thread(target=receive_messages, args=(client,))
    receive_thread.daemon = True
    receive_thread.start()

    # Mesaj gönderme döngüsü
    print("Sohbete baslayin! (Cikis icin 'q' yazin)")
    while True:
        try:
            message = sys.stdin.readline()
            if message.lower().strip() == 'q':
                break
            client.send(message.encode('utf-8'))
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Gönderme hatası: {e}")
            break

    client.close()
    print("Sohbetten ayrildiniz.")

if __name__ == "__main__":
    start_client()