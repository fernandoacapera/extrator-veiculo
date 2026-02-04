import streamlit as st
import pandas as pd
import main  # Certifique-se que o main.py está na mesma pasta
from io import BytesIO

# Configuração da página
st.set_page_config(page_title='Extração Veicular Checkpro', layout='wide')

st.title('🚗 Extração de Dados Veiculares')
st.markdown('Envie os PDFs do Checkpro para gerar uma planilha consolidada.')

# Upload de múltiplos arquivos
uploaded_files = st.file_uploader(
    "Arraste ou selecione os arquivos PDF", 
    type="pdf", 
    accept_multiple_files=True
)

if st.button("🚀 Processar Arquivos"):
    if uploaded_files:
        all_data = []
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Container para logs de erro
        error_container = st.container()

        for i, file in enumerate(uploaded_files):
            status_text.text(f"Processando: {file.name} ({i+1}/{len(uploaded_files)})")
            
            try:
                # O pdfplumber aceita o arquivo do Streamlit diretamente
                extracted_data = main.Dados(file)
                
                # Sua função retorna uma lista [{}], usamos extend para achatar a lista final
                all_data.extend(extracted_data)
                
            except AttributeError as e:
                error_container.error(f"❌ Erro de formato no arquivo **{file.name}**: Algum campo esperado não foi encontrado no PDF.")
            except Exception as e:
                error_container.error(f"⚠️ Erro inesperado em **{file.name}**: {e}")
            
            progress_bar.progress((i + 1) / len(uploaded_files))

        if all_data:
            st.success("✅ Extração concluída!")
            df = pd.DataFrame(all_data)
            
            # Mostra prévia
            st.subheader("Prévia dos dados extraídos")
            st.dataframe(df)

            # Preparação do Excel em memória
            output = BytesIO()
            with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                df.to_excel(writer, index=False, sheet_name='Dados')
            
            st.download_button(
                label="📥 Baixar Planilha Excel",
                data=output.getvalue(),
                file_name="dados_veiculares.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
    else:
        st.warning("Selecione pelo menos um arquivo PDF.")