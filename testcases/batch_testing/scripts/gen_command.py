import sys,os,json

def get_ctx_flags(exp_conf_file:str):
    # check if config file exists
    if(not os.path.isfile(exp_conf_file)):
        print(f"config file {exp_conf_file} not found")
        exit(1)

    command=''
    file = open(exp_conf_file)
    conf = json.load(file)
    file.close()
    if conf['General']['options']['Isa']['value'] =='riscv':
        command=f"{command}RiscV"
    else:
        command=f"{command}Arm"
    if conf['General']['options']['EnableOptimizations']['value'] =='true':
        command=f"{command}|Optimized"
    else:
        command=f"{command}|NotOptimized"
    if conf['General']['options']['DisableHardwareFloat']['value'] =='true':
        command=f"{command}|SoftFloat"
    else:
        command=f"{command}|HardFloat"
    
    return command

def gen_command_part(exp_conf_file,overrides):

    # check if config file exists
    if(not os.path.isfile(exp_conf_file)):
        print(f"config file {exp_conf_file} not found")
        exit(1)

    command='../../build/bin/llvmta'
    file = open(exp_conf_file)
    conf = json.load(file)
    file.close()
     
    always_use_options = ['ta-memory-type','ta-muarch-type']

    # llvmta options 
    for cat in conf:
        if(cat!='General'):
            for opt_name in conf[cat]['options']:
                opt=conf[cat]['options'][opt_name]
                if(opt['cl_name'] in overrides):
                    command = f"{command} --{opt['cl_name']}={overrides[opt['cl_name']]}"
                elif((opt['value']!= "not defined" and opt['value']!= "")and (opt['value']!= opt['default'] or opt['cl_name'] in always_use_options)):
                    command = f"{command} --{opt['cl_name']}={opt['value']}"
            for opt_name in conf[cat]['bits']:
                opt=conf[cat]['bits'][opt_name]
                if(opt['cl_name'] in overrides):
                    command = f"{command} --{opt['cl_name']}={overrides[opt['cl_name']]}"
                elif(opt['value']!= "not defined"):
                    command = f"{command} --{opt['cl_name']}={opt['value']}"
    

    # compiler options
    command=f"{command} -disable-tail-calls"
    if conf['General']['options']['Isa']['value'] =='riscv':
        if conf['General']['options']['DisableHardwareFloat']['value'] =='true':
            command=f"{command} -mattr=+m -float-abi=soft"
        else:
            command=f"{command} -mattr=+m,+f,+d -float-abi=hard"
    else:
        if conf['General']['options']['DisableHardwareFloat']['value'] =='true':
            command=f"{command} -float-abi=soft"
        else:
            command=f"{command} -float-abi=hard -mattr=-neon,+vfp2"

    if conf['General']['options']['EnableOptimizations']['value'] =='true':
        command=f"{command} -O2 -disable-lsr -disable-early-ifcvt -disable-ifcvt-diamond -disable-ifcvt-simple -disable-ifcvt-simple-false -disable-ifcvt-triangle -disable-ifcvt-triangle-false -disable-ifcvt-triangle-false-rev -disable-ifcvt-triangle-rev -tail-dup-placement=false"
    else:
        command=f"{command} -O0"


    

    return command

def gen_compile_cmd(exp_conf_file:str):
    # check if config file exists
    if(not os.path.isfile(exp_conf_file)):
        print(f"config file {exp_conf_file} not found")
        exit(1)

    file = open(exp_conf_file)
    conf = json.load(file)
    file.close()

    command = 'clang -w -S -gline-tables-only -O0 -Xclang -disable-O0-optnone -fno-builtin'

    if conf['General']['options']['Isa']['value'] =='riscv':
        command=f"{command} -target riscv32"
        if conf['General']['options']['DisableHardwareFloat']['value'] =='true':
            command=f"{command} -march=rv32im -mfloat-abi=soft"
        else:
            command=f"{command} -mattr=+m,+f,+d -float-abi=hard"
    else:
        command=f"{command} -target arm -march=armv4t"
        if conf['General']['options']['DisableHardwareFloat']['value'] =='true':
            command=f"{command} -mfloat-abi=soft"
        else:
            command=f"{command} -mfloat-abi=hard"

    command=f"{command} -emit-llvm"

    return command

def gen_link_cmd(exp_conf_file:str):
     # check if config file exists
    if(not os.path.isfile(exp_conf_file)):
        print(f"config file {exp_conf_file} not found")
        exit(1)
    
    file = open(exp_conf_file)
    conf = json.load(file)
    file.close()

    command = '' #'llvm-link '
    LIB_PATH='../libraries'
    if conf['General']['options']['Isa']['value'] =='riscv':
        command=f"{command} {LIB_PATH}/riscv/builtininteger.ll {LIB_PATH}/riscv/builtinstd.ll"
        if conf['General']['options']['DisableHardwareFloat']['value'] =='true':
            command=f"{command} {LIB_PATH}/riscv/builtinfloat.ll"
    else:
        command=f"{command} {LIB_PATH}/arm/builtininteger.ll {LIB_PATH}/arm/builtinstd.ll"
        if conf['General']['options']['DisableHardwareFloat']['value'] =='true':
            command=f"{command} {LIB_PATH}/arm/builtinfloat.ll"


    return command
