# Enable Powerlevel10k instant prompt. Should stay close to the top of ~/.zshrc.
# Initialization code that may require console input (password prompts, [y/n]
# confirmations, etc.) must go above this block; everything else may go below.
if [[ -r "${XDG_CACHE_HOME:-$HOME/.cache}/p10k-instant-prompt-${(%):-%n}.zsh" ]]; then
  source "${XDG_CACHE_HOME:-$HOME/.cache}/p10k-instant-prompt-${(%):-%n}.zsh"
fi

source /usr/share/cachyos-zsh-config/cachyos-config.zsh

# To customize prompt, run `p10k configure` or edit ~/.p10k.zsh.
[[ ! -f ~/.p10k.zsh ]] || source ~/.p10k.zsh

export ZSH_CUSTOM="$HOME/.oh-my-zsh/custom"

plugins=(git zsh-autosuggestions zsh-syntax-highlighting)


export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"  # This loads nvm
[ -s "$NVM_DIR/bash_completion" ] && \. "$NVM_DIR/bash_completion"  # This loads nvm bash_completion
export PATH="$HOME/.config/composer/vendor/bin:$PATH"
alias vpn-on="sudo vpnc /etc/vpnc/contax.conf && sudo resolvectl domain tun0 contax-br.contax.root '~contax.com.br' '~intracorp.local' '~liq.com.br'"
alias vpn-off="sudo vpnc-disconnect"
export TERMINAL=kitty
export PATH="$HOME/.platformio/penv/bin:$PATH"


# Added by Antigravity CLI installer
export PATH="/home/victor/.local/bin:$PATH"
