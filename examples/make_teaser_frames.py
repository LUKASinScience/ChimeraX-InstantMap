"""Make the frames of the InstantMap teaser (run inside ChimeraX with a graphics window, internet for the model fetch):
    runscript examples/make_teaser_frames.py <output folder>
Each scene = graphics window on the left + the real tool window on the right + a caption. Then:
    ffmpeg -framerate 8 -i <folder>/f%04d.png -vf "scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse" teaser.gif
"""
import os, sys
from chimerax.core.commands import run
from PIL import Image, ImageDraw, ImageFont
from Qt.QtCore import QBuffer, QIODevice

out = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/teaser_frames")
os.makedirs(out, exist_ok=True)
for f in os.listdir(out):
    if f.endswith(".png"):
        os.remove(os.path.join(out, f))
W, H, CAP, GW = 800, 460, 44, 416
bi = session.toolshed.find_bundle("ChimeraX-InstantMap", session.logger, installed=True)
frame_no = [0]
try:
    FONT = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
except Exception:
    FONT = ImageFont.load_default()

def grab_tool(tool):
    pm = tool.tool_window.ui_area.grab()
    buf = QBuffer(); buf.open(QIODevice.OpenModeFlag.WriteOnly); pm.save(buf, "PNG")
    import io
    return Image.open(io.BytesIO(bytes(buf.data()))).convert("RGB")

ICONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "icons")
CUR_ICON = [None]

