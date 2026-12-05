class ConfiguracaoFTP:
    def __init__(self, servidor, usuario, senha, porta=2121):
        self.servidor = servidor
        self.porta = porta
        self.__usuario = usuario
        self.__senha = senha

    @property
    def servidor(self):
        return self.__servidor

    @servidor.setter
    def servidor(self, valor):
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError('Servidor inválido.')
        self.__servidor = valor.strip()

    @property
    def porta(self):
        return self.__porta

    @porta.setter
    def porta(self, valor):
        if type(valor) is not int or not 1 <= valor <= 65535:
            raise ValueError('Porta inválida.')
        self.__porta = valor

    @property
    def usuario(self):
        return self.__usuario

    @property
    def senha(self):
        return self.__senha
