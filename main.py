import pypdf
import re
import warnings

# Tenta silenciar avisos se possível
warnings.filterwarnings("ignore")

def Dados(pdf_file):
    # Função auxiliar para limpar o texto
    def limpar_texto(texto):
        if not texto: return "Não informado"
        return texto.strip()

    # Função para extrair valor baseado em um rótulo (Regex)
    def buscar(texto_completo, rotulo):
        # Procura por: RÓTULO + (espaços/quebras) + (VALOR ATÉ O FIM DA LINHA)
        # O padrão (?:\n|$) garante que pegamos até a quebra de linha
        # O re.IGNORECASE deixa a busca insensível a maiúsculas/minúsculas
        pattern = re.escape(rotulo) + r'[:\s]*\n\s*(.+?)(?:\n|$)'
        match = re.search(pattern, texto_completo, re.IGNORECASE)
        
        if match:
            valor = match.group(1).strip()
            # Validação simples: se o valor parece ser outro rótulo (tudo maiúsculo e termina com :), ignora
            if valor.isupper() and valor.endswith(':'):
                return "Não informado"
            return limpar_texto(valor)
        return "Não informado"

    # Leitura do PDF
    try:
        reader = pypdf.PdfReader(pdf_file)
        
        # Concatena texto de todas as páginas para busca global
        texto_paginas = []
        for page in reader.pages:
            texto_paginas.append(page.extract_text())
        
        texto_completo = "\n".join(texto_paginas)

    except Exception as e:
        return [{'Erro': f'Falha ao ler PDF: {str(e)}'}]

    # --- EXTRAÇÃO DOS DADOS ---
    # A ordem aqui não importa para a extração, mas importa para organizar o código
    
    # Identificadores
    placa = buscar(texto_completo, "PLACA")
    renavam = buscar(texto_completo, "RENAVAM")
    chassi = buscar(texto_completo, "CHASSI")
    motor = buscar(texto_completo, "MOTOR")
    
    # Detalhes do Veículo
    municipio = buscar(texto_completo, "MUNICÍPIO/UF")
    marca = buscar(texto_completo, "MARCA/MODELO")
    cor = buscar(texto_completo, "COR")
    ano = buscar(texto_completo, "ANO FAB./MODELO")
    combustivel = buscar(texto_completo, "COMBUSTÍVEL")
    situacao = buscar(texto_completo, "SITUAÇÃO DO VEÍCULO")
    categoria = buscar(texto_completo, "CATEGORIA")
    
    # Proprietário (O rótulo no PDF é "PROPRIETÁRIO:", diferente de "PROPRIETÁRIO DO VEÍCULO")
    proprietario = buscar(texto_completo, "PROPRIETÁRIO")
    doc_proprietario = buscar(texto_completo, "Nº DO DOCUMENTO")
    prop_anterior = buscar(texto_completo, "PROPRIETÁRIO ANTERIOR")
    
    # Financeiro (Página 2)
    # Valores vêm logo após os rótulos específicos
    val_ipva = buscar(texto_completo, "VALOR IPVA")
    val_licenc = buscar(texto_completo, "VALOR LICENC.")
    val_multas = buscar(texto_completo, "VALOR MULTAS")
    emissao_crlv = buscar(texto_completo, "EMISSÃO DO CRLV")

    # Montagem do Dicionário (Ordem das Colunas no Excel)
    dados = [{
        'Placa': placa,
        'Renavam': renavam,
        'Marca/Modelo': marca,
        'Cor': cor,
        'Ano Fab/Modelo': ano,
        'Município': municipio,
        'Proprietário': proprietario,
        'N° do Documento': doc_proprietario,
        'Proprietário Anterior': prop_anterior,
        'Chassi': chassi,
        'Motor': motor,
        'Situação': situacao,
        'Categoria': categoria,
        'Emissão CRLV': emissao_crlv,
        'Valor IPVA': val_ipva,
        'Valor Licenciamento': val_licenc,
        'Valor Multas': val_multas
    }]

    return dados