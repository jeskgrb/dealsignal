# DealSignal

**Aplicação online:** https://dealsignal-jessica.streamlit.app

Aplicação de Jéssica Castro para priorizar oportunidades comerciais por probabilidade
de fechamento, receita esperada e sinais de fricção. Este repositório é independente
do desafio onde o projeto foi criado.

## Executar o painel

Use **Python 3.12**. Na pasta do projeto:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Acesse http://localhost:8501. No Windows, ative o ambiente com
`.venv\Scripts\Activate.ps1`.

O painel já inclui `data/results.csv` e funciona sem executar o treinamento,
sem iniciar a API e sem configurar chaves. Os dados são a base de demonstração
preservada do projeto original; o painel não sincroniza com um CRM.
Todas as pessoas com acesso à aplicação veem essa mesma base.

## Publicar para outras pessoas

O caminho recomendado é **Streamlit Community Cloud**:

1. Entre em https://share.streamlit.io com a conta GitHub `jeskgrb`.
2. Clique em **Create app** e selecione o repositório `jeskgrb/dealsignal`.
3. Preencha **Branch**: `main` e **Main file path**: `streamlit_app.py`.
4. Em **Advanced settings**, selecione **Python 3.12**.
5. Escolha um endereço disponível e clique em **Deploy**.
6. Em **Sharing**, permita acesso público para compartilhar o link com qualquer pessoa.

A configuração de Python precisa ser escolhida na plataforma; `.python-version`
registra a versão local, mas não substitui essa escolha no Streamlit Cloud.
Se o código estiver em um repositório privado, autorize o Streamlit a acessá-lo.
O endereço antigo `dealsignal.streamlit.app` pode continuar associado à aplicação
anterior; use um endereço novo para publicar sem interrompê-la.

A publicação executa somente o painel. Não é necessário contratar um servidor
para testar esse caminho. Consulte a documentação e os limites atuais do serviço:
https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

### IA opcional

Sem `GROQ_API_KEY`, a análise usa as regras do próprio DealSignal.
Para ativar os textos gerados por IA, adicione em **App settings > Secrets**:

```toml
GROQ_API_KEY = "sua_chave"
```

Localmente, copie `.streamlit/secrets.example.toml` para `.streamlit/secrets.toml`
e configure a chave. Nunca envie esse arquivo para o GitHub.

### Outros servidores com Docker

```bash
docker build -t dealsignal .
docker run --rm -p 8501:8501 dealsignal
```

O contêiner aceita a variável `PORT` da hospedagem e escuta em `0.0.0.0`.
O endpoint de saúde é `/_stcore/health`. O Dockerfile publica somente o painel.

## API e treinamento opcionais

```bash
python -m pip install -r requirements-full.txt
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Documentação da API: http://127.0.0.1:8000/docs.
Os artefatos treinados estão incluídos; `scikit-learn==1.6.1` corresponde à versão
registrada nesses arquivos.
A API contém envio de e-mail e não implementa autenticação; mantenha-a local
até adicionar controle de acesso antes de publicá-la na internet.

Para atualizar o processamento dos CSVs ou refazer o treinamento:

```bash
python run_pipeline.py
python run_pipeline.py --force-train
```

Esses comandos sobrescrevem os resultados e, no segundo caso, os artefatos do modelo.
Não são necessários para abrir ou publicar o painel.
Os scripts de experimentos que usam XGBoost exigem a instalação adicional de `xgboost`.

As integrações de enriquecimento e e-mail leem variáveis de ambiente.
Use `.env.example` como referência; o código não carrega `.env` automaticamente.
Configure essas variáveis no terminal ou na hospedagem.

## Verificação

```bash
python -m unittest discover -s tests -v
```

Os testes de painel usam `requirements.txt`; para executar também os testes da API,
instale `requirements-full.txt`. Nenhum teste envia e-mail ou chama um serviço de IA.

## Documentação

- [Arquitetura e funcionalidades](docs/architecture.md)
- [Origem e extração](ORIGIN.md)
- [Registro de desenvolvimento](process-log/DealSignal_Process_Log.md)
- [Licença MIT original](LICENSE)
