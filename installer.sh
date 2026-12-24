#!/data/data/com.termux/files/usr/bin/bash
# ─────────────────────────────────────────
#  GIT-PUSH — installer.sh
#  Maintainer: Sadesha Hansana
# ─────────────────────────────────────────

G="\033[92m"
R="\033[91m"
O="\033[38;5;208m"
W="\033[97m"
B="\033[1m"
DIM="\033[2m"
RST="\033[0m"

clear

echo -e "${G}${B}"
echo "  ██████╗ ██╗████████╗      ██████╗ ██╗   ██╗███████╗██╗  ██╗"
echo " ██╔════╝ ██║╚══██╔══╝      ██╔══██╗██║   ██║██╔════╝██║  ██║"
echo " ██║  ███╗██║   ██║   █████╗██████╔╝██║   ██║███████╗███████║"
echo " ██║   ██║██║   ██║   ╚════╝██╔═══╝ ██║   ██║╚════██║██╔══██║"
echo " ╚██████╔╝██║   ██║         ██║     ╚██████╔╝███████║██║  ██║"
echo "  ╚═════╝ ╚═╝   ╚═╝         ╚═╝      ╚═════╝ ╚══════╝╚═╝  ╚═╝"
echo -e "${RST}"
echo -e "  ${O}${B}Installer  v1.0.0  |  github.com/sadeshahansana5-cloud${RST}"
echo -e "  ${W}GitHub File Uploader for Termux${RST}"
echo ""
echo -e "  ${O}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RST}"
echo ""

# ── Shade block progress bar ──────────────────────────────────────────────────
progress_bar() {
    local label="$1"
    local total=40
    local bar_width=24
    for i in $(seq 1 $total); do
        local filled=$(( bar_width * i / total ))
        local empty=$(( bar_width - filled ))

        local bar=""
        if [ $filled -gt 0 ]; then
            [ $filled -gt 1 ] && bar=$(printf '%0.s▓' $(seq 1 $(( filled - 1 ))))
            bar="${bar}▒"
        fi
        local emp=""
        [ $empty -gt 0 ] && emp=$(printf '%0.s░' $(seq 1 $empty))

        local pct=$(( 100 * i / total ))
        if   [ $pct -lt 40 ]; then bc="${R}"
        elif [ $pct -lt 80 ]; then bc="${O}"
        else bc="${G}"; fi

        printf "\r  ${W}%-22s${RST}  ${bc}${B}▕%s%s▏${RST}  ${W}%3d%%${RST}" \
               "$label" "$bar" "$emp" "$pct"
        sleep 0.03
    done
    echo ""
}

ok_msg()   { echo -e "  ${G}${B}+${RST}  ${W}$1${RST}"; }
skip_msg() { echo -e "  ${O}${B}o${RST}  ${DIM}${W}$1  (already installed)${RST}"; }
step_msg() { echo -e "\n  ${O}${B}>${RST}  ${W}$1${RST}"; }

