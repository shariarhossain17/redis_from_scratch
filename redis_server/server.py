import select
import socket

from .command import CommandHandler
from .storage import DataStore


class RedisServer:
    def __init__(self,host="localhost",port=6379):
        self.host=host
        self.port=port
        self.server_socket=None
        self.running=False
        self.clients={}
        self.storage=DataStore()
        self.commandHandler=CommandHandler(self.storage)
        
    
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
                        self._handle_client(sock)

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
    
    def _handle_client(self,client):
        try:
            data=client.recv(4096)
            if not data:
                self._disconnect_client(client)
                return
            self.clients[client]["buffer"]+=data
            self._process_buffer(client)
        except ConnectionError:
            self._disconnect_client(client)
        except Exception as e:
            print(f"error from handle client{e}")
       
     
    def _process_buffer(self,client):
        buffer=self.clients[client]["buffer"]
        while b"\n" in buffer:
            command,buffer=buffer.split(b"\n",1)
            if command:
                try:
                    response=self._process_command(command.decode("utf-8"))
                    client.send(response)
                except Exception as e:
                    print(f"error processing command {e}")
                    error_response=f"-ERR {str(e)}\r\n".encode()
                    client.send(error_response)
        self.clients[client]["buffer"]=buffer

    def _process_command(self,command_line):
        parts=command_line.strip().split()
        if not parts:
            return b"-ERR empty command"
        
        return self.commandHandler.execute(parts[0],*parts[1:])
        
    


    def _disconnect_client(self,client):
        try:
            addr=self.clients.get(client,{}).get("addr","unknown")
            print(f"client {addr} disconnected")
            self.clients.pop(client,None)
        except Exception as e:
            print(f"err disconnect client {e}")

    def stop(self):
        self.running=False
        for client in list(self.clients.keys()):
            self._disconnect_client(client)
        
        if self.server_socket:
            self.server_socket.close()
        print("server stopped")


    

    


        