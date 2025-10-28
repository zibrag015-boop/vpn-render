import socket
import threading
import os

def socks5_handler(client_socket):
    try:
        data = client_socket.recv(1024)
        if data[0] == 5:
            client_socket.send(b'\x05\x00')
        
        data = client_socket.recv(1024)
        cmd = data[1]
        
        if cmd == 1:
            atyp = data[3]
            
            if atyp == 1:
                addr = '.'.join(map(str, data[4:8]))
                port = int.from_bytes(data[8:10], 'big')
            elif atyp == 3:
                len_addr = data[4]
                addr = data[5:5+len_addr].decode()
                port = int.from_bytes(data[5+len_addr:7+len_addr], 'big')
            
            try:
                remote = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                remote.connect((addr, port))
                client_socket.send(b'\x05\x00\x00\x01' + socket.inet_aton('127.0.0.1') + port.to_bytes(2, 'big'))
                
                def relay(src, dst):
                    while True:
                        data = src.recv(4096)
                        if not data: break
                        dst.send(data)
                
                t1 = threading.Thread(target=relay, args=(client_socket, remote))
                t2 = threading.Thread(target=relay, args=(remote, client_socket))
                t1.daemon = True
                t2.daemon = True
                t1.start()
                t2.start()
            except:
                client_socket.send(b'\x05\x01\x00\x01' + socket.inet_aton('0.0.0.0') + b'\x00\x00')
    except:
        pass
    finally:
        client_socket.close()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(('0.0.0.0', port))
    server.listen(5)
    print(f"SOCKS5 сервер запущен на :{port}")
    
    while True:
        client, addr = server.accept()
        t = threading.Thread(target=socks5_handler, args=(client,))
        t.daemon = True
        t.start()
