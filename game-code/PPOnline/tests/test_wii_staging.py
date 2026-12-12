"""Start an isolated loopback instance of upstream accounts, mm and PostgreSQL.
Run from PPOnline under Windows after building the server debug binaries.
"""
import json
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import time
import urllib.request

root=Path("../..").resolve()
sys.path[:0]=[str(root/"tools/staging"),str(Path("tests").resolve())]
import staging as s
from test_wii_ticket import staging_pair,two_peers

(root/"run").mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir=root/"run",prefix="wii-",ignore_cleanup_errors=True) as base:
    s.STAGE=Path(base)
    s.LOGS=s.STAGE/"logs"
    s.LOGS.mkdir()
    (s.STAGE/'pgdata').mkdir()
    cfg=dict(s.DEFAULTS,lan_ip="127.0.0.1",pg_password=secrets.token_hex(16),
             play_key_secret=secrets.token_hex(32),pg_port=55479,accounts_port=18184,
             mm_port=43314,mm_status_port=43315,games_store=False)
    services=[]
    s.say=lambda msg:None
    def launch(name,**params):
        with (s.LOGS/(name+".log")).open("wb") as f:
            proc=subprocess.Popen([root/"server/target/debug"/(name+".exe")],cwd=root/"server",
                env=dict(s.server_env(cfg),**params),stdout=f,stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NO_WINDOW)
        services.append(proc)
        for _ in range(150):
            time.sleep(.1)
            if proc.poll() is not None: raise RuntimeError(name+" exited: "+str(proc.returncode))
            if name=="accounts" and s.accounts_healthy(cfg): return
            if name=="mm" and b"mm listening" in (s.LOGS/"mm.log").read_bytes(): return
        raise RuntimeError(name+" did not start")
    def identity(name):
        auth=s.account_login(cfg,name)
        assert auth, "staging login failed"
        req=urllib.request.Request("http://127.0.0.1:18184/v1/me/user-json",
            headers={"Authorization":"Bearer "+auth["token"]})
        with urllib.request.urlopen(req,timeout=5) as response:
            return json.load(response)
    try:
        pw=s.STAGE/"pgpass.tmp"
        pw.write_text(cfg["pg_password"])
        s.run([str(s.PG_BIN/"initdb.exe"),"-D",str(s.STAGE/"pgdata"),"-U","pp","-A","scram-sha-256",
               "--pwfile="+str(pw),"-E","UTF8","--locale=C"],log=s.LOGS/"initdb.log")
        pw.unlink()
        with (s.LOGS/"pg.log").open("wb") as log:
            pg=subprocess.Popen([s.PG_BIN/"postgres.exe","-D",s.STAGE/"pgdata","-p","55479",
                "-c","listen_addresses=127.0.0.1"],stdout=log,stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NO_WINDOW)
        for _ in range(100):
            time.sleep(.1)
            if pg.poll() is not None: raise RuntimeError((s.LOGS/"pg.log").read_text(errors="replace")[-400:])
            if subprocess.call([s.PG_BIN/"pg_isready.exe","-h","127.0.0.1","-p","55479","-U","pp",
                "-d","postgres","-q"])==0: break
        else: raise RuntimeError("Postgres startup timeout")
        s.ensure_database(cfg)
        launch("accounts",ACCOUNTS_LISTEN="127.0.0.1:18184")
        launch("mm",MM_LISTEN="127.0.0.1:43314",MM_STATUS_LISTEN="127.0.0.1:43315")
        red,blue=identity("Red"),identity("Blue")
        staging_pair(red,blue,cfg["mm_port"],2)
        time.sleep(12.5)  # engine.rs FAILED_REQUEUE treats earlier searches as failed P2P
        staging_pair(red,blue,cfg["mm_port"],1)
        time.sleep(12.5)
        two_peers(red,blue,cfg["mm_port"])
    finally:
        for proc in reversed(services):
            if proc.poll() is None: proc.terminate()
            proc.wait(timeout=10)
        if "pg" in locals() and pg.poll() is None:
            if s.pg_ctl("-m","fast","-w","stop",check=False): pg.terminate()
            pg.wait(timeout=10)
