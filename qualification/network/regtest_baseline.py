"""Two real, isolated Aurzola regtest nodes. No resilience adapter linked."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

GENESIS = "ea1e2b682394b7d10fc4efcf1dc01d78abd886bd93f6809db52119e4c5af6000"

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def wait(predicate, timeout=120):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        if predicate():
            return
        time.sleep(.25)
    raise RuntimeError("condition timeout")

class Node:
    def __init__(self, binary, root, index):
        self.binary=binary
        self.data=root/f"node{index}"
        self.data.mkdir()
        self.p2p=19440+index
        self.rpcport=19540+index
        self.proc=None
        self.env=dict(os.environ,HOME=str(root),XDG_CONFIG_HOME=str(root/"config"),
                      XDG_DATA_HOME=str(root/"xdg"))
    def rpc(self,*args,timeout=30):
        result=subprocess.run([str(self.binary/"aurzola-cli"),"-chain=regtest",
            f"-datadir={self.data}",f"-rpcport={self.rpcport}",*map(str,args)],
            env=self.env,capture_output=True,text=True,timeout=timeout,check=True)
        out=result.stdout.strip()
        try: return json.loads(out)
        except json.JSONDecodeError: return out
    def start(self):
        self.proc=subprocess.Popen([str(self.binary/"aurzolad"),"-chain=regtest",
            f"-datadir={self.data}",f"-port={self.p2p}",f"-rpcport={self.rpcport}",
            f"-bind=127.0.0.1:{self.p2p}","-rpcbind=127.0.0.1",
            "-rpcallowip=127.0.0.1","-server=1","-listen=1","-connect=0",
            "-dnsseed=0","-fixedseeds=0","-discover=0","-listenonion=0",
            "-disablewallet=1","-printtoconsole=0","-enablemainnetmining=0",
            "-recoverstalemainnettip=0"],env=self.env)
        def ready():
            if self.proc.poll() is not None: raise RuntimeError("node exited")
            try: return self.rpc("getblockchaininfo")["chain"]=="regtest"
            except (subprocess.CalledProcessError,subprocess.TimeoutExpired): return False
        wait(ready)
        require(self.rpc("getblockhash",0)==GENESIS,"wrong genesis")
    def stop(self):
        if self.proc is None: return
        try:
            if self.proc.poll() is None:
                self.rpc("stop")
                self.proc.wait(timeout=60)
            require(self.proc.returncode==0,"unclean node exit")
        finally:
            if self.proc.poll() is None:
                self.proc.terminate()
                try: self.proc.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    self.proc.kill(); self.proc.wait()
    def mine(self,n,script):
        hashes=self.rpc("generatetodescriptor",n,f"raw({script})",timeout=600)
        require(isinstance(hashes,list) and len(hashes)==n,"block generation incomplete")
        return hashes[-1]
    def info(self): return self.rpc("getblockchaininfo")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--bin",type=Path,required=True)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="rc06-regtest-") as path:
        root=Path(path)
        a,b=[Node(args.bin.resolve(),root,i) for i in (0,1)]
        def connect():
            a.rpc("addnode",f"127.0.0.1:{b.p2p}","onetry")
            wait(lambda:a.rpc("getconnectioncount")>0 and b.rpc("getconnectioncount")>0)
        def same(tip):
            wait(lambda:a.info()["bestblockhash"]==tip and b.info()["bestblockhash"]==tip)
            require(a.info()["chainwork"]==b.info()["chainwork"],"chainwork mismatch")
        try:
            a.start(); b.start(); connect()
            base=a.mine(1,"51")
            same(base)
            print("Independent genesis and Scrypt propagation PASS",flush=True)
            a.rpc("setnetworkactive","false"); b.rpc("setnetworkactive","false")
            wait(lambda:a.rpc("getconnectioncount")==0 and b.rpc("getconnectioncount")==0)
            left=a.mine(1,"51")
            right=b.mine(2,"52")
            require(left!=right,"competing tips required")
            require(int(b.info()["chainwork"],16)>int(a.info()["chainwork"],16),"fixture must have higher work")
            require(a.info()["bestblockhash"]==left and b.info()["bestblockhash"]==right,"partition failed")
            a.rpc("setnetworkactive","true"); b.rpc("setnetworkactive","true")
            connect(); same(right)
            require(any(t["hash"]==left and t["status"]!="active" for t in a.rpc("getchaintips")),"old tip missing")
            print("Real P2P competing histories and higher-work convergence PASS",flush=True)
            def utxo(n):
                s=n.rpc("gettxoutsetinfo",timeout=120)
                return (s["height"],s["bestblock"],s["txouts"],s["total_amount"],s["hash_serialized_3"])
            expected=utxo(b)
            require(utxo(a)==expected,"UTXO mismatch")
            a.stop(); a.start(); connect(); same(right)
            require(utxo(a)==expected,"restart UTXO mismatch")
            print(json.dumps({"tip":right,"chainwork":a.info()["chainwork"],"utxo":expected}))
            print("Restart and independent UTXO reconciliation PASS",flush=True)
        finally:
            try: a.stop()
            finally: b.stop()

if __name__=="__main__":
    main()
