from socket import *
import pickle
from constMP import *

class GroupManager:
    def __init__(self):
        self.membership = []

    def serverLoop(self):
        serverSock = socket(AF_INET, SOCK_STREAM)
        serverSock.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
        serverSock.bind(('0.0.0.0', GROUPMNGR_TCP_PORT))
        serverSock.listen(6)
        while(1):
            (conn, addr) = serverSock.accept()
            msgPack = conn.recv(2048)
            req = pickle.loads(msgPack)
            if req["op"] == "register":
                self.membership.append((req["ipaddr"], req["port"]))
                print('Registered peer: ', req)
            elif req["op"] == "list":
                list = [m[0] for m in self.membership]
                print('List of peers sent to server: ', list)
                conn.send(pickle.dumps(list))
            elif req["op"] == "unregister":
                pass
            elif req["op"] == "stop":
                print("Stopping.")
                serverSock.close()
                break
            else:
                pass
            conn.close()

GroupManager().serverLoop()
