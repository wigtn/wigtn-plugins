#!/usr/bin/env bash
# paper-workflow-figure가 쓰는 도구를 확인하고, --install이면 설치한다.
# 확인: pdflatex, TeX 클래스 · 패키지(standalone · xkeyval · tikz · times · mathptmx · helvet),
#       글꼴 파일(rsfs10 · phvr8t · ptmr8t · psyr), pdftoppm, pdfinfo
# 사용: ensure_tex.sh            → 빠진 것과 설치 명령을 출력 (종료 코드 0 = 모두 있음, 2 = 빠진 것 있음)
#       ensure_tex.sh --install  → 설치를 시도한 뒤 다시 확인
set -uo pipefail

INSTALL=0
[ "${1:-}" = "--install" ] && INSTALL=1

# macOS BasicTeX / MacTeX는 /Library/TeX/texbin에 깔린다. PATH에 없을 수 있다.
# figkit.py와 같은 규칙: PATH에 없을 때만 맨 앞에 넣고, 이미 있으면 순서를 건드리지 않는다.
# 그래야 검사와 그림 생성이 같은 pdflatex를 쓴다.
add_texbin() {
  [ -d /Library/TeX/texbin ] || return 0
  case ":$PATH:" in
    *":/Library/TeX/texbin:"*) ;;
    *) PATH="/Library/TeX/texbin:$PATH" ;;
  esac
  export PATH
}
add_texbin

PKGS=(standalone.cls xkeyval.sty tikz.sty times.sty mathptmx.sty helvet.sty rsfs10.tfm phvr8t.tfm ptmr8t.tfm psyr.tfm)
TLMGR_PKGS=(standalone xkeyval pgf psnfss helvetic times rsfs symbol)

check() {
  MISSING=()
  command -v pdflatex >/dev/null 2>&1 || MISSING+=("pdflatex")
  if command -v kpsewhich >/dev/null 2>&1; then
    for p in "${PKGS[@]}"; do
      [ -n "$(kpsewhich "$p" 2>/dev/null)" ] || MISSING+=("tex:$p")
    done
  fi
  command -v pdftoppm >/dev/null 2>&1 || MISSING+=("pdftoppm")
  command -v pdfinfo >/dev/null 2>&1 || MISSING+=("pdfinfo")
}

commands() {
  local os tex=0 pop=0 tl apt=""
  case " ${MISSING[*]} " in *" pdflatex "*|*"tex:"*) tex=1 ;; esac
  case " ${MISSING[*]} " in *"pdftoppm"*|*"pdfinfo"*) pop=1 ;; esac
  os="$(uname -s)"
  # TeX는 있고 패키지만 빠졌으며 tlmgr가 쓰기 가능한 곳(TinyTeX 등)에 있으면 관리자 권한 없이 받는다.
  tl="$(command -v tlmgr 2>/dev/null || true)"
  if [ $tex -eq 1 ] && [ -n "$tl" ] && command -v pdflatex >/dev/null 2>&1 && [ -w "$(dirname "$tl")" ]; then
    echo "tlmgr install ${TLMGR_PKGS[*]}"
    tex=0
  fi
  if [ "$os" = "Darwin" ]; then
    case " ${MISSING[*]} " in *" pdflatex "*) echo "brew install --cask basictex" ;; esac
    if [ $tex -eq 1 ]; then
      echo "sudo /Library/TeX/texbin/tlmgr update --self"
      echo "sudo /Library/TeX/texbin/tlmgr install ${TLMGR_PKGS[*]}"
    fi
    [ $pop -eq 1 ] && echo "brew install poppler"
  else
    [ $tex -eq 1 ] && apt="texlive-latex-base texlive-latex-recommended texlive-latex-extra texlive-pictures texlive-fonts-recommended"
    [ $pop -eq 1 ] && apt="$apt poppler-utils"
    [ -n "$apt" ] && echo "sudo apt-get update && sudo apt-get install -y ${apt# }"
  fi
  return 0
}

# 관리자 암호를 묻는 명령. BasicTeX 설치 패키지도 내부에서 암호를 받는다.
needs_admin() {
  [[ "$1" == sudo* ]] || [[ "$1" == "brew install --cask basictex" ]]
}

check
if [ ${#MISSING[@]} -eq 0 ]; then
  echo "ok: pdflatex $(pdflatex --version 2>/dev/null | head -1 | sed 's/^pdfTeX //') · TikZ · 글꼴 패키지 · poppler 모두 있음"
  exit 0
fi

echo "빠진 것: ${MISSING[*]}"
if [ $INSTALL -eq 0 ]; then
  echo "설치 명령 (ensure_tex.sh --install 로 실행하거나 직접 실행):"
  commands | sed 's/^/  /'
  exit 2
fi

echo "설치를 시도합니다."
while IFS= read -r cmd; do
  if [[ "$cmd" == sudo* ]] && [ "$(id -u)" -eq 0 ] && ! command -v sudo >/dev/null 2>&1; then
    cmd="${cmd//sudo /}"   # sudo 없는 root(컨테이너 등)는 sudo를 빼고 실행
  elif needs_admin "$cmd" && ! sudo -n true 2>/dev/null; then
    echo "  관리자 암호가 필요합니다. 별도 터미널 앱에서 직접 실행하세요(세션 안의 ! 명령은 암호를 받지 못함): $cmd"
    continue
  fi
  echo "+ $cmd"
  bash -c "$cmd" </dev/null || echo "  실패: $cmd"
  add_texbin
done < <(commands)

check
if [ ${#MISSING[@]} -eq 0 ]; then
  echo "ok: 설치 완료"
  exit 0
fi
echo "아직 빠진 것: ${MISSING[*]}"
echo "남은 명령:"
commands | sed 's/^/  /'
exit 2
