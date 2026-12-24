import socket

def _netcat(host, port, content):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((host, int(port)))
    s.sendall(content.encode())
    s.shutdown(socket.SHUT_WR)
    data = s.recv(1024).decode("utf-8").strip("\n\x00")
    s.close()
    return data

def paste(content):
    return _netcat("termbin.com", 9999, content)
