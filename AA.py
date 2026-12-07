import os, sys, gspread, webbrowser, locale, requests, subprocess
import tkinter as tk
from tkinter import *
from PIL import Image, ImageTk
from tkinter import messagebox
from oauth2client.service_account import ServiceAccountCredentials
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

def tabela_filtrada_pdf():
    CRISMA_SFXC = resource_path('TABELA FILTRADA.py')
    subprocess.Popen(['python', f'{CRISMA_SFXC}'])

def Pesquisar():
    pesquisa = BUSCAR.get().upper().strip()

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
        nome_planilha = "CRISMA"
        id_pasta = '1JviEQPu_I0-4jE6gGMFMWgoSX82jOIl4'
        planilha = client.open(title=nome_planilha, folder_id=id_pasta).get_worksheet(0)
        
        # VERIFICA SE RG OU NOME JA TEM CADASTRO
        registros = planilha.get_all_records()

        # Verifica se ha mais de um registro
        if not isinstance(registros, list):
            messagebox.showerror("SFXC - CRISMA", "DESCULPE!\n\nHOUVE ALGUM ERRO NA PESQUISA.\nTENTE NOVAMENTE...")
            return
        
        if pesquisa == '':
            messagebox.showwarning("SFXC - CRISMA", "INFORME O RG OU NOME!!!")
            return

        resultados = [registro for registro in registros if isinstance(registro, dict) and (pesquisa in str(registro.get('RG', '')) or pesquisa in registro.get('NOME', ''))]
        
        if not resultados:  # Se a lista de resultados estiver vazia
            messagebox.showinfo("SFXC - CRISMA", "NENHUM REGISTRO ENCONTRADO COM OS DADOS INFORMADOS!!!")
            return
        
        if len(resultados) > 1:  # Se houver mais de um registro
            messagebox.showinfo("SFXC - CRISMA", "AH MAIS DE UMA PESSOA REGISTRADA COM O MESMO NOME!!!\n\nINFORME O RG, PARA UMA MELHOR PESQUISA.")
            return
        
        # Limpa os campos Entry
        NOME.delete(0, tk.END)
        RG.delete(0, tk.END)
        CPF.delete(0, tk.END)
        NASCIMENTO.delete(0, tk.END)
        NOME_MAE.delete(0, tk.END)
        NOME_PAI.delete(0, tk.END)
        #EUCARISTIA
        #TURMA
        #HOARIO
        #PADRINHO / MADRINHA
        #LOCAL DOS DOCS
        #DOCUMENTACAO:
            #DOC RG
            #DOC CPF
            #DOC CERTIDAO DE NASCIMENTO
            #DOC CERTIDAO DE BATISMO
            #DOC CRISMA PADRINHO / MADRINHA

        # Insere os resultados nos campos Entry
        for row in resultados:
            NOME.insert(0, row['NOME'])
            RG.insert(0, row['RG'])
            CPF.insert(0, row['CPF'])
            NASCIMENTO.insert(0, row['NASCIMENTO'])
            NOME_MAE.insert(0, row['NOME DA MAE'])
            NOME_PAI.insert(0, row['NOME DO PAI'])
            #EUCARISTIA
            #TURMA
            #HOARIO
            #DOCUMENTACAO

    except Exception as e:
        messagebox.showerror("Erro: ", str(e))

def verificar_documento(doc):
    return "OK" if doc else "PENDENTE"

