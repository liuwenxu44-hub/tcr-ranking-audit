"""Audit existing ranking scores against tie-aware references and candidate coverage."""
from diagnose import *
import argparse,tempfile
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('mode',choices=['tables']);a.add_argument('input',type=Path);a.add_argument('output',type=Path)
 z=a.parse_args();need(not z.output.exists(),'output exists; choose a new directory');need(z.output.parent.is_dir(),'missing output parent')
 with tempfile.TemporaryDirectory(dir=z.output.parent) as td:
  out=Path(td)/'result';out.mkdir()
  general(z.input,out)
  (out/'SHA256SUMS.txt').write_text(''.join(sha(f.read_bytes())+'  '+f.name+'\n' for f in sorted(out.iterdir())),encoding='utf8',newline='\n')
  out.rename(z.output)
 print('Completed',z.mode,'audit in',z.output)
if __name__=='__main__':main()
