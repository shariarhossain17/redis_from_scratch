import socket
class RedisServer:
    def __init__(self,host="localhost",port=6379):
        self.host=host
        self.port=port
        self.server_socket=None
        self.running=False
        self.clients={}
        
    

    def start(self):
        self.server_socket=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        self.server_socket.bind((self.host,self.port))
        self.server_socket.listen()
        self.server_socket.setblocking(False)
        self.running=True

        print(f"server running on host:{self.host} port:{self.port}")

        