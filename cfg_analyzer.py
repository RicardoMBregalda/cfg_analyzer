class BlocoBasico:
    def __init__(self, block_id):
        self.id = block_id
        self.label = None
        self.instrucoes = []
        self.sucessores = set()


def eh_if_goto(line):
    return 'if' in line and 'goto' in line


def eh_goto(line):
    return line.startswith('goto')


def nome_label(line):
    return line.replace(':', '').strip()


def eh_label(instrucao):
    return ':' in instrucao


def alvo_goto(line):
    parts = line.split('goto')
    if len(parts) > 1:
        return parts[1].strip()
    return ""


def encontra_inicios_blocos(instrucoes):
    inicios = [0]  # primeira instrução sempre inicia um bloco
    
    for i, inst in enumerate(instrucoes):
        # label inicia novo bloco
        if eh_label(inst):
            inicios.append(i)
        
        # linha após goto/if goto inicia novo bloco
        if i > 0:
            prev = instrucoes[i-1]
            if eh_goto(prev) or eh_if_goto(prev):
                inicios.append(i)
    
    return sorted(set(inicios))


def cria_blocos(instrucoes):
    starts = encontra_inicios_blocos(instrucoes)
    blocos = []
    label_para_bloco = {}  # mapeia label -> id do bloco
    
    for i, start in enumerate(starts):
        end = starts[i+1] if i+1 < len(starts) else len(instrucoes)
        
        bloco = BlocoBasico(i+1)
        
        for j in range(start, end):
            inst = instrucoes[j]
            bloco.instrucoes.append(inst)
            
            # se for label, mapeia label -> bloco
            if eh_label(inst):
                label = nome_label(inst)
                bloco.label = label
                label_para_bloco[label] = bloco.id
        
        blocos.append(bloco)
    
    return blocos, label_para_bloco


def conecta_blocos(blocos, label_para_bloco):
    for i, bloco in enumerate(blocos):
        if not bloco.instrucoes:
            continue
        
        last = bloco.instrucoes[-1]
        
        # destino do goto e próximo bloco
        if eh_if_goto(last):
            target = alvo_goto(last)
            if target in label_para_bloco:
                bloco.sucessores.add(label_para_bloco[target])
            
            if i + 1 < len(blocos):
                bloco.sucessores.add(blocos[i+1].id)
        
        # destino do goto
        elif eh_goto(last):
            target = alvo_goto(last)
            if target in label_para_bloco:
                bloco.sucessores.add(label_para_bloco[target])
        
        # instrução normal: próximo bloco
        else:
            if i + 1 < len(blocos):
                bloco.sucessores.add(blocos[i+1].id)
    
    return blocos


def main():
    arquivo_entrada = "instrucoes.txt"
    arquivo_saida = "saida.txt"
    instrucoes = []
    
    with open(arquivo_entrada, 'r', encoding='utf-8') as f:
        for line in f:
            linha_limpa = line.strip()
            if linha_limpa:
                instrucoes.append(linha_limpa)
    
    blocos, label_para_bloco = cria_blocos(instrucoes)
    blocos = conecta_blocos(blocos, label_para_bloco)
    
    with open(arquivo_saida, 'w', encoding='utf-8') as f:
        # cabeçalho com sucessores
        for bloco in blocos:
            succs = ' '.join(map(str, sorted(bloco.sucessores)))
            f.write(f"Bloco {bloco.id}: succs {{ {succs} }}\n")
        
        f.write("\n\n")
        
        # blocos com instruções
        for bloco in blocos:
            f.write(f"Bloco {bloco.id}:\n")
            for inst in bloco.instrucoes:
                f.write(f"{inst}\n")
            f.write("\n")
    
    print(f"Salvo em {arquivo_saida}")


if __name__ == "__main__":
    main()
