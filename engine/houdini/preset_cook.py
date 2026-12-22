"""Nonblocking YmirLand CLI bridge. Call from the host main thread, one queue per output."""
import base64
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from uuid import uuid4


class PresetCook:
    def __init__(self,command,folder,working_directory=None):
        self.command=list(command)
        self.cwd=working_directory
        self.root=Path(folder).resolve()
        self.root.mkdir(parents=True,exist_ok=True)
        self.active=None
        self.latest=None

    def start(self,collection,name):
        self.cancel()
        token=uuid4().hex
        scratch=TemporaryDirectory(dir=self.root)
        path=Path(scratch.name)
        try:
            with (path/"result.json").open("wb") as output:
                proc=subprocess.Popen([*self.command,"cook-preset","--collection","@"+str(Path(collection).resolve()),
                                       "--name="+name],cwd=self.cwd,stdout=output,stderr=subprocess.STDOUT,
                                      creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        except Exception:
            scratch.cleanup()
            raise
        self.active=(token,proc,scratch)
        return token

    def cancel(self,token=None):
        if self.active is None or token is not None and self.active[0]!=token:
            return False
        _,proc,scratch=self.active
        if proc.poll() is None:
            proc.kill()
        proc.wait()
        self.active=None
        scratch.cleanup()
        return True

    def poll(self,token):
        """None while pending. Only the current token may publish a new immutable layer set."""
        if self.active is None or token!=self.active[0]:
            raise ValueError("Stale cook")
        _,proc,scratch=self.active
        if proc.poll() is None:
            return None
        self.active=None
        path=Path(scratch.name)
        try:
            text=(path/"result.json").read_text(encoding="utf8")
            if proc.returncode:
                raise RuntimeError(text[:1000])
            data=json.loads(text)
            layers=path/"layers"
            layers.mkdir()
            kind=data["kind"]
            if kind=="h":
                (layers/"height.png").write_bytes(base64.b64decode(data["png"],validate=True))
            if "texture" in data:
                filename="mask.png" if kind=="m" else "color.png"
                (layers/filename).write_bytes(base64.b64decode(data["texture"],validate=True))
            metadata={k:data[k] for k in ("name","kind","size","credits","min_m","max_m")}
            (layers/"layers.json").write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding="utf8")
            destination=self.root/token
            os.rename(layers,destination)
            self.latest=destination
            return destination
        finally:
            scratch.cleanup()
