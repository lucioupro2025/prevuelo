import json, subprocess, time, tempfile, os, sys, socket
import requests
import websocket

BASE_APP = "http://127.0.0.1:8097"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
CDP_PORT = 9224

def free_port(port):
    s = socket.socket()
    try:
        return s.connect_ex(("127.0.0.1", port)) != 0
    finally:
        s.close()

# 1) Start Flask server
env = dict(os.environ)
env["PORT"] = "8097"
server = subprocess.Popen([sys.executable, "main.py"], env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
for _ in range(80):
    if not free_port(8097):
        break
    time.sleep(0.25)
else:
    print("ERROR: server did not start")
    server.terminate(); sys.exit(1)
print("Server up on", BASE_APP)

# Ensure the test user exists (ignore error if already registered)
requests.post(BASE_APP + "/register", data={
    "full_name": "View Test", "email": "view.test@prevuelo.com",
    "password": "ViewPass123", "role": "agronomo",
}, timeout=10)

# 2) Start Chrome headless with CDP
userdir = tempfile.mkdtemp(prefix="prev3d_")
chrome = subprocess.Popen([
    CHROME, "--headless=new", f"--remote-debugging-port={CDP_PORT}",
    f"--user-data-dir={userdir}", "--no-first-run", "--no-default-browser-check",
    "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
    "--window-size=1400,1000", "about:blank",
], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

base = f"http://127.0.0.1:{CDP_PORT}"
for _ in range(80):
    try:
        requests.get(base + "/json/version", timeout=1)
        break
    except Exception:
        time.sleep(0.25)
else:
    print("ERROR: chrome CDP not ready")
    chrome.terminate(); server.terminate(); sys.exit(1)

r = requests.put(base + "/json/new?about:blank", timeout=10)
target = r.json()
ws = websocket.create_connection(target["webSocketDebuggerUrl"], timeout=20)

_id = 0
events = []

def send(method, params=None):
    global _id
    _id += 1
    mid = _id
    ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
    while True:
        msg = json.loads(ws.recv())
        if msg.get("id") == mid:
            return msg
        events.append(msg)

def eval_js(expr, await_promise=False):
    res = send("Runtime.evaluate", {"expression": expr, "returnByValue": True,
                                    "awaitPromise": await_promise})
    return res.get("result", {}).get("result", {}).get("value")

def wait_js(expr, timeout=25, interval=0.3):
    end = time.time() + timeout
    while time.time() < end:
        try:
            if eval_js(expr):
                return True
        except Exception:
            pass
        time.sleep(interval)
    return False

send("Page.enable")
send("Runtime.enable")
send("Log.enable")
send("Network.enable")

# 3) Login
send("Page.navigate", {"url": BASE_APP + "/login"})
wait_js("document.readyState === 'complete'")
eval_js("""
(function(){
  document.getElementById('login-email').value = 'view.test@prevuelo.com';
  document.getElementById('login-password').value = 'ViewPass123';
  document.getElementById('form-login').submit();
  return true;
})()
""")
logged = wait_js("location.pathname === '/' && document.readyState === 'complete'", timeout=25)
print("Login+redirect:", "OK" if logged else "FAILED")

# Wait for report render
report_ok = wait_js("document.getElementById('doc-lote') && document.getElementById('doc-lote').textContent.trim() !== '—'", timeout=25)
print("Report rendered:", "OK" if report_ok else "FAILED")

import base64, pathlib
shotdir = pathlib.Path("shots_3d"); shotdir.mkdir(exist_ok=True)
def screenshot(name):
    try:
        r = send("Page.captureScreenshot", {"format": "png", "fromSurface": True})
        data = r.get("result", {}).get("data")
        if data:
            (shotdir / name).write_bytes(base64.b64decode(data))
            print("Screenshot saved:", shotdir / name)
    except Exception as e:
        print("Screenshot failed:", e)

screenshot("index_2d.png")

# 4) Switch to 3D
eval_js("""
(function(){
  var sel = document.getElementById('view-select');
  sel.value = '3d';
  sel.dispatchEvent(new Event('change', { bubbles: true }));
  return sel.value;
})()
""")

cesium_loaded = wait_js("typeof window.Cesium !== 'undefined'", timeout=30)
print("Cesium.js loaded:", "OK" if cesium_loaded else "FAILED (sin CDN)")

if cesium_loaded:
    viewer_ok = wait_js("window.__hasViewer === true || (document.getElementById('cesium-container') && !document.getElementById('cesium-container').hidden)", timeout=20)
    # Expose viewer via a probe: check canvas inside container
    canvas3d = wait_js("!!document.querySelector('#cesium-container canvas')", timeout=30)
    print("Cesium viewer canvas:", "OK" if canvas3d else "FAILED")
    # Entity count via scene? We can't access closure. Check DOM canvas size.
    size = eval_js("""(() => {
      var c = document.querySelector('#cesium-container canvas');
      return c ? (c.width + 'x' + c.height) : 'none';
    })()""")
    print("Cesium canvas size:", size)
    ents = eval_js("window.__prevuelo3d && window.__prevuelo3d.entities")
    print("Cesium entities (zonas+obstáculos+base):", ents)
    probe = eval_js("""(() => {
      var v = window.__prevuelo3d && window.__prevuelo3d.viewer;
      if (!v) return 'no viewer';
      var cam = v.camera.positionCartographic;
      return JSON.stringify({
        imageryLayers: v.imageryLayers.length,
        tilesLoaded: v.scene.globe.tilesLoaded,
        camHeight_m: Math.round(cam.height),
        camLat: (cam.latitude*180/Math.PI).toFixed(5),
        camLon: (cam.longitude*180/Math.PI).toFixed(5),
        globeShow: v.scene.globe.show
      });
    })()""")
    print("Viewer probe:", probe)
    time.sleep(8)  # dejar que el globo y los tiles carguen
    screenshot("index_3d.png")
    # tile network summary
    tile_total = 0; tile_ok = 0; tile_fail = 0
    for ev in events:
        if ev.get("method") == "Network.responseReceived":
            u = ev["params"]["response"].get("url", "")
            if "tile.openstreetmap.org" in u or "arcgisonline" in u:
                tile_total += 1
                st = ev["params"]["response"].get("status", 0)
                if 200 <= st < 300: tile_ok += 1
                else: tile_fail += 1
    print(f"Map tiles requested: {tile_total} (ok={tile_ok}, fail={tile_fail})")

# 5) Switch back to 2D
eval_js("""
(function(){
  var sel = document.getElementById('view-select');
  sel.value = '2d';
  sel.dispatchEvent(new Event('change', { bubbles: true }));
  return sel.value;
})()
""")
time.sleep(0.5)
back2d = eval_js("document.getElementById('cesium-container').hidden")
print("Back to 2D:", "OK" if back2d else "FAILED")

# Responsive check at several widths
print("\nResponsive overflow check:")
for w in (320, 390, 640, 768, 1024, 1440):
    send("Emulation.setDeviceMetricsOverride", {
        "width": w, "height": 900, "deviceScaleFactor": 1, "mobile": w < 768
    })
    time.sleep(0.35)
    res = eval_js("""(() => {
      var sw = document.documentElement.scrollWidth;
      var cw = document.documentElement.clientWidth;
      var bad = 0, worst = '';
      document.querySelectorAll('body *').forEach(function(el){
        var r = el.getBoundingClientRect();
        if (r.width > 0 && (r.right > cw + 1 || r.left < -1)) {
          bad++; if (!worst) worst = el.tagName + '.' + (el.className || '');
        }
      });
      return JSON.stringify({sw: sw, cw: cw, overflow: sw > cw + 1, outside: bad, worst: worst});
    })()""")
    print(f"  {w}px -> {res}")
send("Emulation.clearDeviceMetricsOverride")

# 6) Collect serious console errors / exceptions
errs = []
for ev in events:
    m = ev.get("method")
    if m == "Runtime.exceptionThrown":
        d = ev["params"].get("exceptionDetails", {})
        errs.append("EXCEPTION: " + (d.get("exception", {}).get("description") or d.get("text", "")))
    elif m == "Log.entryAdded":
        e = ev["params"]["entry"]
        if e.get("level") in ("error",):
            errs.append("LOG ERROR: " + e.get("text", ""))
    elif m == "Runtime.consoleAPICalled":
        if ev["params"].get("type") == "error":
            args = ev["params"].get("args", [])
            txt = " ".join(str(a.get("value", a.get("description", ""))) for a in args)
            errs.append("CONSOLE ERROR: " + txt)

# Filter out network errors that are unrelated (e.g., favicon)
print("\nConsole errors captured:", len(errs))
for e in errs[:20]:
    print("  -", e[:240])

# 7) Cleanup
try:
    ws.close()
except Exception:
    pass
subprocess.run(["taskkill", "/F", "/T", "/PID", str(chrome.pid)], capture_output=True)
server.terminate()
try:
    server.wait(timeout=5)
except Exception:
    server.kill()

print("\nDONE")
