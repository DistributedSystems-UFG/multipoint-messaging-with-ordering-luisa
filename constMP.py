PEER_UDP_PORT    = 6789
PEER_TCP_PORT    = 5679
SERVER_PORT      = 5678
NAMESERVICE_ADDR = '100.28.187.116'
NAMESERVICE_PORT = 5681

N = 6  # Number of peers

CLIENTES      = ['A', 'B', 'C', 'D']
SALDO_INICIAL = {'A': 100, 'B': 200, 'C': 50, 'D': 150}

OPERATIONS = [
    ('DEPOSITAR',  'A', None, 50),
    ('DEBITAR',    'B', None, 80),
    ('DEPOSITAR',  'C', None, 30),
    ('DEBITAR',    'A', None, 90),
    ('TRANSFERIR', 'A', 'B',  40),
    ('DEPOSITAR',  'D', None, 20),
    ('DEBITAR',    'C', None, 60),
    ('TRANSFERIR', 'C', 'D',  50),
    ('DEPOSITAR',  'B', None, 40),
    ('DEBITAR',    'D', None, 30),
]
