from abc import ABC, abstractmethod


class Armazenamento(ABC):
    @abstractmethod
    def enviar(self, caminho, progresso=None):
        pass

    @abstractmethod
    def listar(self):
        pass

    @abstractmethod
    def baixar(self, nome, destino):
        pass

    @abstractmethod
    def excluir(self, nome):
        pass
