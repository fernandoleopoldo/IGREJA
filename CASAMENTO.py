import os, sys, gspread, webbrowser, locale, requests, subprocess
from tkinter import ttk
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
    CASAMENTO_SFXC = resource_path('TABELA FILTRADA.py')
    subprocess.Popen(['python', f'{CASAMENTO_SFXC}'])

def Limpar_campos():
    BUSCAR.delete(0, tk.END)

    NOME_NOIVO.delete(0, tk.END)
    RG_NOIVO.delete(0, tk.END)
    CPF_NOIVO.delete(0, tk.END)
    dia_nascimento_noivo.set('')
    mes_nascimento_noivo.set('')
    ano_nascimento_noivo.set('')

    NOME_NOIVA.delete(0, tk.END)
    RG_NOIVA.delete(0, tk.END)
    CPF_NOIVA.delete(0, tk.END)
    dia_nascimento_noiva.set('')
    mes_nascimento_noiva.set('')
    ano_nascimento_noiva.set('')

    NOME_MADRINHA.delete(0, tk.END)
    NOME_PADRINHO.delete(0, tk.END)

    dia_casamento.set('')
    mes_casamento.set('')
    ano_casamento.set('')
    g_HORARIO.set('')
    g_COMUNHAO.set(VAZIO)
    g_EFEITO_CIVIL.set(VAZIO)
    
    #DOCUMENTACAO:
    LOCALIZACAO.delete(0, tk.END)
    RG_NOIVO_DOC_VF.set(False)
    CPF_NOIVO_DOC_VF.set(False)
    CERTIDAO_NASC_NOIVO_DOC_VF.set(False)
    BATISMO_NOIVO_DOC_VF.set(False)

    RG_NOIVA_DOC_VF.set(False)
    CPF_NOIVA_DOC_VF.set(False)
    CERTIDAO_NASC_NOIVA_DOC_VF.set(False)
    BATISMO_NOIVA_DOC_VF.set(False)

    RG_MADRINHA_DOC_VF.set(False)
    CPF_MADRINHA_DOC_VF.set(False)
    CERTIDAO_CASAMENTO_MADRINHA_DOC_VF.set(False)

    RG_PADRINHO_DOC_VF.set(False)
    CPF_PADRINHO_DOC_VF.set(False)
    CERTIDAO_CASAMENTO_PADRINHO_DOC_VF.set(False)
    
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
        nome_planilha = "CASAMENTO"
        id_pasta = '1KaLXAkr_rPXain2z4sDXQY6K5pXGfLow'
        planilha = client.open(title=nome_planilha, folder_id=id_pasta).get_worksheet(0)
        
        # VERIFICA SE RG OU NOME JA TEM CADASTRO
        registros = planilha.get_all_records()

        # Verifica se ha mais de um registro
        if not isinstance(registros, list):
            messagebox.showerror("SFXC - CASAMENTO", "DESCULPE!\n\nHOUVE ALGUM ERRO NA PESQUISA.\nTENTE NOVAMENTE...")
            return
        
        if pesquisa == '':
            messagebox.showwarning("SFXC - CASAMENTO", "INFORME O RG DO NOIVO OU NOIVA!!!")
            return

        resultados = [registro for registro in registros if isinstance(registro, dict) and (pesquisa in str(registro.get('RG NOIVO', '')) or pesquisa in str(registro.get('RG NOIVA', '')))]
        
        if not resultados:  # Se a lista de resultados estiver vazia
            messagebox.showinfo("SFXC - CASAMENTO", "NENHUM REGISTRO ENCONTRADO COM OS DADOS INFORMADOS!!!")
            return
        
        # Limpa os campos Entry
        Limpar_campos()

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

        # Insere os resultados nos campos Entry
        for row in resultados:
            NOME_NOIVO.insert(0, row['NOME NOIVO'])
            RG_NOIVO.insert(0, row['RG NOIVO'])
            CPF_NOIVO.insert(0, row['CPF NOIVO'])
            NASCIMENTO_NOIVO = row['NASCIMENTO NOIVO']
            if NASCIMENTO_NOIVO.strip() == "":
                dia_nascimento_noivo.set('')
                mes_nascimento_noivo.set('')
                ano_nascimento_noivo.set('')
            else:
                dia, mes, ano = NASCIMENTO_NOIVO.split('/')
                dia_nascimento_noivo.set(dia)
                mes_nascimento_noivo.set((meses.get(mes)))
                ano_nascimento_noivo.set(ano)
            
            NOME_NOIVA.insert(0, row['NOME NOIVA'])
            RG_NOIVA.insert(0, row['RG NOIVA'])
            CPF_NOIVA.insert(0, row['CPF NOIVA'])
            NASCIMENTO_NOIVA = row['NASCIMENTO NOIVA']
            if NASCIMENTO_NOIVA.strip() == "":
                dia_nascimento_noiva.set('')
                mes_nascimento_noiva.set('')
                ano_nascimento_noiva.set('')
            else:
                dia, mes, ano = NASCIMENTO_NOIVA.split('/')
                dia_nascimento_noiva.set(dia)
                mes_nascimento_noiva.set((meses.get(mes)))
                ano_nascimento_noiva.set(ano)

            NOME_PADRINHO.insert(0, row['NOME PADRINHO'])
            NOME_MADRINHA.insert(0, row['NOME MADRINHA'])

            DT_CASAMENTO = row['DATA DO CASAMENTO']
            if DT_CASAMENTO.strip() == "":
                dia_casamento.set('')
                mes_casamento.set('')
                ano_casamento.set('')
            else:
                dia_c, mes_c, ano_c = DT_CASAMENTO.split('/')
                dia_casamento.set(dia_c)
                mes_casamento.set((meses.get(mes_c)))
                ano_casamento.set(ano_c)

            HORARIO = row['HORARIO']
            if HORARIO.strip() == "":
                g_HORARIO.set('')
            else:
                g_HORARIO.set(HORARIO)

            g_COMUNHAO.set(row['COMUNHAO'])
            g_EFEITO_CIVIL.set(row['EFEITO CIVIL'])

            #DOCUMENTACAO
            LOCALIZACAO.insert(0, row['LOCALIZACAO DOCS'])
            documentos = {
                'RG NOIVO DOC': RG_NOIVO_DOC_VF,
                'CPF NOIVO DOC': CPF_NOIVO_DOC_VF,
                'CERTIDAO NASCIMENTO NOIVO DOC': CERTIDAO_NASC_NOIVO_DOC_VF,
                'CERTIDAO BATISMO NOIVO DOC': BATISMO_NOIVO_DOC_VF,
                'RG NOIVA DOC': RG_NOIVA_DOC_VF,
                'CPF NOIVA DOC': CPF_NOIVA_DOC_VF,
                'CERTIDAO NASCIMENTO NOIVA DOC': CERTIDAO_NASC_NOIVA_DOC_VF,
                'CERTIDAO BATISMO NOIVA DOC': BATISMO_NOIVA_DOC_VF,
                'RG MADRINHA DOC': RG_MADRINHA_DOC_VF,
                'CPF MADRINHA DOC': CPF_MADRINHA_DOC_VF,
                'CERTIDAO DE CASAMENTO MADRINHA DOC': CERTIDAO_CASAMENTO_MADRINHA_DOC_VF,
                'RG PADRINHO DOC': RG_PADRINHO_DOC_VF,
                'CPF PADRINHO DOC': CPF_PADRINHO_DOC_VF,
                'CERTIDAO DE CASAMENTO PADRINHO DOC': CERTIDAO_CASAMENTO_PADRINHO_DOC_VF
                }
            
            # Itera sobre as chaves do dicionário 'documentos'
            for tipo_doc, true_false in documentos.items():
                if row.get(tipo_doc) == 'PENDENTE':
                    true_false.set(False)
                else:
                    true_false.set(True)

    except Exception as e:
        messagebox.showerror("Erro: ", str(e))