# ── Loading dots animation ─────────────────
loading_dots() {
    local label="$1"
    local frames=("." ".." "..." "")
    local i

    for i in {0..7}; do
        printf "\\r  ${O}${B}>${RST}  ${W}%s%s${RST}\\033[K" \
            "$label" "${frames[$((i % 4))]}"
        sleep 0.18
    done

    printf "\\r  ${O}${B}>${RST}  ${W}%s...${RST}\\033[K\\n" "$label"
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FLAG_FILE="$SCRIPT_DIR/.installed"
STORAGE_FLAG="$SCRIPT_DIR/.storage_granted"


# ── Nerd Font Setup ──────────────────────────────────────────────────────────
setup_nerd_font() {
    local source="$SCRIPT_DIR/assets/fonts/JetBrainsMonoNLNFM-Bold.ttf"
    local target="$HOME/.termux/font.ttf"
    local temp_dir temp_font archive entry backup

    mkdir -p "$HOME/.termux" || return 1

    if [ -s "$target" ] && cmp -s "$source" "$target" 2>/dev/null; then
        echo -e "  ${G}+  GIT-PUSH Nerd Font already installed.${RST}"
        return 0
    fi

    temp_dir="$(mktemp -d)" || return 1
    temp_font="$temp_dir/font.ttf"
    archive="$temp_dir/JetBrainsMono.tar.xz"

    # Validate TrueType font header and minimum size.
    valid_font() {
        [ -s "$1" ] || return 1
        [ "$(wc -c < "$1")" -ge 100000 ] || return 1
        [ "$(od -An -tx1 -N4 "$1" 2>/dev/null | tr -d ' \n')" = "00010000" ]
    }

    # Primary: bundled font.
    echo -e "  ${W}Installing bundled Nerd Font...${RST}"

    if [ -s "$source" ] && cp "$source" "$temp_font" && valid_font "$temp_font"; then
        echo -e "  ${G}+  Bundled font verified.${RST}"
    else
        echo -e "  ${O}o  Bundled font failed. Trying official online font...${RST}"

        # Fallback: official Nerd Fonts release.
        echo ""
        echo -e "  ${CY}${B}Downloading Official Nerd Font${RST}"
        echo -e "  ${W}Source: GitHub Nerd Fonts${RST}"
        echo -e "  ${O}Please wait while the font archive downloads...${RST}"
        echo ""

        if command -v curl >/dev/null 2>&1; then
            curl -fL --progress-bar --show-error --retry 2 --connect-timeout 15 \
                "https://github.com/ryanoasis/nerd-fonts/releases/latest/download/JetBrainsMono.tar.xz" \
                -o "$archive"
        elif command -v wget >/dev/null 2>&1; then
            wget --show-progress --tries=2 \
                "https://github.com/ryanoasis/nerd-fonts/releases/latest/download/JetBrainsMono.tar.xz" \
                -O "$archive"
        else
            echo -e "  ${R}x Neither curl nor wget is available.${RST}"
            rm -rf "$temp_dir"
            return 0
        fi

        echo ""

        if [ -s "$archive" ]; then
            entry="$(tar -tJf "$archive" 2>/dev/null |
                awk '/(^|\/)JetBrainsMonoNerdFontMono-Bold\.ttf$/ {print; exit}')"

            if [ -n "$entry" ] &&
               tar -xJOf "$archive" "$entry" > "$temp_font" 2>/dev/null &&
               valid_font "$temp_font"; then
                echo -e "  ${G}+  Official online font downloaded and verified.${RST}"
            else
                echo -e "  ${R}x Official font download/extraction failed.${RST}"
                rm -rf "$temp_dir"
                return 0
            fi
        else
            echo -e "  ${R}x Official font download failed.${RST}"
            rm -rf "$temp_dir"
            return 0
        fi
    fi

    # Preserve the previous font before replacing it.
    if [ -f "$target" ]; then
        backup="$target.backup_$(date +%Y%m%d_%H%M%S)"
        if ! cp -p "$target" "$backup"; then
            echo -e "  ${R}x Could not back up existing font.${RST}"
            rm -rf "$temp_dir"
            return 0
        fi
        echo -e "  ${O}o  Previous font backed up.${RST}"
    fi

    if chmod 600 "$temp_font" && mv -f "$temp_font" "$target"; then
        echo -e "  ${G}${B}+  Nerd Font installed successfully!${RST}"
        echo -e "  ${W}Close and reopen Termux to apply the font.${RST}"
    else
        echo -e "  ${R}x Font installation failed.${RST}"
    fi

    rm -rf "$temp_dir"
}

setup_nerd_font

# ── Global gitpush command setup ──────────────────────────────────────────────
install_gitpush_command() {
    local launcher_dir="$PREFIX/bin"
    local launcher="$launcher_dir/gitpush"

    if [ -z "$PREFIX" ] || ! mkdir -p "$launcher_dir"; then
        echo -e "  ${R}x Could not prepare the command directory.${RST}"
        return 1
    fi

    cat > "$launcher" <<LAUNCHER_EOF
#!/data/data/com.termux/files/usr/bin/bash
PROJECT_DIR="$SCRIPT_DIR"
cd "$PROJECT_DIR" || exit 1
exec python main.py
LAUNCHER_EOF

    chmod 755 "$launcher" || return 1
    echo -e "  ${G}${B}+ Global gitpush command installed.${RST}"
}

# ── Already installed → just launch ──────────────────────────────────────────
if [ -f "$FLAG_FILE" ]; then
    echo -e "  ${G}${B}+  Already installed!${RST}"
    install_gitpush_command || exit 1
    echo -e "  ${G}${B}+  Launching GIT-PUSH...${RST}\n"
    sleep 1
    cd "$SCRIPT_DIR"
    python main.py
    exit 0
fi

