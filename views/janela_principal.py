import customtkinter as ctk
from tkinter import filedialog, messagebox
from threading import Thread
from queue import Queue, Empty
from services.armazenamento import Armazenamento


class JanelaPrincipal(ctk.CTk):
    def __init__(self, armazenamento: Armazenamento):
        super().__init__()
        self.__armazenamento = armazenamento
        self.__fila = Queue()
        self.__ocupado = False
        self.title('FileTransfer | Gerenciador FTP')
        self.geometry('1000x650')
        self.minsize(800, 540)
        self.configure(fg_color='#111827')
        self.__montar_interface()
        self.after(80, self.__processar_eventos)
        self.__atualizar_lista()

    def __montar_interface(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        lateral = ctk.CTkFrame(self, width=200, corner_radius=0, fg_color='#1c2535')
        lateral.grid(row=0, column=0, sticky='nsew')
        lateral.grid_propagate(False)
        ctk.CTkLabel(lateral, text='FileTransfer', font=('Segoe UI', 23, 'bold')).pack(pady=(30, 6))
        ctk.CTkLabel(lateral, text='GERENCIADOR FTP', text_color='#94a3b8').pack(pady=(0, 32))
        ctk.CTkButton(lateral, text='Meus arquivos', command=self.__atualizar_lista).pack(fill='x', padx=16, pady=5)
        ctk.CTkButton(lateral, text='Enviar arquivo', command=self.__selecionar_arquivo).pack(fill='x', padx=16, pady=5)
        self.__status = ctk.CTkLabel(lateral, text='Não verificado', text_color='#94a3b8', wraplength=160)
        self.__status.pack(side='bottom', pady=24)
        corpo = ctk.CTkFrame(self, fg_color='transparent')
        corpo.grid(row=0, column=1, sticky='nsew', padx=26, pady=24)
        ctk.CTkLabel(corpo, text='Meus arquivos', font=('Segoe UI', 28, 'bold')).pack(anchor='w')
        ctk.CTkLabel(corpo, text='Gerencie seus documentos no servidor remoto.', text_color='#94a3b8').pack(anchor='w', pady=(0, 18))
        self.__contador = ctk.CTkLabel(corpo, text='— arquivos', font=('Segoe UI', 20, 'bold'))
        self.__contador.pack(anchor='w', pady=(0, 12))
        painel = ctk.CTkFrame(corpo, fg_color='#1c2535', border_width=1, border_color='#334155')
        painel.pack(fill='x', pady=(0, 15))
        ctk.CTkLabel(painel, text='Enviar um arquivo', font=('Segoe UI', 17, 'bold')).pack(pady=(16, 4))
        ctk.CTkButton(painel, text='Procurar arquivo', command=self.__selecionar_arquivo).pack(pady=8)
        self.__progresso = ctk.CTkProgressBar(painel)
        self.__progresso.pack(fill='x', padx=24, pady=(8, 5))
        self.__progresso.set(0)
        self.__mensagem = ctk.CTkLabel(painel, text='Pronto para transferir', text_color='#94a3b8')
        self.__mensagem.pack(pady=(0, 12))
        cabecalho = ctk.CTkFrame(corpo, fg_color='transparent')
        cabecalho.pack(fill='x')
        ctk.CTkLabel(cabecalho, text='Arquivos remotos', font=('Segoe UI', 17, 'bold')).pack(side='left')
        ctk.CTkButton(cabecalho, text='Atualizar', width=100, command=self.__atualizar_lista).pack(side='right')
        self.__lista = ctk.CTkScrollableFrame(corpo, fg_color='#1c2535')
        self.__lista.pack(fill='both', expand=True, pady=10)

    def __executar(self, tarefa, mensagem):
        if self.__ocupado:
            return
        self.__ocupado = True
        self.__mensagem.configure(text=mensagem)
        def trabalho():
            try:
                tarefa()
                arquivos = self.__armazenamento.listar()
                self.__fila.put(('resultado', arquivos))
            except Exception as erro:
                self.__fila.put(('erro', str(erro)))
        Thread(target=trabalho, daemon=True).start()

    def __processar_eventos(self):
        try:
            while True:
                tipo, valor = self.__fila.get_nowait()
                if tipo == 'progresso':
                    self.__progresso.set(valor)
                elif tipo == 'resultado':
                    self.__ocupado = False
                    self.__status.configure(text='FTP acessível', text_color='#4ade80')
                    self.__mensagem.configure(text='Operação concluída')
                    self.__renderizar_lista(valor)
                elif tipo == 'erro':
                    self.__ocupado = False
                    self.__status.configure(text='Verifique a operação', text_color='#fbbf24')
                    self.__mensagem.configure(text='Falha na operação')
                    messagebox.showerror('FileTransfer', valor, parent=self)
        except Empty:
            pass
        self.after(80, self.__processar_eventos)

    def __atualizar_lista(self):
        self.__executar(lambda: None, 'Consultando servidor...')

    def __selecionar_arquivo(self):
        if self.__ocupado:
            return
        caminho = filedialog.askopenfilename(parent=self)
        if caminho:
            self.__progresso.set(0)
            self.__executar(lambda: self.__armazenamento.enviar(caminho, lambda p: self.__fila.put(('progresso', p))), 'Enviando arquivo...')

    def __renderizar_lista(self, arquivos):
        for widget in self.__lista.winfo_children():
            widget.destroy()
        self.__contador.configure(text=f'{len(arquivos)} arquivos armazenados')
        if not arquivos:
            ctk.CTkLabel(self.__lista, text='Nenhum arquivo armazenado.').pack(pady=24)
        for nome in arquivos:
            linha = ctk.CTkFrame(self.__lista, fg_color='#263143')
            linha.pack(fill='x', pady=4, padx=3)
            ctk.CTkButton(linha, text='Excluir', width=75, fg_color='#8b3342', hover_color='#692533', command=lambda n=nome: self.__excluir(n)).pack(side='right', padx=6, pady=8)
            ctk.CTkButton(linha, text='Baixar', width=75, command=lambda n=nome: self.__baixar(n)).pack(side='right', padx=4)
            ctk.CTkLabel(linha, text=nome, anchor='w', wraplength=350).pack(side='left', fill='x', expand=True, padx=12, pady=8)

    def __baixar(self, nome):
        if self.__ocupado:
            return
        destino = filedialog.asksaveasfilename(initialfile=nome, parent=self)
        if destino:
            self.__executar(lambda: self.__armazenamento.baixar(nome, destino), 'Baixando arquivo...')

    def __excluir(self, nome):
        if self.__ocupado:
            return
        if messagebox.askyesno('Confirmar exclusão', f'Excluir {nome}?', parent=self):
            self.__executar(lambda: self.__armazenamento.excluir(nome), 'Excluindo arquivo...')