def cadastrar_pessoa():
    nome = NOME.get()
    rg = RG.get()
    cpf = CPF.get()
    nascimento = NASCIMENTO.get()
    nome_mae = NOME_MAE.get()
    nome_pai = NOME_PAI.get()
    eucaristia = g_1Eucaristia.get()
    turma = g_TURMA.get()
    horario = g_Horario.get()
    localizacao_docs = LOCALIZACAO.get()
    #PADRINHO / MADRINHA = PAD_MAD.get()
    #DOCUMENTACAO
    rg_doc = verificar_documento(RG_DOC_VF.get())
    cpf_doc = verificar_documento(CPF_DOC_VF.get())
    certidao_nasc_doc = verificar_documento(CERTIDAO_NASC_DOC_VF.get())
    batismo_doc = verificar_documento(BATISMO_DOC_VF.get())
    crisma_padrinho_madrinha = ''#verificar_documento(PAD_MAD_DOC_VF.get())

    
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
        nome_planilha = "CRISMA"
        id_pasta = '1JviEQPu_I0-4jE6gGMFMWgoSX82jOIl4'
        planilha = client.open(title=nome_planilha, folder_id=id_pasta).get_worksheet(0)
        
        # VERIFICA SE RG OU NOME JA TEM CADASTRO
        registros = planilha.get_all_records()
        
        if any(registro['RG'] == rg for registro in registros):
            messagebox.showwarning("SFXC - CRISMA", "Já existe um cadastro com este RG!!!")
            return
        elif any(registro['NOME'] == nome for registro in registros):
            messagebox.showwarning("SFXC - CRISMA", "Já existe um cadastro com este Nome!!!")
            return
        else:
            # Adiciona novo registro
            planilha.append_row([nome, rg, cpf, nascimento, nome_mae, nome_pai, eucaristia, turma, horario, crisma_padrinho_madrinha, localizacao_docs, rg_doc, cpf_doc, certidao_nasc_doc, batismo_doc])
            messagebox.showinfo("SFXC - CRISMA", "CADASTRO REALIZADO COM SUCESSO!!!")

    except Exception as e:
        messagebox.showerror("Erro: ", str(e))

def enter_pressed(event):
    actions = {NOME:RG, RG:CPF, CPF:BT_CADASTRAR}

    action = actions.get(event.widget)
    if action:
        action.focus_set()  # Move o foco

def copiar_doc_crisma():
    global g_copia    

    # Configurações
    SCOPES = ['https://www.googleapis.com/auth/drive']
    SERVICE_ACCOUNT_FILE = 'SFXC.json'
    DOCUMENT_ID = '1X4gpJ0zphWC0p6bgFQyjYy5ZGGP25Lb1S5b84cNv_fA'
    PASTA_CRISMA_CERTIDOES = '1K6PKYWpp34qaIpSv3HwDStEFUhJy4ymQ'
    NOVO_NOME = f'CRISMA - {NOME.get()}'

    # Autenticação
    credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    service = build('drive', 'v3', credentials=credentials)

    query = f"name='{NOVO_NOME}' and '{PASTA_CRISMA_CERTIDOES}' in parents"
    results = service.files().list(q=query, fields="files(id)").execute()
    arquivos_existentes = results.get('files', [])
    # Se existir, exclui o arquivo

    for arquivo in arquivos_existentes:
        service.files().delete(fileId=arquivo['id']).execute()

    # Define os metadados da cópia
    file_metadata = {
        'name': NOVO_NOME,
        'mimeType': 'application/vnd.google-apps.document',  # Tipo para Google Docs
        'parents': [PASTA_CRISMA_CERTIDOES]  # Define a pasta de destino
    }

    # Faz a cópia do documento
    g_copia = service.files().copy(fileId=DOCUMENT_ID, body=file_metadata).execute()

