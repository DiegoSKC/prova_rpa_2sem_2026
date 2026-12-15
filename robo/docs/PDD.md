# PDD — Process Definition Document

## Automação de Contas a Pagar — ContaFacil

**Aluno:** Diego Pestana  
**RA:** 6326097

## 1. Objetivo

Automatizar o processo de contas a pagar da empresa ContaFacil, reduzindo atividades manuais, erros de digitação e o tempo necessário para processar pagamentos.

O robô utiliza Python para validar informações, aplicar regras de negócio, registrar pagamentos e gerar relatórios.

## 2. Matriz de viabilidade

| Processo | Regras claras | Dados estruturados | Volume | Repetição | Estabilidade | Decisão |
|---|---|---|---|---|---|---|
| Lotes de pagamento | Alta | Alta | Alto | Alta | Alta | Automatizar |
| ERP Desktop | Alta | Alta | Alto | Alta | Média | Automatizar |
| Portal de fornecedores | Alta | Alta | Alto | Alta | Média | Automatizar |
| Catálogo de preços | Alta | Média | Alto | Alta | Média | Automatizar |
| Leitura de faturas PDF | Alta | Média | Alto | Alta | Média | Automatizar parcialmente |
| Lançamentos via API | Alta | Alta | Alto | Alta | Alta | Automatizar |
| Envio de e-mail | Alta | Alta | Médio | Alta | Alta | Automatizar |
| Auditoria de pagamentos | Parcial | Média | Variável | Média | Média | Manter revisão humana |

Os processos repetitivos e com regras bem definidas são adequados para automação. Pagamentos que exigem análise financeira ou apresentam inconsistências devem ser encaminhados para um responsável humano.

## 3. Processo atual — AS-IS

1. O funcionário recebe os lotes de pagamentos.
2. Consulta o cadastro dos fornecedores.
3. Valida documentos, valores e vencimentos.
4. Verifica os limites de aprovação.
5. Digita manualmente os pagamentos no ERP.
6. Consulta as pendências no portal de fornecedores.
7. Pesquisa preços no catálogo.
8. Analisa as faturas em PDF.
9. Gera relatórios e comunica os responsáveis.

Esse processo está sujeito a erros de digitação, duplicidade de registros e demora na execução.

## 4. Processo proposto — TO-BE

1. O robô carrega as configurações do ambiente.
2. Realiza a leitura dos arquivos de pagamentos.
3. Normaliza os valores, documentos e datas.
4. Aplica as regras de negócio.
5. Classifica os pagamentos conforme seus respectivos status.
6. Gera um relatório CSV.
7. Realiza os lançamentos aprovados no ERP Desktop.
8. Consulta o catálogo de preços.
9. Extrai informações das faturas em PDF.
10. Realiza lançamentos pela API.
11. Consulta e aprova pendências permitidas no portal.
12. Envia um resumo da execução por e-mail.

As etapas de catálogo, PDF, API, portal e e-mail fazem parte do processo proposto e ainda estão pendentes de implementação.

## 5. Regras de negócio

| Status | Regra |
|---|---|
| APROVADO | Pagamento válido dentro dos limites configurados. |
| AUDITORIA | Pagamento acima do limite de alçada ou do limite específico de Marketing. |
| REJEITADO_CADASTRO | Pagamento com CNPJ inválido. |
| ERRO_CRITICO | Valor inválido, negativo ou igual a zero. |
| NAO_PROCESSADO | Pagamento posterior a um erro crítico no mesmo lote. |
| AGUARDANDO_HUMANO | Pendência do portal que ultrapassa o limite de aprovação automática. |

Os limites financeiros devem ser configuráveis por meio de variáveis de ambiente.

Quando ocorre um erro crítico, o processamento do lote atual é interrompido, mas os demais lotes podem continuar sendo processados.

## 6. Sistemas, entradas e saídas

| Sistema | Tecnologia | Entrada | Saída |
|---|---|---|---|
| Processamento de lotes | Python e Pandas | CSV e Excel | lote_resultado.csv |
| ERP Desktop | PyAutoGUI | Pagamentos aprovados | Registros e evidências |
| Portal de fornecedores | Selenium | Pendências financeiras | CSV de pendências e aprovações |
| Catálogo | Requests e BeautifulSoup | Páginas HTML | catalogo.csv |
| Faturas | PDF, Regex e Pandas | Arquivos PDF | relatorio_faturas.xlsx |
| API ERP | Requests | Dados das faturas | lancamentos_erp.csv |
| E-mail | SMTP | Relatórios | Mensagem com anexo |

As credenciais devem ser armazenadas em variáveis de ambiente ou no arquivo .env, que não deve ser enviado ao GitHub.

## 7. Controles e riscos

| Risco | Controle proposto |
|---|---|
| Pagamentos acima da alçada | Encaminhamento para auditoria humana. |
| Documentos inválidos | Validação do CNPJ antes do lançamento. |
| Valores incorretos | Normalização e validação dos valores. |
| Exposição de credenciais | Utilização de variáveis de ambiente. |
| Pagamentos duplicados | Verificação dos registros e controle de estado. |
| Interrupção da execução | Registro do progresso para permitir retomada. |
| Falha nos sistemas | Tratamento de exceções e registro de logs. |
| Mudanças na interface | Revisão dos seletores e da automação desktop. |

### 7.1. Limite de alçada

O limite de alçada deve ser definido pelo responsável financeiro da empresa. O robô não deve aprovar pagamentos que ultrapassem esse limite.

### 7.2. Segregação de funções

Permitir que o mesmo robô realize lançamentos e aprovações pode aumentar o risco de pagamentos indevidos.

Recomenda-se separar as permissões de lançamento e aprovação, mantendo a supervisão humana para operações de maior risco.

### 7.3. Idempotência e retomada

Como melhoria, o robô deverá armazenar os itens concluídos em um arquivo estado.json, evitando a repetição de operações.

Caso o estado local indique que um pagamento foi lançado, mas o ERP não possua o registro, a divergência deverá ser investigada antes de realizar um novo lançamento.

Esse controle ainda não está implementado.

## 8. Testes automatizados

Foram executados 17 testes automatizados utilizando Pytest, todos aprovados.

Os testes verificam:

- Validação de CNPJ.
- Normalização de valores.
- Normalização de datas.
- Aprovação de pagamentos.
- Limite de alçada.
- Regra de Marketing.
- Valores inválidos.
- Interrupção do lote por erro crítico.

## 9. Conclusão

A automação proposta busca melhorar a eficiência do processo de contas a pagar, reduzir erros operacionais e aumentar a rastreabilidade das operações.

O projeto utiliza uma arquitetura modular, permitindo a implementação gradual de novas funcionalidades e facilitando a manutenção do código.