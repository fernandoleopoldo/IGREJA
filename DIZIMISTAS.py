############################################################
#################### FINALIZADO OK ####################
############################################################

import os, sys, gspread, webbrowser, locale, subprocess,  requests
import tkinter as tk
from tkinter import *
from tkinter import ttk
from PIL import Image, ImageTk
from tkinter import messagebox
from oauth2client.service_account import ServiceAccountCredentials
from google.auth.transport.requests import Request
from google.oauth2 import service_account
from googleapiclient.discovery import build
from datetime import datetime

locale.setlocale(locale.LC_TIME, 'portuguese')

DATA = datetime.today().strftime('%d/%m/%Y')
DIA = datetime.today().strftime('%d')
MES = datetime.today().strftime('%B')
ANO = datetime.today().strftime('%Y')

def resource_path(relative_path):
    ### Obtém o caminho absoluto para um recurso, levando em conta se estamos em um executável
    try:
        # PyInstaller cria um atributo especial para o caminho do executável
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

def Pesquisar():
    pesquisa = BUSCAR.get().upper().strip()

    meses = {
    "01": "JANEIRO",
    "02": "FEVEREIRO",
    "03": "MARÇO",
    "04": "ABRIL",
    "05": "MAIO",
    "06": "JUNHO",
    "07": "JULHO",
    "08": "AGOSTO",
    "09": "SETEMBRO",
    "10": "OUTUBRO",
    "11": "NOVEMBRO",
    "12": "DEZEMBRO"
    }
    

    try:
        # Nome do arquivo de credenciais
        filename = 'SFXC.json'

        # Escopos das APIs do Google Sheets e Drive
        scopes = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive",
        ]

        # Autenticar com a conta de serviço
        creds = ServiceAccountCredentials.from_json_keyfile_name(filename=filename, scopes=scopes)
        client = gspread.authorize(creds)

        # Acessar a planilha pelo nome e ID da pasta
        nome_planilha = "DIZIMISTAS"
        id_pasta = '1QhYNmM6p8BkMC9LAZ256nzZbY9Mbjyao'
        planilha = client.open(title=nome_planilha, folder_id=id_pasta).get_worksheet(0)
        
        # VERIFICA SE RG OU NOME JA TEM CADASTRO
        registros = planilha.get_all_records()

        # Verifica se ha mais de um registro
        if not isinstance(registros, list):
            messagebox.showerror("SFXC - DIZIMISTAS", "DESCULPE!\n\nHOUVE ALGUM ERRO NA PESQUISA.\nTENTE NOVAMENTE...")
            return
        
        if pesquisa == '':
            messagebox.showwarning("SFXC - DIZIMISTAS", "INFORME O RG OU NOME!!!")
            return

        resultados = [registro for registro in registros if isinstance(registro, dict) and (pesquisa in str(registro.get('RG', '')) or pesquisa in registro.get('NOME', ''))]
        
        if not resultados:  # Se a lista de resultados estiver vazia
            messagebox.showinfo("SFXC - DIZIMISTAS", "NENHUM REGISTRO ENCONTRADO COM OS DADOS INFORMADOS!!!")
            return
        
        if len(resultados) > 1:  # Se houver mais de um registro
            messagebox.showinfo("SFXC - DIZIMISTAS", "AH MAIS DE UMA PESSOA REGISTRADA COM O MESMO NOME!!!\n\nINFORME O RG, PARA UMA MELHOR PESQUISA.")
            return
        
        # Limpa os campos Entry
        NOME.delete(0, tk.END)
        RG.delete(0, tk.END)
        CPF.delete(0, tk.END)
        ENDERECO.delete(0, tk.END)
        dia_nascimento.set('')
        mes_nascimento.set('')
        ano_nascimento.set('')
        

        # Insere os resultados nos campos Entry
        for row in resultados:
            NOME.insert(0, row['NOME'])
            RG.insert(0, row['RG'])
            CPF.insert(0, row['CPF'])
            ENDERECO.insert(0, row['ENDEREÇO'])

            nascimento_str = row['NASCIMENTO']
            if nascimento_str.strip() == "":
                dia_nascimento.set('')
                mes_nascimento.set('')
                ano_nascimento.set('')
            else:
                dia, mes, ano = nascimento_str.split('/')
                dia_nascimento.set(dia)
                mes_nascimento.set((meses.get(mes)))
                ano_nascimento.set(ano)
            
    except Exception as e:
        messagebox.showerror("Erro: ", str(e))