def imprimir_crisma():
    global g_copia
    
    MESAGENS.config(text="CRIANDO DOCUMENTO AGUARDE...")
    
    copiar_doc_crisma()

    # Autenticação
    file_cred_json = 'SFXC.json'
    scopes = ['https://www.googleapis.com/auth/documents', 'https://www.googleapis.com/auth/drive']
    credentials = service_account.Credentials.from_service_account_file(file_cred_json, scopes=scopes)
    service = build('docs', 'v1', credentials=credentials)

    DOCUMENT_ID_NEW = f'{g_copia["id"]}'

    CHAVE_PAROQUIA =  'Santa Francisca Xavier Cabrini' # (PADRE MARCELO) Santuário Theotokos - Mãe de Deus
    CHAVE_LOCAL = 'Rua Eurídice de Caccine, 286 - Vila Santa Francisca' # Av. Interlagos, 3823 - Jardim Umuarama
    CHAVE_CELEBRANTE = 'Pe Vinicius Henrique Maciel' # Bispo Don Fernando
    CHAVE_NOME = NOME.get()
    CHAVE_NASCIMENTO = NASCIMENTO.get()
    CHAVE_PAI = NOME_PAI.get()
    CHAVE_MAE = NOME_MAE.get()
    CHAVE_PADRINHO = 'PADRINHO ESCOLHIDO'
    CHAVE_DATA = '10/10/2024'
    CHAVE_LIVRO = 'A'
    CHAVE_FOLHA = '10'
    CHAVE_NUMERO = '1'

    palavras_para_modificar = {'CHAVE_DATA': f'{CHAVE_DATA}', 'CHAVE_LOCAL': f'{CHAVE_LOCAL}', 'CHAVE_CELEBRANTE': f'{CHAVE_CELEBRANTE}', 'CHAVE_PAROQUIA': f'{CHAVE_PAROQUIA}',
                               'CHAVE_NOME': f'{CHAVE_NOME}', 'CHAVE_NASCIMENTO': f'{CHAVE_NASCIMENTO}', 'CHAVE_PAI': f'{CHAVE_PAI}', 'CHAVE_MAE': f'{CHAVE_MAE}', 
                               'CHAVE_PADRINHO': f'{CHAVE_PADRINHO}', 'CHAVE_LIVRO': f'{CHAVE_LIVRO}', 'CHAVE_FOLHA': f'{CHAVE_FOLHA}', 'CHAVE_NUMERO': f'{CHAVE_NUMERO}',
                               'CHAVE_DAT_ATUAL': F'{DATA}', 'CHAVE_DIA': F'{DIA}', 'CHAVE_MES': F'{MES}', 'CHAVE_ANO': F'{ANO}'}

    document = service.documents().get(documentId=DOCUMENT_ID_NEW).execute()
    content = document.get('body').get('content')

    # Prepara as requisições para substituir palavras
    requests = []
    
    for element in content:
        if 'paragraph' in element:
            for text_run in element['paragraph'].get('elements', []):
                if 'textRun' in text_run:
                    text_content = text_run['textRun']['content']
                    for palavra_antiga, nova_palavra in palavras_para_modificar.items():
                        if palavra_antiga in text_content:
                            requests.append({
                                'replaceAllText': {
                                    'containsText': {
                                        'text': palavra_antiga,
                                        'matchCase': True
                                    },
                                    'replaceText': nova_palavra
                                }
                            })

    # Envia as requisições para modificar o documento
    if requests:
        service.documents().batchUpdate(documentId=DOCUMENT_ID_NEW, body={'requests': requests}).execute()
        
        # Abre o documento modificado no navegador
        url = f'https://docs.google.com/document/d/{DOCUMENT_ID_NEW}/edit'
        webbrowser.open(url)

    MESAGENS.config(text="")

######################################################################################################
######################################## JANELA PRINCIPAL ############################################
######################################################################################################
AA = Tk()

######################################### TAMANHO DA JANELA ###############################################
LARGURA = 800
ALTURA = 600

############################### POSICIONAMENTO DA JANELA (CENTRO DA TELA) #################################
LARGURA_SCREEN = AA.winfo_screenwidth()
ALTURA_SCREEN = AA.winfo_screenheight()
POSX = LARGURA_SCREEN/2 - LARGURA/2
POSY = ALTURA_SCREEN/2 - ALTURA/2
AA.geometry(f'{LARGURA}x{ALTURA}+{int(POSX)}+{int(POSY)}')
AA.resizable(False, False)
AA.maxsize(LARGURA, ALTURA)

####################################### TITULO E ICONE DA JANELA ##########################################
AA.title("SANTA FRANCISCA - CRISMA")

