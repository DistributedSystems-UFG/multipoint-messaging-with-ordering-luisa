from socket import *
from constMP import *
import threading
import random
import time
import pickle
from requests import get


def nsRequest(req):
    s = socket(AF_INET, SOCK_STREAM)
    s.connect((NAMESERVICE_ADDR, NAMESERVICE_PORT))
    s.send(pickle.dumps(req))
    result = pickle.loads(s.recv(4096))
    s.close()
    return result


class MsgHandler(threading.Thread):
    def __init__(self, sock, peer):
        threading.Thread.__init__(self)
        self.sock = sock
        self.peer = peer

    def applyOperation(self, op):
        tipo, origem, destino, valor = op
        if tipo == 'DEPOSITAR':
            self.peer.db[origem] += valor
        elif tipo == 'DEBITAR':
            if self.peer.db[origem] >= valor:
                self.peer.db[origem] -= valor
        elif tipo == 'TRANSFERIR':
            if self.peer.db[origem] >= valor:
                self.peer.db[origem] -= valor
                self.peer.db[destino] += valor

    def run(self):
        print('Handler is ready. Waiting for the handshakes...')

        logList = []

        while self.peer.handShakeCount < N:
            msgPack = self.sock.recv(1024)
            msg = pickle.loads(msgPack)
            if msg[0] == 'READY':
                self.peer.handShakeCount = self.peer.handShakeCount + 1
                print('--- Handshake received: ', msg[1])

        print('Secondary Thread: Received all handshakes. Entering the loop to receive messages.')

        stopCount = 0
        while True:
            msgPack = self.sock.recv(1024)
            msg = pickle.loads(msgPack)
            if msg[0] == -1:
                stopCount = stopCount + 1
                if stopCount == N:
                    break
            else:
                print('Message ' + str(msg[1]) + ' from process ' + str(msg[0]) + ': ' + str(msg[2]))
                self.applyOperation(msg[2])
                print('DB state: ' + str(self.peer.db))
                logList.append(msg)

        logFile = open('logfile' + str(self.peer.myself) + '.log', 'w')
        logFile.writelines(str(logList))
        logFile.close()

        # descobre endereco do servidor via name service
        serverAddr = nsRequest({'op': 'lookup', 'nome': 'comparisonServer'})
        print('Sending log to server at ' + str(serverAddr))
        clientSock = socket(AF_INET, SOCK_STREAM)
        clientSock.connect(serverAddr)
        clientSock.send(pickle.dumps((logList, self.peer.db)))
        clientSock.close()

        # remove do name service
        nsRequest({'op': 'unbind', 'nome': self.peer.myName})

        self.peer.handShakeCount = 0
        self.peer.db = dict(SALDO_INICIAL)

        exit(0)


class PeerCommunicator:
    def __init__(self):
        self.handShakeCount = 0
        self.PEERS          = []
        self.myself         = None
        self.myName         = None
        self.db             = dict(SALDO_INICIAL)

        self.sendSocket = socket(AF_INET, SOCK_DGRAM)

        self.recvSocket = socket(AF_INET, SOCK_DGRAM)
        self.recvSocket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
        self.recvSocket.bind(('0.0.0.0', PEER_UDP_PORT))

        self.serverSock = socket(AF_INET, SOCK_STREAM)
        self.serverSock.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
        self.serverSock.bind(('0.0.0.0', PEER_TCP_PORT))
        self.serverSock.listen(1)

    def run(self):
        ipAddr = get('https://api.ipify.org').content.decode('utf8')
        print('My public IP address is: {}'.format(ipAddr))

        # registra no name service
        self.myName = 'peer-' + ipAddr
        nsRequest({'op': 'bind',     'nome': self.myName, 'endereco': (ipAddr, PEER_UDP_PORT)})
        nsRequest({'op': 'register', 'nome': self.myName, 'tipo': 'peer'})
        print('Registered in name service as ' + self.myName)

        while 1:
            print('Waiting for signal to start...')

            (conn, addr) = self.serverSock.accept()
            msgPack = conn.recv(1024)
            msg = pickle.loads(msgPack)
            self.myself = msg[0]
            nMsgs = msg[1]
            conn.send(pickle.dumps('Peer process ' + str(self.myself) + ' started.'))
            conn.close()

            print('I am up, and my ID is: ', str(self.myself))

            if nMsgs == 0:
                print('Terminating.')
                exit(0)

            msgHandler = MsgHandler(self.recvSocket, self)
            msgHandler.start()
            print('Handler started')

            # descobre peers via name service
            peersInfo = nsRequest({'op': 'discover', 'tipo': 'peer'})
            self.PEERS = [endereco[0] for endereco in peersInfo.values()]
            print('Got list of peers: ' + str(self.PEERS))

            for addrToSend in self.PEERS:
                print('Sending handshake to ', addrToSend)
                msg = ('READY', self.myself)
                self.sendSocket.sendto(pickle.dumps(msg), (addrToSend, PEER_UDP_PORT))

            print('Main Thread: Sent all handshakes. handShakeCount=', str(self.handShakeCount))

            while (self.handShakeCount < N):
                pass

            for msgNumber in range(0, nMsgs):
                time.sleep(random.randrange(10, 100) / 1000)
                op = OPERATIONS[msgNumber % len(OPERATIONS)]
                msg = (self.myself, msgNumber, op)
                msgPack = pickle.dumps(msg)
                for addrToSend in self.PEERS:
                    self.sendSocket.sendto(msgPack, (addrToSend, PEER_UDP_PORT))
                    print('Sent message ' + str(msgNumber) + ': ' + str(op))

            for addrToSend in self.PEERS:
                self.sendSocket.sendto(pickle.dumps((-1, -1, None)), (addrToSend, PEER_UDP_PORT))


PeerCommunicator().run()
