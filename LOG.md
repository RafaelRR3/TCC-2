# Log de decisões arquiteturais — Mapear Livro-Jogo

**Projeto:** Mapear Livro-Jogo  
**Documento:** Registro de decisões arquiteturais  
**Status:** Em desenvolvimento conceitual

---

## 1. Separação entre interpretação e simulação

**Decisão:** O parser e o simulador serão componentes independentes.

- **Parser:** interpreta o texto do livro e extrai sua estrutura.
- **Simulador:** executa as mecânicas e atualiza o estado individual do jogador.
- **Módulo de regras:** fornece as regras específicas da obra para o simulador.

O parser não deve executar as ações do jogador nem decidir resultados que dependam do estado da partida.

## 2. Arquitetura modular

**Decisão:** Cada mecânica terá seu próprio módulo, mas todos utilizarão estruturas padronizadas para comunicação.

Exemplos de módulos:
- Inventário.
- Combate.
- Atributos do jogador.
- Ouro e tesouros.
- Chaves.
- Poções e consumíveis.
- Condições e transições.

Essa organização permitirá desenvolver, testar e modificar cada mecânica independentemente.

## 3. Estrutura padronizada de eventos

**Decisão:** Os eventos extraídos pelo parser terão os seguintes campos:

| Campo | Responsabilidade |
|---|---|
| Tipo | Categoria do evento |
| Alvo | Entidade ou atributo afetado |
| Valor | Quantidade ou informação envolvida |
| Origem | Referência do livro |
| Operação | Ação que deverá ser executada |

Exemplos de operações: adicionar, remover, atualizar e consumir.

O parser identifica a operação, enquanto o simulador a executa.

## 4. Condições e ramificações

**Decisão:** O parser deve identificar as condições e seus respectivos caminhos, sem decidir qual caminho o jogador seguirá.

Exemplo:

- Condição verdadeira: destino 120.
- Condição falsa: destino 85.

O simulador consulta o estado do jogador e determina qual ramificação deve ser executada.

## 5. Estado individual do jogador

**Decisão:** Cada partida terá seu próprio estado.

O estado poderá armazenar:
- Inventário.
- Quantidade de ouro.
- Chaves.
- Atributos e habilidades.
- Itens adquiridos e perdidos.
- Histórico de eventos.
- Referências visitadas.
- Caminho percorrido.

Uma mesma passagem poderá produzir resultados diferentes dependendo do estado do jogador.

## 6. Entidades e atributos dos itens

**Decisão:** As entidades terão uma estrutura própria, incluindo atributos além do nome.

Exemplos:
- Nome.
- Tipo.
- Material.
- Quantidade.
- Propriedades especiais.
- Identificador único.

O sistema deverá registrar as ocorrências das entidades nas referências, permitindo consultar onde e como cada uma apareceu.

## 7. Resolução de correferência

**Decisão:** O sistema deverá reconhecer expressões diferentes que representem a mesma entidade.

Exemplo:
- Espada.
- Espada de prata.
- Sua arma.

A resolução deverá combinar:

1. Contexto narrativo.
2. Histórico das referências.
3. Estado atual e inventário do jogador.

### 7.1 Identificação de inconsistências

Quando o contexto narrativo apontar para uma entidade que não existe no inventário do jogador:

- Registrar a inconsistência.
- Não associar automaticamente a expressão a outro objeto.
- Não executar a operação sobre uma entidade cuja identidade não foi resolvida.
- Permitir que a simulação continue quando possível.

**Princípio:** o sistema não deve inventar associações sem evidências suficientes.

### 7.2 Múltiplas referências

Uma entidade poderá estar associada a diversas referências do livro.

O sistema deverá manter sua identidade ao longo da narrativa e acompanhar as mudanças de estado conforme as interações do jogador.

## 8. Regras específicas de cada livro

**Decisão:** O simulador será genérico, enquanto cada livro terá seu próprio conjunto de regras.

Exemplo:

- Livro A: permite carregar uma espada.
- Livro B: permite carregar até três espadas.

O simulador consulta o conjunto de regras correspondente à obra durante a execução.

As regras não deverão ficar espalhadas diretamente pelo código do simulador.

## 9. Regras explícitas e implícitas

**Decisão:** O sistema deverá identificar tanto regras explicitamente declaradas quanto regras implícitas.

### 9.1 Regras explícitas

São aquelas declaradas diretamente pelo livro.

Exemplo: uma instrução que determina uma quantidade máxima de itens.

### 9.2 Regras implícitas

São aquelas deduzidas a partir do contexto narrativo, de comportamentos recorrentes ou de diferentes passagens.

O sistema deverá registrar que essas regras foram inferidas, e não declaradas diretamente.

### 9.3 Confiança das regras inferidas

**Decisão:** Cada regra inferida deverá possuir:

- Pontuação de confiança.
- Evidências textuais que justificam a inferência.
- Referências de origem.
- Indicação de possíveis contradições.
- Classificação como regra inferida.

A pontuação deverá considerar não apenas a quantidade de evidências, mas também sua qualidade, origem e consistência.

### 9.4 Execução automática

**Decisão:** Regras inferidas com confiança alta poderão ser executadas normalmente pelo simulador, sem confirmação humana prévia.

Regras com confiança insuficiente não deverão ser tratadas automaticamente como regras confirmadas.

---

## 10. Questões ainda em aberto

1. Como calcular a pontuação de confiança das regras inferidas?
2. Qual será o limite mínimo de confiança para permitir execução automática?
3. Como tratar evidências contraditórias?
4. Como representar regras que dependem de outras regras?
5. Como permitir revisão manual das regras inferidas?
6. Como identificar regras que mudam conforme o contexto da partida?
7. Como representar substituição, descarte e aquisição de itens?
8. Como distinguir uma entidade narrativa de um objeto efetivamente pertencente ao jogador?

---

## 11. Princípios arquiteturais estabelecidos

- Separação entre parser e simulador.
- Modularidade das mecânicas.
- Estruturas padronizadas de eventos.
- Estado independente por jogador.
- Identidade persistente das entidades.
- Resolução de correferência baseada em contexto e estado.
- Registro de inconsistências e ambiguidades.
- Simulador genérico e regras específicas por livro.
- Identificação de regras explícitas e inferidas.
- Execução automática de regras inferidas com alta confiança.
- Rastreabilidade das decisões por meio das evidências textuais.

**Status geral:** arquitetura conceitual em desenvolvimento. As decisões acima representam o entendimento atual do projeto, não uma implementação já validada.