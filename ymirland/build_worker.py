"""One process per package. Its OS high-water mark belongs to this job alone."""
import json
from pathlib import Path
import subprocess
import sys

from .features import FeatureError


def peak_bytes():
    try:
        if sys.platform=="win32":
            import ctypes as c
            # PROCESS_MEMORY_COUNTERS begins with two DWORDs followed by eight SIZE_T fields.
            class Counters(c.Structure):
                _fields_ = [("size",c.c_uint32),("faults",c.c_uint32),("values",c.c_size_t*8)]
            stats = Counters()
            stats.size = c.sizeof(stats)
            process = c.windll.kernel32.GetCurrentProcess
            process.restype = c.c_void_p
            if c.windll.psapi.GetProcessMemoryInfo(c.c_void_p(process()),c.byref(stats),stats.size):
                return stats.values[0]
        elif sys.platform in ("linux","darwin"):
            import resource
            return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=="darwin" else 1024)
    except (ImportError,AttributeError,OSError):
        pass
    return None


WORKER_FLAG="--build-worker"


def worker_command(path):
    """The process that runs one package. A frozen build has no ``python -m``: its command-line program takes
    ``--build-worker <file>`` instead (``ymirland.desktop.cli_main``)."""
    if getattr(sys,"frozen",False):
        from . import APP_SLUG
        folder = Path(sys.executable).resolve().parent
        return [str(next((folder/(APP_SLUG+"-cli"+ext) for ext in (".exe","") if (folder/(APP_SLUG+"-cli"+ext)).is_file()),
                         folder/(APP_SLUG+"-cli"))),WORKER_FLAG,str(path.resolve())]
    python = Path(sys.executable)
    if python.name.lower()=="pythonw.exe":
        python = python.with_name("python.exe")
    return [str(python),"-m","ymirland.build_worker",str(path.resolve())]


def run_worker(doc,options,path):
    result = subprocess.run(worker_command(path),
                            cwd=Path(__file__).resolve().parents[1],
                            input=json.dumps([doc,options],ensure_ascii=False).encode(),
                            capture_output=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    if result.returncode:
        raise FeatureError(f"Export worker exited with code {result.returncode}",500)
    response = json.loads(result.stdout)
    if "error" in response:
        raise FeatureError(response["error"],response["status"])
    return response["peak_bytes"]


def main(target):
    from .build import files
    document,options = json.load(sys.stdin.buffer)
    try:
        with Path(target).open("xb") as out:
            files(document,destination=out,**options)
        print(json.dumps({"peak_bytes":peak_bytes()}))
    except OSError as error:
        print(json.dumps({"error":str(error),"status":500}))
    except FeatureError as error:
        print(json.dumps({"error":str(error),"status":error.status}))


if __name__=="__main__":
    main(sys.argv[1])
