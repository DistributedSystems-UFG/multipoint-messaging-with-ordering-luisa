from socket import *
import pickle
from constMP import *


class NameService:
    def __init__(self):
        self.registry = {}  # nome -> endereco
        self.types    = {}  # nome -> tipo

        self.serverSock = socket(AF_INET, SOCK_STREAM)
        self.serverSock.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
        self.serverSock.bind(('0.0.0.0', NAMESERVICE_PORT))
        self.serverSock.listen(10)

    def bind(self, nome, endereco):
        self.registry[nome] = endereco
        print('bind: ' + nome + ' -> ' + str(endereco))
        return 'ok'

    def lookup(self, nome):
        if nome not in self.registry:
            return 'erro: nome nao encontrado'
        return self.registry[nome]

    def unbind(self, nome):
        if nome not in self.registry:
            return 'erro: nome nao encontrado'
        self.registry.pop(nome)
        self.types.pop(nome, None)
        print('unbind: ' + nome)
        return 'ok'

    def register(self, nome, tipo):
        if nome not in self.registry:
            return 'erro: nome nao encontrado'
        self.types[nome] = tipo
        print('register: ' + nome + ' tipo=' + tipo)
        return 'ok'

    def discover(self, tipo):
        result = {n: self.registry[n] for n in self.types if self.types[n] == tipo}
        print('discover tipo=' + tipo + ': ' + str(result))
        return result

    def handleRequest(self, req):
        op = req['op']
        if op == 'bind':
            return self.bind(req['nome'], req['endereco'])
        elif op == 'lookup':
            return self.lookup(req['nome'])
        elif op == 'unbind':
            return self.unbind(req['nome'])
        elif op == 'register':
            return self.register(req['nome'], req['tipo'])
        elif op == 'discover':
            return self.discover(req['tipo'])
        elif op == 'stop':
            return 'stop'
        return 'erro: operacao desconhecida'

    def run(self):
        print('Name Service running on port ' + str(NAMESERVICE_PORT))
        while True:
            (conn, addr) = self.serverSock.accept()
            msgPack = conn.recv(2048)
            req = pickle.loads(msgPack)
            result = self.handleRequest(req)
            conn.send(pickle.dumps(result))
            conn.close()
            if result == 'stop':
                print('Stopping.')
                self.serverSock.close()
                break


NameService().run()