def verificar_documento(doc):
    return "OK" if doc else "PENDENTE"

def cadastrar_casamento():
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
    "DEZEMBRO": "12"
    }
    
    mes_nasci_noivo = mes_nascimento_noivo.get()
    mes_nasci_noiva = mes_nascimento_noiva.get()
    mes_casa = mes_casamento.get()
    
    nome_noivo = NOME_NOIVO.get().upper()
    rg_noivo = RG_NOIVO.get().upper()
    cpf_noivo = CPF_NOIVO.get().upper()
    nascimento_noivo = f"{dia_nascimento_noivo.get()}/{meses.get(mes_nasci_noivo)}/{ano_nascimento_noivo.get()}"

    nome_noiva = NOME_NOIVA.get().upper()
    rg_noiva = RG_NOIVA.get().upper()
    cpf_noiva = CPF_NOIVA.get().upper()
    nascimento_noiva = f"{dia_nascimento_noiva.get()}/{meses.get(mes_nasci_noiva)}/{ano_nascimento_noiva.get()}"

    nome_madrinha = NOME_MADRINHA.get().upper()
    nome_padrinho = NOME_PADRINHO.get().upper()
    data_do_casamento = f"{dia_casamento.get()}/{meses.get(mes_casa)}/{ano_casamento.get()}"
    horario = g_HORARIO.get()
    comunhao = g_COMUNHAO.get()
    efeito_civil = g_EFEITO_CIVIL.get()
    localizacao_docs = LOCALIZACAO.get().upper()
    
    #DOCUMENTACAO
    rg_noivo_doc = verificar_documento(RG_NOIVO_DOC_VF.get())
    cpf_noivo_doc = verificar_documento(CPF_NOIVO_DOC_VF.get())
    certidao_nasc_noivo_doc = verificar_documento(CERTIDAO_NASC_NOIVO_DOC_VF.get())
    batismo_noivo_doc = verificar_documento(BATISMO_NOIVO_DOC_VF.get())

    rg_noiva_doc = verificar_documento(RG_NOIVA_DOC_VF.get())
    cpf_noiva_doc = verificar_documento(CPF_NOIVA_DOC_VF.get())
    certidao_nasc_noiva_doc = verificar_documento(CERTIDAO_NASC_NOIVA_DOC_VF.get())
    batismo_noiva_doc = verificar_documento(BATISMO_NOIVA_DOC_VF.get())

    rg_madrinha_doc = verificar_documento(RG_MADRINHA_DOC_VF.get())
    cpf_madrinha_doc = verificar_documento(CPF_MADRINHA_DOC_VF.get())
    certidao_casamento_madrinha_doc = verificar_documento(CERTIDAO_CASAMENTO_MADRINHA_DOC_VF.get())
    
    rg_padrinho_doc = verificar_documento(RG_PADRINHO_DOC_VF.get())
    cpf_padrinho_doc = verificar_documento(CPF_NOIVO_DOC_VF.get())
    certidao_casmento_parinho_doc = verificar_documento(CERTIDAO_CASAMENTO_PADRINHO_DOC_VF.get())
        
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
        nome_planilha = "CASAMENTO"
        id_pasta = '1KaLXAkr_rPXain2z4sDXQY6K5pXGfLow'
        planilha = client.open(title=nome_planilha, folder_id=id_pasta).get_worksheet(0)
        
        # VERIFICA SE RG OU NOME JA TEM CADASTRO
        registros = planilha.get_all_records()
        
        if any(registro['RG NOIVO'] == rg_noivo for registro in registros):
            messagebox.showwarning("SFXC - CASAMENTO", "Já existe um cadastro com este RG!!!")
            return
        elif any(registro['RG NOIVA'] == rg_noiva for registro in registros):
            messagebox.showwarning("SFXC - CASAMENTO", "Já existe um cadastro com este Nome!!!")
            return
        else:
            # Adiciona novo registro
            planilha.append_row([nome_noivo, rg_noivo, cpf_noivo, nascimento_noivo,
                                 nome_noiva, rg_noiva, cpf_noiva, nascimento_noiva,
                                 nome_madrinha, nome_padrinho,
                                 horario, data_do_casamento,comunhao, efeito_civil, localizacao_docs,
                                 rg_noivo_doc, cpf_noivo_doc, certidao_nasc_noivo_doc, batismo_noivo_doc,
                                 rg_noiva_doc, cpf_noiva_doc, certidao_nasc_noiva_doc, batismo_noiva_doc,
                                 rg_madrinha_doc, cpf_madrinha_doc, certidao_casamento_madrinha_doc,
                                 rg_padrinho_doc, cpf_padrinho_doc, certidao_casmento_parinho_doc])
            messagebox.showinfo("SFXC - CASAMENTO", "CADASTRO REALIZADO COM SUCESSO!!!")

    except Exception as e:
        messagebox.showerror("Erro: ", str(e))

