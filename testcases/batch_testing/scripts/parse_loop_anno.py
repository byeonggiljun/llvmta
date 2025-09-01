
#!/usr/bin/python3

import os,json,re,subprocess,sys,time

from scripts.gen_command import get_ctx_flags,gen_compile_cmd,gen_link_cmd,gen_command_part



def parse_loop_anno(bench_select_conf,force):


    def recover():
        subprocess.call("rm -f -r ./tmp",shell=True)
        subprocess.call("rm -f ./*.ll",shell=True)


            
    # check for correct cwd
    sub_path="/testcases/batch_testing"
    if(os.getcwd()[-len(sub_path):]!=sub_path):
        print(f"This script can only be run from ${{main_folder}}{sub_path}/")
        print(f"current cwd:{os.getcwd()}")
        exit(1)


    # find config file 
    exp_select_conf="./parse_loop_anno_configs/select_conf.json"

    # Check if all files exist
    for file in [exp_select_conf,bench_select_conf]:
        if(not os.path.isfile(file)):
            print(f"file {file} not found")
            exit(1)

    print('loading configuration ...')

    # loading exp_select_conf
    f=open(exp_select_conf,'r')
    configs=json.load(f)
    f.close()
    en_configs=[]
    for name in configs:
        enable = configs[name]
        if(enable):
            en_configs.append(name)
    print(f"{len(en_configs)} of {len(configs)} architecture configs are enabled for determining machine code loops")

    # loading benchmark selection
    f=open(bench_select_conf,'r')
    test_j=json.load(f)
    f.close()
    c_pointer_stack=[test_j]
    en_stack=[True]
    name_stack=['testcases']
    testcases=0
    en_testcases={}
    while (len(c_pointer_stack)>0):
        cp=c_pointer_stack[-1]
        c_pointer_stack=c_pointer_stack[:-1]
        enable = en_stack[-1]
        en_stack=en_stack[:-1]
        name = name_stack[-1]
        name_stack=name_stack[:-1]
        if('path' in cp):
            testcases=testcases+1
            if(enable and cp['enable']):
                en_testcases[name]=cp
        else:
            enable=enable and cp['enable']
            for i in cp:
                if(i!='enable'):
                    c_pointer_stack.append(cp[i])
                    en_stack.append(enable)
                    name_stack.append(i)
    print(f"{len(en_testcases)} of {testcases} Benchmarks are enabled")

    total=0
    done=0

    config_count=1
    for config in en_configs:
        print(f"---------------------------- Testing config '{config}' [{config_count}/{len(en_configs)}] -----------------------------")
        config_count=config_count+1
        ctx_flags=get_ctx_flags(config)
        testcout=1
        for case in en_testcases:
            print(f"---------- Running test '{case}' [{testcout}/{len(en_testcases)}] ------------------")
            testcout=testcout+1
            cmdext=''
            overrides={}


            # llvmta test style
            loopanno=f"{en_testcases[case]['path']}/LoopAnnotations_{ctx_flags}.csv"
            if(os.path.isfile(loopanno)):
                cmdext=f'{cmdext} --ta-loop-bounds-file="../{loopanno}"'
                if(not force):
                    print("Loop anno already exists: skipping test")
                    continue

            loopanno=f"{en_testcases[case]['path']}/CtxSensLoopAnnotations_{ctx_flags}.csv"
            if(os.path.isfile(loopanno)):
                cmdext=f'{cmdext} --ta-loop-bounds-file="../{loopanno}"'
            
            loopanno=f"{en_testcases[case]['path']}/ExtFuncAnnotations_{ctx_flags}.csv"
            if(os.path.isfile(loopanno)):
                cmdext=f'{cmdext} --ta-extfunc-annotation-file="../{loopanno}"'
                overrides["ta-restart-after-external"]='true'

            # # tackle bench style
            # if ctx_flags.startswith("Arm"):
            #     ctx_flags_tackle=ctx_flags[len("Arm|"):]
            # else:
            #     ctx_flags_tackle=ctx_flags[len("RiscV|"):]
            # loopanno=f"{en_testcases[case]['path']}/LoopAnnotations_{ctx_flags_tackle}.csv"
            # if(os.path.isfile(loopanno)):
            #     cmdext=f'{cmdext} --ta-loop-bounds-file="../{loopanno}"'
            
            # loopanno=f"{en_testcases[case]['path']}/CtxSensLoopAnnotations_{ctx_flags_tackle}.csv"
            # if(os.path.isfile(loopanno)):
            #     cmdext=f'{cmdext} --ta-loop-bounds-file="../{loopanno}"'
            
            # loopanno=f"{en_testcases[case]['path']}/ExtFuncAnnotations_{ctx_flags_tackle}.csv"
            # if(os.path.isfile(loopanno)):
            #     cmdext=f'{cmdext} --ta-extfunc-annotation-file="../{loopanno}"'
            #     overrides["ta-restart-after-external"]='true'


            #read ctx file
            ctxF=f"{en_testcases[case]['path']}/ContextSensitivity.txt"
            if(os.path.isfile(ctxF)):
                ctxF=open(ctxF)
                ctxs=ctxF.read()
                ctxF.close()
                isa,opt,flt=re.findall(r"([^|]*)\|([^|]*)\|([^|]*)",ctx_flags)[0]
                ctxsens=re.findall(f"{opt}\\|{flt} (\\d+)",ctxs)[0]
                overrides['ta-num-callsite-tokens']=ctxsens
            
            # clean uncomplete prev. run 
            subprocess.call("rm -f ./*.ll",shell=True)

            # compile test
            compile_cmd=gen_compile_cmd(config)
            for i in  en_testcases[case]["code_files"]:
                compile_cmd= compile_cmd+ " " + i
            if "compile_args" in en_testcases[case].keys() :
                compile_cmd=compile_cmd=" " + en_testcases[case]["compile_args"]
            if(subprocess.call(compile_cmd,shell=True)):
                print(f"ERROR compiling with cmd: {compile_cmd}")
                recover()
                continue
            # link test
            link_cmd=""
            for root,dirs,files in os.walk('./'):
                for i in files:
                    if os.path.splitext(i)[1]=='.ll' and not os.path.basename(i) in ["unoptimized.ll","optimized.ll"]:
                        link_cmd=f"{link_cmd} {i}"
                break
            link_cmd="llvm-link "+link_cmd+' '+gen_link_cmd(config)+' -o unoptimized.ll'
            if(subprocess.call(link_cmd,shell=True)):
                print(f"ERROR linking with cmd: {link_cmd}")
                recover()
                continue

            # optimize
            if(subprocess.call("opt -S unoptimized.ll -mem2reg -indvars -loop-simplify -instcombine -globaldce -dce -o optimized.ll",shell=True)):
                print(f"ERROR optimizing with cmd: opt -S unoptimized.ll -mem2reg -indvars -loop-simplify -instcombine -globaldce -dce -o optimized.ll")
                recover()
                continue

            # run llvmta
            subprocess.call("rm -r -f ./tmp",shell=True)
            subprocess.call("mkdir ./tmp",shell=True)
            subprocess.call("cp optimized.ll ./tmp/",shell=True)
            subprocess.call("rm -f ./*.ll",shell=True)
            llvmta_cmd=gen_command_part(config,overrides)+' '+cmdext+' optimized.ll'


            
            if(subprocess.call(f"cd ./tmp/ ;time -v ../{llvmta_cmd}",shell=True) ):
                print(f"ERROR runnig llvmta with cmd: {llvmta_cmd}")
                recover()
                continue
            

            bench_path=en_testcases[case]["path"]
            subprocess.call(f"./scripts/LoopAnnotationHelper.py {bench_path} \"./tmp/LoopAnnotations.csv\" \"{ctx_flags}\">/dev/null",shell=True)
            
            subprocess.call("rm -f -r ./tmp",shell=True)
            
            
        subprocess.call("rm -f -r ./tmp_*",shell=True)

    print("All tests done          ")


        










