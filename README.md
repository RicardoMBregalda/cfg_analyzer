# Analisador de Código de 3 Endereços - Construtor de CFG

Analisador simples que identifica blocos básicos e constrói o Grafo de Fluxo de Controle (CFG) a partir de código de três endereços.

## Descrição

Este projeto:

- **Lê** código de três endereços de um arquivo
- **Identifica** blocos básicos automaticamente
- **Constrói** o CFG determinando os sucessores de cada bloco
- **Gera** arquivo de saída com o CFG formatado

## Tipos de Instrução

1. **Labels**: Destinos de desvios
   ```
   loop:
   fim:
   ```

2. **Atribuições**: Operações simples ou aritméticas
   ```
   x = 10
   t0 = a + b
   ```

3. **Desvios Condicionais**: if + goto
   ```
   if x > 0 goto label_positivo
   ```

4. **Desvios Incondicionais**: goto
   ```
   goto fim
   ```

## Requisitos

- Python 3.6 ou superior
- Sem dependências externas

## Instalação

Basta ter Python instalado:

```bash
python --version
```

## Como Usar

### 1. Criar arquivo de entrada

Crie `instrucoes.txt` com o código de três endereços:

```
x = 10
y = 5
if x > y goto maior
x = x + y
goto fim
maior:
x = x * 2
fim:
result = x
```

### 2. Executar

```bash
python cfg_analyzer.py
```

### 3. Ver resultado

Arquivo `saida.txt` contém o CFG:

```
Bloco 1: succs { 2 3 }
Bloco 2: succs { 4 }
Bloco 3: succs { 4 }
Bloco 4: succs { }

Bloco 1:
x = 10
y = 5
if x > y goto maior
...
```

## Formato de Saída

**Cabeçalho**: Lista blocos e sucessores
```
Bloco 1: succs { 2 3 }
Bloco 2: succs { 4 }
```

**Corpo**: Instruções de cada bloco
```
Bloco 1:
x = 10
if x > 0 goto positivo
```

## Como Funciona

### Estrutura Principal

- **BlocoBasico**: classe com id, label, instruções e sucessores
- **Funções**: processam instruções e montam o CFG

### Fluxo

1. Lê arquivo e limpa linhas vazias
2. Identifica onde começam os blocos (labels, após gotos)
3. Cria blocos e mapeia labels
4. Conecta blocos definindo sucessores
5. Salva CFG formatado

## Regras de Blocos

**Bloco começa em:**
- Primeira instrução
- Labels
- Linha após goto/if goto

**Sucessores:**
- **if goto**: 2 sucessores (destino + próximo)
- **goto**: 1 sucessor (destino)
- **instrução normal**: 1 sucessor (próximo)

## Exemplos

**If-Then-Else:**
```
a = 5
if a > 0 goto positivo
a = 0
goto fim
positivo:
a = 1
fim:
```
Resultado: 4 blocos

**Loop:**
```
i = 0
loop:
i = i + 1
if i < 10 goto loop
```
Resultado: 2 blocos (loop volta para si mesmo)

## Limitações

- Labels devem ser únicos
- Não valida semântica
- Não suporta comentários

## Autores

- Ricardo Bregalda [GitHub](https://github.com/RicardoMBregalda)

- Matheus Tregnago [GitHub](https://github.com/USUARIO)
