#!/usr/bin/python3

import os,json,re,subprocess,sys,time

from scripts.gen_command import get_ctx_flags,gen_compile_cmd,gen_link_cmd,gen_command_part


def recover():
    subprocess.call("rm -f -r ./tmp",shell=True)
    subprocess.call("rm -f ./*.ll",shell=True)

def updateProgressFile(preCompList,postCompList,runningList,doneList,errorList):
    #writing progress file
    progress_file = open("progress.txt",'w')
    progress_file.write(f"--------- Awaiting Compiling ({len(preCompList)}) -----------\n")
    for i in preCompList:
        progress_file.write(f"{i}\n")
    progress_file.write(f"--------- Awaiting Running ({len(postCompList)}) ------------\n")
    for i in postCompList:
        progress_file.write(f"{i}\n")
    progress_file.write(f"--------- Running ({len(runningList)}) ---------------------\n")
    for i in runningList:
        progress_file.write(f"{i}\n")
    progress_file.write(f"--------- Error ({len(errorList)}) -----------------------\n")
    for i in errorList:
        progress_file.write(f"{i}\n")
    progress_file.write(f"--------- Done ({len(doneList)}) ------------------------\n")
    for i in doneList:
        progress_file.write(f"{i}\n")

def run_exp(sys_conf:str,exp_select_conf:str,bench_select_conf:str,multithreading:bool,results_folder:str):

    
    # check for correct cwd
    sub_path="/testcases/batch_testing"
    if(os.getcwd()[-len(sub_path):]!=sub_path):
        print(f"This script can only be run from ${{main_folder}}{sub_path}/")
        exit(1)

    # Check if all files exist
    for file in [sys_conf,exp_select_conf,bench_select_conf]:
        if(not os.path.isfile(file)):
            print(f"file {file} not found")
            exit(1)

    # check result folder exists
    if(not os.path.isdir(results_folder)):
        print(f"folder {results_folder} not found")
        exit(1)

    print('loading configuration ...')

    # read in sys_config
    f=open(sys_conf,'r')
    sys_conf_json=json.load(f)
    f.close()
    reduceResults=sys_conf_json['reduce output']['value']
    max_cores=sys_conf_json['max concurrent experiments']['value']

    # list of files in llvmta output that should be deleted if output reduce is active
    rm_file_list=["AddressInformation.txt","AnnotatedHeuristics.txt","Assembler.txt","CallGraph.txt","ConstantValueAnalysis.txt","MicroArchAnalysis.txt","StateGraph_Time.dot","LongestPathCPLEXorGRB.lp","LongestPath.lp"]

    # currently running experiments
    multithreading_pool=[]
    # commands for experiments waiting to be run
    multi_cmd_list=[]
    multi_outf_list=[]

    # maps experiment id to core it's running on 
    id_to_core=dict()
    # set of currently not used cores
    free_cores=set()
    for i in range (max_cores):
        free_cores.add(i)

    # management of experiment though stages    
    preCompList = []
    postCompList = []
    runningList = []
    doneList = []
    errorList=[]
    # get experiment id for process
    process_to_id=dict()

    # loading exp_select_conf
    f=open(exp_select_conf,'r')
    configs=json.load(f)
    f.close()
    en_configs=[]
    for name in configs:
        enable = configs[name]
        if(enable):
            en_configs.append(name)
    print(f"{len(en_configs)} of {len(configs)} Experiment configs are enabled")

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

    print(f"""
---------------
Running:
{len(en_configs)} experiment configs
{len(en_testcases)} testcases
{len(en_configs)*len(en_testcases)} tests
See ./progress.txt for detailed progress
---------------          
""")

    # init progress file
    for config in en_configs:
        for case in en_testcases:
            config_name=re.sub('/','_',config)
            preCompList.append(f"{config_name}_{case}")
    updateProgressFile(preCompList,postCompList,runningList,doneList,errorList)

    total=0
    done=0


    subprocess.call(f"rm -f -r {results_folder}/*",shell=True)
    subprocess.call("rm -f -r ./tmp_*",shell=True)

    config_count=1
    for config in en_configs:
        print(f"---------------------------- Testing config '{config}' [{config_count}/{len(en_configs)}] -----------------------------")
        config_count=config_count+1
        ctx_flags=get_ctx_flags(config)
        testcount=1
        for case in en_testcases:
            print(f"---------- Running test '{case}' [{testcount}/{len(en_testcases)}] ------------------")
            testcount=testcount+1
            cmdext=''
            overrides={}

            # collecting loop annotations
            loopanno=f"{en_testcases[case]['path']}/LoopAnnotations_{ctx_flags}.csv"
            if(os.path.isfile(loopanno)):
                cmdext=f'{cmdext} --ta-loop-bounds-file="../{loopanno}"'
            
            loopanno=f"{en_testcases[case]['path']}/CtxSensLoopAnnotations_{ctx_flags}.csv"
            if(os.path.isfile(loopanno)):
                cmdext=f'{cmdext} --ta-loop-bounds-file="../{loopanno}"'
            
            loopanno=f"{en_testcases[case]['path']}/ExtFuncAnnotations_{ctx_flags}.csv"
            if(os.path.isfile(loopanno)):
                cmdext=f'{cmdext} --ta-extfunc-annotation-file="../{loopanno}"'
                overrides["ta-restart-after-external"]='true'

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

            # compile benchmarks
            compile_cmd=gen_compile_cmd(config)
            for i in  en_testcases[case]["code_files"]:
                compile_cmd= compile_cmd+ " " + i
            if "compile_args" in en_testcases[case].keys() :
                compile_cmd=compile_cmd=" " + en_testcases[case]["compile_args"]
            if(subprocess.call(compile_cmd,shell=True)):
                print(f"ERROR compiling with cmd: {compile_cmd}")
                recover()
                continue

            # link benchmarks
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

            # copy files into tmp folder
            config_name=re.sub('/','_',config)
            id =f"{config_name}_{case}"
            tmp_folder = f'./tmp_{id}/'
            subprocess.call(f"rm -r -f {tmp_folder}",shell=True)
            subprocess.call(f"mkdir {tmp_folder}",shell=True)
            subprocess.call(f"cp optimized.ll {tmp_folder}",shell=True)
            subprocess.call("rm -f ./*.ll",shell=True)

            preCompList.remove(id)
            postCompList.append(id)
            updateProgressFile(preCompList,postCompList,runningList,doneList,errorList)

            llvmta_cmd=gen_command_part(config,overrides)+' '+cmdext+' optimized.ll'
            
            if (not multithreading):
                # updating progress file
                postCompList.remove(f"{id}")
                runningList.append(f"{id}")
                updateProgressFile(preCompList,postCompList,runningList,doneList,errorList)

                # running llvmta
                output_file=open(f"./tmp_{id}/cmd_output.txt",'w')
                if(subprocess.call(f"cd {tmp_folder} ;time -v taskset --cpu-list 0 ../{llvmta_cmd}",shell=True,stderr=output_file,stdout=output_file)):
                    print(f"ERROR runnig llvmta with cmd: {llvmta_cmd}")
                    runningList.remove(f"{id}")
                    errorList.append(f"{id}")
                    updateProgressFile(preCompList,postCompList,runningList,doneList,errorList)
                    subprocess.call(f'cat {output_file}',shell=True)
                    recover()
                    continue
                

                subprocess.call(f"rm -f -r {results_folder}/{id}",shell=True)
                subprocess.call(f"mkdir {results_folder}/{id}",shell=True)
                subprocess.call(f"cp -r {tmp_folder}/* {results_folder}/{id}/",shell=True)
                subprocess.call(f"rm -f -r {tmp_folder}",shell=True)

                if(reduceResults):
                    rm_list=""
                    for i in range(len(rm_file_list)):
                        rm_list=rm_list+' '+f"{results_folder}/{id}/{rm_file_list[i]}"
                    subprocess.call(f"rm -f {rm_list}",shell=True)

            
            if(multithreading):
                # building cmd
                call_cmd=f"cd ./tmp_{id}/ ;time -v %d ../{llvmta_cmd};cd ..;" # run llvmta
                call_cmd=f"{call_cmd}rm -f -r {results_folder}/{id};"   # clear results folder
                call_cmd=f"{call_cmd}mkdir {results_folder}/{id};"
                call_cmd=f"{call_cmd}cp -r {tmp_folder}/* {results_folder}/{id}/;" # copy to results folder
                call_cmd=f"{call_cmd}rm -f -r {tmp_folder}/;" # remove tmp folder
                # remove files to reduce size
                if(reduceResults):
                    rm_list=""
                    for i in range(len(rm_file_list)):
                        rm_list=rm_list+' '+f"{results_folder}/{id}/{rm_file_list[i]}"
                    call_cmd=f"{call_cmd}rm -f {rm_list};"
                # append to list waiting to run
                multi_cmd_list.append(call_cmd)
                # append output file for cmd 
                multi_outf_list.append(f"./tmp_{id}/cmd_output.txt")
                # add cmd to lookup
                process_to_id[call_cmd]=id
                total=total+1

                # check for finished experiments
                current_len = len(multithreading_pool)
                for i in range(current_len):
                    p=multithreading_pool.pop(0)
                    if(p.poll()==None):
                        multithreading_pool.append(p)
                        continue
                    # mark core as free
                    free_cores.add(id_to_core[process_to_id[p]])
                    # check for errors
                    if(p.poll()!=0 or (not os.path.isfile(f"{results_folder}/{process_to_id[p]}/TotalBound.xml"))):
                        print(f"{results_folder}/{process_to_id[p]}/TotalBound.xml")
                        print(f"Error in {p.args}")
                        runningList.remove(process_to_id[p])
                        errorList.append(process_to_id[p])
                        updateProgressFile(preCompList,postCompList,runningList,doneList,errorList)
                    else:
                        runningList.remove(process_to_id[p])
                        doneList.append(process_to_id[p])
                        updateProgressFile(preCompList,postCompList,runningList,doneList,errorList)

                    done =done+1
                
                # start new threads
                while(len(multi_cmd_list)>0 and len(multithreading_pool)<max_cores-1):
                    output_file=open(multi_outf_list.pop(0),'wb')
                    cmd = multi_cmd_list.pop(0)
                    # find free core
                    id=process_to_id[cmd]
                    core=free_cores.pop()
                    id_to_core[id]=core
                    # add free core to cmd
                    cmd=re.sub(r"%d",f"taskset --cpu-list {core}",cmd)
                    process_to_id[cmd]=id

                    # start llvmta
                    multithreading_pool.append(subprocess.Popen(cmd,shell=True,stderr=output_file,stdout=output_file))
                    p=multithreading_pool[-1]
                    process_to_id[p]=process_to_id[cmd]
                    # update progress file 
                    postCompList.remove(process_to_id[p])
                    runningList.append(process_to_id[p])
                    updateProgressFile(preCompList,postCompList,runningList,doneList,errorList)

    if(multithreading):
        while(done<total):
            # start new threads
            while(len(multi_cmd_list)>0 and len(multithreading_pool)<max_cores):
                output_file=open(multi_outf_list.pop(0),'wb')
                cmd = multi_cmd_list.pop(0)
                # find free core
                id=process_to_id[cmd]
                core=free_cores.pop()
                id_to_core[id]=core
                 # add free core to cmd
                cmd=re.sub(r"%d",f"taskset --cpu-list {core}",cmd)
                process_to_id[cmd]=id
                # start llvmta
                multithreading_pool.append(subprocess.Popen(cmd,shell=True,stderr=output_file,stdout=output_file))
                p=multithreading_pool[-1]
                process_to_id[p]=process_to_id[cmd]
                postCompList.remove(process_to_id[p])
                runningList.append(process_to_id[p])
                updateProgressFile(preCompList,postCompList,runningList,doneList,errorList)

            # check for finished experiments
            current_len = len(multithreading_pool)
            for i in range(current_len):
                p=multithreading_pool.pop(0)
                if(p.poll()==None):
                    multithreading_pool.append(p)
                    continue
                # mark core as free
                free_cores.add(id_to_core[process_to_id[p]])
                # check for errors
                if(p.poll()!=0 or (not os.path.isfile(f"{results_folder}/{process_to_id[p]}/TotalBound.xml"))):
                    print(f"Error in {p.args}")
                    runningList.remove(process_to_id[p])
                    errorList.append(process_to_id[p])
                    updateProgressFile(preCompList,postCompList,runningList,doneList,errorList)
                else:
                    runningList.remove(process_to_id[p])
                    doneList.append(process_to_id[p])
                    updateProgressFile(preCompList,postCompList,runningList,doneList,errorList)

                done =done+1

                print(f"{done}/{total} Tests complete",end='\r')
                time.sleep(1)
        subprocess.call("rm -f -r ./tmp_*",shell=True)

    print("All tests done          ")