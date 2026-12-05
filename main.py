import customtkinter as ctk
from models.configuracao import ConfiguracaoFTP
from services.armazenamento_ftp import ArmazenamentoFTP
from views.janela_principal import JanelaPrincipal


def main():
    ctk.set_appearance_mode('dark')
    ctk.set_default_color_theme('blue')
    configuracao = ConfiguracaoFTP('127.0.0.1', 'aluno', 'senha123')
    armazenamento = ArmazenamentoFTP(configuracao)
    janela = JanelaPrincipal(armazenamento)
    janela.mainloop()


if __name__ == '__main__':
    main()
