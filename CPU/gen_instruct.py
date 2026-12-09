import random

# instructions 
ins = { # intruction format, opcode, funct3, funct7
    "ADDI": ("I", 0b0010011, 0x0, 0x00), 
    "LW": ("I", 0b0000011, 0x2, 0x00),
    "SW": ("S", 0b0100011, 0x2, 0x00),
    "ADD": ("R", 0b0110011, 0x0, 0x00), 
    "SUB": ("R", 0b0110011, 0x0, 0x20),
    "AND": ("R", 0b0110011, 0x7, 0x00),
    "OR": ("R", 0b0110011, 0x6, 0x00),
    "XOR": ("R", 0b0110011, 0x4, 0x00),
    "BEQ": ("B", 0b1100011, 0x0, 0x00) 
}

# The set of registers
registers = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]


# incoding for instructions 
def encode_r(opcode, rd, funct3, rs1, rs2, funct7):
    
    instruction = ((funct7 << 5) | rs2)         
    instruction = (instruction << 5) | rs1       
    instruction = (instruction << 3) | funct3
    instruction = (instruction << 5) | rd
    instruction = (instruction << 7) | opcode
        
    return instruction

def encode_i(opcode, rd, funct3, rs1, imm):
    
    instruction = imm & 0xFFF     
    instruction = (instruction << 5) | rs1       
    instruction = (instruction << 3) | funct3
    instruction = (instruction << 5) | rd
    instruction = (instruction << 7) | opcode
        
    return instruction

def encode_s(opcode, funct3, rs1, rs2, imm):
    
    imm1 = ((imm & 0xFFF) >> 5) & 0x7F
    imm2 = ((imm & 0xFFF)) & 0x1F
    
    instruction = (imm1 << 5) | rs2
    instruction = (instruction << 5) | rs1       
    instruction = (instruction << 3) | funct3
    instruction = (instruction << 5) | imm2
    instruction = (instruction << 7) | opcode
        
    return instruction

def encode_b(opcode, funct3, rs1, rs2, imm):
    
    imma = ((imm & 0x1FFF) >> 12) & 0x1
    immb = ((imm & 0x1FFF) >> 11) & 0x1
    immc = ((imm & 0x1FFF) >> 5) & 0x3F
    immd = ((imm & 0x1FFF) >> 1) & 0xF
    
    imm1 = (imma << 6) | immc
    imm2 = (immd << 1) | immb
    
    instruction = (imm1 << 5) | rs2
    instruction = (instruction << 5) | rs1       
    instruction = (instruction << 3) | funct3
    instruction = (instruction << 5) | imm2
    instruction = (instruction << 7) | opcode
        
    return instruction

def encodeInst(registers, ins_dict, stored_addr, curr_i, maxdepth):
    
    # list of formats
    fmts = ["ADDI", "ADD", "SUB", "AND", "OR", "XOR", "LW", "SW", "BEQ"]
    
    # pick the registers
    reg1 = random.choice(registers)
    reg2 = random.choice(registers)
    rd = random.choice(registers)

    # pick an immediate
    imm = random.randrange(-2048, 2048)
    
    # choose intruction from dictionary at random
    fmt_r = random.choice(fmts)
    
    # break the tuple down 
    i_type, i_op, i_funct3, i_funct7 = ins_dict[fmt_r]
    
    #initalise the ending variable
    encoded_instruction = 0

    # constraint for when the fmt is LW or SW
    if(fmt_r == "LW" or fmt_r == "SW"):
        reg1 = 0
        imm = random.randrange(0, 16) * 4
    
    # if FMT is SW then append the addr
    if(fmt_r == "SW"):
        stored_addr.append(imm)
        
    # if loading for LW then check the addr, if empty then make the inst SW
    if(fmt_r == "LW"):
        if(len(stored_addr) == 0):
            fmt_r = "SW"
            i_type, i_op, i_funct3, i_funct7 = ins_dict[fmt_r]
            stored_addr.append(imm)
        else:
            imm = random.choice(stored_addr)            
        
    # if instruction is BEQ
    if(fmt_r == "BEQ"):
        # limit the branch jump with the max depth 
        max_r = min(8, (maxdepth - curr_i)) # max jump is 8
        imm = random.randint(1, max_r) * 4
            
        # 60% of the time, reg1 and reg2 will be same
        if (random.random() < 0.6): 
            samereg = random.choice(registers)
            reg1 = samereg
            reg2 = samereg
        
    # using case statment to match each instruction to it's function
    match i_type:
        case "R":  
            encoded_instruction = encode_r(i_op, rd, i_funct3, reg1, reg2, i_funct7)
        case "I":  
            encoded_instruction = encode_i(i_op, rd, i_funct3, reg1, imm) 
        case "B":  
            encoded_instruction = encode_b(i_op, i_funct3, reg1, reg2, imm)
        case "S":  
            encoded_instruction = encode_s(i_op, i_funct3, reg1, reg2, imm)
   
   # return the encoded intruction
    return encoded_instruction 


def main():
    # create a random seed
    seed = random.randint(0, 2**32)
    random.seed(seed)
    print(f"The Random Seed used: {seed}")
    
    # keep track of addresses of LW and SW
    stored = []
    
    # array to store instructions
    inst_arr = []
    inst_depth = 1000
    
    # run the loop for creating instructions
    for i in range(inst_depth):
        inst_arr.append(encodeInst(registers, ins, stored, i, inst_depth))
    
    # parking instruction
    park = encode_b(0b1100011, 0x0, 0, 0, 0)
    inst_arr.append(park)
    
    # now create a hex file    
    with open("iData.hex", "w") as f:
        for i in inst_arr:
            f.write(f"{i:08X}\n")
    
main()




