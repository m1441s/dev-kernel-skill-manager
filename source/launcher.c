#include <Python.h>
#include <CoreFoundation/CoreFoundation.h>
#include <sys/stat.h>
#include <limits.h>
#include <unistd.h>

static void check(PyStatus status) {
    if (PyStatus_Exception(status)) Py_ExitStatusException(status);
}

int main(int argc, char **argv) {
    char res[PATH_MAX], path[PATH_MAX];
    CFURLRef resources=CFBundleCopyResourcesDirectoryURL(CFBundleGetMainBundle());
    if (!resources || !CFURLGetFileSystemRepresentation(resources,true,(UInt8*)res,sizeof res)
        || strlen(res)>PATH_MAX-80) return 1;
    umask(077);
    if(chdir("/"))return 1;
    PyPreConfig pre;
    PyPreConfig_InitIsolatedConfig(&pre);
    pre.utf8_mode=1;
    check(Py_PreInitialize(&pre));
    PyConfig config;
    PyConfig_InitIsolatedConfig(&config);
    config.site_import=0;
    config.write_bytecode=0;
    config.module_search_paths_set=1;
    check(PyConfig_SetBytesString(&config,&config.home,res));
    check(PyConfig_SetBytesString(&config,&config.program_name,argv[0]));
    const char *locations[]={"python312.zip","../Frameworks","."};
    for(int i=0;i<3;i++) {
        snprintf(path,sizeof path,"%s/%s",res,locations[i]);
        wchar_t *wide=Py_DecodeLocale(path,NULL);
        if(!wide)return 1;
        check(PyWideStringList_Append(&config.module_search_paths,wide));
        PyMem_RawFree(wide);
    }
    snprintf(path,sizeof path,"%s/bridge.py",res);
    check(PyConfig_SetBytesString(&config,&config.run_filename,path));
    check(PyConfig_SetBytesArgv(&config,argc,argv));
    check(Py_InitializeFromConfig(&config));
    PyConfig_Clear(&config);
    return Py_RunMain();
}
