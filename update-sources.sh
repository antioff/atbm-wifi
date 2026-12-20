#!/bin/sh -eu
# Обновить atbm-wifi: новые коммиты upstream и новые ядра p11.
#
# Модули собираются под точную версию ядра, поэтому после каждого
# обновления kernel-image-6.12 или kernel-image-6.18 в p11 пакет нужно
# пересобрать. Тегов у upstream нет, отслеживается ветка master.
#
# Что делает:
#  1) git fetch upstream; если в master есть новые коммиты: git merge в
#     afalina (наши правки сборки там отдельным коммитом), upcommit в spec,
#     Release alt1.git<дата коммита>, Version из DRIVER_VER
#     (hal_apollo/svn_version.h);
#  2) версии kernel-headers-modules-6.12/6.18 в p11 (API rdb.altlinux.org,
#     иначе apt-cache хоста); если отличаются от k612_*/k618_* в spec,
#     ставит новые;
#  3) если что-то изменилось: Release +1 (при тех же исходниках),
#     changelog, коммит, тег; с -c ещё сборка и выкладка.
# Запуск: ./update-sources.sh [-c]
COMMIT=0
[ "${1:-}" = -c ] && COMMIT=1
G="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
SPEC="$G/.gear/atbm-wifi.spec"
cd "$G"
[ "$(git rev-parse --abbrev-ref HEAD)" = afalina ] || { echo "switch to branch afalina first" >&2; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "uncommitted changes, commit them first" >&2; exit 1; }
log=""

# 1) upstream master
git fetch -q upstream
UP="$(git rev-parse upstream/master)"
OLDUP="$(sed -n 's/^%define upcommit //p' "$SPEC")"
newsrc=0
if [ "$UP" != "$OLDUP" ] && ! git merge-base --is-ancestor "$UP" HEAD; then
	git merge --no-ff --no-commit upstream/master >/dev/null || { echo "merge conflict, resolve by hand (README-AFALINA.md)" >&2; exit 1; }
	D="$(git log -1 --format=%cd --date=format:%Y%m%d "$UP")"
	V="$(sed -n 's/.*DRIVER_VER[[:space:]]*\([0-9]*\).*/\1/p' hal_apollo/svn_version.h | head -1)"
	sed -i "s/^%define upcommit .*/%define upcommit $UP/; 0,/^Version:.*/s//Version: $V/; 0,/^Release:.*/s//Release: alt1.git$D/" "$SPEC"
	log="$log upstream $(git rev-parse --short "$UP") ($D);"
	newsrc=1
fi

# 2) ядра p11
kver() {
	curl -fs "https://rdb.altlinux.org/api/package/package_info?name=kernel-headers-modules-$1&branch=p11&arch=x86_64" |
		python3 -c 'import json,sys; p=json.load(sys.stdin)["packages"][0]; print(p["version"], p["release"])' 2>/dev/null ||
		apt-cache policy "kernel-headers-modules-$1" |
		sed -n 's/^ *Кандидат: \([^-]*\)-\([^:]*\):.*/\1 \2/p; s/^ *Candidate: \([^-]*\)-\([^:]*\):.*/\1 \2/p'
}
for f in 6.12 6.18; do
	k="$(echo "$f" | tr -d .)"
	set -- $(kver "$f")
	[ $# = 2 ] || { echo "cannot find kernel-headers-modules-$f in p11" >&2; exit 1; }
	old="$(sed -n "s/^%define k${k}_ver //p" "$SPEC")-$(sed -n "s/^%define k${k}_rel //p" "$SPEC")"
	echo "kernel $f: p11 $1-$2, spec $old"
	if [ "$1-$2" != "$old" ]; then
		sed -i "s/^%define k${k}_ver .*/%define k${k}_ver $1/; s/^%define k${k}_rel .*/%define k${k}_rel $2/" "$SPEC"
		log="$log kernel $f $1-$2;"
	fi
done
if [ -z "$log" ]; then
	echo "already up to date"
	exit 0
fi

# 3) Release, changelog, коммит, тег
if [ "$newsrc" = 0 ]; then
	# alt1.git20261214 -> alt2.git20261214
	sed -i 's/^\(Release: alt\)\([0-9]*\)\(\..*\)$/echo "\1$((\2 + 1))\3"/e' "$SPEC"
fi
add_changelog -e "- Rebuild:$log" "$SPEC"
git add -A
VR="$(sed -n 's/^Version:[[:space:]]*//p' "$SPEC" | head -1)-$(sed -n 's/^Release:[[:space:]]*//p' "$SPEC" | head -1)"
git commit -q -m "$VR" -m "$log"
gear-create-tag
echo "updated:$log tag $VR"
if [ "$COMMIT" = 1 ]; then
	"$G/../build-gear.sh" atbm-wifi
else
	echo "next: ~/aflinux/git/RPM/build-gear.sh atbm-wifi"
fi