def enter_pressed(event):
    actions = {NOME:RG, RG:CPF, CPF:BT_CADASTRAR}

    action = actions.get(event.widget)
    if action:
        action.focus_set()  # Move o foco

def cadastrar_pessoa():
    meses = {
    "JANEIRO": "01",
    "FEVEREIRO": "02",
    "MARÇO": "03",
    "ABRIL": "04",
    "MAIO": "05",
    "JUNHO": "06",
    "JULHO": "07",
    "AGOSTO": "08",
    "SETEMBRO": "09",
    "OUTUBRO": "10",
    "NOVEMBRO": "11",
    "DEZEMBRO": "12",
    }
    
    nome = NOME.get().upper().strip()
    rg = RG.get().upper().strip()
    cpf = CPF.get().upper().strip()
    mes_nasci = mes_nascimento.get()
    nascimento = f"{dia_nascimento.get()}/{meses.get(mes_nasci)}/{ano_nascimento.get()}"
    endereco = ENDERECO.get().upper().strip()
        
    try:
        # Nome do arquivo de credenciais
        filename = 'SFXC.json'

        # Escopos das APIs do Google Sheets e Drive
        scopes = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive",
        ]

        # Autenticar com a conta de serviço
        creds = ServiceAccountCredentials.from_json_keyfile_name(filename=filename, scopes=scopes)
        client = gspread.authorize(creds)

        # Acessar a planilha pelo nome e ID da pasta
        nome_planilha = "DIZIMISTAS"
        id_pasta = '1QhYNmM6p8BkMC9LAZ256nzZbY9Mbjyao'
        planilha = client.open(title=nome_planilha, folder_id=id_pasta).get_worksheet(0)
        
        # VERIFICA SE RG OU NOME JA TEM CADASTRO
        registros = planilha.get_all_records()
        
        if any(registro['RG'] == rg for registro in registros):
            messagebox.showwarning("SFXC - DIZIMISTAS", "Já existe um cadastro com este RG!!!")
            return
        elif any(registro['NOME'] == nome for registro in registros):
            messagebox.showwarning("SFXC - DIZIMISTAS", "Já existe um cadastro com este Nome!!!")
            return
        else:
            # Adiciona novo registro
            planilha.append_row([nome, rg, cpf, nascimento, endereco])
            messagebox.showinfo("SFXC - DIZIMISTAS", "CADASTRO REALIZADO COM SUCESSO!!!")

    except Exception as e:
        messagebox.showerror("Erro: ", str(e))

