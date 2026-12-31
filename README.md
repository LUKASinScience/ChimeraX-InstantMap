# InstantMap

![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)
![ChimeraX](https://img.shields.io/badge/ChimeraX-plugin-orange)

**Tired of manually refreshing your classification or refinement directories in ChimeraX? InstantMap automatically monitors a directory for new MRC/MAP files and keeps the list up to date — so the latest iteration map is always one click away. Built for Cryo-EM SPA and Cryo-ET STA workflows.**



<p align="center">
  <a href="https://lukasinscience.github.io/ChimeraX-InstantMap/"><img src="https://img.shields.io/badge/%F0%9F%93%96_Open_the_guide-2563eb?style=for-the-badge" alt="Open the guide" /></a>
</p>

<p align="center"><img src="docs/assets/teaser.gif" alt="InstantMap teaser: map browser, mask creation, RELION history and job tree, CryoSPARC and SSH tabs" width="600" /></p>

<p align="center"><sub>Teaser: browsing a Refine3D and a Class3D job, creating a mask, the RELION History with its job tree, and the CryoSPARC and SSH tabs. Demo project built from the public map EMD-101184 (human apoferritin), not real RELION output.</sub></p>

---

## Overview

InstantMap was built to streamline the everyday file management that comes with single particle analysis (SPA) and subtomogram averaging (STA) workflows. Instead of manually navigating to the output directory every time a new iteration finishes, InstantMap watches the directory and keeps the file list up to date automatically. 

**Full walkthrough with screenshots: [GUIDE.md](GUIDE.md)** or the hosted guide at
**[lukasinscience.github.io/ChimeraX-InstantMap](https://lukasinscience.github.io/ChimeraX-InstantMap/)**
(includes step-by-step SSH cluster setup and command-line usage).

See also **[reliontree](https://github.com/LUKASinScience/reliontree)** (guide:
[lukasinscience.github.io/reliontree](https://lukasinscience.github.io/reliontree/)), a companion tool
for RELION job-lineage visualization. Run `instantmap listen` in ChimeraX and the **3D** buttons in reliontree's
browser view open class maps, half maps, masks and angular distributions in this one ChimeraX window
(no network port is opened; see the [release notes](https://github.com/LUKASinScience/ChimeraX-InstantMap/releases)).

#### Version 1.3.1

InstantMap browses Map, Mask, CryoSPARC, and RELION-project directories (local or over SSH/SFTP to a remote cluster), with auto-refresh, RELION job-history/lineage tracking, session save/restore, and a one-click toolbar button. See the [releases](https://github.com/LUKASinScience/ChimeraX-InstantMap/releases) for the version history that led up to this release.

---

## Working outside ChimeraX?

**[reliontree](https://lukasinscience.github.io/reliontree/)** shows the same RELION job history in your web browser, with no ChimeraX needed: the job tree, what changed between two jobs, FSC curves and class maps. Run it from a RELION project folder, or on a cluster and open it through an SSH port forward. Its **3D** buttons can hand maps over to the ChimeraX you already have open (`instantmap listen`).

<p align="center"><img src="https://raw.githubusercontent.com/LUKASinScience/reliontree/main/docs/assets/mouse-hunt.gif" alt="reliontree: the job tree of a RELION project in the browser" width="520" /></p>

## From map to figure and analysis

InstantMap gets the map into ChimeraX. Two companion tools take it from there:

- **[FigureStyle](https://lukasinscience.github.io/ChimeraX-FigureStyle/)** applies a named style (lighting, cartoon, density display, symmetry views) and saves the image - for the map you just opened.
- **[ChopChopMF](https://lukasinscience.github.io/ChopChopMF/)** analyses the model you build into it: PAE interface scores, PDBePISA, Foldseek, AlphaMissense and more.

---

## Features

### RELION Browser Tab

#### Map Browser
- Browse a directory for `.mrc`, `.mrcs`, `.mrc.gz`, `.map`, and `.map.gz` files
- **Auto-refresh** at a configurable interval (default: 60 s) — new maps appear automatically as iterations complete
- Navigate directories with the **↑ button** (go to parent) or double-click a folder to enter it
- **Collapsible folder view** — subdirectories show their contained map files as expandable children
- Toggle between **"Files only"** and **"+ Folders"** display modes
- Double-click any file to open it directly in ChimeraX
- Already-opened files are shown in grey italic so it's always clear what's loaded
- **Close All Maps** button closes all open volumes in one click

#### Mask Browser
- Separate browser panel for mask files, accessed via the **"Open Mask Browser"** button
- Full directory navigation (↑ button + double-click subdirs) for easy browsing through nested project structures
- Same **"Files only" / "+ Folders"** toggle as the map browser
- No auto-refresh on masks by design — masks are stable files that don't change between iterations
- The mask panel can be hidden when not needed to give the map browser more space

### CryoSPARC Browser Tab
- Point it at a CryoSPARC project (`P#`) or job (`J#`) directory on disk — same directory navigation (↑ button, double-click, "Files only" / "+ Folders") as the Map/Mask browsers
- Reads whatever is already on disk, so the project directory needs to be mounted/reachable locally (filesystem-only — no CryoSPARC login or network access involved)
- Recognizes volumes (including sharpened/filtered/raw variants), half-maps, masks, and `.bild` files, and tags each with a best-effort label (`[volume]`/`[volume:sharp]`/`[volume:filtered]`/`[volume:raw]`, `[half-map]`, `[mask]`, `[bild]`) based on filename — see the [CryoSPARC BILD tutorial](https://guide.cryosparc.com/processing-data/tutorials-and-case-studies/tutorial-bild-files) for what `.bild` viewing-direction files are
- Double-click or **Open Selected** to load a file directly in ChimeraX (`.bild` files use ChimeraX's native BILD reader)
- **Copy Path** copies the selected file path(s) to the clipboard
- Optional **auto-refresh** (off by default — enable with a configurable interval, same as the Map browser) alongside the manual **Refresh** button

### SSH Tab
- Browse a RELION or CryoSPARC project on a remote cluster over SFTP — for when the project isn't reachable through a local mount or VPN path
- **Key-based auth only**: reads `~/.ssh` keys (auto-detects `id_ed25519`/`id_rsa`), a running `ssh-agent`, or a key you point at explicitly, with an optional passphrase kept only in memory — no passwords, nothing ever written to disk
- An unknown host's key is **rejected**, not silently trusted — connect to the host once from a terminal (`ssh user@host`) so it's added to your normal `~/.ssh/known_hosts`, then Connect here
- Same navigation as the other browsers (↑ button, double-click, "Files only" / "+ Folders"), with the same volume/half-map/mask/bild badges
- Choose per session: **Auto-download && open** (fetches the file via SFTP into a local cache directory — mirrored per-host under the configurable cache path — then opens it in ChimeraX) or uncheck it for **browse-only** (double-click just selects; use **Copy Remote Path** instead)
- Session save/restore remembers the non-secret connection fields (host, port, username, key path, last directory, download-mode toggle) — **never** the passphrase, and reloading a session **never** auto-connects; you always click Connect yourself

### RELION History Tab
- Select a RELION project directory — reads `default_pipeline.star` automatically
- **Job picker**: a single filterable, newest-first list of every job in the project (RELION numbers jobs globally, so this is a true recency order) — type to filter, click a row to load its history. The newest job auto-loads with zero clicks when you set the directory. **Browse Project Tree** opens the same tree diagram over the whole project — click a job card to select it instead
- Displays the complete **upstream job lineage** in chronological order: job number, job type (color-coded), parent job(s)
- Each job is tagged with its **state** (`succeeded`/`running`/`failed`/`aborted`/`unknown`, detected from RELION's own `RELION_JOB_EXIT_*` sentinel files) and its **output artifacts** (`[postprocess]`/`[map]`, `[half-maps]`, `[mask]`), detected from RELION's standard output filename conventions
- Select a job in the list and click **Open Job Map** (postprocess map if present, else the latest refine/class map) or **Open Half Maps** to load its outputs directly in ChimeraX
- Useful for tracing which classification or selection led to a given refinement
- **Job Tree diagram**: click **Show Job Tree** for a popup top-to-bottom card diagram of the lineage (CryoSPARC-tree-view-style, rounded cards, orthogonal connector lines, resolution/particle-count caption per job) — every job with a map is included by default (a Class3D job with several classes shows them all as a thumbnail grid), with checkboxes plus Select All/None to opt jobs out, and a "Local view: N hops" limit for large lineages. Masks render as a mesh at an explicit level of 0.5; if a later job (e.g. RELION's "Select classes") only carried one class forward, that specific class gets a dashed border in the grid. **"Adjust map levels manually"** (on by default) shows a live preview and a slider to set each map's contour level (remembered per map file) before its thumbnail is captured. **Browse Project Tree** highlights the currently-loaded job's ancestry chain among the full project graph. **Copy Methods Draft…** assembles an editable per-job text draft from each job's own parameters and stats. Exportable as PNG/PDF/SVG (vector formats stay editable in Illustrator/Inkscape); **Export Table…** (History sub-tab) writes the lineage as CSV/Markdown

### General
- Opens at a comfortable size (≥800px tall) and each tab scrolls independently if its content doesn't fit — the panel can still be resized smaller at any time
- Works seamlessly alongside other ChimeraX tools
- Directory scanning runs on a background thread, so browsing large or slow/network-mounted directories doesn't freeze the interface
- Browsed directories, auto-refresh settings, and RELION selection are remembered when you save and reload a ChimeraX session
- One-click access from a **InstantMap** button in a new **EM** section of ChimeraX's built-in **Map** toolbar tab, in addition to **Tools → Volume Data → InstantMap**

---

## Installation

### Via ChimeraX Toolshed
1. Open ChimeraX
2. Go to **Tools → More Tools...** (opens the Toolshed)
3. Search for **InstantMap**
4. Click **Install**

### Manual installation
```
toolshed install /path/to/ChimeraX_InstantMap-<version>-py3-none-any.whl
```

---

## Usage

### Getting started
1. Open the tool via **Tools → Volume Data → InstantMap**
2. In the **RELION Browser** tab, click **Browse** or paste a path into the Map Directory field to select the output directory (e.g. a RELION or cryoSPARC job folder)
3. The file list populates automatically. Files are refreshed every 60 seconds by default.
4. **Double-click** a file to open it, or select multiple files and click **Open Selected**

### Navigating directories
- Use the **↑ button** to go up to the parent directory
- With **"Files only"** mode active, subdirectories appear at the top of the list — click the **▶** arrow to expand them and see their map files, or double-click to navigate into them
- Switch to **"+ Folders"** mode to hide subdirectories and see only map files in the current directory

### Working with masks
- Click **Open Mask Browser** to reveal the mask panel
- Navigate to the mask directory (e.g. `Masks/` or a classification output subfolder)
- Use the same navigation controls as the map browser
- Click **Open Selected Mask** or double-click to load a mask into ChimeraX
- Click **Create Mask from Map...** to make a RELION-style soft mask from an open map: pick the map, the threshold (starts at its contour level), an optional low-pass in Å, `extend` and `soft edge` in voxels, and optionally a file to save. The same from the command line: `instantmap mask #1 threshold 0.0321 extend 3 softEdge 3 lowpass 40 output mask.mrc`. The steps are those of `relion_mask_create` (low-pass, threshold, grow by every voxel closer than `extend`, cosine edge); on two real MaskCreate jobs the result equals RELION's mask voxel for voxel. The mask has exactly the grid of the map and can be used as an external mask in RELION. Negative `extend` (shrinking) is implemented as the mirror image and not checked against RELION.

### Auto-refresh
- The map list refreshes automatically every 60 seconds while the tool is open
- Change the interval with the spin box (5–600 s)
- Uncheck **Auto-refresh every** to disable automatic refreshing
- Click **Refresh Now** at any time to force an immediate update

### Working with CryoSPARC output
1. Switch to the **CryoSPARC Browser** tab
2. Browse to or paste a CryoSPARC project (`P#`) or job (`J#`) directory
3. Double-click or select files and click **Open Selected** to load them in ChimeraX — `.bild` viewing-direction files open the same way as volumes
4. Use **Copy Path** to grab a file's full path, or **Refresh** to rescan (no auto-refresh here)

### RELION History
1. Switch to the **RELION History** tab
2. Browse to or paste the RELION project root (the folder containing `default_pipeline.star`) — the newest job's history loads automatically
3. Type in the filter box to narrow the job list, or click any job to load its history instead — or click **Browse Project Tree** to pick a job from the full project tree
4. The upstream lineage appears in chronological order, each entry tagged with its state and available output artifacts
5. Click a job in the list, then **Open Job Map** or **Open Half Maps** to load its outputs directly

### Connecting to a cluster over SSH
1. Switch to the **SSH** tab
2. Enter the host, port, and username; the key field auto-detects `~/.ssh/id_ed25519`/`id_rsa` if present — change it or enter a passphrase if needed
3. Click **Connect** — an unknown host is rejected; if that happens, `ssh user@host` once from a terminal to trust it, then retry
4. Enter the remote project directory and browse it like the other tabs
5. Leave **Auto-download && open** checked to fetch-and-open files directly, or uncheck it and use **Copy Remote Path** to just grab the path

---

## Typical Cryo-EM / Cryo-ET Workflow

    Project/
        Class3D/
            job001/    navigate here for classification maps
            job002/
        Refine3D/
            job003/    set as Map Directory for refinement iterations
            job004/
        Masks/         set as Mask Directory
            mask_tight.mrc
            mask_loose.mrc

    cryosparc_projects/
        P1/                     set as CryoSPARC Project / Job Directory
            J42/
                cryosparc_P1_J42_volume_map.mrc
                cryosparc_P1_J42_volume_map_half_A.mrc
                cryosparc_P1_J42_volume_map_half_B.mrc
                cryosparc_P1_J42_mask.mrc
                cryosparc_P1_J42_class_00_view_dist.bild

Set the active refinement job as the **Map Directory** — new `*_class*.mrc` or `*_half*.mrc` files will appear automatically as iterations complete. Set the masks folder as the **Mask Directory** and browse to the right mask when needed. Use the **RELION Job History** tab to trace which upstream jobs led to the current refinement.

---

## Requirements

- ChimeraX 1.0 or later
- ChimeraX-Core ≥ 1.0
- ChimeraX-UI ≥ 1.0
- ChimeraX-Map ≥ 1.0
- `paramiko` (SFTP client for the SSH tab — installed automatically as a bundle dependency)

---

## Credits

**Author:** Lukas W. Bauer (AI-assisted development by Claude, Anthropic)

This tool was developed by Lukas W. Bauer. The code was written collaboratively with **Claude** (Anthropic) acting as AI copilot — contributing to Python/Qt implementation, UI design decisions, and iterative improvements based on real-world usage feedback.

The plugin icon was generated with **Gemini** (Google).

---

## Acknowledgments

Looking at [`m2selfA/CryoRemote`](https://github.com/m2selfA/CryoRemote)'s approach to RELION STAR-table parsing and per-job artifact/state detection inspired the shlex-based STAR parser fix and the job state/artifact badges (development iteration 3). No code was copied — InstantMap's implementation is independently written — but the idea traces back to their `src/relion.py`.

---

## License

InstantMap is released under the [MIT License](LICENSE).

See the [releases](https://github.com/LUKASinScience/ChimeraX-InstantMap/releases) for the version history.

---

## Development

Run the test suite (no ChimeraX installation required — the STAR/artifact/badge/directory-scan logic lives in standalone modules under `src/`):

```
pip install pytest
pytest tests/
```

To install into a local ChimeraX for manual testing:

```
ChimeraX --nogui --exit --cmd "devel install . ; exit"
```
