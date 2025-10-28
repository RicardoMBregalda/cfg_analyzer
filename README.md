# Analisador de Código de 3 Endereços e Construtor de CFG

Um analisador léxico e sintático que identifica blocos básicos e constrói o Grafo de Fluxo de Controle (CFG) a partir de código de três endereços.

## Descrição

Este projeto implementa um analisador que:

- **Lê** código de três endereços de um arquivo texto
- **Identifica** automaticamente blocos básicos seguindo as regras de análise de fluxo
- **Constrói** o Grafo de Fluxo de Controle (CFG) determinando sucessores de cada bloco
- **Gera** um arquivo de saída com o CFG formatado

## Características

### Tipos de Instrução Suportados

1. **Labels**: Marcadores de destino para desvios

   ```
   label_inicio:
   loop:
   label_fim:
   ```

2. **Atribuições de 1 operando**: Atribuição simples

   ```
   x = 10
   y = z
   ```

3. **Atribuições de 2 operandos**: Operações aritméticas

   ```
   t0 = a + b
   result = x * 2
   t1 = y - 5
   ```

4. **Desvios Condicionais**: Testa condição e desvia

   ```
   if x > 0 goto label_positivo
   if a == b goto label_igual
   ```

5. **Desvios Incondicionais**: Desvia sempre
   ```
   goto label_fim
   goto loop
   ```

## Requisitos

- Python 3.7 ou superior
- Bibliotecas padrão: `re`, `typing`, `dataclasses`

## Instalação

Não há dependências externas. Basta ter Python instalado:

```bash
python --version  # Deve ser 3.7+
```

## Como Usar

### 1. Preparar o arquivo de entrada

Crie um arquivo `input_code.txt` com seu código de três endereços:

```
x = 10
y = 5
z = 0
if x > y goto label_maior
t0 = x + y
z = t0
goto label_fim
label_maior:
t2 = x * 2
if t2 > 15 goto label_sub
t1 = y + 1
goto label_fim
label_sub:
t1 = x - y
z = t1
label_fim:
result = z
```

### 2. Executar o analisador

```bash
python cfg_analyzer.py
```

### 3. Verificar a saída

Arquivo `cfg_output.txt`\*\*: Contém o CFG formatado

```
Bloco 1: succs { 2 3 }
Bloco 2: succs { 5 }
Bloco 3: succs { 4 5 }
Bloco 4: succs { 5 }
Bloco 5: succs { }


Bloco 1:
x = 10
y = 5
z = 0
if x > y goto label_maior

Bloco 2:
t0 = x + y
z = t0
goto label_fim
...
```

## Formato de Saída

### Cabeçalho (Header)

Lista todos os blocos com seus sucessores:

```
Bloco 1: succs { 2 3 }
Bloco 2: succs { 5 }
Bloco 3: succs { 4 5 }
```

### Corpo (Body)

Detalha cada bloco com suas instruções:

```
Bloco 1:
x = 10
y = 5
if x > 0 goto label_positivo
```

## Arquitetura

### Estrutura de Classes

```
BasicBlock
├── id: int                    # Identificador único do bloco
├── label: Optional[str]       # Label associado (se houver)
├── instructions: List[str]    # Instruções do bloco
├── successors: Set[int]       # IDs dos blocos sucessores
└── start_line: int            # Linha inicial (debug)

ThreeAddressCodeAnalyzer
├── blocks: List[BasicBlock]           # Lista de blocos
├── label_to_block: Dict[str, int]     # Mapa label → block_id
└── instructions: List[str]            # Instruções do código
```

### Fluxo de Execução

```
1. read_file()
   └─> Lê e limpa o arquivo de entrada

2. find_basic_block_boundaries()
   └─> Identifica onde começam os blocos básicos

3. create_basic_blocks()
   └─> Cria objetos BasicBlock e mapeia labels

4. build_cfg()
   └─> Determina sucessores de cada bloco

5. write_output()
   └─> Gera arquivo com CFG formatado
```

## Regras de Blocos Básicos

### Um bloco básico COMEÇA em:

- Primeira instrução do programa
- Qualquer label (destino potencial de desvio)
- Instrução imediatamente após um desvio

### Um bloco básico TERMINA em:

- Desvio condicional ou incondicional
- Instrução anterior a um label

### Sucessores:

- **Desvio Condicional**: 2 sucessores
  - Destino do `goto` (branch taken)
  - Próximo bloco (fall-through)
- **Desvio Incondicional**: 1 sucessor
  - Destino do `goto`
- **Instrução Normal**: 1 sucessor
  - Próximo bloco sequencial

## Exemplos

### Exemplo 1: If-Then-Else

**Entrada:**

```
a = 5
if a > 0 goto positivo
negativo = 1
goto fim
positivo:
positivo = 1
fim:
result = a
```

**Saída (CFG):**

```
Bloco 1: succs { 2 3 }
Bloco 2: succs { 4 }
Bloco 3: succs { 4 }
Bloco 4: succs { }
```

### Exemplo 2: Loop

**Entrada:**

```
i = 0
loop:
t0 = i + 1
i = t0
if i < 10 goto loop
done = 1
```

**Saída (CFG):**

```
Bloco 1: succs { 2 }
Bloco 2: succs { 2 3 }
Bloco 3: succs { }
```

## Notas Técnicas

### Parser Manual

- Não utiliza bibliotecas de parsing externas
- Implementado com expressões regulares simples
- Cada tipo de instrução tem seu padrão regex específico

### Limitações

- Labels devem ser únicos
- Formato de instrução deve ser consistente
- Não suporta comentários no código
- Não valida semântica (apenas sintaxe)

### Complexidade

- **Tempo**: O(n) onde n é o número de instruções
- **Espaço**: O(n) para armazenar instruções e blocos

## Autores

- Ricardo Bregalda [GitHub](https://github.com/RicardoMBregalda)

- Matheus Tregnago [GitHub](https://github.com/USUARIO)