def excluir_cadastro():
    try:
        # Nome do arquivo de credenciais
        filename = 'SFXC.json'

        # Escopos das APIs do Google Sheets e Drive
        scopes = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive",
        ]

        # Autenticar com a conta de serviço
        creds = ServiceAccountCredentials.from_json_keyfile_name(filename=filename, scopes=scopes)
        client = gspread.authorize(creds)

        # Acessar a planilha pelo nome e ID da pasta
        nome_planilha = "DIZIMISTAS"
        id_pasta = '1QhYNmM6p8BkMC9LAZ256nzZbY9Mbjyao'
        planilha = client.open(title=nome_planilha, folder_id=id_pasta).get_worksheet(0)

        # VERIFICA SE RG OU NOME JA TEM CADASTRO
        registros = planilha.get_all_records()
        
        # Inicializar variável para encontrar linha
        resgistro_para_deletar = None

        rg = RG.get()

        for i, row in enumerate(registros, start=2):  # Começando da linha 2 (A2)
            rg_planilha = str(row['RG']).strip()
            if rg == rg_planilha:
                resgistro_para_deletar = i
                break
        
        if resgistro_para_deletar:
            # Se a linha for encontrada, vai exclui
            planilha.delete_rows(resgistro_para_deletar)
            messagebox.showinfo("SFXC - DIZIMISTAS", f"Cadastro com RG {rg} excluído com sucesso!")
        else:
            messagebox.showwarning("SFXC - DIZIMISTAS", "Cadastro não encontrado para Excluir!")
            return

    except Exception as e:
        # Exibe o erro detalhado
        messagebox.showerror("Erro:", str(e))
        print(f"Erro: {str(e)}")

def Lista_dizimistas():
    # Autenticação
    SCOPES =["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive",]
    SERVICE_ACCOUNT_FILE = 'SFXC.json'
    credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)

    # Refresh para garantir que o token é válido
    credentials.refresh(Request())

    # Acessar a planilha original
    BASE_URL = f'https://docs.google.com/spreadsheets/d/1nFjGsBn8Bn_UJe5yFHTMMq6HNe03EnTXqzzqXQPAG8c/export'
    
    # Configurações para exportação em PDF
    params = {
        'format': 'pdf',
        'size': 'A4',
        'portrait': 'true',
        'fitw': 'true', #Ajusta o conteúdo da planilha para a largura da página.
        'sheetnames': 'false', #Define se os nomes das abas devem ser incluídos no PDF. 
        'printtitle': 'false', # Especifica se o título deve ser impresso.
        'pagenumbers': 'false', #Define se os números das páginas devem ser incluídos.
        'gridlines': 'false', #Define se as linhas de grade devem ser mostradas.
        'fzr': 'false', # Define se as linhas devem ser fixadas.
    }

    # Faz a requisição
    response = requests.get(BASE_URL, params=params, headers={
        'Authorization': 'Bearer ' + credentials.token
    })

    # Salva o PDF
    downloads_folder = os.path.join(os.path.expanduser('~'), 'Desktop')
    pdf_file_path = os.path.join(downloads_folder, 'LISTA DE DIZIMISTAS.pdf')

    if response.status_code == 200:
        with open(pdf_file_path, 'wb') as f:
            f.write(response.content)
        # Abre o PDF no navegador
        webbrowser.open(os.path.abspath(pdf_file_path))
    else:
        messagebox.showerror("SFXC", f'ERRO AO CRIAR RELATORIO: {response.status_code}')