def enter_pressed(event):
    actions = {}

    action = actions.get(event.widget)
    if action:
        action.focus_set()  # Move o foco

def copiar_doc_CASAMENTO():
    global g_copia    

    # Configurações
    SCOPES = ['https://www.googleapis.com/auth/drive']
    SERVICE_ACCOUNT_FILE = 'SFXC.json'
    DOCUMENT_ID = '1NXjDcwtFX8hHpZe3g8THQj47Wa9_wCy0mFiVkwJyFtw'
    PASTA_CASAMENTO_CERTIDOES = '1ETIJCaXsSMF7mmeJq_WeLXL84Dmzy9Ei'
    NOVO_NOME = f'CASAMENTO - {NOME_NOIVO.get()} E {NOME_NOIVA.get()}'

    # Autenticação
    credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    service = build('drive', 'v3', credentials=credentials)

    query = f"name='{NOVO_NOME}' and '{PASTA_CASAMENTO_CERTIDOES}' in parents"
    results = service.files().list(q=query, fields="files(id)").execute()
    arquivos_existentes = results.get('files', [])
    # Se existir, exclui o arquivo

    for arquivo in arquivos_existentes:
        service.files().delete(fileId=arquivo['id']).execute()

    # Define os metadados da cópia
    file_metadata = {
        'name': NOVO_NOME,
        'mimeType': 'application/vnd.google-apps.document',  # Tipo para Google Docs
        'parents': [PASTA_CASAMENTO_CERTIDOES]  # Define a pasta de destino
    }

    # Faz a cópia do documento
    g_copia = service.files().copy(fileId=DOCUMENT_ID, body=file_metadata).execute()

