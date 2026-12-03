"""Capture the pixels of a real xterm window in the task-owned X server."""
import argparse,json,os,re,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--title',required=True);p.add_argument('--output',required=True);a=p.parse_args()
root=Path(__file__).resolve().parents[1];session=json.loads((root/'artifacts/evidence/reproduction_run/terminal/session.json').read_text());os.environ['DISPLAY']=session['display'];os.environ['GDK_BACKEND']='x11'
tree=subprocess.check_output(['xwininfo','-display',session['display'],'-root','-tree'],text=True)
ids=[re.search(r'(0x[0-9a-f]+)',line).group(1) for line in tree.splitlines() if '"'+a.title+'"' in line]
assert len(ids)==1,('Expected a single owned terminal window',ids)
info=subprocess.check_output(['xwininfo','-display',session['display'],'-id',ids[0]],text=True)
def value(label):return int(re.search(re.escape(label)+r':\s+(-?\d+)',info).group(1))
x,y,width,height=[value(k) for k in ['Absolute upper-left X','Absolute upper-left Y','Width','Height']]
import gi
gi.require_version('Gdk','3.0');from gi.repository import Gdk
Gdk.init([]);display=Gdk.Display.get_default();window=display.get_default_screen().get_root_window();pix=Gdk.pixbuf_get_from_window(window,x,y,width,height);assert pix
out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True);pix.savev(str(out),'png',[],[])
(out.with_suffix('.capture.json')).write_text(json.dumps({'capture':'Actual pixels from task-owned xterm/X11 display','title':a.title,'window_id':ids[0],'display':session['display'],'width':width,'height':height},indent=2));print(out)
