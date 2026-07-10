from socket import *
import pickle
from constMP import *


def nsRequest(req):
    s = socket(AF_INET, SOCK_STREAM)
    s.connect((NAMESERVICE_ADDR, NAMESERVICE_PORT))
    s.send(pickle.dumps(req))
    result = pickle.loads(s.recv(4096))
    s.close()
    return result


class ComparisonServer:
    def __init__(self):
        self.serverSock = socket(AF_INET, SOCK_STREAM)
        self.serverSock.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
        self.serverSock.bind(('0.0.0.0', SERVER_PORT))
        self.serverSock.listen(6)

        ipAddr = self.getPublicIp()
        nsRequest({'op': 'bind',     'nome': 'comparisonServer', 'endereco': (ipAddr, SERVER_PORT)})
        nsRequest({'op': 'register', 'nome': 'comparisonServer', 'tipo': 'server'})
        print('Registered in name service as comparisonServer')

    def getPublicIp(self):
        from requests import get
        return get('https://api.ipify.org').content.decode('utf8')

    def promptUser(self):
        nMsgs = int(input('Enter the number of messages for each peer to send (0 to terminate)=> '))
        return nMsgs

    def startPeers(self, peers, nMsgs):
        peerNumber = 0
        for nome, (ip, port) in peers.items():
            clientSock = socket(AF_INET, SOCK_STREAM)
            clientSock.connect((ip, PEER_TCP_PORT))
            msg = (peerNumber, nMsgs)
            clientSock.send(pickle.dumps(msg))
            print(pickle.loads(clientSock.recv(512)))
            clientSock.close()
            peerNumber = peerNumber + 1

    def waitForLogsAndCompare(self, N_MSGS):
        numPeers = 0
        msgs = []
        dbs  = []

        while numPeers < N:
            (conn, addr) = self.serverSock.accept()
            msgPack = conn.recv(32768)
            print('Received log from peer')
            conn.close()
            logList, db = pickle.loads(msgPack)
            msgs.append(logList)
            dbs.append(db)
            numPeers = numPeers + 1

        unordered = 0
        for j in range(0, N_MSGS - 1):
            firstMsg = msgs[0][j]
            for i in range(1, N - 1):
                if firstMsg != msgs[i][j]:
                    unordered = unordered + 1
                    break
        print('Found ' + str(unordered) + ' unordered message rounds')

        print('\nFinal DB state per peer:')
        for i, db in enumerate(dbs):
            print('  Peer ' + str(i) + ': ' + str(db))
        inconsistent = sum(1 for db in dbs[1:] if db != dbs[0])
        print(str(inconsistent) + ' peers with divergent final state')

    def mainLoop(self):
        while True:
            nMsgs = self.promptUser()
            peers = nsRequest({'op': 'discover', 'tipo': 'peer'})
            print('Peers discovered: ' + str(peers))
            self.startPeers(peers, nMsgs)
            if nMsgs != 0:
                print('Now, wait for the message logs from the communicating peers...')
                self.waitForLogsAndCompare(nMsgs)
            else:
                print('Stopping.')
                self.serverSock.close()
                nsRequest({'op': 'stop'})
                break


ComparisonServer().mainLoop()