def imprimir_CASAMENTO():
    global g_copia
    
    MESAGENS.config(text="CRIANDO DOCUMENTO AGUARDE...")
    
    copiar_doc_CASAMENTO()

    # Autenticação
    file_cred_json = 'SFXC.json'
    scopes = ['https://www.googleapis.com/auth/documents', 'https://www.googleapis.com/auth/drive']
    credentials = service_account.Credentials.from_service_account_file(file_cred_json, scopes=scopes)
    service = build('docs', 'v1', credentials=credentials)

    DOCUMENT_ID_NEW = f'{g_copia["id"]}'

    CHAVE_PAROQUIA =  'Santa Francisca Xavier Cabrini' # (PADRE MARCELO) Santuário Theotokos - Mãe de Deus
    CHAVE_LOCAL = 'Rua Eurídice de Caccine, 286 - Vila Santa Francisca' # Av. Interlagos, 3823 - Jardim Umuarama
    CHAVE_CELEBRANTE = 'Pe Vinicius Henrique Maciel' # Bispo Don Fernando
    CHAVE_NOME = 'NOME.get()'
    CHAVE_NASCIMENTO = 'NASCIMENTO.get()'
    CHAVE_PAI = 'NOME_PAI.get()'
    CHAVE_MAE = 'NOME_MAE.get()'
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
CASAMENTO = Tk()

######################################### TAMANHO DA JANELA ###############################################
LARGURA = 805
ALTURA = 720

############################### POSICIONAMENTO DA JANELA (CENTRO DA TELA) #################################
LARGURA_SCREEN = CASAMENTO.winfo_screenwidth()
ALTURA_SCREEN = CASAMENTO.winfo_screenheight()
POSX = LARGURA_SCREEN/2 - LARGURA/2
POSY = ALTURA_SCREEN/2 - ALTURA/2
CASAMENTO.geometry(f'{LARGURA}x{ALTURA}+{int(POSX)}+{int(POSY)}')
CASAMENTO.resizable(False, False)
CASAMENTO.maxsize(LARGURA, ALTURA)

####################################### TITULO E ICONE DA JANELA ##########################################
CASAMENTO.title("SANTA FRANCISCA - CASAMENTO")

############################################### ICONE #####################################################
icon_path = resource_path("Cruz.ico")
CASAMENTO.iconbitmap(icon_path)

########################################### TEXTO TITULO ##################################################
Label(text='SANTA FRANCISCA XAVIER CABRINE', font=["Verdana", "15", "bold"], fg="BLUE").pack()
Label(text='').pack()
Label(text='CASAMENTO', font=["Verdana", "14", "bold"]).pack()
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
Label(PESQUISAR, text='RG NOIVO/NOIVA:').grid(row=0, column=1)
BUSCAR = tk.Entry(PESQUISAR, width=50)
BUSCAR.grid(row=0, column=2)
BUSCAR.bind("<Return>", lambda e: on_enter_key(e, Pesquisar))

######################################################################################################
####################################### FORMULARIO DE CADASRO ########################################
######################################################################################################
FORMULARIO = LabelFrame(padx=10, text='FORMULARIO DE CADASTRO:')
FORMULARIO.place(x=15, y=210)
 
######################################## NOIVO ########################################
##### NOME #####
NOME_NOIVO = LabelFrame(FORMULARIO, text='NOME DO NOIVO: ')
NOME_NOIVO.grid(row=0, column=0, padx=5, pady=5, sticky='nw')
NOME_NOIVO = tk.Entry(NOME_NOIVO, width=50)
NOME_NOIVO.pack(padx=5, pady=5)

##### RG #####
RG_NOIVO = LabelFrame(FORMULARIO, text='RG NOIVO: ')
RG_NOIVO.grid(row=0, column=1, padx=5, pady=5, sticky='nw')
RG_NOIVO = tk.Entry(RG_NOIVO, width=15)
RG_NOIVO.pack(padx=5, pady=5)

##### CPF #####
CPF_NOIVO = LabelFrame(FORMULARIO, text='CPF NOIVO: ')
CPF_NOIVO.grid(row=0, column=2, padx=5, pady=5, sticky='nw')
CPF_NOIVO = tk.Entry(CPF_NOIVO, width=15)
CPF_NOIVO.pack(padx=5, pady=5)

##### NASCIMENTO #####
NASCIMENTO_NOIVO = LabelFrame(FORMULARIO, text='DATA DE NASCIMENTO NOIVO: ')
NASCIMENTO_NOIVO.grid(row=0, column=3, padx=2, pady=5, sticky='nw')

#Adicionar combobox Atualização.
dia_nascimento_noivo = StringVar()
DIA = ttk.Combobox(NASCIMENTO_NOIVO, width = 3, textvariable = dia_nascimento_noivo)
DIA['values'] = ('01','02','03','04','05','06','07','08','09','10','11','12','13','14','15','16','17','18','19','20','21','22','23','24','25','26','27','28','29','30','31')
DIA.grid(column=1, row=0, padx=(5,0), pady=4)

