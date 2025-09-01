import json,os,re


def gen_exp_conf(filepath:str,defaultOpt:str):
    # check for correct cwd
    sub_path="/testcases/batch_testing"
    if(os.getcwd()[-len(sub_path):]!=sub_path):
        print(f"This script can only be run from ${{main_folder}}{sub_path}/")
        exit(1)

    # find Options.cpp
    options_path="../../lib/Util/Options.cpp"
    if(not os.path.isfile(options_path)):
        print(f"${{main_folder}}/lib/Util/Options.cpp was not found")
        exit(1)
    
    # Check if file already exists
    if(os.path.isfile(filepath)):
        print(f"file {filepath} already exists")
        exit(1)

    # Check default
    if(not defaultOpt in ['llvmta','rtas']):
        print(f"default option {defaultOpt} unknown")
        exit(1)

    f=open("./experiment_configs/defaults/rtas_default.json")
    rtas_default=json.load(f)
    f.close()

    # compiler options
    options={'General':{'description':"Options for compiler and test framework",'options':{},'bits':{},'lists':{}}}
    options['General']['options']['Isa']={"type":"IsaType","cl_name":"llvmta-isa","description":"Choose the instruction set architecture of the processor","value":"arm","default":'arm','possible_values':{"IsaType::ARM":{"cl_name":'arm',"description":"ARM"},"IsaType::RISCV":{"cl_name":'riscv',"description":"RISCV"}}}
    options['General']['options']['EnableOptimizations']={"type":"bool","cl_name":"enable-optimisations","description":"Turns on compiler optimisations","value":"false","default":'false'}
    options['General']['options']['DisableHardwareFloat']={"type":"bool","cl_name":"disable-hard-floatingpoint","description":"Disables the use of hardware floating point instructions","value":"false","default":'false'}

    #llvmta options

    f=open(options_path,'r')
    op_cpp=f.read()
    f.close()

    # filter out ; in comments
    op_cpp=re.subn('(^(?:(?:"[^"]*")|[^"])*"[^"]*);([^"]*")',r"\g<1>/../\g<2>",op_cpp)[0]

    # split at semicolon
    op_cpp=re.split(';',op_cpp)
    for i in range(len(op_cpp)):
        op_cpp[i]=re.subn("/../",";",op_cpp[i])[0]
        

    # extract categories

    for line in op_cpp:
        f_list=re.findall(r'cl::OptionCategory\s*(\w+)\("(.*)"\)',line)
        if len(f_list)>0:
            name,desc = f_list[0]
            options[name]=dict()
            options[name]['description']=desc
            options[name]['options']=dict()
            options[name]['bits']=dict()
            options[name]['lists']=dict()


    #extract options
    for line in op_cpp:
        if(re.findall('cl::OptionCategory',line)):
            continue
        if(re.findall('cl::opt',line)):
            #extract cat
            cat=re.findall(r'cl::cat\s*\(\s*(\w+)\s*\)',line)[0]
            #extract name, type, cl_name
            type,name,cl_name=re.findall(r'\s*cl::opt\s*<\s*([a-zA-Z0-9_:]+)\s*>\s*(\w+)\s*\(\s*"([a-zA-Z0-9_:-]+)"\s*,',line,flags=re.MULTILINE)[0]
            #extract desription
            desc=re.findall(r'cl::desc\s*\(\s*((?:"(?:[^"]*)"\s*)+)',line)[0]
            desc=re.subn(r'"\s*"','',desc)[0]
            desc=re.subn(r'"','',desc)[0]
            option={'type':type,'cl_name':cl_name,'description':desc}
            #check if it is en enumtype
            if(re.findall('clEnumValN',line)):
                # build value lookup
                values=dict()
                for v_name,v_cl_name,v_desc in re.findall(r'clEnumValN\s*\(\s*([a-zA-Z0-9_:-]+)\s*,\s*"([^"]*)"\s*,\s*((?:"(?:[^"]*)"\s*)+)',line):
                    v_desc=re.subn(r'"\s*"','',v_desc)[0]
                    v_desc=re.subn(r'"','',v_desc)[0]
                    values[v_name]={'cl_name':v_cl_name,'description':v_desc}
                # default value
                if(re.findall(r'cl::init',line)):
                    default=re.findall(r'cl::init\s*\(\s*([a-zA-Z0-9_.-:]+)\s*\)',line)[0]
                    default=values[default]['cl_name']
                    if(defaultOpt=='rtas'):
                        option['value']=rtas_default[cat]['options'][name]['value']
                    else:
                        option['value']=default
                    option['default']=default
                else:
                    option['value']="not defined"
                    option['default']="not defined"
                option['possible_values']=values
            else:
                if(re.findall(r'cl::init',line)):
                    default=re.findall(r'cl::init\s*\(\s*([a-zA-Z0-9_.-]+|"[^"]*")\s*\)',line)[0]
                    default=re.subn(r'(^")|("$)','',default)[0]
                    if(defaultOpt=='rtas'):
                        option['value']=rtas_default[cat]['options'][name]['value']
                    else:
                        option['value']=default
                    option['default']=default
                else:
                    if(defaultOpt=='rtas'):
                        option['value']=rtas_default[cat]['options'][name]['value']
                    else:
                        option['value']="not defined"
                    option['default']="not defined"
            options[cat]['options'][name]=option
            continue

        if(re.findall('cl::bits',line)):
            #extract cat
            cat=re.findall(r'cl::cat\s*\(\s*(\w+)\s*\)',line)[0]
            #extract name, type, cl_name
            type,name,cl_name=re.findall(r'\s*cl::bits\s*<\s*([a-zA-Z0-9_:]+)\s*>\s*(\w+)\s*\(\s*"([a-zA-Z0-9_:-]+)"\s*,',line,flags=re.MULTILINE)[0]
            #extract desription
            desc=re.findall(r'cl::desc\s*\(\s*((?:"(?:[^"]*)"\s*)+)',line)[0]
            desc=re.subn(r'"\s*"','',desc)[0]
            desc=re.subn(r'"','',desc)[0]
            option={'type':type,'cl_name':cl_name,'description':desc}
            #check if it is en enumtype
            if(re.findall('clEnumValN',line)):
                # build value lookup
                values=dict()
                for v_name,v_cl_name,v_desc in re.findall(r'clEnumValN\s*\(\s*([a-zA-Z0-9_:-]+)\s*,\s*"([^"]*)"\s*,\s*((?:"(?:[^"]*)"\s*)+)',line):
                    v_desc=re.subn(r'"\s*"','',v_desc)[0]
                    v_desc=re.subn(r'"','',v_desc)[0]
                    values[v_name]={'cl_name':v_cl_name,'description':v_desc}
                    if(defaultOpt=='rtas'):
                        option['value']=rtas_default[cat]['bits'][name]['value']
                    else:
                        option['value']="not defined"
                option['possible_values']=values
            else:
                if(defaultOpt=='rtas'):
                    option['value']=rtas_default[cat]['bits'][name]['value']
                else:
                    option['value']="not defined"
            options[cat]['bits'][name]=option   
            continue
        
        o_type=re.findall('cl::(\w+)',line)
        # if(len(o_type)>0):
        #     print(f"not parsed option cl::{o_type[0]}")

    # manual edits
    # options['LLVMTACat']['options']['LpSolver']['value']='lpsolve'
    # options['LLVMTACat']['options']['LpSolver']['default']='lpsolve'

    options['LLVMTACat']['lists']['ManualLoopBounds']="filled automticaly by test framework"
        
    f=open(filepath,'w')
    f.write(json.dumps(options,indent=4))
    f.close()

def gen_exp_select_conf(filepath:str,folder:str):

    # check for correct cwd
    sub_path="/testcases/batch_testing"
    if(os.getcwd()[-len(sub_path):]!=sub_path):
        print(f"This script can only be run from ${{main_folder}}{sub_path}/")
        exit(1)

    # Check if file already exists
    if(os.path.isfile(filepath)):
        print(f"file {filepath} already exists")
        exit(1)


    # check config folder exists
    if(not os.path.isdir(folder)):
        print(f"folder {folder} not found")
        exit(1)
    
    configs = {}
    rel_folder=os.path.relpath(folder)+"/"
    for root,dirs,files in os.walk(folder):
        for i in files:
            _,name =os.path.split(i)
            _,ext = os.path.splitext(name)
            if(ext=='.json'):
                configs[rel_folder+name]=True
        break
    f=open(filepath,'w')
    f.write(json.dumps(configs,indent=4))
    f.close()
