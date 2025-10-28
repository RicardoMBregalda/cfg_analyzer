import re
from typing import List, Set, Dict, Optional
from dataclasses import dataclass, field


@dataclass
class BasicBlock:
    """Representa um bloco básico no CFG"""
    id: int
    label: Optional[str] = None
    instructions: List[str] = field(default_factory=list)
    successors: Set[int] = field(default_factory=set)
    start_line: int = 0  # Linha inicial do bloco (para debug)
    
    def add_instruction(self, instruction: str):
        """Adiciona uma instrução ao bloco"""
        self.instructions.append(instruction)
    
    def add_successor(self, block_id: int):
        """Adiciona um bloco sucessor"""
        self.successors.add(block_id)


class InstructionType:
    """Enumeração dos tipos de instrução"""
    LABEL = "label"
    ASSIGNMENT = "assignment"
    CONDITIONAL_BRANCH = "conditional_branch"
    UNCONDITIONAL_BRANCH = "unconditional_branch"
    UNKNOWN = "unknown"


class ThreeAddressCodeAnalyzer:
    """Analisador de código de 3 endereços e construtor de CFG"""
    
    def __init__(self):
        self.blocks: List[BasicBlock] = []
        self.label_to_block: Dict[str, int] = {}
        self.instructions: List[str] = []
        
        # Padrões regex para identificar tipos de instrução
        # Label: palavra seguida de dois pontos (ex: label1:, loop:)
        self.label_pattern = re.compile(r'^([\w]+):$')
        # Desvio condicional: if <condição> goto <label>
        self.conditional_branch_pattern = re.compile(
            r'^\s*if\s+.+\s+goto\s+([\w]+)\s*$'
        )
        # Desvio incondicional: goto <label>
        self.unconditional_branch_pattern = re.compile(
            r'^\s*goto\s+([\w]+)\s*$'
        )
        # Atribuições (1 ou 2 operandos)
        self.assignment_pattern = re.compile(
            r'^\s*[\w]+\s*=\s*.+\s*$'
        )
    
    def read_file(self, filename: str) -> List[str]:
        """Lê o arquivo de entrada e retorna lista de instruções"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            # Remove linhas vazias e espaços extras
            return [line.strip() for line in lines if line.strip()]
        except FileNotFoundError:
            print(f"Erro: Arquivo '{filename}' não encontrado.")
            return []
    
    def identify_instruction_type(self, instruction: str) -> str:
        """Identifica o tipo de uma instrução"""
        if self.label_pattern.match(instruction):
            return InstructionType.LABEL
        elif self.conditional_branch_pattern.match(instruction):
            return InstructionType.CONDITIONAL_BRANCH
        elif self.unconditional_branch_pattern.match(instruction):
            return InstructionType.UNCONDITIONAL_BRANCH
        elif self.assignment_pattern.match(instruction):
            return InstructionType.ASSIGNMENT
        else:
            return InstructionType.UNKNOWN
    
    def extract_label(self, instruction: str) -> str:
        """Extrai o nome do label de uma instrução de label"""
        match = self.label_pattern.match(instruction)
        if match:
            return match.group(1)
        return ""
    
    def extract_branch_target(self, instruction: str) -> str:
        """Extrai o destino de um desvio (condicional ou incondicional)"""
        # Tenta match com desvio condicional
        match = self.conditional_branch_pattern.match(instruction)
        if match:
            return match.group(1).strip()
        
        # Tenta match com desvio incondicional
        match = self.unconditional_branch_pattern.match(instruction)
        if match:
            return match.group(1).strip()
        
        return ""
    
    def is_branch_instruction(self, instruction: str) -> bool:
        """Verifica se a instrução é um desvio (condicional ou incondicional)"""
        inst_type = self.identify_instruction_type(instruction)
        return (inst_type == InstructionType.CONDITIONAL_BRANCH or 
                inst_type == InstructionType.UNCONDITIONAL_BRANCH)
    
    def find_basic_block_boundaries(self, instructions: List[str]) -> List[int]:
        """
        Identifica os índices onde começam novos blocos básicos.
        
        Um bloco básico começa:
        1. Na primeira instrução do programa
        2. Em qualquer label (destino de desvio)
        3. Na instrução imediatamente após um desvio
        
        Um bloco básico termina:
        1. Antes de um label
        2. Em um desvio (condicional ou incondicional)
        """
        boundaries = set([0])  # Primeira instrução sempre inicia um bloco
        
        for i, instruction in enumerate(instructions):
            inst_type = self.identify_instruction_type(instruction)
            
            # Label sempre inicia um novo bloco
            if inst_type == InstructionType.LABEL:
                boundaries.add(i)
            
            # Instrução após desvio inicia um novo bloco
            if i > 0:
                prev_type = self.identify_instruction_type(instructions[i-1])
                if (prev_type == InstructionType.CONDITIONAL_BRANCH or 
                    prev_type == InstructionType.UNCONDITIONAL_BRANCH):
                    boundaries.add(i)
        
        return sorted(list(boundaries))
    
    def create_basic_blocks(self, instructions: List[str]) -> List[BasicBlock]:
        """Cria os blocos básicos a partir das instruções"""
        boundaries = self.find_basic_block_boundaries(instructions)
        blocks = []
        
        print("\nBoundaries identificados (índices):", boundaries)
        print("\nCriando blocos básicos...")
        
        for i, start_idx in enumerate(boundaries):
            # Determina o fim do bloco (início do próximo ou fim das instruções)
            end_idx = boundaries[i+1] if i+1 < len(boundaries) else len(instructions)
            
            # Cria o bloco
            block = BasicBlock(id=i+1, start_line=start_idx)
            
            # Adiciona instruções ao bloco
            for j in range(start_idx, end_idx):
                instruction = instructions[j]
                inst_type = self.identify_instruction_type(instruction)
                
                # Se for label, marca no bloco e mapeia label -> block_id
                if inst_type == InstructionType.LABEL:
                    label = self.extract_label(instruction)
                    block.label = label
                    self.label_to_block[label] = block.id
                    print(f"  Label '{label}' mapeado para Bloco {block.id}")
                
                block.add_instruction(instruction)
            
            blocks.append(block)
            print(f"  Bloco {block.id} criado com {len(block.instructions)} instrução(ões)")
        
        return blocks
    
    def build_cfg(self, blocks: List[BasicBlock]):
        """Constrói o grafo de fluxo de controle determinando sucessores"""
        print("\nConstruindo grafo de fluxo de controle...")
        
        for i, block in enumerate(blocks):
            if not block.instructions:
                continue
            
            last_instruction = block.instructions[-1]
            inst_type = self.identify_instruction_type(last_instruction)
            
            if inst_type == InstructionType.CONDITIONAL_BRANCH:
                # Desvio condicional tem 2 sucessores:
                # 1. Destino do goto (branch taken)
                # 2. Próximo bloco (fall-through, branch not taken)
                target_label = self.extract_branch_target(last_instruction)
                if target_label in self.label_to_block:
                    target_block_id = self.label_to_block[target_label]
                    block.add_successor(target_block_id)
                    print(f"  Bloco {block.id} -> Bloco {target_block_id} (if goto {target_label})")
                else:
                    print(f"  AVISO: Label '{target_label}' não encontrado!")
                
                # Fall-through para o próximo bloco
                if i + 1 < len(blocks):
                    block.add_successor(blocks[i+1].id)
                    print(f"  Bloco {block.id} -> Bloco {blocks[i+1].id} (fall-through)")
            
            elif inst_type == InstructionType.UNCONDITIONAL_BRANCH:
                # Desvio incondicional tem 1 sucessor: destino do goto
                target_label = self.extract_branch_target(last_instruction)
                if target_label in self.label_to_block:
                    target_block_id = self.label_to_block[target_label]
                    block.add_successor(target_block_id)
                    print(f"  Bloco {block.id} -> Bloco {target_block_id} (goto {target_label})")
                else:
                    print(f"  AVISO: Label '{target_label}' não encontrado!")
            
            else:
                # Instrução normal (não é desvio): sucessor é o próximo bloco (se existir)
                if i + 1 < len(blocks):
                    block.add_successor(blocks[i+1].id)
                    print(f"  Bloco {block.id} -> Bloco {blocks[i+1].id} (sequencial)")
    
    def analyze(self, filename: str):
        """Executa a análise completa do arquivo"""
        print("=" * 70)
        print("ANALISADOR DE CÓDIGO DE 3 ENDEREÇOS")
        print("=" * 70)
        print(f"\nLendo arquivo: {filename}")
        instructions = self.read_file(filename)
        
        if not instructions:
            print("Nenhuma instrução encontrada.")
            return
        
        print(f"Total de instruções lidas: {len(instructions)}")
        
        # Cria blocos básicos
        self.blocks = self.create_basic_blocks(instructions)
        print(f"\nTotal de blocos básicos identificados: {len(self.blocks)}")
        
        # Constrói o CFG
        self.build_cfg(self.blocks)
        print("\nCFG construído com sucesso!")
        print("=" * 70)
    
    def write_output(self, output_filename: str):
        """Gera o arquivo de saída com o CFG"""
        try:
            with open(output_filename, 'w', encoding='utf-8') as f:
                # Lista todos os blocos com seus sucessores no cabeçalho
                for block in self.blocks:
                    successors = sorted(block.successors)
                    succs_str = ' '.join(map(str, successors)) if successors else ""
                    
                    header = f"Bloco {block.id}: succs {{ {succs_str} }}"
                    f.write(header + "\n")
                
                f.write("\n\n")
                
                # Depois, imprime os blocos com suas instruções
                for block in self.blocks:
                    f.write(f"Bloco {block.id}:\n")
                    
                    # Instruções do bloco
                    for instruction in block.instructions:
                        f.write(f"{instruction}\n")
                    
                    f.write("\n")  # Linha em branco entre blocos
            
            print(f"\nSaída gerada em: {output_filename}")
        except IOError as e:
            print(f"Erro ao escrever arquivo de saída: {e}")


def main():
    """Função principal"""
    # Nome dos arquivos de entrada e saída
    input_file = "input_code.txt"
    output_file = "cfg_output.txt"
    
    # Cria o analisador
    analyzer = ThreeAddressCodeAnalyzer()
    
    # Executa a análise
    analyzer.analyze(input_file)
    
    # Gera o arquivo de saída
    analyzer.write_output(output_file)


if __name__ == "__main__":
    main()