import re

# Bloco básico do CFG
class BasicBlock:
    def __init__(self, block_id):
        self.id = block_id
        self.label = None  # label do bloco (ex: loop:)
        self.instructions = []  # lista de instruções
        self.successors = set()  # próximos blocos

# Analisador de código
class Analyzer:
    def __init__(self):
        self.blocks = []
        self.label_to_block = {}  # mapeia label -> id do bloco
    
    # Lê arquivo e retorna linhas não vazias
    def read_file(self, filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return [line.strip() for line in f if line.strip()]
        except:
            print(f"Erro ao ler {filename}")
            return []
    
    # Verifica se é label (ex: loop:)
    def is_label(self, line):
        return re.match(r'^[\w]+:$', line) is not None
    
    # Verifica se é if goto
    def is_if_goto(self, line):
        return 'if' in line and 'goto' in line
    
    # Verifica se é goto
    def is_goto(self, line):
        return line.startswith('goto')
    
    # Pega o nome do label (ex: loop: -> loop)
    def get_label_name(self, line):
        return line.replace(':', '').strip()
    
    # Pega o destino do goto ou if goto
    def get_goto_target(self, line):
        parts = line.split('goto')
        if len(parts) > 1:
            return parts[1].strip()
        return ""
    
    # Encontra onde começam os blocos
    def find_block_starts(self, instructions):
        starts = [0]  # sempre começa no início
        
        for i, inst in enumerate(instructions):
            # label inicia novo bloco
            if self.is_label(inst):
                starts.append(i)
            
            # linha após goto/if goto inicia novo bloco
            if i > 0:
                prev = instructions[i-1]
                if self.is_goto(prev) or self.is_if_goto(prev):
                    starts.append(i)
        
        return sorted(set(starts))
    
    # Cria os blocos
    def create_blocks(self, instructions):
        starts = self.find_block_starts(instructions)
        
        for i, start in enumerate(starts):
            # fim do bloco = início do próximo ou fim do código
            end = starts[i+1] if i+1 < len(starts) else len(instructions)
            
            block = BasicBlock(i+1)
            
            # adiciona instruções ao bloco
            for j in range(start, end):
                inst = instructions[j]
                block.instructions.append(inst)
                
                # se for label, mapeia label -> bloco
                if self.is_label(inst):
                    label = self.get_label_name(inst)
                    block.label = label
                    self.label_to_block[label] = block.id
            
            self.blocks.append(block)
    
    # Conecta os blocos (define sucessores)
    def connect_blocks(self):
        for i, block in enumerate(self.blocks):
            if not block.instructions:
                continue
            
            last = block.instructions[-1]
            
            # if goto: 2 sucessores (destino do goto + próximo bloco)
            if self.is_if_goto(last):
                target = self.get_goto_target(last)
                if target in self.label_to_block:
                    block.successors.add(self.label_to_block[target])
                
                if i + 1 < len(self.blocks):
                    block.successors.add(self.blocks[i+1].id)
            
            # goto: 1 sucessor (destino do goto)
            elif self.is_goto(last):
                target = self.get_goto_target(last)
                if target in self.label_to_block:
                    block.successors.add(self.label_to_block[target])
            
            # instrução normal: próximo bloco
            else:
                if i + 1 < len(self.blocks):
                    block.successors.add(self.blocks[i+1].id)
    
    # Analisa o arquivo
    def analyze(self, filename):
        instructions = self.read_file(filename)
        if not instructions:
            return
        
        self.create_blocks(instructions)
        self.connect_blocks()
        print(f"CFG criado: {len(self.blocks)} blocos")
    
    # Salva resultado
    def save_output(self, filename):
        with open(filename, 'w', encoding='utf-8') as f:
            # cabeçalho com sucessores
            for block in self.blocks:
                succs = ' '.join(map(str, sorted(block.successors)))
                f.write(f"Bloco {block.id}: succs {{ {succs} }}\n")
            
            f.write("\n\n")
            
            # blocos com instruções
            for block in self.blocks:
                f.write(f"Bloco {block.id}:\n")
                for inst in block.instructions:
                    f.write(f"{inst}\n")
                f.write("\n")
        
        print(f"Salvo em {filename}")

# Executa
analyzer = Analyzer()
analyzer.analyze("input_code.txt")
analyzer.save_output("cfg_output.txt")