def frame(caption, tool_img, turn=0):
    if turn:
        run(session, f"turn y {turn} center #1")
    gfx = session.main_view.image(GW, GW).convert("RGB")
    im = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    im.paste(gfx, (0, CAP))
    imgs = [] if tool_img is None else (tool_img if isinstance(tool_img, list) else [tool_img])
    if imgs:
        pw, ph = W - GW - 12, H - CAP - 6
        rs = [pw / i.width for i in imgs]
        tot = sum(i.height * r for i, r in zip(imgs, rs)) + 4 * (len(imgs) - 1)
        k = min(1.0, ph / tot)
        y = CAP + 3
        for i, r in zip(imgs, rs):
            t = i.resize((max(1, int(i.width * r * k)), max(1, int(i.height * r * k))), Image.LANCZOS)
            im.paste(t, (GW + 6 + (pw - t.width) // 2, y)); y += t.height + 4
    d.rectangle([0, 0, W, CAP - 1], fill=(17, 24, 39))
    x = 14
    if CUR_ICON[0]:
        ic = Image.open(os.path.join(ICONS, CUR_ICON[0])).convert("RGBA"); ic.thumbnail((34, 34))
        d.rectangle([8, 4, 48, 40], fill=(255, 255, 255)); im.paste(ic, (11, 5), ic); x = 58
    d.text((x, 9), caption, fill=(255, 255, 255), font=FONT)
    im.save(os.path.join(out, f"f{frame_no[0]:04d}.png")); frame_no[0] += 1

def scene(caption, tool_img, n=12, turn=4):
    for _ in range(n):
        frame(caption, tool_img, turn)

ICON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "assets", "logo.png")

def title_card(n=10):
    im = Image.new("RGB", (W, H), (255, 255, 255))
    ic = Image.open(ICON).convert("RGBA"); ic.thumbnail((220, 220))
    im.paste(ic, ((W - ic.width) // 2, 70), ic)
    d = ImageDraw.Draw(im)
    big = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 44)
    d.text((W // 2, 320), "InstantMap", fill=(17, 24, 39), font=big, anchor="mm")
    d.text((W // 2, 370), "Browse, mask and review cryo-EM maps in UCSF ChimeraX", fill=(90, 90, 90), font=FONT, anchor="mm")
    for _ in range(n):
        im.save(os.path.join(out, f"f{frame_no[0]:04d}.png")); frame_no[0] += 1

def tool(name):
    t = bi.run_provider(session, name, session.toolbar)
    session.ui.processEvents() if hasattr(session.ui, "processEvents") else None
    return t

def fresh_egfr():
    run(session, "close session"); run(session, "graphics silhouettes false"); run(session, "lighting default")
    run(session, "windowsize 440 440")
    run(session, "alphafold fetch P00533")
    run(session, "alphafold pae #1 uniprotId P00533")
    run(session, "view")
    run(session, "zoom 0.95")


from Qt.QtWidgets import QApplication

def pump(n=3):
    for _ in range(n):
        QApplication.processEvents()

def grab_widget(w):
    pm = w.grab()
    buf = QBuffer(); buf.open(QIODevice.OpenModeFlag.WriteOnly); pm.save(buf, "PNG")
    import io
    return Image.open(io.BytesIO(bytes(buf.data()))).convert("RGB")

def latest_tool(sub):
    for t in reversed(list(session.tools.list())):
        if sub.lower() in (getattr(t, "display_name", "") or "").lower():
            return t

def top_dialog():
    from Qt.QtWidgets import QDialog
    ds = [w for w in QApplication.topLevelWidgets() if isinstance(w, QDialog) and w.isVisible()]
    return ds[-1] if ds else None

def hold(session_widgets):
    """Pump events and grab the widgets that session_widgets() returns."""
    pump()
    return [grab_widget(w) for w in session_widgets() if w is not None]

def beat(caption, widgets, n=8, turn=4):
    try:
        imgs = hold(widgets)
    except Exception as e:
        session.logger.warning(f"grab failed for '{caption}': {e}"); imgs = []
    scene(caption, imgs, n, turn)

SKIPPED = []
def safe(label, fn):
    try:
        fn()
    except Exception as e:
        import traceback
        SKIPPED.append(label); session.logger.warning(f"beat '{label}' skipped: {e}\n{traceback.format_exc()[-400:]}")

def ui(t): return t.tool_window.ui_area
def fit(t, w=430, h=720):
    tw = t.tool_window
    tw.floating = True; pump()
    tw._dock_widget.resize(w, h); pump()
    return t

def tool(name):
    t = bi.run_provider(session, name, session.toolbar)
    if t is None:
        pump(); run(session, "ui tool show " + name); pump()
        t = latest_tool(name)
    fit(t); return t
def reset():
    run(session, "close session"); run(session, "set bgColor white"); run(session, "graphics silhouettes false"); run(session, "lighting default"); run(session, "windowsize 440 440")
def settle(): pump(5); run(session, "wait 1")

PROJ = os.environ.get("INSTANTMAP_DEMO", os.path.expanduser("~/Desktop/ChimeraX_Plugins/inSTAnt_Map/demo-projekt/relion_projekt"))
CUR_ICON[0] = None
title_card()
CUR_ICON[0] = "instant_map.png"

def show_map(model="#1", level=3.5, color="#3aa6a6"):
    run(session, f"volume {model} style surface rmsLevel {level} color {color}")
    run(session, "view"); run(session, "zoom 0.9")

def pick(panel, name):
    import time
    t0 = time.time()
    while time.time() - t0 < 20:
        names = [(panel.tree.topLevelItem(i).data(0, Qt.ItemDataRole.UserRole) or [None, ""])[1] for i in range(panel.tree.topLevelItemCount())]
        if any(os.path.basename(str(n)) == name for n in names):
            break
        run(session, "wait 3"); pump()
    for i in range(panel.tree.topLevelItemCount()):
        it = panel.tree.topLevelItem(i)
        data = it.data(0, Qt.ItemDataRole.UserRole)
        if data and data[0] == "file" and os.path.basename(data[1]) == name:
            panel.tree.setCurrentItem(it); it.setSelected(True); return it
    raise RuntimeError(name + " not listed")

from Qt.QtCore import Qt

def sc_browser():
    reset(); t = tool("InstantMap"); p = t._map_panel
    p.set_directory(os.path.join(PROJ, "Refine3D", "job003")); p.refresh(); run(session, "wait 5"); settle()
    beat("1 RELION Browser - point it at a job folder, see the maps in it", lambda: [ui(t)], 10, 0)
    pick(p, "run_class001.mrc"); pump()
    beat("1 RELION Browser - select the final map", lambda: [ui(t)], 8, 0)
    p.open_selected(); show_map(); settle()
    beat("1 RELION Browser - open it: the refined map, ready to inspect", lambda: [ui(t)], 14)
safe("browser", sc_browser)

def sc_iterations():
    reset(); t = tool("InstantMap"); p = t._map_panel
    p.set_directory(os.path.join(PROJ, "Class3D", "job002")); p.refresh(); run(session, "wait 5"); settle()
    beat("1 RELION Browser - a Class3D job: every iteration and class", lambda: [ui(t)], 10, 0)
    pick(p, "run_it001_class001.mrc"); p.open_selected(); show_map("#1", 3, "#e0b040"); settle()
    beat("1 RELION Browser - iteration 1, class 1: still blurry", lambda: [ui(t)], 10)
    run(session, "close #1"); pick(p, "run_it025_class001.mrc"); p.open_selected(); show_map("#1", 3.5, "#3aa6a6"); settle()
    beat("1 RELION Browser - iteration 25, class 1: converged", lambda: [ui(t)], 12)
    run(session, "close #1"); pick(p, "run_it025_class001.mrc"); p.open_selected(); pick(p, "run_it025_class002.mrc"); p.open_selected()
    run(session, "volume #1 style surface rmsLevel 3.5 color #3aa6a6"); run(session, "volume #2 style surface rmsLevel 3.5 color #d9534f"); run(session, "tile"); run(session, "view")
    settle()
    beat("1 RELION Browser - compare the two classes side by side", lambda: [ui(t)], 14)
safe("iterations", sc_iterations)

def sc_mask():
    reset(); t = tool("InstantMap"); p = t._map_panel
    p.set_directory(os.path.join(PROJ, "Refine3D", "job003")); p.refresh(); run(session, "wait 3")
    pick(p, "run_class001.mrc"); p.open_selected(); show_map(); settle()
    t._mask_toggle_btn.setChecked(True) if t._mask_toggle_btn.isCheckable() else t._mask_toggle_btn.click(); pump()
    beat("2 Mask Browser - open the mask section next to the map list", lambda: [ui(t)], 8)
    t._open_mask_dialog(); settle()
    d = t._mask_dialog; d.refresh_maps(); d.threshold.setValue(0.025); d.soft.setValue(3); d.extend.setValue(2); pump()
    beat("2 Mask Browser - Create Mask from Map: threshold, extension, soft edge", lambda: [d, ui(t)], 10)
    d._run(); settle()
    run(session, "volume #2 style surface level 0.5 color #f0b030"); run(session, "hide #1 models"); run(session, "view"); settle()
    beat("2 Mask Browser - the new mask: soft edge around the protein", lambda: [d, ui(t)], 12)
    run(session, "show #1 models"); run(session, "volume #1 style mesh color #3aa6a6"); run(session, "volume #2 style surface level 0.5 color #f0b030 transparency 0.6"); settle()
    beat("2 Mask Browser - map (mesh) inside its mask", lambda: [d, ui(t)], 12)
    d.close()
safe("mask", sc_mask)

def sc_history():
    reset(); t = tool("InstantMap"); t._tabs.setCurrentIndex(1); pump()
    beat("3 RELION History - load a project folder", lambda: [ui(t)], 8, 0)
    t._relion_dir_entry.setText(PROJ); t._on_relion_dir_edited(); settle()
    beat("3 RELION History - every job upstream of the newest one, as a list", lambda: [ui(t)], 12, 0)
    t._relion_job_list.setCurrentRow(t._relion_job_list.count() - 1); pump()
    t._open_relion_job_map(); run(session, "volume #1 style surface rmsLevel 3.5 color #3aa6a6"); run(session, "view"); settle()
    beat("3 RELION History - Open Job Map: the final map of the selected job", lambda: [ui(t)], 12)
    t._show_relion_job_tree(); settle()
    d0 = top_dialog()
    if d0:
        d0.resize(560, 420); pump()
        from Qt.QtWidgets import QGraphicsView
        from Qt.QtCore import Qt as _Qt
        for v in d0.findChildren(QGraphicsView):
            v.fitInView(v.scene().itemsBoundingRect().adjusted(-10, -10, 10, 10), _Qt.AspectRatioMode.KeepAspectRatio)
        pump(); run(session, "wait 2"); pump()
    beat("3 RELION History - Show Job Tree: how the maps were made", lambda: [top_dialog()], 14)
    d = top_dialog()
    if d: d.close()
    t._show_relion_methods_draft(); settle()
    d0 = top_dialog()
    if d0: d0.resize(560, 420); pump(); run(session, "wait 2"); pump()
    beat("3 RELION History - Methods draft: text for the paper, from the pipeline", lambda: [top_dialog()], 12, 0)
    d = top_dialog()
    if d: d.close()
safe("history", sc_history)

def sc_tabs():
    reset(); t = tool("InstantMap")
    t._tabs.setCurrentIndex(2); pump()
    beat("4 CryoSPARC Browser - the same browsing for CryoSPARC job folders", lambda: [ui(t)], 9, 0)
    t._tabs.setCurrentIndex(3); pump()
    beat("5 SSH - browse and open maps on a cluster over SSH", lambda: [ui(t)], 9, 0)
safe("tabs", sc_tabs)

CUR_ICON[0] = None
title_card()
session.logger.info(f"teaser frames: {frame_no[0]} in {out}; skipped beats: {SKIPPED}")