# ── Step 1: Update ────────────────────────────────────────────────────────────
step_msg "Updating package lists..."
progress_bar "apt update"
apt update -y -q 2>/dev/null
ok_msg "Package lists updated"

# ── Step 2: Python ────────────────────────────────────────────────────────────
loading_dots "Checking Python"
if command -v python &>/dev/null || command -v python3 &>/dev/null; then
    skip_msg "Python"
else
    progress_bar "Installing Python"
    apt install -y -q python 2>/dev/null || apt install -y -q python3 2>/dev/null
    ok_msg "Python installed"
fi

# ── Step 3: pip ───────────────────────────────────────────────────────────────
loading_dots "Checking pip"
if command -v pip &>/dev/null; then
    skip_msg "pip"
else
    progress_bar "Installing pip"
    apt install -y -q python-pip 2>/dev/null
    ok_msg "pip installed"
fi

# ── Step 4: git ───────────────────────────────────────────────────────────────
loading_dots "Checking git"
if command -v git &>/dev/null; then
    skip_msg "git"
else
    progress_bar "Installing git"
    apt install -y -q git 2>/dev/null
    ok_msg "git installed"
fi

# ── Step 5: requests ──────────────────────────────────────────────────────────
loading_dots "Checking Python packages"
if python -c "import requests" 2>/dev/null || python3 -c "import requests" 2>/dev/null; then
    skip_msg "requests"
else
    progress_bar "pip install requests"
    pip install requests -q 2>/dev/null
    ok_msg "requests installed"
fi

# ── Step 6: Storage permission ────────────────────────────────────────────────
echo ""
echo -e "  ${O}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RST}"

if [ -f "$STORAGE_FLAG" ] || [ -d "/sdcard/Android" ]; then
    echo -e "\n  ${G}${B}+  Storage permission already granted. Skipping.${RST}"
else
    echo -e "\n  ${G}${B}  Requesting Android storage permission...${RST}"
    echo -e "  ${W}A dialog will appear -- tap ALLOW to enable /sdcard access.${RST}\n"
    termux-setup-storage
    sleep 2
    touch "$STORAGE_FLAG"
    ok_msg "Storage permission granted"
fi

# ── Installation Verification ────────────────────────────────────────────────
echo ""
echo -e "  ${O}${B}GIT-PUSH INSTALLATION VERIFICATION${RST}"
echo ""

VERIFY_FAIL=0

verify_file() {
    if [ -s "$SCRIPT_DIR/$1" ]; then
        ok_msg "$1"
    else
        echo -e "  ${R}${B}x${RST}  ${W}Missing or empty: $1${RST}"
        VERIFY_FAIL=1
    fi
}

verify_command() {
    if command -v "$1" >/dev/null 2>&1; then
        ok_msg "$1 available"
    else
        echo -e "  ${R}${B}x${RST}  ${W}$1 not found${RST}"
        VERIFY_FAIL=1
    fi
}

verify_command python
verify_command git

for file in main.py diagnostics.py config.py auth.py updater.py \
            github_api.py uploader.py git_engine.py menu.py \
            utils.py banner.py watermark.py; do
    verify_file "$file"
done

if python -m py_compile "$SCRIPT_DIR"/*.py 2>/dev/null; then
    ok_msg "Python syntax verification passed"
else
    echo -e "  ${R}${B}x${RST}  ${W}Python syntax verification failed${RST}"
    VERIFY_FAIL=1
fi

if python -c "import requests" 2>/dev/null; then
    ok_msg "Python requests dependency"
else
    echo -e "  ${R}${B}x${RST}  ${W}Python requests dependency missing${RST}"
    VERIFY_FAIL=1
fi

if [ "$VERIFY_FAIL" -ne 0 ]; then
    echo -e "\n  ${R}${B}Installation verification failed. Please check the errors above.${RST}"
    exit 1
fi

echo -e "\n  ${G}${B}+ Installation verification passed.${RST}"

install_gitpush_command || exit 1

touch "$FLAG_FILE"


# ── Done ──────────────────────────────────────────────────────────────────────
echo ""
echo -e "  ${O}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RST}"
echo -e "\n  ${G}${B}+  Installation complete!${RST}\n"

for i in 3 2 1; do
    printf "\r  ${O}${B}Starting GIT-PUSH in ${G}$i${O}...${RST}   "
    sleep 1
done
echo -e "\r  ${G}${B}Launching GIT-PUSH...${RST}              \n"

cd "$SCRIPT_DIR"
python main.py
