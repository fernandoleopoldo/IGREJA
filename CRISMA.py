############################################################
#################### FINALIZADO OK ####################
############################################################

import os, sys, gspread, webbrowser, locale, requests, subprocess
import tkinter as tk
from tkinter import *
from PIL import Image, ImageTk
from tkinter import messagebox
from tkinter import ttk
from oauth2client.service_account import ServiceAccountCredentials
from google.oauth2 import service_account
from googleapiclient.discovery import build
from datetime import datetime

locale.setlocale(locale.LC_TIME, 'portuguese')

g_DATA = datetime.today().strftime('%d/%m/%Y')
g_DIA = datetime.today().strftime('%d')
g_MES = datetime.today().strftime('%B')
g_ANO = datetime.today().strftime('%Y')

def resource_path(relative_path):
    ### Obtém o caminho absoluto para um recurso, levando em conta se estamos em um executável
    try:
        # PyInstaller cria um atributo especial para o caminho do executável
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

def tabela_filtrada_pdf():
    CRISMA_SFXC = resource_path('FILTRO CRISMA.py')
    subprocess.Popen(['python', f'{CRISMA_SFXC}'])

def Limpar_campos():
    # Limpa os campos Entry
    NOME.delete(0, tk.END)
    RG.delete(0, tk.END)
    CPF.delete(0, tk.END)
    dia_nascimento.set('')
    mes_nascimento.set('')
    ano_nascimento.set('')
    NOME_MAE.delete(0, tk.END)
    NOME_PAI.delete(0, tk.END)
    g_1Eucaristia.set(False)
    g_TURMA.set(False)
    g_Horario.set(False)
    NOME_PAD_MAD.delete(0, tk.END)
    LOCAL_CRISMA.delete(0, tk.END)
    dia_do_crisma.set('')
    mes_do_crisma.set('')
    ano_do_crisma.set('')
    LIVRO.delete(0, tk.END)
    FOLHA.delete(0, tk.END)
    NUMERO.delete(0, tk.END)
    #DOCUMENTACAO:
    LOCALIZACAO.delete(0, tk.END)
    RG_DOC_VF.set(False)
    CPF_DOC_VF.set(False)
    CERTIDAO_NASC_DOC_VF.set(False)
    BATISMO_DOC_VF.set(False)
    PAD_MAD_DOC_VF.set(False)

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

        # Limpa os campos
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
            NOME.insert(0, row['NOME'])
            RG.insert(0, row['RG'])
            CPF.insert(0, row['CPF'])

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

            NOME_MAE.insert(0, row['NOME DA MAE'])
            NOME_PAI.insert(0, row['NOME DO PAI'])
            NOME_PAD_MAD.insert(0, row['PADRINHO / MADRINHA'])
            g_1Eucaristia.set(row['1 EUCARISTIA'])
            g_TURMA.set(row['TURMA'])
            g_Horario.set(row['HORARIO'])
            LOCALIZACAO.insert(0, row['LOCALIZACAO DOS DOCS'])
            
            data_crisma_str = row['DATA CRISMA']
            if data_crisma_str.strip() == "":
                dia_do_crisma.set('')
                mes_do_crisma.set('')
                ano_do_crisma.set('')
            else:
                dia_crisma, mes_crisma, ano_crisma = data_crisma_str.split('/')
                dia_do_crisma.set(dia_crisma)
                mes_do_crisma.set((meses.get(mes_crisma)))
                ano_do_crisma.set(ano_crisma)

            PAROQUIA.set(row['PAROQUIA'])
            LOCAL_CRISMA.insert(0, row['LOCAL'])
            LIVRO.insert(0, row['LIVRO'])
            FOLHA.insert(0, row['FOLHA'])
            NUMERO.insert(0, row['NUMERO'])

            #DOCUMENTACAO
            documentos = {
                'DOC RG': RG_DOC_VF,
                'DOC CPF': CPF_DOC_VF,
                'DOC CERTIDAO DE NASCIMENTO': CERTIDAO_NASC_DOC_VF,
                'DOC CERTIDAO DE BATISMO': BATISMO_DOC_VF,
                'DOC CRISMA PADRINHO / MADRINHA': PAD_MAD_DOC_VF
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
        nome_planilha = "CRISMA"
        id_pasta = '1JviEQPu_I0-4jE6gGMFMWgoSX82jOIl4'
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
        
        nome = NOME.get().upper()
        rg = RG.get()
        cpf = CPF.get()
        nascimento = f"{dia_nascimento.get()}/{meses.get(mes_nascimento.get())}/{ano_nascimento.get()}"
        nome_mae = NOME_MAE.get().upper()
        nome_pai = NOME_PAI.get().upper()
        eucaristia = g_1Eucaristia.get()
        turma = g_TURMA.get()
        horario = g_Horario.get()
        localizacao_docs = LOCALIZACAO.get().upper()
        nome_pad_mad = NOME_PAD_MAD.get().upper()
        #DOCUMENTACAO
        rg_doc = verificar_documento(RG_DOC_VF.get())
        cpf_doc = verificar_documento(CPF_DOC_VF.get())
        certidao_nasc_doc = verificar_documento(CERTIDAO_NASC_DOC_VF.get())
        batismo_doc = verificar_documento(BATISMO_DOC_VF.get())
        crisma_padrinho_madrinha = verificar_documento(PAD_MAD_DOC_VF.get())
        #data_crisma = f"{dia_do_crisma.get()}/{meses.get(mes_do_crisma.get())}/{ano_do_crisma.get()}"
        if mes_do_crisma.get().strip() == '':
            data_crisma = ''
        else:
            data_crisma = f"{dia_do_crisma.get()}/{meses.get(mes_do_crisma.get())}/{ano_do_crisma.get()}"

        paroquia = PAROQUIA.get()
        local = LOCAL_CRISMA.get()
        livro = LIVRO.get().upper()
        folha = FOLHA.get()
        numero = NUMERO.get()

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
            messagebox.showwarning("SFXC - CRISMA", "Cadastro não encontrado para o RG!")
            return

        # Atualiza os dados na linha encontrada (linha_para_atualizar)
        # As colunas são indexadas a partir de 1 no Google Sheets
        planilha.update_cell(linha_para_atualizar, 1, nome)
        planilha.update_cell(linha_para_atualizar, 2, rg)
        planilha.update_cell(linha_para_atualizar, 3, cpf)
        planilha.update_cell(linha_para_atualizar, 4, nascimento)
        planilha.update_cell(linha_para_atualizar, 5, nome_mae)
        planilha.update_cell(linha_para_atualizar, 6, nome_pai)
        planilha.update_cell(linha_para_atualizar, 7, eucaristia)
        planilha.update_cell(linha_para_atualizar, 8, turma)
        planilha.update_cell(linha_para_atualizar, 9, horario)
        planilha.update_cell(linha_para_atualizar, 10, nome_pad_mad)
        planilha.update_cell(linha_para_atualizar, 11, localizacao_docs)
        planilha.update_cell(linha_para_atualizar, 12, rg_doc)
        planilha.update_cell(linha_para_atualizar, 13, cpf_doc)
        planilha.update_cell(linha_para_atualizar, 14, certidao_nasc_doc)
        planilha.update_cell(linha_para_atualizar, 15, batismo_doc)
        planilha.update_cell(linha_para_atualizar, 16, crisma_padrinho_madrinha)
        planilha.update_cell(linha_para_atualizar, 17, data_crisma)
        planilha.update_cell(linha_para_atualizar, 18, paroquia)
        planilha.update_cell(linha_para_atualizar, 19, local)
        planilha.update_cell(linha_para_atualizar, 20, livro)
        planilha.update_cell(linha_para_atualizar, 21, folha)
        planilha.update_cell(linha_para_atualizar, 22, numero)
        

        # Exibe a mensagem de sucesso
        messagebox.showinfo("SFXC - CRISMA", "Cadastro atualizado com sucesso!")

    except Exception as e:
        # Exibe o erro detalhado
        messagebox.showerror("Erro:", str(e))
        print(f"Erro: {str(e)}")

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
    
    mes_nasci = mes_nascimento.get()
    nome = NOME.get().upper()
    rg = RG.get()
    cpf = CPF.get()
    nascimento = f"{dia_nascimento.get()}/{meses.get(mes_nasci)}/{ano_nascimento.get()}"
    nome_mae = NOME_MAE.get().upper()
    nome_pai = NOME_PAI.get().upper()
    eucaristia = g_1Eucaristia.get()
    turma = g_TURMA.get()
    horario = g_Horario.get()
    localizacao_docs = LOCALIZACAO.get().upper()
    nome_pad_mad = NOME_PAD_MAD.get().upper()
    #DOCUMENTACAO
    rg_doc = verificar_documento(RG_DOC_VF.get())
    cpf_doc = verificar_documento(CPF_DOC_VF.get())
    certidao_nasc_doc = verificar_documento(CERTIDAO_NASC_DOC_VF.get())
    batismo_doc = verificar_documento(BATISMO_DOC_VF.get())
    crisma_padrinho_madrinha = verificar_documento(PAD_MAD_DOC_VF.get())
    #data_crisma = f"{dia_do_crisma.get()}/{meses.get(mes_do_crisma)}/{ano_do_crisma.get()}"
    if mes_do_crisma.get().strip() == '':
            data_crisma = ''
    else:
        data_crisma = f"{dia_do_crisma.get()}/{meses.get(mes_do_crisma.get())}/{ano_do_crisma.get()}"

    paroquia = PAROQUIA.get()
    local = LOCAL_CRISMA.get()
    livro = LIVRO.get().upper()
    folha = FOLHA.get().upper()
    numero = NUMERO.get().upper()
        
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
            planilha.append_row([nome, rg, cpf, nascimento, nome_mae, nome_pai, eucaristia, turma, horario, nome_pad_mad, localizacao_docs, rg_doc, cpf_doc, certidao_nasc_doc, batismo_doc, crisma_padrinho_madrinha, data_crisma, paroquia, local, livro, folha, numero])
            messagebox.showinfo("SFXC - CRISMA", "CADASTRO REALIZADO COM SUCESSO!!!")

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
        nome_planilha = "CRISMA"
        id_pasta = '1JviEQPu_I0-4jE6gGMFMWgoSX82jOIl4'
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
            messagebox.showinfo("SFXC - CRISMA", f"Cadastro com RG {rg} excluído com sucesso!")
        else:
            messagebox.showwarning("SFXC - CRISMA", "Cadastro não encontrado para Excluir!")
            return

    except Exception as e:
        # Exibe o erro detalhado
        messagebox.showerror("Erro:", str(e))
        print(f"Erro: {str(e)}")

def enter_pressed(event):
    actions = {BUSCAR:BT_PESQUISAR, NOME:RG, RG:CPF, CPF:BT_CADASTRAR}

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
    global g_copia, g_DIA, g_MES, g_ANO, g_DATA
    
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

    MESAGENS.config(text="CRIANDO DOCUMENTO AGUARDE...")
    
    copiar_doc_crisma()

    # Autenticação
    file_cred_json = 'SFXC.json'
    scopes = ['https://www.googleapis.com/auth/documents', 'https://www.googleapis.com/auth/drive']
    credentials = service_account.Credentials.from_service_account_file(file_cred_json, scopes=scopes)
    service = build('docs', 'v1', credentials=credentials)

    DOCUMENT_ID_NEW = f'{g_copia["id"]}'

    CHAVE_PAROQUIA = PAROQUIA.get()
    CHAVE_LOCAL = LOCAL_CRISMA.get()
    CHAVE_CELEBRANTE = 'Pe Vinicius Henrique Maciel'
    CHAVE_NOME = NOME.get()
    CHAVE_NASCIMENTO = f"{dia_nascimento.get()}/{meses.get(mes_nascimento.get())}/{ano_nascimento.get()}"
    CHAVE_PAI = NOME_PAI.get()
    CHAVE_MAE = NOME_MAE.get()
    CHAVE_PADRINHO = NOME_PAD_MAD.get()
    CHAVE_DATA = f'{dia_do_crisma.get()}/{meses.get(mes_do_crisma.get())}/{ano_do_crisma.get()}'
    CHAVE_LIVRO = LIVRO.get()
    CHAVE_FOLHA = FOLHA.get()
    CHAVE_NUMERO = NUMERO.get()
    DIA = g_DIA
    MES = g_MES
    ANO = g_ANO
    DATA = g_DATA

    palavras_para_modificar = {'CHAVE_DATA': f'{CHAVE_DATA}', 'CHAVE_LOCAL': f'{CHAVE_LOCAL}', 'CHAVE_CELEBRANTE': f'{CHAVE_CELEBRANTE}', 'CHAVE_PAROQUIA': f'{CHAVE_PAROQUIA}',
                               'CHAVE_NOME': f'{CHAVE_NOME}', 'CHAVE_NASCIMENTO': f'{CHAVE_NASCIMENTO}', 'CHAVE_PAI': f'{CHAVE_PAI}', 'CHAVE_MAE': f'{CHAVE_MAE}', 
                               'CHAVE_PADRINHO': f'{CHAVE_PADRINHO}', 'CHAVE_LIVRO': f'{CHAVE_LIVRO}', 'CHAVE_FOLHA': f'{CHAVE_FOLHA}', 'CHAVE_NUMERO': f'{CHAVE_NUMERO}',
                               'CHAVE_DAT_ATUAL': f'{DATA}', 'CHAVE_DIA': f'{DIA}', 'CHAVE_MES': f'{MES}', 'CHAVE_ANO': f'{ANO}'}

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

def atualizar_local_crisma(event=None):
    paroquia_selecionada = PAROQUIA.get()
    
    # Atualizar o campo LOCAL_CRISMA de acordo com a paróquia
    if paroquia_selecionada == 'Santa Francisca Xavier Cabrine':
        LOCAL_CRISMA.delete(0, tk.END)
        LOCAL_CRISMA.insert(0, 'Rua Eurídice de Caccine, 286 - Vila Santa Francisca')
    elif paroquia_selecionada == 'Santuário Theotókos (Mãe de Deus - Padre Marcelo)':
        LOCAL_CRISMA.delete(0, tk.END)
        LOCAL_CRISMA.insert(0, 'Av. Interlagos, 3823 - Jardim Umuarama')

######################################################################################################
######################################## JANELA PRINCIPAL ############################################
######################################################################################################
CRISMA = Tk()

######################################### TAMANHO DA JANELA ###############################################
LARGURA = 820
ALTURA = 700

############################### POSICIONAMENTO DA JANELA (CENTRO DA TELA) #################################
LARGURA_SCREEN = CRISMA.winfo_screenwidth()
ALTURA_SCREEN = CRISMA.winfo_screenheight()
POSX = LARGURA_SCREEN/2 - LARGURA/2
POSY = ALTURA_SCREEN/2 - ALTURA/2
CRISMA.geometry(f'{LARGURA}x{ALTURA}+{int(POSX)}+{int(POSY)}')
CRISMA.resizable(False, False)
CRISMA.maxsize(LARGURA, ALTURA)

####################################### TITULO E ICONE DA JANELA ##########################################
CRISMA.title("SANTA FRANCISCA - CRISMA")

############################################### ICONE #####################################################
icon_path = resource_path("Cruz.ico")
CRISMA.iconbitmap(icon_path)

########################################### TEXTO TITULO ##################################################
Label(text='SANTA FRANCISCA XAVIER CABRINE', font=["Verdana", "15", "bold"], fg="BLUE").pack()
Label(text='').pack()
Label(text='CRISMA', font=["Verdana", "14", "bold"]).pack()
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
Label(PESQUISAR, text='NOME COMPLETO OU RG:').grid(row=0, column=1)
BUSCAR = tk.Entry(PESQUISAR, width=50)
BUSCAR.grid(row=0, column=2)

######################################################################################################
####################################### FORMULARIO DE CADASRO ########################################
######################################################################################################
FORMULARIO = LabelFrame(padx=10, text='FORMULARIO DE CADASTRO:')
FORMULARIO.place(x=20, y=210)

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

##### NOME PADRINHO / MADRINHA #####
NOME_PAD_MAD = LabelFrame(FORMULARIO, text='NOME PADRINHO / MADRINHA:')
NOME_PAD_MAD.grid(row=2, column=0, columnspan=3, padx=5, pady=5, sticky='nw')
NOME_PAD_MAD = tk.Entry(NOME_PAD_MAD, width=50)
NOME_PAD_MAD.pack(padx=5, pady=5)

##### DATA DO CRISMA #####
DATA_DO_CRISMA = LabelFrame(FORMULARIO, text='DATA DO CRISMA:')
DATA_DO_CRISMA.grid(row=2, column=1, columnspan=2, padx=5, pady=5)

#Adicionar combobox Atualização.
dia_do_crisma = StringVar()
DIA = ttk.Combobox(DATA_DO_CRISMA, width = 3, textvariable = dia_do_crisma)
DIA['values'] = ('01','02','03','04','05','06','07','08','09','10','11','12','13','14','15','16','17','18','19','20','21','22','23','24','25','26','27','28','29','30','31')
DIA.grid(column=1, row=0, padx=(5,0), pady=4)

mes_do_crisma = StringVar()
MES = ttk.Combobox(DATA_DO_CRISMA, width = 10, textvariable = mes_do_crisma)
MES['values'] = ('JANEIRO','FEVEREIRO','MARÇO','ABRIL','MAIO','JUNHO','JULHO','AGOSTO','SETEMBRO','OUTUBRO','NOVEMBRO','DEZEMBRO')
MES.grid(column=2, row=0, pady=4)

ano_atual = datetime.now().year
ano_do_crisma = StringVar()
ANOS = list(range(ano_atual, ano_atual + 5))
ANO = ttk.Combobox(DATA_DO_CRISMA, width = 4, textvariable = ano_do_crisma)
ANO['values'] = ANOS
ANO.grid(column=3, row=0, padx=(0,5), pady=4)

##### LIVRO #####
LIVRO = LabelFrame(FORMULARIO, text='LIVRO:')
LIVRO.grid(row=2, column=3, padx=1, pady=5, sticky='nw')
LIVRO = tk.Entry(LIVRO, width=5)
LIVRO.pack(padx=5, pady=5)

##### FOLHA #####
FOLHA = LabelFrame(FORMULARIO, text='FOLHA:')
FOLHA.grid(row=2, column=3, padx=(61,0), pady=5, sticky='nw')
FOLHA = tk.Entry(FOLHA, width=5)
FOLHA.pack(padx=5, pady=5)

##### NUMERO #####
NUMERO = LabelFrame(FORMULARIO, text='NUMERO:')
NUMERO.grid(row=2, column=3, padx=1, pady=5, sticky='ne')
NUMERO = tk.Entry(NUMERO, width=5)
NUMERO.pack(padx=5, pady=5)

##### PAROQUIA #####
NOME_PAROQUIA = LabelFrame(FORMULARIO, text='PAROQUIA:')
NOME_PAROQUIA.grid(row=3, column=0, padx=5, pady=5, sticky='nw')
PAROQUIA = StringVar()
PAROQUIA_BOX = ttk.Combobox(NOME_PAROQUIA, width = 47, textvariable = PAROQUIA)
PAROQUIA_BOX['values'] = ('Santa Francisca Xavier Cabrine', 'Santuário Theotókos (Mãe de Deus - Padre Marcelo)')
PAROQUIA_BOX.grid(row=0, column=0, padx=5, pady=5, sticky='nw')
PAROQUIA_BOX.bind("<<ComboboxSelected>>", atualizar_local_crisma)

##### LOCAL DO CRISMA #####
LOCAL_CRISMA_FRAME = LabelFrame(FORMULARIO, text='ENDEREÇO:')
LOCAL_CRISMA_FRAME.grid(row=3, column=1, columnspan=4, padx=5, pady=5, sticky='nw')
LOCAL_CRISMA = tk.Entry(LOCAL_CRISMA_FRAME, width=60)
LOCAL_CRISMA.pack(padx=5, pady=5)


##### 1 EUCARISTIA #####
g_1Eucaristia = StringVar(value=" ")
EUCARISTIA = LabelFrame(FORMULARIO, text='1ª EUCARISTIA:')
EUCARISTIA.grid(row=4, column=0, padx=5, pady=5, sticky='nw', columnspan=4)
VAZIO = Radiobutton(EUCARISTIA, text='', variable=g_1Eucaristia, value=" ")
SIM = Radiobutton(EUCARISTIA, text='SIM', font=['Arial', '8'], variable=g_1Eucaristia, value="SIM")
SIM.grid(row=0, column=0, padx=(0,20))
NAO = Radiobutton(EUCARISTIA, text="NÃO", font=['Arial', '8'], variable=g_1Eucaristia, value="NAO")
NAO.grid(row=0, column=1)

##### TURMA #####
g_TURMA = StringVar(value=" ")
TURMA = LabelFrame(FORMULARIO, text='TURMA:')
TURMA.grid(row=4, column=0, padx=(180,0), pady=5, sticky='nw', columnspan=4)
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
HORARIO.grid(row=4, column=0, padx=(480,0), pady=5, sticky='nw', columnspan=4)
VAZIO = Radiobutton(HORARIO, text='', variable=g_Horario, value=" ")
MANHA = Radiobutton(HORARIO, text='MANHÃ', font=['Arial', '8'], variable=g_Horario, value="MANHA")
MANHA.grid(row=0, column=0, padx=(0,20))
TARDE = Radiobutton(HORARIO, text="TARDE", font=['Arial', '8'], variable=g_Horario, value="TARDE")
TARDE.grid(row=0, column=1, padx=(0,20))
NOITE = Radiobutton(HORARIO, text="NOITE", font=['Arial', '8'], variable=g_Horario, value="NOITE")
NOITE.grid(row=0, column=2)

##### DOCUMENTAÇÃO #####
DOCUMENTOS = LabelFrame(FORMULARIO, text='DOCUMENTAÇÃO:')
DOCUMENTOS.grid(row=5, column=0, columnspan=4, padx=5, pady=5, sticky='nw')

Label(DOCUMENTOS, text='LOCALIZAÇÃO:').grid(row=0, column=0, sticky='w', padx=(20,0))
LOCALIZACAO = tk.Entry(DOCUMENTOS, width=50)
LOCALIZACAO.grid(row=0, column=0, columnspan=3)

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
BATISMO_DOC = Checkbutton(DOCUMENTOS, text="CERTIDÃO DE BATISMO", variable=BATISMO_DOC_VF)
BATISMO_DOC.grid(row=1, column=0, sticky='w', pady=(10,0), padx=(360,0), columnspan=4)

PAD_MAD_DOC_VF = tk.BooleanVar()
DOC_CRISMA_PADRINHO = Checkbutton(DOCUMENTOS, text="CERTIDÃO DE CRISMA PAD/MAD", variable=PAD_MAD_DOC_VF)
DOC_CRISMA_PADRINHO.grid(row=1, column=0, sticky='w', pady=(10,0), padx=(520,20), columnspan=4)


##### CORRECAO DE ESPAÇO INFERIOR #####
LabelFrame(FORMULARIO).grid(row=4, column=0, padx=5, pady=(0,50), sticky='nw')

MESAGENS = Label(text='', font=['Arial', '10', 'bold'])
MESAGENS.place(x=450, y=600)

######################################################################################################
############################################### BOTOES ###############################################
######################################################################################################
BOTOES = LabelFrame(bd=0)
BOTOES.place(x=60, y=615)

BOTOES1 = LabelFrame(bd=0)
BOTOES1.place(x=55, y=650)

################################### COR FUNDO DOS BOTOES #############################################
#### Quando teclar enter vai executar botao destacado
def on_enter_key(e, action):
    action()

#### Quando o mouse sair de cima do botãp mudar para a cor padrão ####
def on_leave(e):
    e.widget.config(bg='SystemButtonFace')

############ BT PESQUISAR ###########
def on_enter_pesquisar(e):
    e.widget.config(bg='lightblue')

BT_PESQUISAR = tk.Button(text="PESQUISAR", font=['Arial','10', 'bold'], command=Pesquisar, bg='SystemButtonFace')
BT_PESQUISAR.place(y=100, x=620, width=150, height=35)
BT_PESQUISAR.bind("<Enter>", on_enter_pesquisar)
BT_PESQUISAR.bind("<Leave>", on_leave)
BT_PESQUISAR.bind("<Return>", lambda e: on_enter_key(e, Pesquisar))

############ BT CADASTRAR ###########
def on_enter_cadastrar(e):
    e.widget.config(bg='lightgreen')

BT_CADASTRAR = tk.Button(BOTOES, text="CADASTRAR", font=['Arial','10', 'bold'], command=cadastrar_pessoa, bg='SystemButtonFace', width=15)
BT_CADASTRAR.grid(row=0, column=0, padx=(0, 5))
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

############ BT LIMPAR ###########
def on_enter_limpar(e):
    e.widget.config(bg='lightyellow')

BT_RELATORIO = tk.Button(BOTOES, text="LIMPAR", font=['Arial','10', 'bold'], command=Limpar_campos, bg='SystemButtonFace', width=15)
BT_RELATORIO.grid(row=0, column=3, padx=5)
BT_RELATORIO.bind("<Enter>", on_enter_limpar)
BT_RELATORIO.bind("<Leave>", on_leave)
BT_RELATORIO.bind("<Return>", lambda e: on_enter_key(e, Limpar_campos))

############ BT IMRIMIR CRISMA ###########
def on_enter_pesquisar(e):
    e.widget.config(bg='lightblue')

BT_IMP_CRISMA = tk.Button(BOTOES1, text="IMPRIMIR CRISMA", font=['Arial','10', 'bold'], command=imprimir_crisma, bg='SystemButtonFace', width=15)
BT_IMP_CRISMA.grid(row=0, column=0, padx=5)
BT_IMP_CRISMA.bind("<Enter>", on_enter_pesquisar)
BT_IMP_CRISMA.bind("<Leave>", on_leave)
BT_IMP_CRISMA.bind("<Return>", lambda e: on_enter_key(e, imprimir_crisma))

############ BT CRIAR RELATORIO ###########
def on_enter_pesquisar(e):
    e.widget.config(bg='lightblue')

BT_RELATORIO = tk.Button(BOTOES1, text="CRIAR RELATORIO", font=['Arial','10', 'bold'], command=tabela_filtrada_pdf, bg='SystemButtonFace', width=15)
BT_RELATORIO.grid(row=0, column=1, padx=5)
BT_RELATORIO.bind("<Enter>", on_enter_pesquisar)
BT_RELATORIO.bind("<Leave>", on_leave)
BT_RELATORIO.bind("<Return>", lambda e: on_enter_key(e, tabela_filtrada_pdf))


######################################################################################################
######################################## FOCO ENTRY E BOTOES #########################################
######################################################################################################
# Vincular o evento de tecla Enter a cada entrada
inputs = [BUSCAR, NOME, RG, CPF]

for widget in inputs:
    widget.bind("<Return>", enter_pressed)


CRISMA.mainloop()