import select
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
        self._event_loop()

    def _event_loop(self):
        while self.running:
            try:
                read,_,_=select.select(
                    [self.server_socket]+list(self.clients.keys()),[],[],0.05
                )
                for sock in read:
                    if sock is self.server_socket:
                        self._accept_client()
                    else:
                        print("from else")

            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"event loop error:{e}")

    def _accept_client(self):
        try:
            client,addr=self.server_socket.accept()
            client.setblocking(False)
            self.clients[client]={"addr":addr,"buffer":b""}
            print(f"client connected from:{addr}")
        except Exception as e:
            print(f"client accepting error:{e}")

    

    


        