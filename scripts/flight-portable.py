"""Bundle the simulator for local use with an installed esbuild executable."""
import base64
from pathlib import Path
import subprocess
import sys

site = Path(__file__).resolve().parents[1] / "public"
flight = site / "drones/fly"
html = (flight / "index.html").read_text()
font = base64.b64encode((site / "static/fonts/IBMPlexSans-Regular.ttf").read_bytes()).decode()
css = (flight / "fly.css").read_text().replace("/static/fonts/IBMPlexSans-Regular.ttf","data:font/ttf;base64,"+font)
js = subprocess.check_output(["esbuild", "fly.mjs", "--bundle", "--minify","--format=iife"],cwd=flight,text=True)
html = html.replace('<link rel="stylesheet" href="fly.css" />', f"<style>{css}</style>")
html = html.replace('<link rel="manifest" href="app.webmanifest" />', "")
html = html.replace('<script type="module" src="fly.mjs"></script>', '<script type="module">'+js.replace('</script','<\\/script')+'</script>')
licenses = [(flight/"three-LICENSE.txt").read_text(), (site/"static/fonts/IBM-Plex-OFL.txt").read_text()]
Path(sys.argv[1]).write_text(html+"\n<!--"+"\n".join(licenses).replace("--","- -")+"-->\n")
