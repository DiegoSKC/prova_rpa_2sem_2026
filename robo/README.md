# RPA — ContaFacil

## Identificação

- Aluno: Diego Pestana
- RA: 6326097
- Curso: Análise e Desenvolvimento de Sistemas

## Objetivo

Desenvolver um robô para automatizar o processo de contas a pagar da empresa ContaFacil, utilizando Python, validação de dados, automação desktop e integração com sistemas.

## Tecnologias utilizadas

- Python
- Pandas
- OpenPyXL
- PyAutoGUI
- Python-dotenv
- Pytest
- Git e GitHub

## Estrutura do projeto

- `config/`: configurações e variáveis de ambiente.
- `modules/`: módulos responsáveis pelas automações.
- `tests/`: testes automatizados.
- `docs/`: documentação do processo.
- `saida/`: relatórios e evidências.
- `estado/`: pasta destinada ao controle de progresso.
- `main.py`: menu e execução dos módulos.

## Instalação

Crie um ambiente virtual:

```powershell
python -m venv .venv
```

Ative o ambiente:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

## Configuração

As configurações são carregadas por meio de variáveis de ambiente.

O arquivo `.env` contém os parâmetros de execução, limites financeiros e credenciais dos sistemas.

Por segurança, esse arquivo não deve ser versionado.

## Comandos disponíveis

| Comando | Função |
|---|---|
| python main.py | Abre o menu interativo |
| python main.py config | Exibe as configurações |
| python main.py lote | Processa os lotes de pagamento |
| python main.py desktop | Executa a automação do ERP Desktop |

Para executar a automação desktop, o ERP deve estar aberto previamente.

## Regras de negócio

Os pagamentos são classificados como:

- APROVADO
- AUDITORIA
- REJEITADO_CADASTRO
- ERRO_CRITICO
- NAO_PROCESSADO

Os limites de alçada e Marketing são configuráveis.

Erros críticos interrompem o processamento do lote atual.

## Testes automatizados

Para executar os testes:

```powershell
python -m pytest -v -p no:cacheprovider
```

Na última execução, os 17 testes foram aprovados.

## Decisões e limitações

### Decisões técnicas

1. Arquitetura modular: escolhida em vez de concentrar todo o código no main.py, facilitando a manutenção.

2. Decimal para valores financeiros: escolhido em vez de float para reduzir problemas de precisão monetária.

3. Variáveis de ambiente: escolhidas em vez de configurações fixas no código, permitindo alterações sem modificar os módulos.

4. Pytest: escolhido em vez de depender exclusivamente de testes manuais, permitindo verificar automaticamente as regras de negócio.

5. Navegação por teclado no ERP: escolhida em vez de coordenadas fixas do mouse, reduzindo a dependência da resolução da tela.

### Limitações conhecidas

- A automação desktop depende de a janela do ERP permanecer ativa. Uma melhoria seria implementar verificações adicionais de foco e recuperação de falhas.
- O robô desktop ainda não confirma individualmente se cada pagamento foi salvo. Uma melhoria seria verificar a mensagem de confirmação após cada lançamento.
- A retomada automática e o controle de duplicidade entre execuções ainda não foram implementados.

## Funcionalidades pendentes

- Catálogo de preços.
- Portal de fornecedores.
- Processamento de faturas PDF.
- Integração com API.
- Envio de e-mail.
- Idempotência e retomada.

## Documentação

A definição do processo está disponível em `docs/PDD.md`.