mes_nascimento_noivo = StringVar()
MES = ttk.Combobox(NASCIMENTO_NOIVO, width = 10, textvariable = mes_nascimento_noivo)
MES['values'] = ('JANEIRO','FEVEREIRO','MARÇO','ABRIL','MAIO','JUNHO','JULHO','AGOSTO','SETEMBRO','OUTUBRO','NOVEMBRO','DEZEMBRO')
MES.grid(column=2, row=0, pady=4)

ano_atual = datetime.now().year
ano_nascimento_noivo = StringVar()
ANOS = list(range(1960, ano_atual + 1))
ANO = ttk.Combobox(NASCIMENTO_NOIVO, width = 4, textvariable = ano_nascimento_noivo)
ANO['values'] = ANOS
ANO.grid(column=3, row=0, pady=4)

######################################## NOIVA ########################################
##### NOME #####
NOME_NOIVA = LabelFrame(FORMULARIO, text='NOME DA NOIVA: ')
NOME_NOIVA.grid(row=1, column=0, padx=5, pady=5, sticky='nw')
NOME_NOIVA = tk.Entry(NOME_NOIVA, width=50)
NOME_NOIVA.pack(padx=5, pady=5)

##### RG #####
RG_NOIVA = LabelFrame(FORMULARIO, text='RG NOIVA: ')
RG_NOIVA.grid(row=1, column=1, padx=5, pady=5, sticky='nw')
RG_NOIVA = tk.Entry(RG_NOIVA, width=15)
RG_NOIVA.pack(padx=5, pady=5)

##### CPF #####
CPF_NOIVA = LabelFrame(FORMULARIO, text='CPF  NOIVA: ')
CPF_NOIVA.grid(row=1, column=2, padx=5, pady=5, sticky='nw')
CPF_NOIVA = tk.Entry(CPF_NOIVA, width=15)
CPF_NOIVA.pack(padx=5, pady=5)

##### NASCIMENTO #####
NASCIMENTO_NOIVA = LabelFrame(FORMULARIO, text='DATA DE NASCIMENTO NOIVA: ')
NASCIMENTO_NOIVA.grid(row=1, column=3, padx=2, pady=5, sticky='nw')

#Adicionar combobox Atualização.
dia_nascimento_noiva = StringVar()
DIA = ttk.Combobox(NASCIMENTO_NOIVA, width = 3, textvariable = dia_nascimento_noiva)
DIA['values'] = ('01','02','03','04','05','06','07','08','09','10','11','12','13','14','15','16','17','18','19','20','21','22','23','24','25','26','27','28','29','30','31')
DIA.grid(column=1, row=0, pady=4)

mes_nascimento_noiva = StringVar()
MES = ttk.Combobox(NASCIMENTO_NOIVA, width = 10, textvariable = mes_nascimento_noiva)
MES['values'] = ('JANEIRO','FEVEREIRO','MARÇO','ABRIL','MAIO','JUNHO','JULHO','AGOSTO','SETEMBRO','OUTUBRO','NOVEMBRO','DEZEMBRO')
MES.grid(column=2, row=0, pady=4)

ano_atual = datetime.now().year
ano_nascimento_noiva = StringVar()
ANOS = list(range(1960, ano_atual + 1))
ANO = ttk.Combobox(NASCIMENTO_NOIVA, width = 4, textvariable = ano_nascimento_noiva)
ANO['values'] = ANOS
ANO.grid(column=3, row=0, pady=4)

##### NOME MADRINHA #####
NOME_MADRINHA = LabelFrame(FORMULARIO, text='NOME DA MADRINHA: ')
NOME_MADRINHA.grid(row=2, column=0, padx=5, pady=5, sticky='nw')
NOME_MADRINHA = tk.Entry(NOME_MADRINHA, width=50)
NOME_MADRINHA.pack(padx=5, pady=5)

##### NOME PADRINHO #####
NOME_PADRINHO = LabelFrame(FORMULARIO, text='NOME DO PADRINHO: ')
NOME_PADRINHO.grid(row=2, column=1, columnspan=3, padx=5, pady=5, sticky='nw')
NOME_PADRINHO = tk.Entry(NOME_PADRINHO, width=50)
NOME_PADRINHO.pack(padx=5, pady=5)

##### DATA #####
DATA = LabelFrame(FORMULARIO, text='DATA DO CASAMENTO: ')
DATA.grid(row=3, column=0, padx=5, pady=5, sticky='nw')

#Adicionar combobox Atualização.
dia_casamento = StringVar()
DIA = ttk.Combobox(DATA, width = 3, textvariable = dia_casamento)
DIA['values'] = ('01','02','03','04','05','06','07','08','09','10','11','12','13','14','15','16','17','18','19','20','21','22','23','24','25','26','27','28','29','30','31')
DIA.grid(column=1, row=0, padx=(5,0), pady=4)

