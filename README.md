# Mapear Livro-Jogo

Projeto acadêmico de Ciência da Computação voltado à análise computacional de livros-jogos, com identificação de referências narrativas, extração de transições e representação da estrutura de navegação por meio de grafos.

## 1. Objetivo

O Mapear Livro-Jogo tem como objetivo desenvolver uma ferramenta capaz de analisar livros-jogos digitais em PDF e identificar elementos estruturais da narrativa, especialmente:

- Referências numeradas.
- Instruções de navegação entre trechos.
- Condições e ações presentes nas instruções.
- Relações entre diferentes partes da narrativa.
- Estrutura do livro-jogo representada por grafos.

A partir dessas informações, pretende-se permitir a análise da estrutura narrativa, dos caminhos possíveis e das relações entre os trechos de um livro-jogo.

## 2. Funcionamento

O processamento é organizado nas seguintes etapas:

1. **Extração:** leitura do conteúdo textual dos arquivos PDF.
2. **Normalização:** preparação do texto para facilitar o processamento.
3. **Identificação de referências:** reconhecimento das seções numeradas.
4. **Identificação de transições:** detecção de instruções que direcionam o leitor para outras referências.
5. **Classificação:** identificação de eventos e elementos presentes no texto.
6. **Representação:** organização das referências e transições em estruturas de grafo.
7. **Análise:** avaliação das conexões e dos caminhos narrativos.

## 3. Tecnologias utilizadas

- Python 3.14
- PyMuPDF
- NetworkX
- NumPy
- Matplotlib
- pytest
- Ruff
- uv

## 4. Requisitos

Antes de executar o projeto, é necessário possuir:

- Python 3.14 ou superior.
- uv instalado.
- Git (opcional, para clonar o repositório).

## 5. Instalação

Clone o repositório e entre na pasta do projeto:

```bash
git clone <URL_DO_REPOSITORIO>
cd Mapear-Livro-Jogo
```

Sincronize o ambiente e instale as dependências:

```bash
uv sync
```

Esse comando utiliza o `pyproject.toml` e o `uv.lock` para preparar o ambiente.

Para verificar a versão do Python utilizada:

```bash
uv run python --version
```

O resultado esperado é Python 3.14 ou superior.

## 6. Organização do projeto

A organização lógica esperada dos componentes é:

```text
Mapear-Livro-Jogo/
│
├── docs/
│   ├── raw/
│   │   └── arquivos PDF originais
│   │
│   └── processed/
│       └── arquivos processados
│
├── src/
│   └── livroJogo/
│       └── parsing/
│           ├── parser.py
│           ├── referencia.py
│           └── transicao.py
│
├── tests/
│
├── pyproject.toml
├── uv.lock
├── requirements.txt
└── README.md
```

Essa estrutura representa a organização dos componentes e pode ser ajustada conforme a estrutura efetiva do repositório.

## 7. Como executar o projeto

Os comandos devem ser executados a partir da raiz do repositório.

### 7.1. Executar o programa principal

Caso o ponto de entrada `tcc_2:main` esteja configurado no `pyproject.toml`, execute:

```bash
uv run tcc-2
```

Esse comando utiliza o script definido na configuração do projeto.

### 7.2. Executar um módulo Python

Para executar um arquivo Python diretamente:

```bash
uv run python caminho/do/arquivo.py
```

Por exemplo, caso exista um script principal na raiz:

```bash
uv run python main.py
```

A execução direta depende de o arquivo possuir um ponto de entrada executável.

### 7.3. Processar os livros

Os arquivos PDF utilizados como entrada devem estar disponíveis no diretório de documentos definido pela configuração do projeto.

Livros utilizados no desenvolvimento:

- *A Cidadela do Caos*.
- *O Feiticeiro da Montanha de Fogo*.

O processamento deve seguir o fluxo de extração, identificação de referências, detecção de transições e construção da representação narrativa.

A execução automatizada desse fluxo depende da função principal e da integração entre os módulos de processamento.

## 8. Testes

O projeto utiliza pytest para executar os testes automatizados.

Execute todos os testes:

```bash
uv run pytest
```

Para obter informações detalhadas:

```bash
uv run pytest -v
```

Para executar os testes de um arquivo específico:

```bash
uv run pytest tests/test_parser.py -v
```

## 9. Análise estática e qualidade do código

O Ruff é utilizado para verificar problemas de estilo e possíveis erros no código.

Verificar o projeto:

```bash
uv run ruff check .
```

Corrigir automaticamente problemas que possam ser corrigidos:

```bash
uv run ruff check . --fix
```

Formatar o código:

```bash
uv run ruff format .
```

Verificar a formatação sem modificar os arquivos:

```bash
uv run ruff format . --check
```

## 10. Desenvolvimento

Para adicionar novas funcionalidades, recomenda-se manter a separação entre os componentes:

- `parser.py`: coordenação do processamento e integração dos componentes.
- `referencia.py`: identificação e tratamento das referências numeradas.
- `transicao.py`: identificação e interpretação das transições narrativas.

Novas funcionalidades devem possuir testes automatizados para verificar o comportamento esperado e evitar regressões.

## 11. Limitações

A identificação de referências e transições é baseada em regras de processamento textual. Dessa forma, existem desafios relacionados a:

- Variações na formatação dos livros.
- Diferenças na extração textual dos PDFs.
- Instruções narrativas com construções linguísticas ambíguas.
- Referências duplicadas ou incorretamente identificadas.
- Transições condicionais e instruções com múltiplos destinos.

Os resultados precisam ser validados em relação ao conteúdo original dos livros.

## 12. Trabalhos futuros

Entre as possibilidades de evolução estão:

- Aprimoramento da identificação automática de referências.
- Melhoria na interpretação de instruções narrativas.
- Classificação mais precisa de condições e ações.
- Construção e visualização dos grafos narrativos.
- Análise de caminhos, ciclos, conectividade e acessibilidade.
- Avaliação dos resultados com métricas e validação manual.
- Ampliação da quantidade de livros utilizados nos experimentos.

## 13. Contexto acadêmico

O Mapear Livro-Jogo é desenvolvido como projeto acadêmico no curso de Ciência da Computação da Universidade do Estado do Rio de Janeiro (UERJ).

A proposta envolve a aplicação de técnicas de processamento de texto, algoritmos de grafos e análise computacional de estruturas narrativas.