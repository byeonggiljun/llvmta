import os,json,re,subprocess
import sqlite3


def collect_results(exp_select_conf:str,bench_select_conf:str,results_folder:str):
    print("collecting results ...")
    # check for correct cwd
    sub_path="/testcases/batch_testing"
    if(os.getcwd()[-len(sub_path):]!=sub_path):
        print(f"This script can only be run from ${{main_folder}}{sub_path}/")
        exit(1)

    # Check if all files exist
    for file in [exp_select_conf,bench_select_conf]:
        if(not os.path.isfile(file)):
            print(f"file {file} not found")
            exit(1)

    # check result folder exists
    if(not os.path.isdir(results_folder)):
        print(f"folder {results_folder} not found")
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


    # clean up results folder
    if (not os.path.isdir(f"{results_folder}/individual/")):
        subprocess.call(f"mkdir ./individual/; mv {results_folder}/* ./individual/; mv ./individual/ {results_folder}/individual/",shell=True)

    subprocess.call(f"rm -f -r {results_folder}/testcases",shell=True)
    subprocess.call(f"mkdir {results_folder}/testcases",shell=True)

    #create database
    subprocess.call(f"rm -f {results_folder}/testdata.sqlite",shell=True)
    db = sqlite3.connect(f"{results_folder}/testdata.sqlite")
    tablename="Testruns"

    # extract relevant settings for database
    type_map={'int':'INT', 'unsigned':'INT', 'double':'DOUBLE', 'std::string':'VARCHAR', 'bool':'BOOL'}
    rel_settings=set()
    f=open(en_configs[0],'r')
    base_config= json.load(f)
    f.close()
    type_set=dict()
    for conf_it in en_configs:
        f=open(conf_it,'r')
        conf= json.load(f)
        f.close()
        for cat in conf:
            for opt_name in conf[cat]['options']:
                opt=conf[cat]['options'][opt_name]
                type_set[opt_name]=conf[cat]['options'][opt_name]['type']
                if(opt['value']!=base_config[cat]['options'][opt_name]['value']):
                    rel_settings.add(opt_name)
            for opt_name in conf[cat]['bits']:
                opt=conf[cat]['bits'][opt_name]
                type_set[opt_name]=conf[cat]['bits'][opt_name]['type']
                if(opt['value']!=base_config[cat]['bits'][opt_name]['value']):
                    rel_settings.add(opt_name)

    # generate Table
    settings_query_str=''
    for i in rel_settings:
        i_type=type_set[i]
        if(i_type in type_map.keys()):
            i_type=type_map[i_type]    
        else:
            i_type='VARCHAR'
        type_set[i]=i_type
        settings_query_str=f'{settings_query_str}{i} {i_type}, '
    db.execute(f"CREATE TABLE {tablename}(name VARCHAR PRIMARY KEY, benchmark VARCHAR, config VARCHAR, {settings_query_str}wcet INT, i_misses INT, d_misses INT, solver_loss_wcet INT, solver_loss_i_misses INT, solver_loss_d_misses INT, runtime DOUBLE, cpu_usage DOUBLE, memory_usage INT, wall_run_time DOUBLE)")
    # add rows
    for case in en_testcases:
        for conf in en_configs:
            db.execute(f"INSERT INTO {tablename}(name,benchmark,config)VALUES(\"{case}_{conf}\",\"{case}\",\"{conf}\")")
            # add additional information
            conf_f=open(conf)
            conf_j=json.load(conf_f)
            conf_f.close()
            for cat in conf_j:
                for opt_name in conf_j[cat]['options']:
                    if(opt_name in rel_settings):
                        opt=conf_j[cat]['options'][opt_name]
                        value=opt['value']
                        if(type_set[opt_name]=='VARCHAR'):
                            db.execute(f'UPDATE {tablename} SET {opt_name}="{value}"  WHERE name = "{case}_{conf}"')
                        else:
                            db.execute(f'UPDATE {tablename} SET {opt_name}={value}  WHERE name = "{case}_{conf}"') 
                for opt_name in conf_j[cat]['bits']:
                    if(opt_name in rel_settings):
                        opt=conf_j[cat]['bits'][opt_name]
                        value=opt['value']
                        if(type_set[opt_name]=='VARCHAR'):
                            db.execute(f'UPDATE {tablename} SET {opt_name}="{value}"  WHERE name = "{case}_{conf}"')
                        else:
                            db.execute(f'UPDATE {tablename} SET {opt_name}={value}  WHERE name = "{case}_{conf}"')

    for case in en_testcases:
        d_miss_list=[]
        i_miss_list=[]
        timing_list=[]
        d_miss_sloss_list=[]
        i_miss_sloss_list=[]
        timing_sloss_list=[]
        run_time_list=[]
        ignore_conf=True
        for conf in en_configs:
            config_name=re.sub('/','_',conf)
            id =f"{config_name}_{case}"
            # find results
            dmisses="inf"
            imisses="inf"
            timing="inf"
            dmisseslb="inf"
            imisseslb="inf"
            timinglb="inf"
            bounds_files_path=f"{results_folder}/individual/{id}/TotalBound.xml"
            if(not os.path.isfile(bounds_files_path)):
                print(f"Warning: file {bounds_files_path} not found")
                continue
            else:
                ignore_conf=False
            r_file = open(bounds_files_path,'r')
            r_txt=r_file.read()
            r_file.close()
            try:
                dmisses=int(re.findall(r'<IntAna_MaxDataMisses_DataMisses\s*ub="(-?\d*)"\s*lb="-?\d*"\s*/>',r_txt)[0])
                dmisseslb=int(re.findall(r'<IntAna_MaxDataMisses_DataMisses\s*ub="-?\d*"\s*lb="(-?\d*)"\s*/>',r_txt)[0])
            except:
                dmisses="inf"
                dmisseslb="inf"
            try:
                imisses=int(re.findall(r'<IntAna_MaxInstrMisses_InstrMisses\s*ub="(-?\d*)"\s*lb="-?\d*"\s*/>',r_txt)[0])
                imisseslb=int(re.findall(r'<IntAna_MaxInstrMisses_InstrMisses\s*ub="-?\d*"\s*lb="(-?\d*)"\s*/>',r_txt)[0])
            except:
                imisses="inf"
                imisseslb="inf"
            try:
                timing=int(re.findall(r'<time\s*ub="(-?\d*)"\s*lb="-?\d*"\s*/>',r_txt)[0])
                timinglb=int(re.findall(r'<time\s*ub="-?\d*"\s*lb="(-?\d*)"\s*/>',r_txt)[0])
            except:
                timing="inf"      
                timinglb="inf"

            t_file = open(f"{results_folder}/individual/{id}/cmd_output.txt",'r')
            t_txt=t_file.read()
            t_file.close()
            try:
                run_time=float(re.findall(r'User\s+time\s+\(seconds\):\s+(\d*\.?\d+)',t_txt)[0])
                run_time=run_time+float(re.findall(r'System\s+time\s+\(seconds\):\s+(\d*\.?\d+)',t_txt)[0])      
                cpu_usage=float(re.findall(r'Percent\s+of\s+CPU\s+this\s+job\s+got:\s+(\d*\.?\d+)',t_txt)[0])/100.0
                memory_usage=int(re.findall(r'Maximum\s+resident\s+set\s+size\s+\(kbytes\):\s+(\d+)',t_txt)[0])
                wall_run_time = 0.0
                if(len(re.findall(r'Elapsed\s+\(wall\s+clock\)\s+time\s+\(h:mm:ss\s+or\s+m:ss\):\s+\d+:\d+:\d+',t_txt))>0):
                    wall_run_time=int(re.findall(r'Elapsed\s+\(wall\s+clock\)\s+time\s+\(h:mm:ss\s+or\s+m:ss\):\s+(\d+):\d+:\d+',t_txt)[0])*3600 + int(re.findall(r'Elapsed\s+\(wall\s+clock\)\s+time\s+\(h:mm:ss\s+or\s+m:ss\):\s+\d+:(\d+):\d+',t_txt)[0])*60 + float(re.findall(r'Elapsed\s+\(wall\s+clock\)\s+time\s+\(h:mm:ss\s+or\s+m:ss\):\s+\d+:\d+:(\d*\.?\d+)',t_txt)[0])
                else:
                    wall_run_time=int(re.findall(r'Elapsed\s+\(wall\s+clock\)\s+time\s+\(h:mm:ss\s+or\s+m:ss\):\s+(\d+):\d+',t_txt)[0])*60 + float(re.findall(r'Elapsed\s+\(wall\s+clock\)\s+time\s+\(h:mm:ss\s+or\s+m:ss\):\s+\d+:(\d*\.?\d+)',t_txt)[0])
            except:
                run_time=-1
                cpu_usage=-1
                memory_usage=-1
                wall_run_time=-1
                print(f"Cmd output:/n{t_txt}")
            solver_loss_dmisses= dmisses-dmisseslb if dmisses !="inf" else 0
            solver_loss_imisses= imisses-imisseslb if imisses !="inf" else 0
            solver_loss_timing= timing-timinglb if timing !="inf" else 0
            
            dmisses=dmisses if dmisses !="inf" else -1
            imisses=imisses if imisses !="inf" else -1
            timing=timing if timing !="inf" else -1
            db.execute(f"UPDATE {tablename} SET wcet = {timing},i_misses = {imisses},d_misses = {dmisses},solver_loss_wcet = {solver_loss_timing},solver_loss_i_misses = {solver_loss_imisses},solver_loss_d_misses = {solver_loss_dmisses},runtime = {run_time}, cpu_usage = {cpu_usage}, memory_usage = {memory_usage}, wall_run_time = {wall_run_time} WHERE name = \"{case}_{conf}\"")
            
    # create benchmark db views
    for case in en_testcases:
        db.execute(f'CREATE VIEW cases_{case} AS SELECT * FROM {tablename} WHERE benchmark = \'{case}\'')
    # comit database
    db.commit()

    print("collecting done")
    print(f"results can be found in {results_folder}/testdata.sqlite")
