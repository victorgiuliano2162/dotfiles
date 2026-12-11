# Dotfiles

![Wayland](https://img.shields.io/badge/Wayland-Sway-4c566a?style=flat-square&logo=wayland&logoColor=white)
![OS](https://img.shields.io/badge/Arch%20%2F%20CachyOS-Linux-1793d1?style=flat-square&logo=archlinux&logoColor=white)
![Shell](https://img.shields.io/badge/Shell-Zsh%20%2B%20P10k-89e051?style=flat-square&logo=gnu-bash&logoColor=black)
![Editor](https://img.shields.io/badge/Editor-Neovim-57a143?style=flat-square&logo=neovim&logoColor=white)

Repositório com minhas configurações pessoais de ambiente **Sway / Wayland**, terminais, shell, editores e scripts utilitários.

---

## ✨ Destaques

- **Sway (Wayland):**
  - `Caps Lock` remapeado para **Hyper** (`caps:hyper`), mantendo layout `br` (ABNT2) / `us` (`Super + Space` alterna).
  - Navegação rápida entre workspaces com `Super + Tab` (avançar) e `Super + Hyper` / `Super + Shift + Tab` (retroceder).
  - `Super + Return` abre o **Kitty**, `Super + d` abre o **Wofi** e `Super + e` abre o **Cosmic Files**.
  - Touchpad com *tap-to-click* e *natural scroll* habilitados.
- **Waybar customizada:**
  - Menu de áudio GTK3 (`audio-menu.py`), calendário interativo (`calendar-menu.py`) e seletor de perfil de energia (`set-power-profile.py` / `power_profiles_menu.xml`).
  - Monitoramento de bateria e temperatura da CPU no tooltip.
- **Bloqueio e Idle:** `swaylock`, `hyprlock`, `hypridle` e script de status do `faillock`.
- **Backup automático:** O `install.sh` faz backup seguro de arquivos existentes em `~/.cache/dotfiles-backup/` antes de criar os links simbólicos.

---

## 📁 Estrutura Gerenciada

### `~/.config/`

| Categoria | Pastas |
| :--- | :--- |
| **WM & Wayland** | `sway`, `waybar`, `swaync`, `swaylock`, `wofi`, `kanshi`, `nwg-displays`, `gsimplecal`, `hypr` |
| **Terminais** | `kitty`, `foot` |
| **Editores & CLI** | `nvim`, `micro`, `yazi`, `btop`, `bottom`, `fish` |

### `$HOME`

| Arquivo no sistema | Arquivo no repositório |
| :--- | :--- |
| `~/.zshrc` | [`zshrc`](./zshrc) |
| `~/.p10k.zsh` | [`p10k.zsh`](./p10k.zsh) |
| `~/.gitconfig` | [`gitconfig`](./gitconfig) |

---

## 🚀 Instalação (nova máquina)

Clone o repositório em `~/dotfiles` e execute o instalador:

```bash
git clone <url-do-seu-repo> ~/dotfiles
cd ~/dotfiles
./install.sh
```

> Arquivos ou pastas já existentes no destino são movidos automaticamente para `~/.cache/dotfiles-backup/<timestamp>/` antes da criação dos symlinks.

---

## 🛠️ Uso no dia a dia

### Atualizar configurações existentes
Como tudo em `~/.config/` e `$HOME` é link simbólico apontando para `~/dotfiles`, basta editar normalmente nos caminhos padrão e versionar:

```bash
cd ~/dotfiles
git add -A
git commit -m "Atualiza configurações"
git push
```

### Adotar uma nova pasta da `~/.config/`
1. Adicione o nome da pasta ao array `CONFIG_FOLDERS` em [`adopt-dotfiles.sh`](./adopt-dotfiles.sh) e [`install.sh`](./install.sh).
2. Execute:
   ```bash
   ./adopt-dotfiles.sh
   ```
