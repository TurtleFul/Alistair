# Alistair — KDE Plasma 6 Test Environment Guide (macOS Apple Silicon + UTM)

This guide sets up a fast, reproducible **KDE Plasma 6** virtual machine on your Apple Silicon Mac using **UTM** (already installed in `/Applications/UTM.app`) with live shared-folder symlinks so edits made on macOS appear on the Plasma desktop in seconds.

---

## 1. Download a Plasma 6 ARM64 ISO

**Recommended:** **Fedora KDE Plasma Desktop (`aarch64` / ARM64)**
- First-class official Apple Silicon (`aarch64`) builds
- Ships current KDE Plasma 6 + Wayland + `plasma-sdk` + `papirus-icon-theme` directly in `dnf`
- Download the **ARM64 (aarch64) Live ISO** from [fedoraproject.org/spins/kde](https://fedoraproject.org/spins/kde/download)

*(Alternative: Arch Linux ARM or KDE Neon ARM64—`vm/setup-vm.sh` automatically supports `dnf`, `apt`, and `pacman`.)*

---

## 2. Create the VM in UTM (Apple Silicon)

1. Open **UTM** → **Create a New Virtual Machine** → **Virtualize** → **Linux**.
2. Select the **Fedora KDE (`aarch64`) ISO** as the Boot ISO Image.
3. Recommended hardware settings:
   - **Memory:** `4096 MB`–`6144 MB` (4–6 GB)
   - **CPU Cores:** `4`
   - **Storage:** `32 GB`–`40 GB`
   - **Shared Directory:** Check **Enable Directory Sharing** and select:
     ```text
     /Users/afe/Documents/Private/Alistair
     ```
4. Before booting, open the VM's **Settings → Display**:
   - **Emulated Display Card:** `virtio-gpu-gl-pci` (or `virtio-gpu-pci` if you ever hit a Wayland GL glitch; Alistair is matte opaque-first so both render identically!)
   - **Retina Mode:** Leave **off** initially for crisp 100% scaling, or turn **on** when testing 150%/200% HiDPI scaling.
5. Boot the VM, run **Install to Hard Drive** inside the Fedora KDE live session, then shut down, eject the ISO in UTM, and boot into your installed Fedora KDE Plasma 6 desktop.

---

## 3. Mount the Shared Workspace Inside the VM (One-Time)

Open **Konsole** inside the Fedora KDE VM and mount the UTM VirtioFS share at `~/Alistair` (and make it automatic on every boot):

```bash
mkdir -p ~/Alistair
sudo mount -t virtiofs share ~/Alistair
```

Verify your repo files are visible:

```bash
ls ~/Alistair
# Should show: DESIGN_BRIEF.md  PLAN.md  build  dist  docs  src  tokens  vm
```

Make the mount persistent across reboots:

```bash
echo "share $HOME/Alistair virtiofs rw,nofail 0 0" | sudo tee -a /etc/fstab
```

*(Note: If UTM shows a different share tag or uses SPICE WebDAV instead of VirtioFS, switch UTM **Sharing → Directory Share Mode** to **VirtFS** in VM Settings.)*

---

## 4. Provision Dev Tools & Live Symlinks (One-Time)

Inside the VM's Konsole, run:

```bash
~/Alistair/vm/setup-vm.sh
```

What this does automatically:
- Installs `plasma-sdk` (`plasmathemeexplorer`, `lookandfeelexplorer`, `cuttlefish`), `papirus-icon-theme`, `python3`, `libnotify`, `qt6-qttools`, and GTK3/GTK4 widget factories.
- Runs `build/generate.py` and `build/validate.py`.
- Symlinks `dist/` outputs straight into `~/.local/share/color-schemes/`, `~/.local/share/plasma/desktoptheme/`, `~/.local/share/aurorae/themes/`, and `~/.local/share/konsole/`.

*(Pass `--with-inkscape` if you also want Inkscape inside the VM for inspecting SVGs.)*

### Optional: Match Papirus Folder Colors to Alistair
To tint Papirus-Dark folders to match Alistair's two flavors:

```bash
curl -LO https://raw.githubusercontent.com/PapirusDevelopmentTeam/papirus-folders/master/papirus-folders
chmod +x papirus-folders
sudo mv papirus-folders /usr/local/bin/

# For Alistair Graphite (Purple):
sudo papirus-folders -C violet --theme Papirus-Dark

# For Alistair Moss (Deep Forest):
sudo papirus-folders -C green --theme Papirus-Dark
```

---

## 5. Day-to-Day Fast Iteration Workflow

1. **Edit tokens or generators on your Mac** (in `/Users/afe/Documents/Private/Alistair`).
2. **Apply & reload inside the VM** (takes ~2–4 seconds):
   ```bash
   # Apply Graphite (Primary):
   ~/Alistair/vm/reload.sh graphite

   # Switch to Moss (Flavor):
   ~/Alistair/vm/reload.sh moss

   # Full plasmashell restart (only needed if panel geometry changes):
   ~/Alistair/vm/reload.sh graphite --restart-shell
   ```
3. **Launch the Visual QA Harness** to inspect every surface side-by-side:
   ```bash
   ~/Alistair/vm/open-qa-apps.sh --explorer --gtk
   ```

---

## 6. Quick QA Checks to Run Each Phase

- **Titlebar Button Side Swap:** Open **System Settings → Colors & Themes → Window Decorations → Configure Titlebar Buttons** and drag Minimize/Maximize/Close to the **Left** side, then back to **Right** to verify symmetric spacing and hover boxes.
- **HiDPI Scaling:** Open **System Settings → Display & Monitor** and test **100%**, **125%**, **150%**, and **200%** to verify crisp 1px outer hairlines and zero blurry SVGs.
- **Panel Layout:** Right-click the bottom panel → **Show Panel Configuration** → toggle **Floating** ON and OFF to verify both Docked (0px flush) and Floating (6px rounded) styles.
- **Inspect Individual Plasma SVGs:** Run `plasmathemeexplorer` and choose **Alistair** to preview `dialogs/background`, `widgets/panel-background`, `widgets/tasks`, `widgets/button`, and `widgets/slider` in isolation.

---

## Troubleshooting

| Symptom | Cause & Fix |
| :--- | :--- |
| Edited SVG doesn't visually update in Plasma | Plasma caches SVGs in `~/.cache/plasma_theme_*.kcache`. Always use `vm/reload.sh`, which clears caches and bounces the theme automatically. |
| `Permission denied` on `~/Alistair/vm/*.sh` | Run `chmod +x ~/Alistair/vm/*.sh` (or run via `bash ~/Alistair/vm/setup-vm.sh`). |
| `qdbus6: command not found` on Fedora | Fedora names it `qdbus-qt6` (from `qt6-qttools`). Our scripts automatically detect both `qdbus6` and `qdbus-qt6`. |
| VirtioFS mount fails with `No such device` | In UTM VM Settings → **Sharing**, make sure **Directory Share Mode** is set to **VirtFS** and the folder `/Users/afe/Documents/Private/Alistair` is selected. |
