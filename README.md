
## Consistência Sequencial com Relógios de Lamport

Para evitar que mensagens fora de ordem causem resultado finais incorretos, foi implementado um modelo de consistência.


**Modelo de consistência escolhido**

Consistência sequencial — todos os peers precisam aplicar as operações na mesma ordem global. Consistência causal não é suficiente porque operações sem relação causal entre si ainda precisam ser ordenadas igualmente por todos.

**Como foi implementado**

Relógios lógicos de Lamport com fila de espera local em cada peer. Cada mensagem carrega um timestamp lógico, e ao receber uma mensagem, o peer a enfileira ordenada por `clock`, com `peer_id` como critério de desempate. A mensagem só é aplicada quando o peer já recebeu pelo menos uma mensagem de todos os outros peers com clock maior, garantindo que nenhuma mensagem com timestamp menor pode chegar depois.

**O que mudou no código**

Apenas `peerCommunicatorUDP.py`:
- `self.clock = 0` adicionado ao `PeerCommunicator`
- Clock incrementado e incluído na tupla de cada mensagem enviada
- `MsgHandler` mantem uma fila ordenada por timestamp em vez de aplicar operações imediatamente
- Ao receber todos os sinais de parada, o restante da fila é aplicado antes de encerrar