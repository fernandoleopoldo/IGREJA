import os, sys, gspread
import tkinter as tk
from tkinter import messagebox
from tkinter import *
from PIL import Image, ImageTk
from oauth2client.service_account import ServiceAccountCredentials

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Função para buscar no BD
def Pesquisar():
    pesquisa = BUSCAR.get()
    
    try:
        filename = 'SFXC.json'
        scopes = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive",
        ]
        creds = ServiceAccountCredentials.from_json_keyfile_name(filename=filename, scopes=scopes)
        client = gspread.authorize(creds)

        # Acessar a planilha pelo nome
        nome_planilha = "CRISMA"
        planilha = client.open(nome_planilha).get_worksheet(0)

        registros = planilha.get_all_records()
        
        if pesquisa == '':
            messagebox.showinfo("SFXC - CRISMA", "INFORME O CPF OU NOME!!!")
            return

        resultados = [registro for registro in registros if registro['RG'] == pesquisa or registro['NOME'] == pesquisa]

        if not resultados:  # Se a lista de resultados estiver vazia
            messagebox.showinfo("SFXC - CRISMA", "NENHUM REGISTRO ENCONTRADO COM OS DADOS INFORMADOS!!!")
            return
        
        # Limpa os campos Entry antes de inserir novos resultados
        NOME.delete(0, tk.END)
        RG.delete(0, tk.END)
        CPF.delete(0, tk.END)
        NASCIMENTO.delete(0, tk.END)

        # Insere os resultados nos campos Entry
        for row in resultados:
            NOME.insert(0, row['NOME'])
            RG.insert(0, row['RG'])
            CPF.insert(0, row['CPF'])
            NASCIMENTO.insert(0, row['NASCIMENTO'])

    except Exception as e:
        messagebox.showerror("Erro: ", str(e))

# Função para cadastrar pessoa
def cadastrar_pessoa():
    nome = NOME.get()
    rg = RG.get()
    cpf = CPF.get()
    nascimento = NASCIMENTO.get()

    try:
        filename = 'SFXC.json'
        scopes = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive",
        ]
        creds = ServiceAccountCredentials.from_json_keyfile_name(filename=filename, scopes=scopes)
        client = gspread.authorize(creds)

        nome_planilha = "CRISMA"
        planilha = client.open(nome_planilha).get_worksheet(0)

        registros = planilha.get_all_records()
        
        if any(registro['RG'] == rg for registro in registros):
            messagebox.showwarning("SFXC - CRISMA", "Já existe um cadastro com este RG!!!")
            return
        elif any(registro['NOME'] == nome for registro in registros):
            messagebox.showwarning("SFXC - CRISMA", "Já existe um cadastro com este Nome!!!")
            return
        
        # Adiciona novo registro
        planilha.append_row([nome, rg, cpf, nascimento])
        messagebox.showinfo("SFXC - CRISMA", "CADASTRO REALIZADO COM SUCESSO!!!")

    except Exception as e:
        messagebox.showerror("Erro: ", str(e))

def enter_pressed(event):
    actions = {BUSCAR: BT_PESQUISAR, NOME: RG, RG: CPF, CPF: BT_CADASTRAR}
    action = actions.get(event.widget)
    if action:
        action.focus_set()

# Janela Principal
CRISMA = tk.Tk()
LARGURA = 800
ALTURA = 600

LARGURA_SCREEN = CRISMA.winfo_screenwidth()
ALTURA_SCREEN = CRISMA.winfo_screenheight()
POSX = LARGURA_SCREEN / 2 - LARGURA / 2
POSY = ALTURA_SCREEN / 2 - ALTURA / 2
CRISMA.geometry(f'{LARGURA}x{ALTURA}+{int(POSX)}+{int(POSY)}')
CRISMA.title("SANTA FRANCISCA - CRISMA")

Label(text='SANTA FRANCISCA XAVIER CABRINE', font=["Verdana", "15", "bold"], fg="BLUE").pack()
Label(text='').pack()
Label(text='CRISMA', font=["Verdana", "14", "bold"]).pack()
Label(text='').pack()

# Carregar imagem
SFXC_IMG = Image.open(resource_path('SFXC.png')).resize((100, 150))
SFXC = ImageTk.PhotoImage(SFXC_IMG)
FRAME_IMG = tk.LabelFrame(padx=5, pady=5)
FRAME_IMG.place(x=20, y=30)
IMG1 = tk.Label(FRAME_IMG, image=SFXC)
IMG1.pack()

# Pesquisar
PESQUISAR = tk.LabelFrame(padx=5, pady=5, text='PESQUISAR')
PESQUISAR.place(x=150, y=90)
Label(PESQUISAR, text='NOME OU RG:').grid(row=0, column=1)
BUSCAR = tk.Entry(PESQUISAR, width=50)
BUSCAR.grid(row=0, column=2)

# Formulário de Cadastro
FORMULARIO = tk.LabelFrame(padx=10, text='FORMULARIO DE CADASTRO:')
FORMULARIO.place(x=30, y=210)

# Campos de entrada
NOME = tk.Entry(FORMULARIO, width=50)
NOME.grid(row=0, column=0, padx=5, pady=5)
RG = tk.Entry(FORMULARIO, width=15)
RG.grid(row=0, column=1, padx=5, pady=5)
CPF = tk.Entry(FORMULARIO, width=15)
CPF.grid(row=0, column=2, padx=5, pady=5)
NASCIMENTO = tk.Entry(FORMULARIO, width=20)
NASCIMENTO.grid(row=0, column=3, padx=5, pady=5)

# Botões
BT_CADASTRAR = tk.Button(text="CADASTRAR / ATUALIZAR", font=['Arial', '11', 'bold'], command=cadastrar_pessoa)
BT_CADASTRAR.place(y=550, x=170, width=220, height=35)

BT_PESQUISAR = tk.Button(text="PESQUISAR", font=['Arial', '10', 'bold'], command=Pesquisar)
BT_PESQUISAR.place(y=100, x=560, width=200, height=35)

BT_FECHAR = tk.Button(text="FECHAR", font=['Arial', '11', 'bold'], command=quit)
BT_FECHAR.place(y=550, x=400, width=220, height=35)

# Vincular o evento de tecla Enter a cada entrada
inputs = [BUSCAR, NOME, RG, CPF]

for widget in inputs:
    widget.bind("<Return>", enter_pressed)

CRISMA.mainloop()