def atualizar_cadastro():
    try:
        # Nome do arquivo de credenciais
        filename = 'SFXC.json'

        # Escopos das APIs do Google Sheets e Drive
        scopes = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive",
        ]

        # Autenticar com a conta de serviço
        creds = ServiceAccountCredentials.from_json_keyfile_name(filename=filename, scopes=scopes)
        client = gspread.authorize(creds)

        # Acessar a planilha pelo nome e ID da pasta
        nome_planilha = "DIZIMISTAS"
        id_pasta = '1QhYNmM6p8BkMC9LAZ256nzZbY9Mbjyao'
        planilha = client.open(title=nome_planilha, folder_id=id_pasta).get_worksheet(0)

        meses = {
        "JANEIRO": "01",
        "FEVEREIRO": "02",
        "MARÇO": "03",
        "ABRIL": "04",
        "MAIO": "05",
        "JUNHO": "06",
        "JULHO": "07",
        "AGOSTO": "08",
        "SETEMBRO": "09",
        "OUTUBRO": "10",
        "NOVEMBRO": "11",
        "DEZEMBRO": "12",
        }
        
        nome = NOME.get().upper().strip()
        rg = RG.get().upper().strip()
        cpf = CPF.get().upper().strip()
        nascimento = f"{dia_nascimento.get()}/{meses.get(mes_nascimento.get())}/{ano_nascimento.get()}"
        endereco = ENDERECO.get().upper().strip()
        
        if mes_nascimento.get().strip() == '':
            nascimento = ''
        else:
            nascimento = f"{dia_nascimento.get()}/{meses.get(mes_nascimento.get())}/{ano_nascimento.get()}"

        # VERIFICA SE RG OU NOME JA TEM CADASTRO
        registros = planilha.get_all_records()
        
        # Inicializar variável para encontrar linha
        linha_para_atualizar = None

        # Verificar se já existe um cadastro com o RG
        for i, registro in enumerate(registros, start=2):  # Começa de 2 porque a linha 1 é o cabeçalho
            rg_planilha = str(registro['RG']).strip()  # Garantir que o RG da planilha não tenha espaços extras
            if rg == rg_planilha:  # Agora compara os RGs de maneira exata e sem espaços extras
                linha_para_atualizar = i
                break

        # Caso não tenha encontrado o RG, exibe mensagem de erro
        if linha_para_atualizar is None:
            messagebox.showwarning("SFXC - DIZIMISTAS", "Cadastro não encontrado para o RG!")
            return

        # Atualiza os dados na linha encontrada (linha_para_atualizar)
        # As colunas são indexadas a partir de 1 no Google Sheets
        planilha.update_cell(linha_para_atualizar, 1, nome)
        planilha.update_cell(linha_para_atualizar, 2, rg)
        planilha.update_cell(linha_para_atualizar, 3, cpf)
        planilha.update_cell(linha_para_atualizar, 4, nascimento)
        planilha.update_cell(linha_para_atualizar, 5, endereco)
        
        # Exibe a mensagem de sucesso
        messagebox.showinfo("SFXC - DIZIMISTAS", "Cadastro atualizado com sucesso!")

    except Exception as e:
        # Exibe o erro detalhado
        messagebox.showerror("Erro:", str(e))
        print(f"Erro: {str(e)}")

######################################################################################################
######################################## JANELA PRINCIPAL ############################################
######################################################################################################
DIZIMISTAS = Tk()

######################################### TAMANHO DA JANELA ###############################################
LARGURA = 650
ALTURA = 500

############################### POSICIONAMENTO DA JANELA (CENTRO DA TELA) #################################
LARGURA_SCREEN = DIZIMISTAS.winfo_screenwidth()
ALTURA_SCREEN = DIZIMISTAS.winfo_screenheight()
POSX = LARGURA_SCREEN/2 - LARGURA/2
POSY = ALTURA_SCREEN/2 - ALTURA/2
DIZIMISTAS.geometry(f'{LARGURA}x{ALTURA}+{int(POSX)}+{int(POSY)}')
DIZIMISTAS.resizable(False, False)
DIZIMISTAS.maxsize(LARGURA, ALTURA)

####################################### TITULO E ICONE DA JANELA ##########################################
DIZIMISTAS.title("SANTA FRANCISCA - DIZIMISTAS")

############################################### ICONE #####################################################
icon_path = resource_path("Cruz.ico")
DIZIMISTAS.iconbitmap(icon_path)

########################################### TEXTO TITULO ##################################################
Label(text='SANTA FRANCISCA XAVIER CABRINE', font=["Verdana", "15", "bold"], fg="BLUE").pack()
Label(text='').pack()
Label(text='DIZIMISTAS', font=["Verdana", "14", "bold"]).pack()
Label(text='').pack()

############################################### IMAGENS ###################################################
# CARREGAR IMAGEM E DEFINIR TAMANHO (LARGURA X ALTURA)
SFXC_IMG = Image.open(resource_path('SFXC.png')).resize((100, 150))
SFXC = ImageTk.PhotoImage(SFXC_IMG)
FRAME_IMG = LabelFrame(padx=5, pady=5)
FRAME_IMG.place(x=20,y=35)
IMG1 = Label(FRAME_IMG, image=SFXC)
IMG1.pack()