############################################### ICONE #####################################################
icon_path = resource_path("Cruz.ico")
AA.iconbitmap(icon_path)

########################################### TEXTO TITULO ##################################################
Label(text='SANTA FRANCISCA XAVIER CABRINE', font=["Verdana", "15", "bold"], fg="BLUE").pack()
Label(text='').pack()
Label(text='ALCOÓLICOS ANONIMOS', font=["Verdana", "14", "bold"]).pack()
Label(text='').pack()

############################################### IMAGENS ###################################################
# CARREGAR IMAGEM E DEFINIR TAMANHO (LARGURA X ALTURA)
SFXC_IMG = Image.open(resource_path('SFXC.png')).resize((100, 150))
SFXC = ImageTk.PhotoImage(SFXC_IMG)
FRAME_IMG = LabelFrame(padx=5, pady=5)
FRAME_IMG.place(x=20,y=30)
IMG1 = Label(FRAME_IMG, image=SFXC)
IMG1.pack()


######################################################################################################
############################################### PESQUISAR ############################################
######################################################################################################
PESQUISAR = LabelFrame(padx=5, pady=5, text='PESQUISAR')
PESQUISAR.place(x=150, y=90)
##### NOME #####
Label(PESQUISAR, text='NOME OU RG:').grid(row=0, column=1)
BUSCAR = tk.Entry(PESQUISAR, width=50)
BUSCAR.grid(row=0, column=2)

######################################################################################################
####################################### FORMULARIO DE CADASRO ########################################
######################################################################################################
FORMULARIO = LabelFrame(padx=10, text='FORMULARIO DE CADASTRO:')
FORMULARIO.place(x=30, y=210)

##### NOME #####
NOME = LabelFrame(FORMULARIO, text='NOME:')
NOME.grid(row=0, column=0, padx=5, pady=5, sticky='nw')
NOME = tk.Entry(NOME, width=50)
NOME.pack(padx=5, pady=5)

##### RG #####
RG = LabelFrame(FORMULARIO, text='RG:')
RG.grid(row=0, column=1, padx=5, pady=5, sticky='nw')
RG = tk.Entry(RG, width=15)
RG.pack(padx=5, pady=5)

##### CPF #####
CPF = LabelFrame(FORMULARIO, text='CPF:')
CPF.grid(row=0, column=2, padx=5, pady=5, sticky='nw')
CPF = tk.Entry(CPF, width=15)
CPF.pack(padx=5, pady=5)

##### NASCIMENTO #####
NASCIMENTO = LabelFrame(FORMULARIO, text='DATA DE NASCIMENTO:')
NASCIMENTO.grid(row=0, column=3, padx=5, pady=5, sticky='nw')
NASCIMENTO = tk.Entry(NASCIMENTO, width=20)
NASCIMENTO.pack(padx=5, pady=5)

##### NOME MAE #####
NOME_MAE = LabelFrame(FORMULARIO, text='NOME DA MÃE:')
NOME_MAE.grid(row=1, column=0, padx=5, pady=5, sticky='nw')
NOME_MAE = tk.Entry(NOME_MAE, width=50)
NOME_MAE.pack(padx=5, pady=5)

##### NOME PAI #####
NOME_PAI = LabelFrame(FORMULARIO, text='NOME DO PAI:')
NOME_PAI.grid(row=1, column=1, columnspan=3, padx=5, pady=5, sticky='nw')
NOME_PAI = tk.Entry(NOME_PAI, width=50)
NOME_PAI.pack(padx=5, pady=5)

##### 1 EUCARISTIA #####
g_1Eucaristia = StringVar(value=" ")
EUCARISTIA = LabelFrame(FORMULARIO, text='1ª EUCARISTIA:')
EUCARISTIA.grid(row=2, column=0, padx=5, pady=5, sticky='nw', columnspan=4)
VAZIO = Radiobutton(EUCARISTIA, text='', variable=g_1Eucaristia, value=" ")
SIM = Radiobutton(EUCARISTIA, text='SIM', font=['Arial', '8'], variable=g_1Eucaristia, value="SIM")
SIM.grid(row=0, column=0, padx=(0,20))
NAO = Radiobutton(EUCARISTIA, text="NÃO", font=['Arial', '8'], variable=g_1Eucaristia, value="NAO")
NAO.grid(row=0, column=1)

