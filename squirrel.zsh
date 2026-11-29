autoload -Uz add-zsh-hook
zmodload zsh/datetime

typeset -g _SQRL_SPOOL="${SQUIRREL_SPOOL:-${XDG_STATE_HOME:-$HOME/.local/state}/squirrel/spool}"
typeset -g _sqrl_cmd _sqrl_start _sqrl_cwd

# owner only directory and file, created once at load time
() {
  local dir=${_SQRL_SPOOL:h}
  [[ -d $dir ]] || mkdir -p -m 700 "$dir" 2>/dev/null
  [[ -e $_SQRL_SPOOL ]] || (umask 077; : >> "$_SQRL_SPOOL") 2>/dev/null
}

_sqrl_preexec() {
    # skip commands that start with a space
    [[ $1 == [[:space:]]* ]] && { _sqrl_cmd=; return }

    _sqrl_cmd=$1
    _sqrl_start="$EPOCHREALTIME"
    _sqrl_cwd="$PWD"

}

_sqrl_precmd() {
    local exit_code=$?

    [[ -z $_sqrl_cmd ]] && return

    local c=$_sqrl_cmd
    _sqrl_cmd=""

    # clean text
    c=${c//\\/\\\\}     # backslash
    c=${c//$'\n'/\\n}   # newline
    c=${c//$'\t'/\\t}   # tab 
    
    local -i start_ms=$(( _sqrl_start * 1000 ))
    local -i dur_ms=$(( (EPOCHREALTIME - _sqrl_start) * 1000 ))
    { print -r -- "$start_ms"$'\t'"$dur_ms"$'\t'"$exit_code"$'\t'"$_sqrl_cwd"$'\t'"$c" >> "$_SQRL_SPOOL" } 2>/dev/null
    
    return $exit_code

}

add-zsh-hook preexec _sqrl_preexec
add-zsh-hook precmd _sqrl_precmd