######################################################################################################
############################################### PESQUISAR ############################################
######################################################################################################
PESQUISAR = LabelFrame(padx=5, pady=5, text=' PESQUISAR ')
PESQUISAR.place(x=150, y=90)
##### NOME #####
Label(PESQUISAR, text='NOME OU RG: ').grid(row=0, column=1)
BUSCAR = tk.Entry(PESQUISAR, width=62)
BUSCAR.grid(row=0, column=2)
BUSCAR.bind("<Return>", lambda e: on_enter_key(e, Pesquisar))

######################################################################################################
####################################### FORMULARIO DE CADASRO ########################################
######################################################################################################
FORMULARIO = LabelFrame(padx=5, text=' FORMULARIO DE CADASTRO: ')
FORMULARIO.place(x=30, y=210)

##### NOME #####
NOME = LabelFrame(FORMULARIO, text=' NOME: ')
NOME.grid(row=0, column=0, padx=5, pady=5, sticky='nw')
NOME = tk.Entry(NOME, width=50)
NOME.pack(padx=5, pady=5)

##### RG #####
RG = LabelFrame(FORMULARIO, text=' RG: ')
RG.grid(row=0, column=1, padx=5, pady=5, sticky='nw')
RG = tk.Entry(RG, width=15)
RG.pack(padx=5, pady=5)

##### CPF #####
CPF = LabelFrame(FORMULARIO, text=' CPF: ')
CPF.grid(row=0, column=2, padx=5, pady=5, sticky='nw')
CPF = tk.Entry(CPF, width=15)
CPF.pack(padx=5, pady=5)

##### NASCIMENTO #####
NASCIMENTO = LabelFrame(FORMULARIO, text=' DATA DE NASCIMENTO:  ')
NASCIMENTO.grid(row=1, column=0, padx=5, pady=5, sticky='nw')

#Adicionar combobox Atualização.
dia_nascimento = StringVar()
DIA = ttk.Combobox(NASCIMENTO, width = 3, textvariable = dia_nascimento)
DIA['values'] = ('01','02','03','04','05','06','07','08','09','10','11','12','13','14','15','16','17','18','19','20','21','22','23','24','25','26','27','28','29','30','31')
DIA.grid(column=1, row=0, padx=(5,0), pady=4)

mes_nascimento = StringVar()
MES = ttk.Combobox(NASCIMENTO, width = 10, textvariable = mes_nascimento)
MES['values'] = ('JANEIRO','FEVEREIRO','MARÇO','ABRIL','MAIO','JUNHO','JULHO','AGOSTO','SETEMBRO','OUTUBRO','NOVEMBRO','DEZEMBRO')
MES.grid(column=2, row=0, pady=4)

ano_atual = datetime.now().year
ano_nascimento = StringVar()
ANOS = list(range(1960, ano_atual + 1))
ANO = ttk.Combobox(NASCIMENTO, width = 4, textvariable = ano_nascimento)
ANO['values'] = ANOS
ANO.grid(column=3, row=0, padx=(0,5), pady=4)

##### ENDEREÇO #####
ENDERECO = LabelFrame(FORMULARIO, text=' ENDEREÇO: ')
ENDERECO.grid(row=2, column=0, padx=5, pady=(5,20), sticky='nw', columnspan=3)
ENDERECO = tk.Entry(ENDERECO, width=50)
ENDERECO.pack(padx=5, pady=5)

######################################################################################################
############################################### BOTOES ###############################################
######################################################################################################
BOTOES = LabelFrame(bd=0)
BOTOES.place(x=25, y=450)