##### TURMA #####
g_TURMA = StringVar(value=" ")
TURMA = LabelFrame(FORMULARIO, text='TURMA:')
TURMA.grid(row=2, column=0, padx=(180,0), pady=5, sticky='nw', columnspan=4)
VAZIO = Radiobutton(TURMA, text='', variable=g_TURMA, value=" ")
INFANTIL = Radiobutton(TURMA, text='INFANTIL', font=['Arial', '8'], variable=g_TURMA, value="INFANTIL")
INFANTIL.grid(row=0, column=0, padx=(0,20))
JOVEM = Radiobutton(TURMA, text="JOVEM", font=['Arial', '8'], variable=g_TURMA, value="JOVEM")
JOVEM.grid(row=0, column=1, padx=(0,20))
ADULTO = Radiobutton(TURMA, text="ADULTO", font=['Arial', '8'], variable=g_TURMA, value="ADULTO")
ADULTO.grid(row=0, column=2)

##### HORAIO #####
g_Horario = StringVar(value=" ")
HORARIO = LabelFrame(FORMULARIO, text='HORARIO:')
HORARIO.grid(row=2, column=0, padx=(480,0), pady=5, sticky='nw', columnspan=4)
VAZIO = Radiobutton(HORARIO, text='', variable=g_Horario, value=" ")
MANHA = Radiobutton(HORARIO, text='MANHÃ', font=['Arial', '8'], variable=g_Horario, value="MANHA")
MANHA.grid(row=0, column=0, padx=(0,20))
TARDE = Radiobutton(HORARIO, text="TARDE", font=['Arial', '8'], variable=g_Horario, value="TARDE")
TARDE.grid(row=0, column=1, padx=(0,20))
NOITE = Radiobutton(HORARIO, text="NOITE", font=['Arial', '8'], variable=g_Horario, value="NOITE")
NOITE.grid(row=0, column=2)

##### DOCUMENTAÇÃO #####
DOCUMENTOS = LabelFrame(FORMULARIO, text='DOCUMENTAÇÃO:')
DOCUMENTOS.grid(row=3, column=0, columnspan=4, padx=5, pady=5, sticky='nw')

Label(DOCUMENTOS, text='LOCALIZAÇÃO:').grid(row=0, column=0, sticky='w', padx=(20,0))
LOCALIZACAO = tk.Entry(DOCUMENTOS, width=50)
LOCALIZACAO.grid(row=0, column=0, padx=(100,50))

RG_DOC_VF = tk.BooleanVar()
RG_DOC = Checkbutton(DOCUMENTOS, text="RG", variable=RG_DOC_VF)
RG_DOC.grid(row=1, column=0, sticky='w', pady=(10,0), padx=(20,0), columnspan=4)

CPF_DOC_VF = tk.BooleanVar()
CPF_DOC = Checkbutton(DOCUMENTOS, text="CPF", variable=CPF_DOC_VF)
CPF_DOC.grid(row=1, column=0, sticky='w', pady=(10,0), padx=(90,0), columnspan=4)

CERTIDAO_NASC_DOC_VF = tk.BooleanVar()
CERTIDAO_NASC_DOC = Checkbutton(DOCUMENTOS, text="CERTIDÃO DE NASCIMENTO", variable=CERTIDAO_NASC_DOC_VF)
CERTIDAO_NASC_DOC.grid(row=1, column=0, sticky='w', pady=(10,0), padx=(160,0), columnspan=4)

