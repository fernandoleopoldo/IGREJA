############################################################
#################### FINALIZADO OK ####################
############################################################

import os, sys, gspread, webbrowser, requests
import tkinter as tk
from tkinter import *
from PIL import Image, ImageTk
from tkinter import messagebox
from google.oauth2 import service_account
from google.auth.transport.requests import Request

def resource_path(relative_path):
    ### Obtém o caminho absoluto para um recurso, levando em conta se estamos em um executável
    try:
        # PyInstaller cria um atributo especial para o caminho do executável
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

def filtrar():
    # Autenticação
    SCOPES =["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive",]
    SERVICE_ACCOUNT_FILE = 'SFXC.json'
    credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    client = gspread.authorize(credentials)

    # Acessar a planilha original
    SPREADSHEET_ID = '12FvyFszQBQ_jFXceLLFRi5kt74XVHI-wGOxpQmUQuA0'
    original_sheet = client.open_by_key(SPREADSHEET_ID).sheet1

    # Cria uma nova planilha
    new_sheet = client.create('Planilha Filtrada')
    new_worksheet = new_sheet.get_worksheet(0)

    #A - NOME  /  #B - RG  /  #C - CPF  /  #D - NASCIMENTO  /  #E - NOME DA MAE  /  #F - NOME DO PAI  /  #G - 1 EUCARISTIA  /  #H - TURMA
    #I - HORARIO  /  #J - PADRINHO/MADRINHA  /  #K - LOCALIZACAO DOS DOCS  /  #L - DOC RG  /  #M - DOC CPF  /  #N - DOC CERTIDAO DE NASCIMENTO
    #O - DOC CERTIDAO DE BATISMO  /  #P - DOC CRISMA PADRINHO / MADRINHA

    LISTA_COLUNAS_FILTRADAS = []
    
    for coluna in [COLUNA_NOME, COLUNA_RG, COLUNA_CPF, COLUNA_NASCIMENTO, COLUNA_NOME_MAE, COLUNA_NOME_PAI, COLUNA_EUCARISTIA, COLUNA_TURMA, COLUNA_HORARIO, COLUNA_PADRINHO, 
                   COLUNA_LOCALIZACAO_DOS_DOCS, COLUNA_DOC_RG, COLUNA_DOC_CPF, COLUNA_DOC_CERT_NASCIMENTO, COLUNA_DOC_CERT_BATISMO, COLUNA_DOC_CRISMA_PADRINHO]:
        valor = coluna.get()
        #if valor != "" or " ":
        if valor.strip() != "":
            LISTA_COLUNAS_FILTRADAS.append(valor)
    
    if len(LISTA_COLUNAS_FILTRADAS) == 0:
        LISTA_COLUNAS_FILTRADAS = ['A', 'D', 'G', 'H', 'I']

    # Copia colunas específicas (por exemplo, A, B, C e H) e aplica o filtro
    columns_to_copy = LISTA_COLUNAS_FILTRADAS
    data = original_sheet.get_all_records()  # Obtém todos os registros da planilha

    # Define o filtro para a coluna "Turma"
    TURMA_FILTRO = FILTRO_TURMA.get()  # Substitua pelo nome da turma que deseja filtrar

    # Filtra os dados pela coluna "Turma", se um filtro estiver definido
    if TURMA_FILTRO != " ":
        filtered_data = [row for row in data if row.get('TURMA') == TURMA_FILTRO]
    else:
        # Se não houver filtro, use todos os dados
        filtered_data = data
    

    column_mapping = {
    'A': 'NOME',
    'B': 'RG',
    'C': 'CPF',
    'D': 'NASCIMENTO',
    'E': 'NOME DA MAE',
    'F': 'NOME DO PAI',
    'G': '1 EUCARISTIA',
    'H': 'TURMA',
    'I': 'HORARIO',
    'J': 'PADRINHO/MADRINHA',
    'K': 'LOCALIZACAO DOS DOCS',
    'L': 'DOC RG',
    'M': 'DOC CPF',
    'N': 'DOC CERTIDAO DE NASCIMENTO',
    'O': 'DOC CERTIDAO DE BATISMO',
    'P': 'DOC CRISMA PADRINHO / MADRINHA'
    }

    if filtered_data:
        for col in columns_to_copy:
            column_name = column_mapping[col]  # Mapeia a letra para o nome da coluna
            col_data = [row[column_name] for row in filtered_data]  # Pega os dados filtrados
            new_worksheet.update(values=[[header] for header in col_data], range_name=col + '1')

    # URL da nova planilha
    NEW_SPREADSHEET_ID = new_sheet.id
    BASE_URL = f'https://docs.google.com/spreadsheets/d/{NEW_SPREADSHEET_ID}/export'

    if ret_pais.get() == " ":
        messagebox.showinfo("SFXC", f'SELECIONE UM FORMATO (RETRATO OU PAISAGEM)!')
        return
    else:
        retrato_paisagem = ret_pais.get()

    # Configurações para exportação em PDF
    params = {
        'format': 'pdf',
        'size': 'A4',
        'portrait': retrato_paisagem,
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
    # Especifica o diretório onde você deseja salvar o PDF
    downloads_folder = os.path.join(os.path.expanduser('~'), 'Downloads')
    pdf_file_path = os.path.join(downloads_folder, 'RELATORIO_TABELA_FILTRADA.pdf')

    if response.status_code == 200:
        with open(pdf_file_path, 'wb') as f:
            f.write(response.content)
        # Abre o PDF no navegador
        webbrowser.open(os.path.abspath(pdf_file_path))
    else:
        messagebox.showerror("SFXC", f'ERRO AO CRIAR RELATORIO: {response.status_code}')

    # Deleta a nova planilha após a exportação
    client.del_spreadsheet(NEW_SPREADSHEET_ID)

    # Abre o PDF no navegador
    webbrowser.open(os.path.abspath(pdf_file_path))

def Tudo():
    # Autenticação
    SCOPES =["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive",]
    SERVICE_ACCOUNT_FILE = 'SFXC.json'
    credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)

    # Refresh para garantir que o token é válido
    credentials.refresh(Request())

    if ret_pais.get() == " ":
        messagebox.showinfo("SFXC", f'SELECIONE UM FORMATO (RETRATO OU PAISAGEM)!')
        return
    else:
        retrato_paisagem = ret_pais.get()

    retrato_paisagem = ret_pais.get()

    # Acessar a planilha original
    BASE_URL = f'https://docs.google.com/spreadsheets/d/12FvyFszQBQ_jFXceLLFRi5kt74XVHI-wGOxpQmUQuA0/export'
    
    # Configurações para exportação em PDF
    params = {
        'format': 'pdf',
        'size': 'A4',
        'portrait': retrato_paisagem,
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
    pdf_file_path = os.path.join(downloads_folder, 'RELATORIO_TABELA_COMPLETA.pdf')

    if response.status_code == 200:
        with open(pdf_file_path, 'wb') as f:
            f.write(response.content)
        # Abre o PDF no navegador
        webbrowser.open(os.path.abspath(pdf_file_path))
    else:
        messagebox.showerror("SFXC", f'ERRO AO CRIAR RELATORIO: {response.status_code}')

def executar():
    global g_tudo

    if g_tudo.get() == "True":
        Tudo()
    else:
        filtrar()

######################################################################################################
######################################## JANELA PRINCIPAL ############################################
######################################################################################################

TABELAFILTRADA = tk.Tk()

######################################### TAMANHO DA JANELA ###############################################
LARGURA = 800
ALTURA = 600

############################### POSICIONAMENTO DA JANELA (CENTRO DA TELA) #################################
LARGURA_SCREEN = TABELAFILTRADA.winfo_screenwidth()
ALTURA_SCREEN = TABELAFILTRADA.winfo_screenheight()
POSX = LARGURA_SCREEN/2 - LARGURA/2
POSY = ALTURA_SCREEN/2 - ALTURA/2
TABELAFILTRADA.geometry(f'{LARGURA}x{ALTURA}+{int(POSX)}+{int(POSY)}')
TABELAFILTRADA.resizable(False, False)
TABELAFILTRADA.maxsize(LARGURA, ALTURA)

####################################### TITULO E ICONE DA JANELA ##########################################
TABELAFILTRADA.title("TABELA FILTRADA")

############################################### ICONE #####################################################
icon_path = resource_path("Cruz.ico")
TABELAFILTRADA.iconbitmap(icon_path)

########################################### TEXTO TITULO ##################################################
Label(text='PARÓQUIA NOSSA SENHORA DE FÁTIMA', font=["Verdana", "15", "bold"], fg="BLUE").pack()
Label(text='').pack()
Label(text='TABELA FILTRADA', font=["Verdana", "14", "bold"]).pack()
Label(text='').pack()

############################################### IMAGENS ###################################################
# CARREGAR IMAGEM E DEFINIR TAMANHO (LARGURA X ALTURA)
IGREJA_IMG = Image.open(resource_path('NSDF.png')).resize((100, 150))
IGREJA = ImageTk.PhotoImage(IGREJA_IMG)
FRAME_IMG = LabelFrame(padx=5, pady=5)
FRAME_IMG.place(x=20,y=30)
IMG1 = Label(FRAME_IMG, image=IGREJA)
IMG1.pack()

TABELA_PNG = Image.open(resource_path('Tabela.png')).resize((150, 100))
TABELA = ImageTk.PhotoImage(TABELA_PNG)
TABELA_IMG = Label(image=TABELA)
TABELA_IMG.place(x='320', y='80')

######################################################################################################
####################################### FORMULARIO DE CONFIG #########################################
######################################################################################################
CONFIG = LabelFrame(padx=5, text='CONFIGURAÇÃO:')
CONFIG.place(x=20, y=210)

##### TUDO OU FILTRAR #####
g_tudo = StringVar(value=" ")
FILTRAR_TUDO = LabelFrame(CONFIG, text='TODA A PLANILHA:')
FILTRAR_TUDO.grid(row=0, column=0, padx=5, pady=5, sticky='nw')
SIM = Radiobutton(FILTRAR_TUDO, text='SIM', font=['Arial', '8'], variable=g_tudo, value="True")
SIM.grid(row=0, column=0, padx=(0,10))
NAO = Radiobutton(FILTRAR_TUDO, text="NAO", font=['Arial', '8'], variable=g_tudo, value="False")
NAO.grid(row=0, column=1)

##### RETRATO OU PAISAGEM #####
ret_pais = StringVar(value=" ")
RET_PAISAG = LabelFrame(CONFIG, text='RETRATO OU PAISAGEM:')
RET_PAISAG.grid(row=0, column=1, padx=5, pady=5, sticky='nw')
RETRATO = Radiobutton(RET_PAISAG, text='RETRATO', font=['Arial', '8'], variable=ret_pais, value="true")
RETRATO.grid(row=0, column=0, padx=(0,5))
PAISAGEM = Radiobutton(RET_PAISAG, text="PAISAGEM", font=['Arial', '8'], variable=ret_pais, value="false")
PAISAGEM.grid(row=0, column=1)

##### TURMA #####
TURMA = LabelFrame(CONFIG, text='TURMA:')
TURMA.grid(row=0, column=2, padx=5, pady=5, sticky='nw')

FILTRO_TURMA = StringVar(value=" ")
INFANTIL = Radiobutton(TURMA, text='INFANTIL', font=['Arial', '8'], variable=FILTRO_TURMA, value="INFANTIL")
INFANTIL.grid(row=0, column=0, padx=(0,5))

JOVEN = Radiobutton(TURMA, text="JOVEM", font=['Arial', '8'], variable=FILTRO_TURMA, value="JOVEM")
JOVEN.grid(row=0, column=1, padx=(0,5))

ADULTO = Radiobutton(TURMA, text="ADULTO", font=['Arial', '8'] , variable=FILTRO_TURMA, value="ADULTO")
ADULTO.grid(row=0, column=2, padx=(0,5))

##### HORARIO #####
HORARIO = LabelFrame(CONFIG, text='HORÁRIO:')
HORARIO.grid(row=0, column=3, padx=5, pady=5, sticky='nw')

FILTRO_HORARIO = StringVar(value=" ")
MANHA = Radiobutton(HORARIO, text="MANHÃ", font=['Arial', '8'], variable=FILTRO_HORARIO, value="MANHA")
MANHA.grid(row=0, column=0, padx=(0,5))

TARDE = Radiobutton(HORARIO, text="TARDE", font=['Arial', '8'], variable=FILTRO_HORARIO, value="TARDE")
TARDE.grid(row=0, column=1, padx=(0,5))

NOITE = Radiobutton(HORARIO, text="NOITE", font=['Arial', '8'], variable=FILTRO_HORARIO, value="NOITE")
NOITE.grid(row=0, column=2, padx=(0,5))

##### COLUNAS #####
COLUNAS = LabelFrame(CONFIG, text='COLUNAS:')
COLUNAS.grid(row=2, column=0, padx=5, pady=5, sticky='nw', columnspan=4)

COLUNA_NOME = StringVar(value="")
NOME = Checkbutton(COLUNAS, text="NOME", variable=COLUNA_NOME, onvalue="A", offvalue="")
NOME.grid(row=0, column=0, padx=(0,10), sticky='nw')

COLUNA_RG = StringVar(value="")
RG = Checkbutton(COLUNAS, text="RG", variable=COLUNA_RG, onvalue="B", offvalue="")
RG.grid(row=0, column=1, padx=(0,10), sticky='nw')

COLUNA_CPF = StringVar(value="")
CPF = Checkbutton(COLUNAS, text="CPF", variable=COLUNA_CPF, onvalue="C", offvalue="")
CPF.grid(row=0, column=2, padx=(0,10), sticky='nw')

COLUNA_NASCIMENTO = StringVar(value="")
NASCIMENTO = Checkbutton(COLUNAS, text="DT NASCIMENTO", variable=COLUNA_NASCIMENTO, onvalue="D", offvalue="")
NASCIMENTO.grid(row=0, column=3, padx=(0,10), sticky='nw')

COLUNA_NOME_MAE = StringVar(value="")
NOME_MAE = Checkbutton(COLUNAS, text="NOME MAE", variable=COLUNA_NOME_MAE, onvalue="E", offvalue="")
NOME_MAE.grid(row=1, column=0, padx=(0,10), sticky='nw')

COLUNA_NOME_PAI = StringVar(value="")
NOME_PAI = Checkbutton(COLUNAS, text="NOME PAI", variable=COLUNA_NOME_PAI, onvalue="F", offvalue="")
NOME_PAI.grid(row=1, column=1, padx=(0,10), sticky='nw')

COLUNA_EUCARISTIA = StringVar(value="")
EUCARISTIA = Checkbutton(COLUNAS, text="1ª EUCARISTIA", variable=COLUNA_EUCARISTIA, onvalue="G", offvalue="")
EUCARISTIA.grid(row=1, column=2, padx=(0,10), sticky='nw')

COLUNA_PADRINHO = StringVar(value="")
PADRINHO = Checkbutton(COLUNAS, text="NOME PADRINHO/MADRINHA", variable=COLUNA_PADRINHO, onvalue="J", offvalue="")
PADRINHO.grid(row=1, column=3, padx=(0,10), sticky='nw')

COLUNA_TURMA = StringVar(value="")
C_TURMA = Checkbutton(COLUNAS, text="TURMA", variable=COLUNA_TURMA, onvalue="H", offvalue="")
C_TURMA.grid(row=2, column=0, padx=(0,10), sticky='nw')

COLUNA_HORARIO = StringVar(value="")
C_HORARIO = Checkbutton(COLUNAS, text="HORÁRIO", variable=COLUNA_HORARIO, onvalue="I", offvalue="")
C_HORARIO.grid(row=2, column=1, padx=(0,10), sticky='nw')

COLUNA_LOCALIZACAO_DOS_DOCS = StringVar(value="")
LOCAL_DOCS = Checkbutton(COLUNAS, text="LOCAL DOS DOCS", variable=COLUNA_LOCALIZACAO_DOS_DOCS, onvalue="K", offvalue="")
LOCAL_DOCS.grid(row=3, column=0, padx=(0,10), sticky='nw')

COLUNA_DOC_CRISMA_PADRINHO = StringVar(value="")
DOC_CRISMA_PADRINHO = Checkbutton(COLUNAS, text="DOC CRISMA PADRINHO/MADRINHA", variable=COLUNA_DOC_CRISMA_PADRINHO, onvalue="P", offvalue="")
DOC_CRISMA_PADRINHO.grid(row=3, column=1, padx=(0,10), sticky='nw')

COLUNA_DOC_RG = StringVar(value="")
DOC_RG = Checkbutton(COLUNAS, text="DOC RG", variable=COLUNA_DOC_RG, onvalue="L", offvalue="")
DOC_RG.grid(row=4, column=0, padx=(0,10), sticky='nw')

COLUNA_DOC_CPF = StringVar(value="")
DOC_CPF = Checkbutton(COLUNAS, text="DOC CPF", variable=COLUNA_DOC_CPF, onvalue="M", offvalue="")
DOC_CPF.grid(row=4, column=1, padx=(0,10), sticky='nw')

COLUNA_DOC_CERT_NASCIMENTO = StringVar(value="")
DOC_CERT_NASC = Checkbutton(COLUNAS, text="DOC CERT. DE NASC.", variable=COLUNA_DOC_CERT_NASCIMENTO, onvalue="N", offvalue="")
DOC_CERT_NASC.grid(row=4, column=2, padx=(0,10), sticky='nw')

COLUNA_DOC_CERT_BATISMO = StringVar(value="")
DOC_CERT_BATISMO = Checkbutton(COLUNAS, text="DOC CERT. BATISMO", variable=COLUNA_DOC_CERT_BATISMO, onvalue="O", offvalue="")
DOC_CERT_BATISMO.grid(row=4, column=3, padx=(0,10), sticky='nw')

######################################################################################################
############################################### BOTOES ###############################################
######################################################################################################

################################### COR FUNDO DOS BOTOES #############################################
#### Quando o mouse sair de cima do botãp mudar para a cor padrão ####
def on_leave(e):
    e.widget.config(bg='SystemButtonFace')

############ BT CADASTRAR ###########
def on_enter_cadastrar(e):
    e.widget.config(bg='lightgreen')

BT_CADASTRAR = tk.Button(text="CRIAR TABELA", font=['Arial','11', 'bold'], command=executar, bg='SystemButtonFace')
BT_CADASTRAR.place(y=550, x=70, width=220, height=35)
BT_CADASTRAR.bind("<Enter>", on_enter_cadastrar)
BT_CADASTRAR.bind("<Leave>", on_leave)

############ BT FECHAR ###########
def on_enter_fechar(e):
    e.widget.config(bg='#E52033')

BT_FECHAR = tk.Button(text="FECHAR", font=['Arial','11', 'bold'], command=quit, bg='SystemButtonFace')
BT_FECHAR.place(y=550, x=550, width=220, height=35)
BT_FECHAR.bind("<Enter>", on_enter_fechar)
BT_FECHAR.bind("<Leave>", on_leave)


TABELAFILTRADA.mainloop()