################################### COR FUNDO DOS BOTOES #############################################
#### Quando o mouse sair de cima do botãp mudar para a cor padrão ####
def on_leave(e):
    e.widget.config(bg='SystemButtonFace')

#### Quando teclar enter vai executar o que estiver em foco
def on_enter_key(e, action):
    action()

############ BT PESQUISAR ###########
def on_enter_pesquisar(e):
    e.widget.config(bg='lightblue')

BT_PESQUISAR = tk.Button(text="PESQUISAR", font=['Arial','10', 'bold'], command=Pesquisar, bg='SystemButtonFace')
BT_PESQUISAR.place(y=150, x=250, width=200, height=30)
BT_PESQUISAR.bind("<Enter>", on_enter_pesquisar)
BT_PESQUISAR.bind("<Leave>", on_leave)
BT_PESQUISAR.bind("<Return>", lambda e: on_enter_key(e, Pesquisar))

############ BT CADASTRAR ###########
def on_enter_cadastrar(e):
    e.widget.config(bg='lightgreen')

BT_CADASTRAR = tk.Button(BOTOES, text="CADASTRAR", font=['Arial','10', 'bold'], command=cadastrar_pessoa, bg='SystemButtonFace', width=15)
BT_CADASTRAR.grid(row=0, column=0, padx=5)
BT_CADASTRAR.bind("<Enter>", on_enter_cadastrar)
BT_CADASTRAR.bind("<Leave>", on_leave)
BT_CADASTRAR.bind("<Return>", lambda e: on_enter_key(e, cadastrar_pessoa))

############ BT ATUALIZAR ###########
def on_enter_atualizar(e):
    e.widget.config(bg='lightyellow')

BT_ATUALIZAR = tk.Button(BOTOES, text="ATUALIZAR", font=['Arial','10', 'bold'], command=atualizar_cadastro, bg='SystemButtonFace', width=15)
BT_ATUALIZAR.grid(row=0, column=1, padx=5)
BT_ATUALIZAR.bind("<Enter>", on_enter_atualizar)
BT_ATUALIZAR.bind("<Leave>", on_leave)
BT_ATUALIZAR.bind("<Return>", lambda e: on_enter_key(e, atualizar_cadastro))

############ BT EXCLUIR ###########
def on_enter_fechar(e):
    e.widget.config(bg='#FF0800')
    #e.widget.config(bg='#E52033')

BT_EXCLUIR = tk.Button(BOTOES, text="EXCLUIR", font=['Arial','10', 'bold'], command=excluir_cadastro, bg='SystemButtonFace', width=15)
BT_EXCLUIR.grid(row=0, column=2, padx=5)
BT_EXCLUIR.bind("<Enter>", on_enter_fechar)
BT_EXCLUIR.bind("<Leave>", on_leave)
BT_EXCLUIR.bind("<Return>", lambda e: on_enter_key(e, excluir_cadastro))

############ BT CRIAR RELATORIO ###########
def on_enter_pesquisar(e):
    e.widget.config(bg='lightblue')

BT_IMP_CRISMA = tk.Button(BOTOES, text="LISTA DE DIZIMISTAS", font=['Arial','10', 'bold'], command=Lista_dizimistas, bg='SystemButtonFace', width=20)
BT_IMP_CRISMA.grid(row=0, column=3, padx=5)
BT_IMP_CRISMA.bind("<Enter>", on_enter_pesquisar)
BT_IMP_CRISMA.bind("<Leave>", on_leave)
BT_IMP_CRISMA.bind("<Return>", lambda e: on_enter_key(e, Lista_dizimistas))

######################################################################################################
######################################## FOCO ENTRY E BOTOES #########################################
######################################################################################################
# Vincular o evento de tecla Enter a cada entrada
inputs = [NOME, RG, CPF, DIA, MES, ANO, ENDERECO, BT_CADASTRAR]

for widget in inputs:
    widget.bind("<Return>", enter_pressed)


DIZIMISTAS.mainloop()