mes_casamento = StringVar()
MES = ttk.Combobox(DATA, width = 10, textvariable = mes_casamento)
MES['values'] = ('JANEIRO','FEVEREIRO','MARÇO','ABRIL','MAIO','JUNHO','JULHO','AGOSTO','SETEMBRO','OUTUBRO','NOVEMBRO','DEZEMBRO')
MES.grid(column=2, row=0, pady=4)

ano_atual = datetime.now().year
ano_casamento = StringVar()
ANOS = list(range(ano_atual, ano_atual + 10))
ANO = ttk.Combobox(DATA, width = 4, textvariable = ano_casamento)
ANO['values'] = ANOS
ANO.grid(column=3, row=0, pady=4, padx=(0,5))

##### HORARIO #####
HORARIO = LabelFrame(FORMULARIO, text='HORÁRIO: ')
HORARIO.grid(row=3, column=0, padx=(215,0), pady=5, sticky='nw')
g_HORARIO = StringVar()
HORARIO = ttk.Combobox(HORARIO, width = 6, textvariable = g_HORARIO)
HORARIO['values'] = ('00:00','01:00','02:00','03:00','04:00','05:00','06:00','07:00','08:00','09:00','10:00','11:00','12:00','13:00','14:00','15:00','16:00','17:00','18:00','19:00','20:00','21:00','22:00','23:00')
HORARIO.grid(row=0, column=0, padx=5, pady=4, sticky='nw')

##### COMUNHAO #####
g_COMUNHAO = StringVar(value=" ")
COMUNHAO = LabelFrame(FORMULARIO, text='COMUNHÃO: ')
COMUNHAO.grid(row=3, column=1, padx=5, pady=5, sticky='nw', columnspan=4)
VAZIO = Radiobutton(COMUNHAO, text='', variable=g_COMUNHAO, value=" ")
SIM = Radiobutton(COMUNHAO, text='SIM', font=['Arial', '8'], variable=g_COMUNHAO, value="SIM")
SIM.grid(row=0, column=0, padx=(0,20))
NAO = Radiobutton(COMUNHAO, text="NÃO", font=['Arial', '8'], variable=g_COMUNHAO, value="NAO")
NAO.grid(row=0, column=1)

##### EFEITO CIVIL #####
g_EFEITO_CIVIL = StringVar(value=" ")
EFITO_CIVIL = LabelFrame(FORMULARIO, text='EFEITO CIVIL: ')
EFITO_CIVIL.grid(row=3, column=1, padx=(150,0), pady=5, sticky='nw', columnspan=4)
VAZIO = Radiobutton(EFITO_CIVIL, text='', variable=g_EFEITO_CIVIL, value=" ")
SIM = Radiobutton(EFITO_CIVIL, text='SIM', font=['Arial', '8'], variable=g_EFEITO_CIVIL, value="SIM")
SIM.grid(row=0, column=0, padx=(0,20))
NAO = Radiobutton(EFITO_CIVIL, text="NÃO", font=['Arial', '8'], variable=g_EFEITO_CIVIL, value="NAO")
NAO.grid(row=0, column=1)

##### DOCUMENTAÇÃO #####
DOCUMENTOS = LabelFrame(FORMULARIO, text='DOCUMENTAÇÃO: ')
DOCUMENTOS.grid(row=4, column=0, columnspan=4, padx=5, pady=5, sticky='nw')

Label(DOCUMENTOS, text='LOCALIZAÇÃO: ').grid(row=0, column=0, sticky='w', padx=(20,0))
LOCALIZACAO = tk.Entry(DOCUMENTOS, width=50)
LOCALIZACAO.grid(row=0, column=0, padx=(130,305))

RG_NOIVO_DOC_VF = tk.BooleanVar()
RG_NOIVO_DOC = Checkbutton(DOCUMENTOS, text="RG NOIVO", variable=RG_NOIVO_DOC_VF)
RG_NOIVO_DOC.grid(row=1, column=0, sticky='w', pady=(10,0), padx=(20,0), columnspan=4)

CPF_NOIVO_DOC_VF = tk.BooleanVar()
CPF_NOIVO_DOC = Checkbutton(DOCUMENTOS, text="CPF NOIVO", variable=CPF_NOIVO_DOC_VF)
CPF_NOIVO_DOC.grid(row=1, column=0, sticky='w', pady=(10,0), padx=(120,0), columnspan=4)

CERTIDAO_NASC_NOIVO_DOC_VF = tk.BooleanVar()
CERTIDAO_NASC_NOIVO_DOC = Checkbutton(DOCUMENTOS, text="CERTIDÃO DE NASCIMENTO NOIVO", variable=CERTIDAO_NASC_NOIVO_DOC_VF)
CERTIDAO_NASC_NOIVO_DOC.grid(row=1, column=0, sticky='w', pady=(10,0), padx=(230,0), columnspan=4)

