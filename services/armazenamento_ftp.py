from contextlib import contextmanager
from ftplib import FTP, all_errors
from pathlib import Path

from services.armazenamento import Armazenamento


class ArmazenamentoFTP(Armazenamento):

    def __init__(self, configuracao):
        self.__configuracao = configuracao

    @contextmanager
    def __conectar(self):
        ftp = FTP(timeout=15)
        ftp.set_debuglevel(2)

        try:
            c = self.__configuracao

            ftp.connect(c.servidor, c.porta)
            ftp.login(c.usuario, c.senha)
            ftp.set_pasv(True)

            yield ftp

        finally:
            try:
                ftp.quit()
            except all_errors:
                ftp.close()

    def __validar_nome(self, nome):
        if (
            not nome
            or nome in ('.', '..')
            or any(c in nome for c in '/\\\r\n')
        ):
            raise ValueError('Nome inválido.')

    def enviar(self, caminho, progresso=None):
        caminho = Path(caminho)

        self.__validar_nome(caminho.name)

        if not caminho.is_file():
            raise FileNotFoundError('Arquivo não encontrado.')

        total = caminho.stat().st_size
        enviados = 0

        def atualizar(bloco):
            nonlocal enviados

            enviados += len(bloco)

            if progresso:
                progresso(
                    min(1, enviados / max(1, total))
                )

        with self.__conectar() as ftp:
            with caminho.open('rb') as arquivo:
                ftp.storbinary(
                    f'STOR {caminho.name}',
                    arquivo,
                    callback=atualizar
                )

        if progresso:
            progresso(1)

        return caminho.name

    def listar(self):
        arquivos = []

        with self.__conectar() as ftp:

            def processar_linha(linha):
                partes = linha.split(maxsplit=8)

                if len(partes) == 9 and linha.startswith('-'):
                    arquivos.append(partes[8])

            ftp.retrlines('LIST', processar_linha)

        return sorted(arquivos)

    def baixar(self, nome, destino):
        self.__validar_nome(nome)

        destino = Path(destino)

        with self.__conectar() as ftp:
            with destino.open('wb') as arquivo:
                ftp.retrbinary(
                    f'RETR {nome}',
                    arquivo.write
                )

    def excluir(self, nome):
        self.__validar_nome(nome)

        with self.__conectar() as ftp:
            ftp.delete(nome)