BATISMO_DOC_VF = tk.BooleanVar()
BATISMO_DOC = Checkbutton(DOCUMENTOS, text="CERTIDÃO DE BATIMO", variable=BATISMO_DOC_VF)
BATISMO_DOC.grid(row=1, column=0, sticky='w', pady=(10,0), padx=(360,150), columnspan=4)


##### CORRECAO DE ESPAÇO INFERIOR #####
LabelFrame(FORMULARIO).grid(row=4, column=0, padx=5, pady=(0,50), sticky='nw')

MESAGENS = Label(text='', font=['Arial', '10', 'bold'], bg='Red')
MESAGENS.place(x=450, y=600)

######################################################################################################
############################################### BOTOES ###############################################
######################################################################################################

################################### COR FUNDO DOS BOTOES #############################################
#### Quando o mouse sair de cima do botãp mudar para a cor padrão ####
def on_leave(e):
    e.widget.config(bg='SystemButtonFace')

############ BT PESQUISAR ###########
def on_enter_pesquisar(e):
    e.widget.config(bg='lightblue')

#### Quando teclar enter vai executar o que estiver em foco
def on_enter_key(e, action):
    action()

BT_PESQUISAR = tk.Button(text="PESQUISAR", font=['Arial','10', 'bold'], command=Pesquisar, bg='SystemButtonFace')
BT_PESQUISAR.place(y=100, x=560, width=200, height=35)
BT_PESQUISAR.bind("<Enter>", on_enter_pesquisar)
BT_PESQUISAR.bind("<Leave>", on_leave)
BT_PESQUISAR.bind("<Return>", lambda e: on_enter_key(e, Pesquisar))

############ BT CADASTRAR ###########
def on_enter_cadastrar(e):
    e.widget.config(bg='lightgreen')

BT_CADASTRAR = tk.Button(text="CADASTRAR / ATUALIZAR", font=['Arial','11', 'bold'], command=cadastrar_pessoa, bg='SystemButtonFace')
BT_CADASTRAR.place(y=550, x=40, width=200, height=30)
BT_CADASTRAR.bind("<Enter>", on_enter_cadastrar)
BT_CADASTRAR.bind("<Leave>", on_leave)
BT_CADASTRAR.bind("<Return>", lambda e: on_enter_key(e, cadastrar_pessoa))

############ BT IMRIMIR CRISMA ###########
def on_enter_pesquisar(e):
    e.widget.config(bg='lightblue')

BT_IMP_CRISMA = tk.Button(text="IMPRIMIR CRISMA", font=['Arial','11', 'bold'], command=imprimir_crisma, bg='SystemButtonFace')
BT_IMP_CRISMA.place(y=550, x=250, width=150, height=30)
BT_IMP_CRISMA.bind("<Enter>", on_enter_pesquisar)
BT_IMP_CRISMA.bind("<Leave>", on_leave)
BT_IMP_CRISMA.bind("<Return>", lambda e: on_enter_key(e, imprimir_crisma))

############ BT CRIAR RELATORIO ###########
def on_enter_pesquisar(e):
    e.widget.config(bg='lightblue')

BT_CRIAR_RELATORIO = tk.Button(text="CRIAR RELATORIO", font=['Arial','11', 'bold'], command=tabela_filtrada_pdf, bg='SystemButtonFace')
BT_CRIAR_RELATORIO.place(y=550, x=410, width=150, height=30)
BT_CRIAR_RELATORIO.bind("<Enter>", on_enter_pesquisar)
BT_CRIAR_RELATORIO.bind("<Leave>", on_leave)
BT_CRIAR_RELATORIO.bind("<Return>", lambda e: on_enter_key(e, tabela_filtrada_pdf))

############ BT FECHAR ###########
def on_enter_fechar(e):
    e.widget.config(bg='#E52033')


######################################################################################################
######################################## FOCO ENTRY E BOTOES #########################################
######################################################################################################
# Vincular o evento de tecla Enter a cada entrada
inputs = [NOME, RG, CPF]

for widget in inputs:
    widget.bind("<Return>", enter_pressed)


AA.mainloop()