BATISMO_NOIVO_DOC_VF = tk.BooleanVar()
BATISMO_NOIVO_DOC = Checkbutton(DOCUMENTOS, text="CERTIDÃO DE BATISMO NOIVO", variable=BATISMO_NOIVO_DOC_VF)
BATISMO_NOIVO_DOC.grid(row=1, column=0, sticky='w', pady=(10,0), padx=(480,0), columnspan=4)

RG_NOIVA_DOC_VF = tk.BooleanVar()
RG_NOIVA_DOC = Checkbutton(DOCUMENTOS, text="RG NOIVA", variable=RG_NOIVA_DOC_VF)
RG_NOIVA_DOC.grid(row=2, column=0, sticky='w', pady=(10,0), padx=(20,0), columnspan=4)

CPF_NOIVA_DOC_VF = tk.BooleanVar()
CPF_NOIVA_DOC = Checkbutton(DOCUMENTOS, text="CPF NOIVA", variable=CPF_NOIVA_DOC_VF)
CPF_NOIVA_DOC.grid(row=2, column=0, sticky='w', pady=(10,0), padx=(120,0), columnspan=4)

CERTIDAO_NASC_NOIVA_DOC_VF = tk.BooleanVar()
CERTIDAO_NASC_NOIVA_DOC = Checkbutton(DOCUMENTOS, text="CERTIDÃO DE NASCIMENTO NOIVA", variable=CERTIDAO_NASC_NOIVA_DOC_VF)
CERTIDAO_NASC_NOIVA_DOC.grid(row=2, column=0, sticky='w', pady=(10,0), padx=(230,0), columnspan=4)

BATISMO_NOIVA_DOC_VF = tk.BooleanVar()
BATISMO_NOIVA_DOC = Checkbutton(DOCUMENTOS, text="CERTIDÃO DE BATISMO NOIVA", variable=BATISMO_NOIVA_DOC_VF)
BATISMO_NOIVA_DOC.grid(row=2, column=0, sticky='w', pady=(10,0), padx=(480,0), columnspan=4)


RG_MADRINHA_DOC_VF = tk.BooleanVar()
RG_MADRINHA_DOC = Checkbutton(DOCUMENTOS, text="RG MAD.", variable=RG_MADRINHA_DOC_VF)
RG_MADRINHA_DOC.grid(row=3, column=0, sticky='w', pady=(10,0), padx=(20,0), columnspan=4)

CPF_MADRINHA_DOC_VF = tk.BooleanVar()
CPF_MADRINHA_DOC = Checkbutton(DOCUMENTOS, text="CPF MAD.", variable=CPF_MADRINHA_DOC_VF)
CPF_MADRINHA_DOC.grid(row=3, column=0, sticky='w', pady=(10,0), padx=(120,0), columnspan=4)

CERTIDAO_CASAMENTO_MADRINHA_DOC_VF = tk.BooleanVar()
CERTIDAO_CASAMENTO_MADRINHA_DOC = Checkbutton(DOCUMENTOS, text="CERTIDÃO DE CASAMENTO MADRINHA", variable=CERTIDAO_CASAMENTO_MADRINHA_DOC_VF)
CERTIDAO_CASAMENTO_MADRINHA_DOC.grid(row=3, column=0, sticky='w', pady=(10,0), padx=(230,0), columnspan=4)


RG_PADRINHO_DOC_VF = tk.BooleanVar()
RG_PADRINHO_DOC = Checkbutton(DOCUMENTOS, text="RG PAD.", variable=RG_PADRINHO_DOC_VF)
RG_PADRINHO_DOC.grid(row=4, column=0, sticky='w', pady=(10,0), padx=(20,0), columnspan=4)

CPF_PADRINHO_DOC_VF = tk.BooleanVar()
CPF_PADRINHO_DOC = Checkbutton(DOCUMENTOS, text="CPF PAD.", variable=CPF_PADRINHO_DOC_VF)
CPF_PADRINHO_DOC.grid(row=4, column=0, sticky='w', pady=(10,0), padx=(120,0), columnspan=4)

CERTIDAO_CASAMENTO_PADRINHO_DOC_VF = tk.BooleanVar()
CERTIDAO_CASAMENTO_PADRINHO_DOC = Checkbutton(DOCUMENTOS, text="CERTIDÃO DE CASAMENTO PADRINHO", variable=CERTIDAO_CASAMENTO_PADRINHO_DOC_VF)
CERTIDAO_CASAMENTO_PADRINHO_DOC.grid(row=4, column=0, sticky='w', pady=(10,0), padx=(230,0), columnspan=4)

