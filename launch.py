import os, sys, socket, subprocess, time, webbrowser, urllib.request
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
with socket.socket() as sock:
    sock.bind(("127.0.0.1",0))
    port=str(sock.getsockname()[1])
url="http://127.0.0.1:"+port
env={**os.environ,"PYTHONUTF8":"1","STREAMLIT_BROWSER_GATHER_USAGE_STATS":"false"}
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
with open("startup.log","w",encoding="utf-8") as log:
    proc=subprocess.Popen([sys.executable,"-m","streamlit","run","app.py","--server.address=127.0.0.1","--server.port="+port,"--server.headless=true"],stdout=log,stderr=subprocess.STDOUT,env=env)
    try:
        for i in range(120):
            if proc.poll() is not None: break
            try:
                with opener.open(url+"/_stcore/health",timeout=1) as response:
                    if response.read().strip()==b"ok":
                        print("IronPulse is ready. Open",url,flush=True)
                        print("Keep this window open. Press Ctrl+C to stop.",flush=True)
                        if "--test" in sys.argv: sys.exit(0)
                        try: webbrowser.open_new_tab(url)
                        except Exception: pass
                        sys.exit(proc.wait())
            except OSError: pass
            time.sleep(.5)
        print("Could not start IronPulse. Check startup.log in this folder.")
        sys.exit(1)
    except KeyboardInterrupt: pass
    finally:
        if proc.poll() is None: proc.terminate()