##### CORRECAO DE ESPAÇO INFERIOR #####
LabelFrame(FORMULARIO).grid(row=6, column=0, padx=5, pady=(0,50), sticky='nw')
MESAGENS = Label(text='', font=['Arial', '10', 'bold'])
MESAGENS.place(x=450, y=600)

######################################################################################################
############################################### BOTOES ###############################################
######################################################################################################
BOTOES = LabelFrame(bd=0)
BOTOES.place(x=60, y=660)

################################### COR FUNDO DOS BOTOES #############################################
#### Quando o mouse sair de cima do botãp mudar para a cor padrão ####
def on_leave(e):
    e.widget.config(bg='SystemButtonFace')

#### Quando teclar enter vai executar botao destacado
def on_enter_key(e, action):
    action()

############ BT PESQUISAR ###########
def on_enter_pesquisar(e):
    e.widget.config(bg='lightblue')

BT_PESQUISAR = tk.Button(text="PESQUISAR", font=['Arial','10', 'bold'], command=Pesquisar, bg='SystemButtonFace')
BT_PESQUISAR.place(y=100, x=580, width=180, height=35)
BT_PESQUISAR.bind("<Enter>", on_enter_pesquisar)
BT_PESQUISAR.bind("<Leave>", on_leave)
BT_PESQUISAR.bind("<Return>", lambda e: on_enter_key(e, Pesquisar))

############ BT CADASTRAR ###########
def on_enter_cadastrar(e):
    e.widget.config(bg='lightgreen')

BT_CADASTRAR = tk.Button(BOTOES, text="CADASTRAR", font=['Arial','10', 'bold'], command=cadastrar_casamento, bg='SystemButtonFace', width=15)
BT_CADASTRAR.grid(row=0, column=0, padx=(0, 5))
BT_CADASTRAR.bind("<Enter>", on_enter_cadastrar)
BT_CADASTRAR.bind("<Leave>", on_leave)
BT_CADASTRAR.bind("<Return>", lambda e: on_enter_key(e, cadastrar_casamento))

############ BT ATUALIZAR ###########
def on_enter_atualizar(e):
    e.widget.config(bg='lightgreen')

BT_ATUALIZAR = tk.Button(BOTOES, text="ATUALIZAR", font=['Arial','10', 'bold'], command='cadastrar_pessoa', bg='SystemButtonFace', width=15)
BT_ATUALIZAR.grid(row=0, column=1, padx=5)
BT_ATUALIZAR.bind("<Enter>", on_enter_atualizar)
BT_ATUALIZAR.bind("<Leave>", on_leave)
BT_ATUALIZAR.bind("<Return>", lambda e: on_enter_key(e, 'cadastrar_pessoa'))

############ BT EXCLUIR ###########
def on_enter_fechar(e):
    e.widget.config(bg='#E52033')

BT_EXCLUIR = tk.Button(BOTOES, text="EXCLUIR", font=['Arial','10', 'bold'], command='cadastrar_pessoa', bg='SystemButtonFace', width=15)
BT_EXCLUIR.grid(row=0, column=2, padx=5)
BT_EXCLUIR.bind("<Enter>", on_enter_fechar)
BT_EXCLUIR.bind("<Leave>", on_leave)
BT_EXCLUIR.bind("<Return>", lambda e: on_enter_key(e, 'cadastrar_pessoa'))

############ BT IMRIMIR CRISMA ###########
def on_enter_pesquisar(e):
    e.widget.config(bg='lightblue')

BT_IMP_CRISMA = tk.Button(BOTOES, text="IMP. CERTIDÃO", font=['Arial','10', 'bold'], command='cadastrar_pessoa', bg='SystemButtonFace', width=15)
BT_IMP_CRISMA.grid(row=0, column=3, padx=5)
BT_IMP_CRISMA.bind("<Enter>", on_enter_pesquisar)
BT_IMP_CRISMA.bind("<Leave>", on_leave)
BT_IMP_CRISMA.bind("<Return>", lambda e: on_enter_key(e, 'cadastrar_pessoa'))

############ BT CRIAR RELATORIO ###########
def on_enter_pesquisar(e):
    e.widget.config(bg='lightblue')

BT_RELATORIO = tk.Button(BOTOES, text="CRIAR RELATORIO", font=['Arial','10', 'bold'], command=tabela_filtrada_pdf, bg='SystemButtonFace', width=15)
BT_RELATORIO.grid(row=0, column=4, padx=5)
BT_RELATORIO.bind("<Enter>", on_enter_pesquisar)
BT_RELATORIO.bind("<Leave>", on_leave)
BT_RELATORIO.bind("<Return>", lambda e: on_enter_key(e, tabela_filtrada_pdf))


######################################################################################################
######################################## FOCO ENTRY E BOTOES #########################################
######################################################################################################
# Vincular o evento de tecla Enter a cada entrada
inputs = []

for widget in inputs:
    widget.bind("<Return>", enter_pressed)


CASAMENTO.mainloop()